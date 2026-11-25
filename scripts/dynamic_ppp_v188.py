"""Fixed historical PPP ablations with immutable V1.8.7 Pace predictions."""
from collections import defaultdict
from datetime import date
from statistics import fmean
from records import require
from pace_efficiency_v187 import replay,EXCEPTIONS,MODELS
from pace_efficiency import target
from pace_diagnostics_v1871 import score_predictions,pregame_groups,score
from evaluation import paired_delta

ADV=MODELS[2]
FIELDS=("home_ppp","away_ppp","total","margin")
def weights(ages,seasons,y,v):
    import numpy as np
    w=np.ones(len(ages),dtype=float)
    if v["half_life_days"] is not None:w*=np.exp2(-np.asarray(ages)/v["half_life_days"])
    w*=np.power(v["season_weight"],y-np.asarray(seasons))
    require(w.sum()>0,"Zero effective training weight")
    return w/w.mean()

def fit(x,y,w,lam):
    import numpy as np
    x=np.asarray(x,dtype=float);y=np.asarray(y,dtype=float)
    x=np.column_stack((np.ones(len(x)),x));d=np.eye(x.shape[1])*lam;d[0,0]=0
    return np.linalg.solve(x.T@(w[:,None]*x)+d,x.T@(w*y))

def contrast(h,a,scale):
    m=(h+a)/2;d=(h-a)*scale/2
    return m+d,m-d

def make(p,h,a):
    return dict(home_ppp=h,away_ppp=a,total=p*(h+a),margin=p*(h-a))

def metrics(rows,model):
    return {k:score([r["pred"][model][k] for r in rows],[r["actual"][k] for r in rows]) for k in FIELDS}
def pd(rows,a,b,k):
    return paired_delta([(r["day"],abs(r["pred"][a][k]-r["actual"][k])-abs(r["pred"][b][k]-r["actual"][k])) for r in rows])
def score_metrics(rows,model):
    return {k:score([r["pred"][model][k] for r in rows],[r["actual"][k] for r in rows]) for k in ("total","margin")}

def study(games,protocol,cfg,prior,experiment):
    import numpy as np
    variants=experiment["variants"]
    require(experiment["production_active"] is False and experiment["selection"]["season"]==2024,"Frozen research protocol required")
    b,days=replay(games,protocol);require(len(b)==5975 and days==793,"Baseline coverage changed")
    base={r["id"]:r for r in b}
    fixed,rolling=score_predictions(games,cfg,protocol)
    groups=pregame_groups(games,protocol)
    targets=[]
    for g in games:
        if g["venue_type"]!="home_court" or g["id"] in EXCEPTIONS:continue
        t=target(g);t["season"]=g["season"];targets.append(t)
    targets.sort(key=lambda x:(x["day"],x["id"]))
    ts=sorted({t[k] for t in targets for k in ("home","away")});ix={t:i for i,t in enumerate(ts)};n=len(ts)
    def x(t,o,h):
        v=np.zeros(2*n+1);v[ix[t]]=1;v[n+ix[o]]=1;v[-1]=h;return v
    mat=np.array([q for g in targets for q in (x(g["home"],g["away"],1),x(g["away"],g["home"],0))])
    ys=np.array([g[s+"_ppp"] for g in targets for s in ("home","away")])
    ords=np.array([date.fromisoformat(g["day"]).toordinal() for g in targets])
    seasons=np.array([g["season"] for g in targets])
    by=defaultdict(list);hist=defaultdict(list);rows=[]
    for i,g in enumerate(targets):by[g["day"]].append(i)
    for d,indices in sorted(by.items()):
        sample=[i for i in indices if targets[i]["id"] in base and targets[i]["season"]>=2022]
        if sample:
            y=targets[indices[0]]["season"];day=date.fromisoformat(d).toordinal()
            fits={}
            for v in variants:
                # Same union-of-team windows definition as original, with no same-day outcomes.
                seq=np.array(sorted({i for h in hist.values() for i in h[-v["window"]:]}),dtype=int)
                require(len(seq)>=protocol["minimum_fit_games"] and max(ords[seq])<day,"Insufficient or future training rows")
                ids=np.column_stack((2*seq,2*seq+1)).ravel()
                w=weights(day-ords[seq],seasons[seq],y,v)
                fits[v["id"]]=fit(mat[ids],ys[ids],np.repeat(w,2),v["lambda"])
            for i in sample:
                g=targets[i];r=base[g["id"]];p=r["pred"][ADV]["pace"];a=r["actual"]
                actual=make(a["pace"],a["home_ppp"],a["away_ppp"])
                out=dict(id=g["id"],day=d,season=y,ot=r["ot"],actual=actual,pred={},groups=groups[g["id"]])
                for v in variants:
                    co=fits[v["id"]]
                    h,aw=[float(co[0]+co[1:]@q) for q in mat[2*i:2*i+2]]
                    h,aw=contrast(h,aw,v["contrast_scale"])
                    out["pred"][v["id"]]=make(p,h,aw)
                for k in ("home_ppp","away_ppp"):
                    require(abs(out["pred"]["v187"][k]-r["pred"][ADV][k])<1e-9,"Weighted baseline not equivalent")
                if g["id"] in fixed and r["ot"]==0:
                    out["pred"]["score_fixed"]=fixed[g["id"]]
                    out["pred"]["prior_blend"]={"total":.3*fixed[g["id"]]["total"]+.7*out["pred"]["v187"]["total"],"margin":fixed[g["id"]]["margin"]}
                rows.append(out)
        for i in indices:
            g=targets[i]
            hist[g["home"]].append(i);hist[g["away"]].append(i)
    dev=[r for r in rows if r["season"] in (2022,2023)]
    val=[r for r in rows if r["season"]==2024];test=[r for r in rows if r["season"]==2025]
    require(len(val)==1224 and len(test)==1225,"Full cohort changed")
    def comp(seq):return {v["id"]:metrics(seq,v["id"]) for v in variants}
    vm=comp(val);dm=comp(dev);tm=comp(test)
    def obj(m):
        return .5*(.5*(vm[m]["home_ppp"]["mae"]/vm["v187"]["home_ppp"]["mae"]+vm[m]["away_ppp"]["mae"]/vm["v187"]["away_ppp"]["mae"])+vm[m]["margin"]["mae"]/vm["v187"]["margin"]["mae"])
    ranks=sorted([dict(id=v["id"],joint_objective=obj(v["id"])) for v in variants],key=lambda a:a["joint_objective"])
    chosen=ranks[0]["id"]
    # Single selected candidate, compared with baseline on untouched-by-this-selection historical test.
    p=[r for r in test if "score_fixed" in r["pred"]];pv=[r for r in val if "score_fixed" in r["pred"]]
    require(len(p)==1098 and len(pv)==1090,"Score comparison cohort changed")
    sub=defaultdict(list)
    for r in p:
        m=abs(r["pred"]["score_fixed"]["margin"])
        sub["strength_close" if m<4 else "strength_large" if m>=10 else "strength_medium"].append(r)
        if "recent_ppp_change" in r["groups"]:sub[r["groups"]["recent_ppp_change"]].append(r)
        sub[r["groups"]["season_stage"]].append(r)
    return {"status":"historical_dynamic_ppp_complete","baseline_reproduced":True,"replay_games":len(b),"candidate_count":len(variants),
            "development_n":len(dev),"validation_n":len(val),"historical_test_n":len(test),"selected":chosen,
            "validation_ranking":ranks,"development_metrics":dm,"validation_metrics":vm,"historical_test_metrics":tm,
            "selected_minus_v187":{k:pd(test,chosen,"v187",k) for k in FIELDS},
            "same_non_ot":{"n":len(p),"validation_n":len(pv),"metrics":{m:score_metrics(p,m) for m in dict.fromkeys(("v187",chosen,"score_fixed","prior_blend"))},
              "selected_minus_score_fixed":{k:pd(p,chosen,"score_fixed",k) for k in ("total","margin")},
              "selected_minus_prior_blend":{k:pd(p,chosen,"prior_blend",k) for k in ("total","margin")}},
            "selected_subgroups":{k:{"n":len(s),"metrics":{m:score_metrics(s,m) for m in dict.fromkeys(("v187",chosen,"score_fixed"))}} for k,s in sub.items()},
            "notes":experiment["notes"]+["Development metrics descriptive, only 2024-25 selects; 2025-26 all candidates reported for transparency, not used to change selected ID.","No new information or player covariates. Marginal intervals exploratory and not adjusted for model search."]}
