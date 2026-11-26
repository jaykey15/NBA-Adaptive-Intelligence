"""V1.8.9: lagged Four Factors and forward-only stacked PPP. No live use."""
from collections import defaultdict
from datetime import date
from statistics import fmean
from records import require
from pace_efficiency import target
from pace_efficiency_v187 import replay,EXCEPTIONS,MODELS
from dynamic_ppp_v188 import weights,fit,make,metrics,pd,score_metrics
from pace_diagnostics_v1871 import score_predictions,score
from evaluation import paired_delta

ADV=MODELS[2]
FIELDS=("home_ppp","away_ppp","total","margin")

def profiles(hist,day,centers,half_life,prior):
    import numpy as np
    # hist entries: (date ordinal, observed offense vector, observed allowed vector)
    if not hist:return np.array(centers),np.array(centers)
    seq=hist[-30:]
    require(max(x[0] for x in seq)<day,"Same-day or future profile")
    w=np.exp2(-np.array([day-x[0] for x in seq])/half_life)
    return tuple((w@np.array([x[k] for x in seq])+prior*np.array(centers))/(w.sum()+prior) for k in (1,2))

def feature_block(off,allowed,centers,scales):
    import numpy as np
    a=(np.asarray(off)-centers)/scales;b=(np.asarray(allowed)-centers)/scales
    return np.column_stack((a,b,a*b)).ravel()

def cols(v,n):
    return list(range(n))+[n+3*i+j for i in v["blocks"] for j in range(3 if v["interaction"] else 2)]

def multifit(x,y,w,lam):
    import numpy as np
    x=np.column_stack((np.ones(len(x)),x));d=np.eye(x.shape[1])*lam;d[0,0]=0
    return np.linalg.solve(x.T@(w[:,None]*x)+d,x.T@(w[:,None]*y))

def study(games,protocol,cfg,prior,experiment):
    import numpy as np
    require(experiment["production_active"] is False and prior["training"]["selected"]=="half_life_60","Approved baseline changed")
    variants=experiment["variants"];names=experiment["factors"]
    centers=np.asarray(experiment["centers"]);scales=np.asarray(experiment["scales"])
    v={"half_life_days":experiment["half_life_days"],"season_weight":1}
    lam=experiment["ridge_lambda"]
    b,days=replay(games,protocol);require(len(b)==5975 and days==793,"Prior coverage changed")
    base={r["id"]:r for r in b}
    fixed,_=score_predictions(games,cfg,protocol)
    targets=[]
    for g in games:
        if g["venue_type"]!="home_court" or g["id"] in EXCEPTIONS:continue
        t=target(g);t["season"]=g["season"];targets.append(t)
    targets.sort(key=lambda x:(x["day"],x["id"]))
    teams=sorted({g[k] for g in targets for k in ("home","away")});ix={t:i for i,t in enumerate(teams)}
    n=2*len(teams)+1
    def identity(t,o,h):
        a=np.zeros(n);a[ix[t]]=1;a[len(teams)+ix[o]]=1;a[-1]=h;return a
    by=defaultdict(list)
    for i,g in enumerate(targets):by[g["day"]].append(i)
    ords=np.array([date.fromisoformat(g["day"]).toordinal() for g in targets])
    seasons=np.array([g["season"] for g in targets])
    ys=np.array([g[s+"_ppp"] for g in targets for s in ("home","away")])
    fs=np.array([[g[s+"_four_factors"][k] for k in names] for g in targets for s in ("home","away")],dtype=float)
    require(np.isfinite(fs).all() and (fs>=0).all(),"Invalid factors")
    require((fs[:,:3]<=1.5).all() and (fs[:,3]<=2).all(),"Implausible factors")
    mat=np.zeros((2*len(targets),n+12));naive=np.zeros_like(fs)
    hist=defaultdict(list);phist=defaultdict(list)
    # Store only memory-local past forecasts for the mediated model.
    oof=np.full_like(fs,np.nan);oof_base=np.full(len(ys),np.nan)
    rows=[];factor_rows=[];meta_days=0
    for d,indices in sorted(by.items()):
        day=date.fromisoformat(d).toordinal();y=targets[indices[0]]["season"]
        for i in indices:
            g=targets[i]
            for j,(s,o) in enumerate((("home","away"),("away","home"))):
                a,al=profiles(phist[g[s]],day,centers,experiment["half_life_days"],experiment["profile_prior_games"])
                b0,bl=profiles(phist[g[o]],day,centers,experiment["half_life_days"],experiment["profile_prior_games"])
                mat[2*i+j]=np.r_[identity(g[s],g[o],j==0),feature_block(a,bl,centers,scales)]
                naive[2*i+j]=(a+bl)/2
        sample=[i for i in indices if targets[i]["id"] in base]
        if sample:
            seq=np.array(sorted({i for h in hist.values() for i in h[-experiment["window"]:]}),dtype=int)
            require(len(seq)>=protocol["minimum_fit_games"] and max(ords[seq])<day,"Insufficient or future fit rows")
            ids=np.column_stack((2*seq,2*seq+1)).ravel();w=np.repeat(weights(day-ords[seq],seasons[seq],y,v),2)
            fitters={}
            for variant in variants:
                if variant.get("mediated"):continue
                columns=cols(variant,n)
                fitters[variant["id"]]=(columns,fit(mat[ids][:,columns],ys[ids],w,lam))
            fc=multifit(mat[ids],fs[ids],w,lam)
            meta_ids=ids[np.isfinite(oof_base[ids]) & np.isfinite(oof[ids]).all(axis=1)]
            meta=None
            if len(meta_ids)>=200:
                mw=w[np.isfinite(oof_base[ids]) & np.isfinite(oof[ids]).all(axis=1)]
                mw=mw/mw.mean()
                meta=fit((oof[meta_ids]-centers)/scales,ys[meta_ids]-oof_base[meta_ids],mw,lam)
                meta_days+=1
            for i in sample:
                g=targets[i];r=base[g["id"]];a=r["actual"];pace=r["pred"][ADV]["pace"]
                actual=make(a["pace"],a["home_ppp"],a["away_ppp"])
                out=dict(id=g["id"],day=d,season=y,ot=r["ot"],actual=actual,pred={})
                current=mat[2*i:2*i+2]
                for m,(columns,co) in fitters.items():
                    h,aw=co[0]+current[:,columns]@co[1:]
                    out["pred"][m]=make(pace,float(h),float(aw))
                fp=fc[0]+current@fc[1:]
                bp=np.array([out["pred"]["v188"][k] for k in ("home_ppp","away_ppp")])
                oof[2*i:2*i+2]=fp;oof_base[2*i:2*i+2]=bp
                if y<2022:continue
                require(meta is not None,"Insufficient earlier OOF forecasts in evaluation")
                hp,ap=bp+meta[0]+((fp-centers)/scales)@meta[1:]
                out["pred"]["factor_mediated"]=make(pace,float(hp),float(ap))
                if g["id"] in fixed and r["ot"]==0:
                    out["pred"]["score_fixed"]=fixed[g["id"]]
                    out["pred"]["prior_blend"]={"total":.3*fixed[g["id"]]["total"]+.7*r["pred"][ADV]["regulation_equivalent_total"],"margin":fixed[g["id"]]["margin"]}
                rows.append(out)
                factor_rows.append((y,d,fs[2*i:2*i+2],fp,naive[2*i:2*i+2]))
        # No same-day updates before every forecast has been generated.
        for i in indices:
            g=targets[i]
            for j,s in enumerate(("home","away")):
                hist[g[s]].append(i)
                phist[g[s]].append((day,fs[2*i+j],fs[2*i+1-j]))
    dev=[r for r in rows if r["season"] in (2022,2023)]
    val=[r for r in rows if r["season"]==2024];test=[r for r in rows if r["season"]==2025]
    require(len(dev)==2454 and len(val)==1224 and len(test)==1225,"Common cohort changed")
    models=[z["id"] for z in variants]
    def comp(s):return {m:metrics(s,m) for m in models}
    dm,vm,tm=comp(dev),comp(val),comp(test)
    for k in FIELDS:
        require(abs(tm["v188"][k]["mae"]-prior["training"]["historical_test_metrics"]["half_life_60"][k]["mae"])<1e-9,"V1.8.8 metric reproduction failed")
        require(abs(vm["v188"][k]["mae"]-prior["training"]["validation_metrics"]["half_life_60"][k]["mae"])<1e-9,"V1.8.8 validation reproduction failed")
    def obj(m):
        return .5*(.5*(vm[m]["home_ppp"]["mae"]/vm["v188"]["home_ppp"]["mae"]+vm[m]["away_ppp"]["mae"]/vm["v188"]["away_ppp"]["mae"])+vm[m]["margin"]["mae"]/vm["v188"]["margin"]["mae"])
    ranks=sorted([{"id":m,"joint_objective":obj(m)} for m in models],key=lambda z:z["joint_objective"])
    chosen=ranks[0]["id"]
    def ff_report(y):
        f=[z for z in factor_rows if z[0]==y];a=np.concatenate([z[2] for z in f]);p=np.concatenate([z[3] for z in f]);q=np.concatenate([z[4] for z in f])
        return {"games":len(f),"team_rows":len(a),"metrics":{k:{"forecast":score(p[:,i],a[:,i]),"lagged_average":score(q[:,i],a[:,i]),
                  "paired_forecast_minus_lagged_mae":paired_delta([(z[1],float(abs(z[3][j,i]-z[2][j,i])-abs(z[4][j,i]-z[2][j,i]))) for z in f for j in (0,1)])} for i,k in enumerate(names)},
                  "forecast_outside_bounds":{k:int(((p[:,i]<0)|(p[:,i]>(1.5 if i==0 else 1 if i in (1,2) else 2))).sum()) for i,k in enumerate(names)}}
    pair=[r for r in test if "score_fixed" in r["pred"]]
    require(len(pair)==1098,"Prior non-OT common cohort changed")
    subs=defaultdict(list)
    for r in pair:
        m=abs(r["pred"]["score_fixed"]["margin"])
        subs["close_lt4" if m<4 else "large_ge10" if m>=10 else "middle"].append(r)
    return {"status":"historical_four_factors_complete","baseline_reproduced":True,"replay_games":len(base),"candidate_count":len(models),
            "development_n":len(dev),"validation_n":len(val),"historical_test_n":len(test),"meta_fit_days":meta_days,
            "selected":chosen,"validation_ranking":ranks,"development_metrics":dm,"validation_metrics":vm,"historical_test_metrics":tm,
            "selected_minus_v188":{k:pd(test,chosen,"v188",k) for k in FIELDS},
            "interaction_minus_additive":{k:pd(test,"all_interaction","all_additive",k) for k in FIELDS},
            "leave_one_out_minus_full":{m:{k:pd(test,m,"all_interaction",k) for k in FIELDS} for m in models if m.startswith("interaction_without_")},
            "factor_forecast":{"validation":ff_report(2024),"historical_test":ff_report(2025)},
            "same_non_ot":{"n":len(pair),"metrics":{m:score_metrics(pair,m) for m in dict.fromkeys(("v188",chosen,"score_fixed","prior_blend"))},
              "selected_minus_score_fixed":{k:pd(pair,chosen,"score_fixed",k) for k in ("total","margin")},
              "selected_minus_prior_blend":{k:pd(pair,chosen,"prior_blend",k) for k in ("total","margin")}},
            "strength_subgroups":{k:{"n":len(s),"metrics":{m:score_metrics(s,m) for m in dict.fromkeys(("v188",chosen,"score_fixed"))}} for k,s in subs.items()},
            "notes":experiment["notes"]+["All 12 candidates, validation-selected single ID; no historical test retuning. Individual ablation estimates are exploratory, not causal or multiplicity-adjusted. FTr is FTA/FGA, not FTM/FGA."]}
