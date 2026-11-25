"""V1.8.9.3 controlled sum/contrast separation on fixed private historical data."""
from collections import defaultdict
from datetime import date
from statistics import fmean
from records import require
from pace_efficiency import target
from pace_efficiency_v187 import replay,EXCEPTIONS,MODELS
from pace_diagnostics_v1871 import score_predictions,score
from dynamic_ppp_v188 import weights,fit,make,pd,metrics
from four_factors_v189 import profiles,feature_block,cols
from elo_ppp_v1892 import score_features,orient
from evaluation import paired_delta
ADV=MODELS[2]
FIELDS=("home_ppp","away_ppp","total","margin")
SCORE_FIELDS=("total","margin","home_score","away_score")

def pair_design(x):
    return (x[::2]+x[1::2])/2,(x[::2]-x[1::2])/2

def gap_fit(x,y,w,lam):
    import numpy as np
    return np.linalg.solve(x.T@(w[:,None]*x)+lam*np.eye(x.shape[1]),x.T@(w*y))

def shared_fit(m,d,ym,yd,w,lam):
    import numpy as np
    a=np.r_[np.c_[np.ones(len(m)),m],np.c_[np.zeros(len(d)),d]]
    p=np.eye(a.shape[1])*lam;p[0,0]=0
    u=np.r_[w,w];y=np.r_[ym,yd]
    return np.linalg.solve(a.T@(u[:,None]*a)+p,a.T@(u*y))

def reconstruct(z):
    h=(z["total"]+z["margin"])/2;a=(z["total"]-z["margin"])/2
    require(h>=0 and a>=0,"Negative reconstructed score")
    require(abs(h+a-z["total"])<1e-9 and abs(h-a-z["margin"])<1e-9,"Score identity failed")
    return dict(z,home_score=h,away_score=a)

def smetrics(seq,m):
    return {k:score([r["pred"][m][k] for r in seq],[r["actual"][k] for r in seq]) for k in SCORE_FIELDS}

def region(val,test,m):
    import numpy as np
    def errors(rows):return np.asarray([[r["actual"][k]-r["pred"][m][k] for k in ("total","margin")] for r in rows])
    a=errors(val);b=errors(test);mu=a.mean(axis=0);cov=np.cov(a,rowvar=False)
    inv=np.linalg.inv(cov)
    def d(z):q=z-mu;return np.einsum("ij,jk,ik->i",q,inv,q)
    q=float(np.quantile(d(a),.9,method="higher"))
    return {"validation_n":len(a),"test_n":len(b),"nominal":.9,"empirical_test_coverage":float(np.mean(d(b)<=q)),
            "validation_residual_mean":mu.tolist(),"validation_residual_covariance":cov.tolist(),
            "test_residual_correlation":float(np.corrcoef(b.T)[0,1]),"ellipse_squared_radius":q,
            "note":"Validation-estimated empirical ellipse; exploratory historical coverage, not prospective calibrated prediction interval."}

def study(games,protocol,cfg,prior,experiment,ffconfig):
    import numpy as np
    require(experiment["production_active"] is False and prior["training"]["selected"]==experiment["baseline"],"Baseline changed")
    variants=experiment["variants"];b,days=replay(games,protocol);require(len(b)==5975 and days==793,"Prior coverage changed")
    base={r["id"]:r for r in b};fixed,_=score_predictions(games,cfg,protocol)
    strength,original,_=score_features(games,cfg)
    require(len(strength)==6132,"Strength history coverage changed")
    targets=[]
    for g in games:
        if g["venue_type"]!="home_court" or g["id"] in EXCEPTIONS:continue
        t=target(g);t["season"]=g["season"];targets.append(t)
    targets.sort(key=lambda g:(g["day"],g["id"]))
    teams=sorted({g[k] for g in targets for k in ("home","away")});ix={t:i for i,t in enumerate(teams)};n=len(teams)
    def identity(t,o,h):
        a=np.zeros(2*n+1);a[ix[t]]=1;a[n+ix[o]]=1;a[-1]=h;return a
    ff=next(z for z in ffconfig["variants"] if z["id"]=="interaction_without_efg")
    fc=cols(ff,2*n+1)
    centers=np.array(ffconfig["centers"]);scales=np.array(ffconfig["scales"])
    ords=np.array([date.fromisoformat(g["day"]).toordinal() for g in targets]);seasons=np.array([g["season"] for g in targets])
    ypace=np.array([g["pace"] for g in targets])
    yppp=np.array([g[s+"_ppp"] for g in targets for s in ("home","away")])
    fs=np.array([[g[s+"_four_factors"][k] for k in ffconfig["factors"]] for g in targets for s in ("home","away")])
    require(np.isfinite(fs).all(),"Invalid factors")
    by=defaultdict(list)
    for i,g in enumerate(targets):by[g["day"]].append(i)
    em=np.zeros((2*len(targets),len(fc)))
    sx=np.array([strength[g["id"]] for g in targets]); oriented=np.array([orient(s,j) for s in sx for j in (0,1)])
    ym=(yppp[::2]+yppp[1::2])/2;yd=(yppp[::2]-yppp[1::2])/2
    equivalence_max=0.
    hist=defaultdict(list);phist=defaultdict(list);rows=[]
    v={"half_life_days":60,"season_weight":1}
    for d,indices in sorted(by.items()):
        day=date.fromisoformat(d).toordinal();y=targets[indices[0]]["season"]
        for i in indices:
            g=targets[i]
            for j,(s,o) in enumerate((("home","away"),("away","home"))):
                off,_=profiles(phist[g[s]],day,centers,60,ffconfig["profile_prior_games"])
                _,allowed=profiles(phist[g[o]],day,centers,60,ffconfig["profile_prior_games"])
                em[2*i+j]=np.r_[identity(g[s],g[o],j==0),feature_block(off,allowed,centers,scales)][fc]
        sample=[i for i in indices if targets[i]["id"] in base and y>=2022]
        if sample:
            seq=np.array(sorted({i for h in hist.values() for i in h[-30:]}),dtype=int)
            require(len(seq)>=100 and max(ords[seq])<day,"Future training data or inadequate fit")
            ids=np.column_stack((2*seq,2*seq+1)).ravel()
            w=np.repeat(weights(day-ords[seq],seasons[seq],y,v),2)
            fits={}
            for z in variants:
                k=z["id"];mode=z["mode"];features=z["features"]
                train=np.c_[em[ids],oriented[ids][:,features]]
                if mode=="coupled":
                    fits[k]=fit(train,yppp[ids],w,20)
                    continue
                m,diff=pair_design(train)
                if mode=="shared":
                    fits[k]=shared_fit(m,diff,ym[seq],yd[seq],w[::2],10)
                    continue
                if mode.startswith("specialized"):
                    m,_=pair_design(np.c_[em[ids],oriented[ids][:,[2]]])
                total_points=mode in ("both_points","specialized_points")
                margin_points=mode in ("both_points","margin_points","specialized_points")
                fits[k]=(fit(m,ym[seq]*ypace[seq]/100 if total_points else ym[seq],w[::2],10),
                         gap_fit(diff,yd[seq]*ypace[seq]/100 if margin_points else yd[seq],w[::2],10))
            for i in sample:
                g=targets[i];r=base[g["id"]];a=r["actual"];pace=r["pred"][ADV]["pace"]
                out=dict(id=g["id"],day=d,season=y,ot=r["ot"],actual=make(a["pace"],a["home_ppp"],a["away_ppp"]),pred={},pace=pace)
                current=em[2*i:2*i+2]
                for z in variants:
                    k=z["id"];mode=z["mode"];features=z["features"];co=fits[k]
                    x=np.c_[current,oriented[2*i:2*i+2][:,features]]
                    if mode=="coupled":
                        hp,ap=co[0]+x@co[1:]
                    else:
                        m,df=pair_design(x)
                        if mode=="shared":
                            mean=float(co[0]+m[0]@co[1:]);gap=float(df[0]@co[1:])
                        else:
                            if mode.startswith("specialized"):
                                m,_=pair_design(np.c_[current,oriented[2*i:2*i+2][:,[2]]])
                            mean=float(co[0][0]+m[0]@co[0][1:]);gap=float(df[0]@co[1])
                            if mode in ("both_points","specialized_points"):mean*=100/pace
                            if mode in ("both_points","margin_points","specialized_points"):gap*=100/pace
                        hp,ap=mean+gap,mean-gap
                    out["pred"][k]=make(pace,float(hp),float(ap))
                for k in FIELDS:
                    e=abs(out["pred"]["coupled"][k]-out["pred"]["orthogonal_shared"][k])
                    equivalence_max=max(equivalence_max,e)
                    require(e<1e-8,"Orthogonal shared loss equivalence failed")
                if g["id"] in fixed and r["ot"]==0:
                    out["pred"]["score_fixed"]=fixed[g["id"]]
                    out["pred"]["prior_blend"]={"total":.3*fixed[g["id"]]["total"]+.7*r["pred"][ADV]["regulation_equivalent_total"],"margin":fixed[g["id"]]["margin"]}
                rows.append(out)
        for i in indices:
            g=targets[i]
            for j,s in enumerate(("home","away")):
                hist[g[s]].append(i);phist[g[s]].append((day,fs[2*i+j],fs[2*i+1-j]))
    dev=[r for r in rows if r["season"] in (2022,2023)];val=[r for r in rows if r["season"]==2024];test=[r for r in rows if r["season"]==2025]
    require((len(dev),len(val),len(test))==(2454,1224,1225),"Common cohort changed")
    models=[z["id"] for z in variants]
    for r in rows:
        r["actual"]=reconstruct(r["actual"])
        r["pred"]={m:reconstruct(z) for m,z in r["pred"].items()}
    def comp(s):return {m:{**metrics(s,m),**smetrics(s,m)} for m in models}
    dm,vm,tm=comp(dev),comp(val),comp(test)
    for data,period in ((vm,"validation_metrics"),(tm,"historical_test_metrics")):
        for k in FIELDS:
            for m,old in (("coupled",experiment["baseline"]),("coupled_elo","ppp_elo")):
                require(abs(data[m][k]["mae"]-prior["training"][period][old][k]["mae"])<1e-9,"V1.8.9.2 baseline mismatch")
    def obj(m):return .5*sum(vm[m][k]["mae"]/vm["coupled"][k]["mae"] for k in ("total","margin"))
    # Orthogonal control is an algebraic duplicate, not a separate candidate for selection.
    ranks=sorted([{"id":m,"objective":obj(m)} for m in models if m!="orthogonal_shared"],key=lambda z:z["objective"]);chosen=ranks[0]["id"]
    pair=[r for r in test if "score_fixed" in r["pred"]];vp=[r for r in val if "score_fixed" in r["pred"]]
    require(len(pair)==1098 and len(vp)==1090,"Score cohort changed")
    comparisons=[("split_ppp","coupled"),("split_margin_points","split_ppp"),("split_both_points","split_margin_points"),("split_elo","coupled_elo"),("split_specialized","split_ppp"),("split_specialized_points","split_both_points")]
    subs=defaultdict(list)
    for r in pair:
        m=abs(r["pred"]["score_fixed"]["margin"]);subs["close_lt4" if m<4 else "large_ge10" if m>=10 else "middle"].append(r)
    return {"status":"historical_decoupled_score_complete","baseline_reproduced":True,"shared_equivalence_max_absolute_error":equivalence_max,
            "replay_games":len(base),"candidate_count":len(models),"development_n":len(dev),"validation_n":len(val),"historical_test_n":len(test),
            "selected":chosen,"validation_ranking":ranks,"development_metrics":dm,"validation_metrics":vm,"historical_test_metrics":tm,
            "selected_minus_coupled":{k:pd(test,chosen,"coupled",k) for k in (*FIELDS,"home_score","away_score")},
            "controlled_comparisons":{a+"_minus_"+b:{k:pd(test,a,b,k) for k in (*FIELDS,"home_score","away_score")} for a,b in comparisons},
            "same_non_ot":{"n":len(pair),"metrics":{m:smetrics(pair,m) for m in (*models,"score_fixed","prior_blend")},
                 "selected_minus_score_fixed":{k:pd(pair,chosen,"score_fixed",k) for k in SCORE_FIELDS},
                 "selected_minus_prior_blend":{k:pd(pair,chosen,"prior_blend",k) for k in SCORE_FIELDS}},
            "joint_residual_regions":{m:region(val,test,m) for m in dict.fromkeys(("coupled",chosen))},
            "strength_subgroups":{k:{"n":len(s),"metrics":{m:smetrics(s,m) for m in dict.fromkeys(("coupled",chosen,"score_fixed"))}} for k,s in subs.items()},
            "notes":experiment["notes"]+["All reconstructed scores are continuous 48-minute equivalent estimates; observed OT status only defines retrospective secondary cohort. No independent prospective test."]}
