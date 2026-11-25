"""V1.8.7.1 private fixed historical error diagnostics, not production."""
from collections import defaultdict,Counter
from datetime import date
from statistics import fmean
from math import sqrt
from records import require
from pace_efficiency_v187 import replay,EXCEPTIONS,MODELS,ridge
from pace_efficiency import target
from historical_training import feature_rows
from quantitative import fit_ridge,predict_ridge
from evaluation import paired_delta

KEYS=("total","margin")
ADV=MODELS[2]
GRID=[i/10 for i in range(11)]

def score(pred,actual):
    errors=[p-a for p,a in zip(pred,actual)]
    require(errors,"Empty evaluation")
    return dict(n=len(errors),mae=fmean(abs(e) for e in errors),rmse=sqrt(fmean(e*e for e in errors)),bias=fmean(errors))

def pred_of(r,m,k):
    return r["pred"][m][k]

def summarize(rows,models):
    if not rows:return {"n":0}
    return {"n":len(rows),"metrics":{m:{k:score([pred_of(r,m,k) for r in rows],[r["actual"][k] for r in rows]) for k in KEYS} for m in models}}

def delta(rows,a,b,k):
    return paired_delta([(r["day"],abs(pred_of(r,a,k)-r["actual"][k])-abs(pred_of(r,b,k)-r["actual"][k])) for r in rows])

def oracle(r):
    p=r["pace_actual"];q=r["pace_pred"];h,a=r["ppp_actual"];i,j=r["ppp_pred"]
    def make(x,y,z):return {"total":x*(y+z),"margin":x*(y-z)}
    return {"predicted_both":make(q,i,j),"actual_pace_only":make(p,i,j),
            "actual_ppp_only":make(q,h,a),"actual_both":make(p,h,a)}

def oracle_report(rows):
    m=[oracle(r) for r in rows];o={}
    for n in m[0]:
        o[n]={k:score([x[n][k] for x in m],[r["actual"][k] for r in rows]) for k in KEYS}
    require(max(o["actual_both"][k]["mae"] for k in KEYS)<1e-9,"Oracle identity mismatch")
    return {"n":len(rows),"metrics":o,"gain_vs_predicted_both":{n:{k:o["predicted_both"][k]["mae"]-o[n][k]["mae"] for k in KEYS} for n in o},
            "note":"Realized information is used exclusively for postgame diagnostic substitution, not a forecast or guaranteed achievable improvement."}

def select_weight(rows,k):
    # weight on advanced model; tie favors simpler original score model.
    vals=[{"advanced_weight":w,"mae":fmean(abs((1-w)*pred_of(r,"score_fixed",k)+w*pred_of(r,ADV,k)-r["actual"][k]) for r in rows)} for w in GRID]
    return min(vals,key=lambda x:(x["mae"],x["advanced_weight"])),vals

def pregame_groups(games,c):
    # Full schedule for rest and season stage; eligible same-population history for performance proxies.
    grouped=defaultdict(list);hist=defaultdict(list);last={};season_count=Counter();out={}
    for g in games:grouped[g["day"]].append(g)
    for day,gs in sorted(grouped.items()):
        dt=date.fromisoformat(day)
        for g in gs:
            h,a=g["home"],g["away"];hs,as_=hist[h][-30:],hist[a][-30:]
            labels={"season_stage":"early_0_19" if min(season_count[g["season"],h],season_count[g["season"],a])<20 else "later_20_plus"}
            if h in last and a in last:
                b2=[(dt-last[t]).days==1 for t in (h,a)]
                labels["rest"]="both_b2b" if all(b2) else "home_only_b2b" if b2[0] else "away_only_b2b" if b2[1] else "neither_b2b"
            if min(len(hs),len(as_))>=10:
                ph,pa=[fmean(x[0] for x in seq) for seq in (hs,as_)]
                labels["pace_matchup"]=("fast_fast" if min(ph,pa)>=100 else "slow_slow" if max(ph,pa)<98 else
                    "fast_slow" if min(ph,pa)<98 and max(ph,pa)>=100 else "middle_other")
            if min(len(hs),len(as_))>=30:
                change=max(abs(fmean(x[1] for x in seq[-10:])-fmean(x[1] for x in seq[:-10])) for seq in (hs,as_))
                labels["recent_ppp_change"]="large_ge_0.05" if change>=.05 else "small_lt_0.05"
            out[g["id"]]=labels
        for g in gs:
            for t in (g["home"],g["away"]):
                last[t]=dt;season_count[g["season"],t]+=1
            if g["venue_type"]=="home_court" and g["id"] not in EXCEPTIONS:
                t=target(g)
                for side in ("home","away"):hist[g[side]].append((t["pace"],t[side+"_ppp"]))
    return out

def score_predictions(games,cfg,protocol):
    eligible=[g for g in games if g["venue_type"]=="home_court" and g["id"] not in EXCEPTIONS]
    basic=[dict(source_id=g["id"],season=g["season"],date=g["day"],home=g["home"],away=g["away"],
                home_score=g["home_box"]["pts"],away_score=g["away_box"]["pts"]) for g in eligible]
    b=feature_rows(basic,cfg);idx={r["game_id"]:r for r in b}
    tr=[r for r in b if r["season"] in cfg["splits"]["train"]]
    co={k:fit_ridge(tr,k,cfg["model"]["ridge_lambda"]) for k in KEYS}
    fixed={r["game_id"]:{k:predict_ridge(co[k],r["x"]) for k in KEYS} for r in b if r["season"]>=2024}
    # Aligned fit schedule and union of last 30 appearances per team; score features
    # retain original Elo and rolling score definitions; normalized target, lambda20.
    grouped=defaultdict(list);past=[];hist=defaultdict(list);rolling={}
    for g in eligible:grouped[g["day"]].append(g)
    for d,gs in sorted(grouped.items()):
        keep={g["id"] for seq in hist.values() for g in seq[-protocol["rolling_window_games"]:]}
        seq=[g for g in past if g["id"] in keep and g["id"] in idx]
        if len(seq)>=protocol["minimum_fit_games"]:
            x=[idx[g["id"]]["x"] for g in seq]
            fits={k:ridge(x,[idx[g["id"]][k]*48/g["duration_minutes"] for g in seq],protocol["ridge_lambda"]).tolist() for k in KEYS}
            for g in gs:
                if g["id"] in idx and min(len(hist[g["home"]]),len(hist[g["away"]]))>=protocol["minimum_prior_team_games"]:
                    rolling[g["id"]]={k:predict_ridge(fits[k],idx[g["id"]]["x"]) for k in KEYS}
        for g in sorted(gs,key=lambda g:g["id"]):
            past.append(g);hist[g["home"]].append(g);hist[g["away"]].append(g)
    return fixed,rolling

def study(games,protocol,cfg,prior):
    import numpy as np
    rows,days=replay(games,protocol)
    require(len(rows)==prior["training"]["n"]==5975 and days==prior["training"]["fitting_days"],"Prior replay coverage changed")
    fixed,rolling=score_predictions(games,cfg,protocol)
    groups=pregame_groups(games,protocol)
    allrows=[];pair=[]
    for r in rows:
        if r["season"] not in (2024,2025):continue
        a=r["actual"];p=r["pred"][ADV]
        actual={k:a["regulation_equivalent_"+k] for k in KEYS}
        preds={m:{k:r["pred"][m]["regulation_equivalent_"+k] for k in KEYS} for m in MODELS}
        x=dict(id=r["id"],season=r["season"],day=r["day"],actual=actual,pred=preds,
               pace_actual=a["pace"],pace_pred=p["pace"],ppp_actual=(a["home_ppp"],a["away_ppp"]),
               ppp_pred=(p["home_ppp"],p["away_ppp"]),groups=dict(groups[r["id"]]))
        allrows.append(x)
        if r["ot"]!=0 or r["id"] not in fixed:continue
        x["pred"]["score_fixed"]=fixed[r["id"]]
        require(r["id"] in rolling,"Aligned model missing common fixture")
        x["pred"]["score_rolling"]=rolling[r["id"]]
        m=abs(fixed[r["id"]]["margin"])
        x["groups"]["pregame_strength_gap"]="close_lt_4" if m<4 else "large_ge_10" if m>=10 else "medium_4_10"
        x["groups"]["postgame_margin"]="blowout_ge_20" if abs(actual["margin"])>=20 else "other"
        pair.append(x)
    val=[r for r in pair if r["season"]==2024];test=[r for r in pair if r["season"]==2025]
    require(len(test)==prior["training"]["score_baseline_same_non_ot_games"]["n"]==1098 and len(val)>=900,"Common cohort differs")
    for k in KEYS:
        for m in ("score_fixed",ADV):
            old="score_ridge" if m=="score_fixed" else m
            v=fmean(abs(pred_of(r,m,k)-r["actual"][k]) for r in test)
            require(abs(v-prior["training"]["score_baseline_same_non_ot_games"][k+"_mae"][old])<1e-8,"Published MAE reproduction failed")
    weights={};search={}
    for k in KEYS:
        best,grid=select_weight(val,k);weights[k]=best["advanced_weight"];search[k]=grid
    for r in pair:
        r["pred"]["blend"]={k:(1-weights[k])*pred_of(r,"score_fixed",k)+weights[k]*pred_of(r,ADV,k) for k in KEYS}
    models=("score_fixed","score_rolling",ADV,"raw_team_average","league_mean","blend")
    by={}
    for label,seq in (("validation",val),("historical_test",test)):
        z=summarize(seq,models)
        z["paired_mae_deltas"]={f"{a}_minus_{b}":{k:delta(seq,a,b,k) for k in KEYS}
          for a,b in ((ADV,"score_fixed"),(ADV,"score_rolling"),("blend","score_fixed"),("blend",ADV))}
        z["error_correlation"]={k:float(np.corrcoef([pred_of(r,"score_fixed",k)-r["actual"][k] for r in seq],
              [pred_of(r,ADV,k)-r["actual"][k] for r in seq])[0,1]) for k in KEYS}
        z["blend_wins_fraction_vs_fixed"]={k:fmean(abs(pred_of(r,"blend",k)-r["actual"][k])<abs(pred_of(r,"score_fixed",k)-r["actual"][k]) for r in seq) for k in KEYS}
        by[label]=z
    strata=defaultdict(list)
    for r in test:
        for k,v in r["groups"].items():strata[k,v].append(r)
    sub={}
    for (k,v),seq in sorted(strata.items()):
        z=summarize(seq,("score_fixed",ADV,"blend"))
        z["small_sample"]=len(seq)<40
        # Descriptive, no claim of subgroup effect or significance.
        sub.setdefault(k,{})[v]=z
    return {"status":"historical_diagnostic_complete","reproduced_v187":True,"replay_games":len(rows),"fitting_days":days,
            "paired_non_ot":by,"oracle_all_eligible":{"validation":oracle_report([r for r in allrows if r["season"]==2024]),
            "historical_test":oracle_report([r for r in allrows if r["season"]==2025])},
            "oracle_same_non_ot":{"validation":oracle_report(val),"historical_test":oracle_report(test)},
            "blend_advanced_weights":weights,"validation_weight_grid":search,"subgroups_historical_test":sub,
            "notes":["Oracle variables are postgame only. Non-OT common cohort selection is retrospective, not known pre-tip.",
            "Weights chosen separately by endpoint on 2024-25 only, grid 0..1 step .1; 2025-26 already seen, exploratory reuse.",
            "Rolling score comparison aligns daily fit timing, 30-game union, lambda and normalized response; score feature histories and season reset differ by design.",
            "No subgroup model selection or promotion, no multiple comparison adjustment, no independent prospective validation.",
            "Only aggregate diagnostics retained; no row-level data, forecasts, or fitted coefficients persisted."]}
