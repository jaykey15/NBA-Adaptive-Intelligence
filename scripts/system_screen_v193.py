"""V1.9.3 same-cohort redundancy audit and fixed-grid model-family screen.
Only aggregate results persist. Never certify historical pre-tip public clocks.
"""
from collections import defaultdict
from datetime import date
from statistics import fmean
import numpy as np
from records import require
from pace_diagnostics_v1871 import score
from evaluation import paired_delta

ENDPOINTS=("total","margin")
MODELS=("frozen_v1924","ridge_full","ridge_delta","hgb_team","hgb_full","hgb_delta","hgb_median_full","hgb_shrink_full")
SPECS={"ridge_full":("ridge","full"),"ridge_delta":("ridge","delta"),"hgb_team":("squared_error","team"),"hgb_full":("squared_error","full"),"hgb_delta":("squared_error","delta"),"hgb_median_full":("absolute_error","full")}
PARENT="T30_direct_refit"
def inputs(b,h,n):
    t=np.array([b[k] for k in ("pace","home_ppp","away_ppp","total","margin")],float)
    out={}
    for k in ENDPOINTS:
        a=np.asarray(h[k],float);z=np.asarray(n[k],float)
        require(a.shape==z.shape==(16,),"Frozen player dimensions changed")
        out[k]={"team":t,"full":np.r_[t,a,z],"delta":np.r_[t,a,z-a]}
    return out

def fit_family(seq,config):
    from sklearn.ensemble import HistGradientBoostingRegressor
    from sklearn.linear_model import Ridge
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    models={}
    for m,(kind,block) in SPECS.items():
        for k in ENDPOINTS:
            x=np.array([z["x"][k][block] for z in seq])
            y=np.array([z["actual"][k]-z["base"][k] for z in seq])
            if kind=="ridge":reg=make_pipeline(StandardScaler(),Ridge(alpha=config["fit"]["ridge_lambda"]))
            else:
                opts=dict(config["fit"]["hgb"] if kind=="squared_error" else config["fit"]["robust"])
                opts["loss"]=kind
                if kind=="absolute_error":opts["learning_rate"]=.05
                reg=HistGradientBoostingRegressor(**opts,random_state=193)
            models[m,k]=reg.fit(x,y)
    return models
def infer(b,x,models):
    return {m:{k:float(b[k]+models[m,k].predict(x[k][block][None,:])[0]) for k in ENDPOINTS} for m,(_,block) in SPECS.items()}
def summarize(rows,m):
    p=[r["pred"][m] for r in rows]
    a=[r["actual"] for r in rows]
    out={k:score([z[k] for z in p],[z[k] for z in a]) for k in ENDPOINTS}
    out["winner_sign_accuracy"]=fmean(float(np.sign(x["margin"])==np.sign(y["margin"])) for x,y in zip(p,a))
    return out
def paired(rows,a,b):
    return {k:paired_delta([(r["day"],abs(r["pred"][a][k]-r["actual"][k])-abs(r["pred"][b][k]-r["actual"][k])) for r in rows]) for k in ENDPOINTS}
def correlation(a,b):
    a=np.asarray(a);b=np.asarray(b)
    return float(np.corrcoef(a,b)[0,1]) if np.std(a)>1e-12 and np.std(b)>1e-12 else None
def redundancy(seq):
    out={}
    for k in ENDPOINTS:
        x=np.array([z["x"][k]["full"] for z in seq]);base=x[:,:5];h=x[:,5:21];n=x[:,21:]
        cross=[correlation(h[:,i],n[:,i]) for i in range(16)]
        r=[correlation(base[:,i],n[:,j]) for i in range(5) for j in range(16)]
        a=x[:,np.std(x,axis=0)>1e-12];a=(a-a.mean(axis=0))/a.std(axis=0)
        s=np.linalg.svd(a,compute_uv=False);eff=(s*s)/(s*s).sum()
        out[k]={"n":len(x),"matching_historical_updated_correlations":cross,"count_abs_ge_0_8":sum(v is not None and abs(v)>=.8 for v in cross),"team_updated_max_abs_correlation":max(abs(v) for v in r if v is not None),"team_updated_pairs_abs_ge_0_8":sum(v is not None and abs(v)>=.8 for v in r),"nominal_features":x.shape[1],"nonconstant_features":a.shape[1],"rank":int(np.linalg.matrix_rank(a)),"components_for_90pct_variance":int(np.searchsorted(np.cumsum(eff),.9)+1)}
    return out
def oracle_diagnostic(rows):
    ret={}
    for mode in ("prediction","actual_pace","actual_ppp","both"):
        values=[]
        for r in rows:
            p=r["pred"][PARENT];a=r["actual"]
            pace=a["pace"] if mode in ("actual_pace","both") else p["pace"]
            h=a["home_ppp"] if mode in ("actual_ppp","both") else p["home_ppp"]
            v=a["away_ppp"] if mode in ("actual_ppp","both") else p["away_ppp"]
            values.append({"total":pace*(h+v),"margin":pace*(h-v)})
        ret[mode]={k:score([z[k] for z in values],[r["actual"][k] for r in rows]) for k in ENDPOINTS}
    return ret
def tail(rows):
    err=[abs(r["pred"][PARENT]["margin"]-r["actual"]["margin"]) for r in rows];den=sum(err)
    out={}
    for name,sel in (("actual_blowout_ge20",lambda r:abs(r["actual"]["margin"])>=20),("actual_other",lambda r:abs(r["actual"]["margin"])<20),("pregame_close_lt4",lambda r:abs(r["pred"][PARENT]["margin"])<4),("pregame_mid_4_to10",lambda r:4<=abs(r["pred"][PARENT]["margin"])<10),("pregame_large_ge10",lambda r:abs(r["pred"][PARENT]["margin"])>=10)):
        sub=[r for r in rows if sel(r)]
        if sub:out[name]={"n":len(sub),"metrics":summarize(sub,PARENT),"margin_absolute_error_share":sum(abs(r["pred"][PARENT]["margin"]-r["actual"]["margin"]) for r in sub)/den}
    return out
def screen(common,pool,selection_start,config):
    require(config["models"]==list(MODELS) and config["production_active"] is False,"Screen protocol changed")
    days=defaultdict(list)
    for row in common:days[row["day"]].append(row)
    training=sorted(pool.values(),key=lambda z:z["day"])
    models=None;lastweek=None;fits=0;evalrows=[]
    for d,rs in sorted(days.items()):
        day=date.fromisoformat(d).toordinal();week=tuple(date.fromisoformat(d).isocalendar()[:2])
        if week!=lastweek:
            seq=[z for z in training if 0<day-z["ordinal"]<=config["fit"]["rolling_days"]]
            if len(seq)<config["fit"]["minimum_games"]:continue
            require(all(z["day"]<d for z in seq),"Same-day leakage")
            models=fit_family(seq,config);lastweek=week;fits+=1
        if models is None:continue
        # First eligible week refits; never include current day outcomes.
        for r in rs:
            if not (r["season"]==2025 or r["season"]==2024 and d>=selection_start):continue
            z=pool[r["id"]];pred=infer(z["base"],z["x"],models)
            frozen={k:r["pred"][PARENT][k] for k in ENDPOINTS}
            pred["frozen_v1924"]=frozen
            pred["hgb_shrink_full"]={k:(frozen[k]+pred["hgb_full"][k])/2 for k in ENDPOINTS}
            evalrows.append({**r,"pred":{**r["pred"],**pred}})
    val=[r for r in evalrows if r["season"]==2024];test=[r for r in evalrows if r["season"]==2025]
    require((len(val),len(test))==(596,1040),"Unified screen cohort changed")
    vm={m:summarize(val,m) for m in MODELS};tm={m:summarize(test,m) for m in MODELS}
    obj=lambda m:fmean(vm[m][k]["mae"]/vm["frozen_v1924"][k]["mae"] for k in ENDPOINTS)
    ranks=[{"model":m,"relative_joint_mae":obj(m),"relative_improvement":1-obj(m)} for m in sorted(MODELS,key=obj)]
    chosen=ranks[0]["model"]
    prior_models=("team_baseline","legacy_hist","hist_direct_fixed","T120_struct_refit",PARENT,"oracle_direct_refit")
    correlations={m:{k:correlation([r["pred"][m][k]-r["actual"][k] for r in test],[r["pred"][PARENT][k]-r["actual"][k] for r in test]) for k in ENDPOINTS} for m in prior_models}
    return {"status":"historical_system_audit_complete","validation_n":len(val),"historical_test_n":len(test),"weekly_fit_count":fits,"selected":chosen,"validation_ranking":ranks,"validation_metrics":vm,"historical_test_metrics":tm,"paired_vs_frozen":{m:paired(test,m,"frozen_v1924") for m in MODELS},"priority_gate":bool(ranks[0]["relative_improvement"]>=.02),"redundancy_validation":redundancy([pool[r["id"]] for r in val]),"historical_error_correlations":correlations,"oracle_same_test":oracle_diagnostic(test),"tail_audit":tail(test),"non_ot_metrics":{m:summarize([r for r in test if r["ot"]==0],m) for m in MODELS},"independent_test":False,"production_active":False}
