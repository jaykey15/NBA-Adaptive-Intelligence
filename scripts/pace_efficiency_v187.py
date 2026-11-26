"""Fixed V1.8.7 historical replay, no deployment or current-game inputs.
Same model definitions as pace_efficiency.learn; one ridge fit per calendar day.
"""
from collections import defaultdict, Counter
from statistics import fmean
from math import sqrt
from records import require
from pace_efficiency import target, box, decompose
from evaluation import paired_delta
from historical_training import feature_rows
from quantitative import fit_ridge,predict_ridge

EXCEPTIONS={"0022100954","0022400460"}
MODELS=("league_mean","raw_team_average","opponent_adjusted_team_effects")
FIELDS=("pace","home_ppp","away_ppp","regulation_equivalent_total","regulation_equivalent_margin")

def target_exception(g):
    try:return target(g)
    except ValueError as e:
        require(g["id"] in EXCEPTIONS and str(e)=="Unreconciled possession estimates","Unapproved estimator exception")
        h,hp=box(g["home_box"]); a,ap=box(g["away_box"])
        p=(hp+ap)/2; pace=p*48/g["duration_minutes"]; eh=h["pts"]/p; ea=a["pts"]/p
        require(60<=pace<=150 and .5<=eh<=2 and .5<=ea<=2,"Exception rates implausible")
        return dict(id=g["id"],day=g["day"],home=g["home"],away=g["away"],pace=pace,
                    home_ppp=eh,away_ppp=ea,regulation_equivalent_total=pace*(eh+ea),
                    final_total=h["pts"]+a["pts"],overtime_minutes=g["duration_minutes"]-48)

def ridge(x,y,lam):
    import numpy as np
    x=np.asarray(x,dtype=float); y=np.asarray(y,dtype=float)
    x=np.column_stack([np.ones(len(x)),x]); d=np.eye(x.shape[1])*lam; d[0,0]=0
    return np.linalg.solve(x.T@x+d,x.T@y)

def replay(games,c,include_exceptions=False):
    import numpy as np
    grouped=defaultdict(list); past=[]; hist=defaultdict(list); rows=[]; fits=0
    for g in games:
        if g["venue_type"]!="home_court" or (g["id"] in EXCEPTIONS and not include_exceptions):continue
        t=target_exception(g) if include_exceptions else target(g)
        t.update(season=g["season"])
        t["regulation_equivalent_margin"]=t["pace"]*(t["home_ppp"]-t["away_ppp"])
        grouped[t["day"]].append(t)
    for d,day in sorted(grouped.items()):
        day=sorted(day,key=lambda x:x["id"])
        eligible=[g for g in day if min(len(hist[g["home"]]),len(hist[g["away"]]))>=c["minimum_prior_team_games"]]
        keep={g["id"] for seq in hist.values() for g in seq[-c["rolling_window_games"]:]}
        seq=[g for g in past if g["id"] in keep]
        if eligible and len(seq)>=c["minimum_fit_games"]:
            teams=sorted({g[k] for g in seq for k in ("home","away")}); ix={t:i for i,t in enumerate(teams)}; n=len(ix)
            def px(h,a):
                v=np.zeros(n);v[ix[h]]=v[ix[a]]=1;return v
            def ex(t,o,h):
                v=np.zeros(2*n+1);v[ix[t]]=1;v[n+ix[o]]=1;v[-1]=h;return v
            pfit=ridge([px(g["home"],g["away"]) for g in seq],[g["pace"] for g in seq],c["ridge_lambda"])
            x=[];y=[]
            for g in seq:
                for s,o in (("home","away"),("away","home")):
                    x.append(ex(g[s],g[o],s=="home"));y.append(g[s+"_ppp"])
            efit=ridge(x,y,c["ridge_lambda"]);fits+=1
            lg=fmean(g["pace"] for g in seq);le=fmean(y)
            def predict(co,v):return float(co[0]+co[1:]@v)
            def raw(t):
                q=hist[t][-c["rolling_window_games"]:]
                return (fmean(g["pace"] for g in q),fmean(g["home_ppp"] if g["home"]==t else g["away_ppp"] for g in q),
                         fmean(g["away_ppp"] if g["home"]==t else g["home_ppp"] for g in q))
            def output(p,h,a):return dict(pace=p,home_ppp=h,away_ppp=a,
                                           regulation_equivalent_total=p*(h+a),regulation_equivalent_margin=p*(h-a))
            for g in eligible:
                h,a=g["home"],g["away"]
                if h not in ix or a not in ix:continue
                hr,ar=raw(h),raw(a)
                pred={"league_mean":output(lg,le,le),
                      "raw_team_average":output((hr[0]+ar[0])/2,(hr[1]+ar[2])/2,(ar[1]+hr[2])/2),
                      "opponent_adjusted_team_effects":output(predict(pfit,px(h,a)),predict(efit,ex(h,a,True)),predict(efit,ex(a,h,False)))}
                rows.append(dict(id=g["id"],season=g["season"],day=d,ot=g["overtime_minutes"],actual=g,pred=pred))
        # Strictly earlier days only. No current score or possession used in predictions.
        for g in day:
            hist[g["home"]].append(g);hist[g["away"]].append(g);past.append(g)
    return rows,fits

def metrics(rows):
    require(rows,"No evaluation rows")
    def err(r,m,k):return r["pred"][m][k]-r["actual"][k]
    result={}
    for m in MODELS:
        q={}
        for k in FIELDS:
            errors=[err(r,m,k) for r in rows]
            q[k+"_mae"]=fmean(abs(v) for v in errors)
            q[k+"_rmse"]=sqrt(fmean(v*v for v in errors))
            q[k+"_bias"]=fmean(errors)
        dc=[decompose(r["pred"][m],r["actual"]) for r in rows]
        q["total_error_decomposition_mean_absolute"]={k:fmean(abs(z[k]) for z in dc) for k in ("pace","home_efficiency","away_efficiency")}
        result[m]=q
    return {"n":len(rows),"metrics":result,"adjusted_minus_raw_mae":
            {k:paired_delta([(r["day"],abs(err(r,MODELS[2],k))-abs(err(r,MODELS[1],k))) for r in rows]) for k in FIELDS}}

def same_game_score_baseline(games,rows,cfg):
    # Existing score ridge protocol, refitted on same approved home-court population.
    basic=[dict(source_id=g["id"],season=g["season"],date=g["day"],home=g["home"],away=g["away"],
                home_score=g["home_box"]["pts"],away_score=g["away_box"]["pts"])
           for g in games if g["venue_type"]=="home_court" and g["id"] not in EXCEPTIONS]
    b=feature_rows(basic,cfg); tr=[g for g in b if g["season"] in cfg["splits"]["train"]]
    co={k:fit_ridge(tr,k,cfg["model"]["ridge_lambda"]) for k in ("total","margin")}
    idx={g["game_id"]:g for g in b if g["season"]==2025}
    pair=[r for r in rows if r["season"]==2025 and r["ot"]==0 and r["id"] in idx]
    require(len(pair)>=900,"Insufficient matched regulation games")
    o={"n":len(pair),"endpoint":"non-OT final score, same games; advanced target equals final score only for these games"}
    for k in ("total","margin"):
        f="regulation_equivalent_"+k
        err=lambda r:abs(predict_ridge(co[k],idx[r["id"]]["x"])-idx[r["id"]][k])
        o[k+"_mae"]={"score_ridge":fmean(err(r) for r in pair)}
        for m in MODELS:o[k+"_mae"][m]=fmean(abs(r["pred"][m][f]-r["actual"][f]) for r in pair)
        o[k+"_adjusted_minus_score_ridge"]=paired_delta([(r["day"],abs(r["pred"][MODELS[2]][f]-r["actual"][f])-err(r)) for r in pair])
    return o

def evaluate(games,protocol,score_cfg):
    rows,fit_count=replay(games,protocol)
    sens,sens_fits=replay(games,protocol,True)
    counts=Counter(r["season"] for r in rows)
    test=[r for r in rows if r["season"]==2025];val=[r for r in rows if r["season"]==2024]
    require(len(test)>=1000 and len(val)>=1000,"Insufficient heldout coverage")
    return {"status":"historical_rolling_research_complete","n":len(rows),"fitting_days":fit_count,
            "prediction_coverage_by_season":dict(counts),"validation":metrics(val),"test":metrics(test),
            "score_baseline_same_non_ot_games":same_game_score_baseline(games,rows,score_cfg),
            "sensitivity_include_two_officially_confirmed_estimator_exceptions":{
                "n":len(sens),"fitting_days":sens_fits,"test":metrics([r for r in sens if r["season"]==2025])},
            "note":"Fixed rolling parameters, prior calendar days only, not a fresh independent holdout or production validation. No coefficients or row-level predictions retained."}
