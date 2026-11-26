"""V1.8.9.1 schedule load ablations on fixed admitted five seasons."""
from collections import defaultdict,Counter
from datetime import date
from records import require
from pace_efficiency import target
from pace_efficiency_v187 import replay,EXCEPTIONS,MODELS
from pace_diagnostics_v1871 import score_predictions,score
from dynamic_ppp_v188 import weights,fit,make,pd,score_metrics
from four_factors_v189 import profiles,feature_block,cols

ADV=MODELS[2]
FIELDS=("pace","home_ppp","away_ppp","total","margin")
BLOCKS={"rest":slice(0,3),"density":slice(3,6),"ot":slice(6,7)}
def side_features(history,day):
    # history: (ordinal, season, duration); already restricted to same regular season.
    require(all(x[0]<day for x in history),"Current/future schedule history")
    gap=day-history[-1][0]-1 if history else 7
    rest=min(7,gap)
    counts=[sum(day-x[0]<=k for x in history) for k in (4,7,14)]
    ot=sum(x[2]-48 for x in history if day-x[0]<=7)
    return [float(rest==0),rest/3,float(not history),counts[0]/3,counts[1]/4,counts[2]/8,ot/10]

def schedule_features(games):
    import numpy as np
    by=defaultdict(list);hist=defaultdict(list);out={}
    for g in games:by[g["day"]].append(g)
    for d,gs in sorted(by.items()):
        day=date.fromisoformat(d).toordinal()
        seen=set()
        for g in gs:
            require(not ({g["home"],g["away"]}&seen),"Repeated team on same calendar day")
            seen.update((g["home"],g["away"]))
            h,a=[np.array(side_features(hist[g["season"],g[s]],day)) for s in ("home","away")]
            group="both_b2b" if h[0] and a[0] else "home_only_b2b" if h[0] else "away_only_b2b" if a[0] else "neither_b2b"
            out[g["id"]]=(h,a,group)
        for g in gs:
            for s in ("home","away"):hist[g["season"],g[s]].append((day,g["season"],g["duration_minutes"]))
    return out

def load_block(h,a,blocks,pace=False):
    import numpy as np
    z=[]
    for b in blocks:
        if b=="interaction":
            # Symmetric for pace; oriented nonlinear B2B x opposing load for PPP.
            z.extend([h[0]*a[0],h[0]*a[4]+a[0]*h[4]] if pace else [h[0]*a[0],h[0]*a[4],a[0]*h[4]])
        else:
            i,j=h[BLOCKS[b]],a[BLOCKS[b]]
            z.extend(np.r_[i+j,np.abs(i-j)] if pace else np.r_[i,j])
    return np.asarray(z)

def output(p,h,a):return dict(make(p,h,a),pace=float(p))
def measures(rows,m):
    return {k:score([r["pred"][m][k] for r in rows],[r["actual"][k] for r in rows]) for k in FIELDS}

def study(games,protocol,cfg,prior,experiment,ffconfig):
    import numpy as np
    require(experiment["production_active"] is False and prior["training"]["selected"]==experiment["baseline"],"Baseline changed")
    variants=experiment["variants"];b,days=replay(games,protocol);require(len(b)==5975 and days==793,"Prior coverage changed")
    base={r["id"]:r for r in b};fixed,_=score_predictions(games,cfg,protocol)
    schedule=schedule_features(games);require(len(schedule)==6150,"Schedule history coverage")
    targets=[]
    for g in games:
        if g["venue_type"]!="home_court" or g["id"] in EXCEPTIONS:continue
        t=target(g);t["season"]=g["season"];targets.append(t)
    targets.sort(key=lambda g:(g["day"],g["id"]))
    teams=sorted({g[k] for g in targets for k in ("home","away")});ix={t:i for i,t in enumerate(teams)};n=len(teams)
    def identity(t,o,h):
        a=np.zeros(2*n+1);a[ix[t]]=1;a[n+ix[o]]=1;a[-1]=h;return a
    ff=next(z for z in ffconfig["variants"] if z["id"]==experiment["baseline"])
    fc=cols(ff,2*n+1)
    centers=np.array(ffconfig["centers"]);scales=np.array(ffconfig["scales"])
    ords=np.array([date.fromisoformat(g["day"]).toordinal() for g in targets]);seasons=np.array([g["season"] for g in targets])
    ypace=np.array([g["pace"] for g in targets])
    yppp=np.array([g[s+"_ppp"] for g in targets for s in ("home","away")])
    fs=np.array([[g[s+"_four_factors"][k] for k in ffconfig["factors"]] for g in targets for s in ("home","away")])
    require(np.isfinite(fs).all(),"Invalid factors")
    by=defaultdict(list)
    for i,g in enumerate(targets):by[g["day"]].append(i)
    pm=np.zeros((len(targets),n));em=np.zeros((2*len(targets),len(fc)))
    pkeys={tuple(v["pace"]) for v in variants};ekeys={tuple(v["ppp"]) for v in variants}
    # Schedule rows precomputed from past dates only, including games excluded from the model.
    px={k:np.array([load_block(*schedule[g["id"]][:2],k,True) for g in targets]) for k in pkeys}
    ex={k:np.array([load_block(h,a,k) for g in targets for h,a in (schedule[g["id"]][:2],schedule[g["id"]][:2][::-1])]) for k in ekeys}
    hist=defaultdict(list);phist=defaultdict(list);rows=[]
    v={"half_life_days":60,"season_weight":1}
    for d,indices in sorted(by.items()):
        day=date.fromisoformat(d).toordinal();y=targets[indices[0]]["season"]
        for i in indices:
            g=targets[i];pm[i,ix[g["home"]]]=pm[i,ix[g["away"]]]=1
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
            pf={k:fit(np.c_[pm[seq],px[k][seq]],ypace[seq],np.ones(len(seq)),20) for k in pkeys}
            ef={k:fit(np.c_[em[ids],ex[k][ids]],yppp[ids],w,20) for k in ekeys}
            for i in sample:
                g=targets[i];r=base[g["id"]];a=r["actual"];h,aw,group=schedule[g["id"]]
                out=dict(id=g["id"],day=d,season=y,ot=r["ot"],group=group,high_density=bool(max(h[4],aw[4])>=1),actual=output(a["pace"],a["home_ppp"],a["away_ppp"]),pred={})
                pp={k:float(co[0]+np.r_[pm[i],px[k][i]]@co[1:]) for k,co in pf.items()}
                ee={k:co[0]+np.c_[em[2*i:2*i+2],ex[k][2*i:2*i+2]]@co[1:] for k,co in ef.items()}
                require(abs(pp[()]-r["pred"][ADV]["pace"])<1e-9,"Pace baseline mismatch")
                for z in variants:
                    hp,ap=ee[tuple(z["ppp"])]
                    out["pred"][z["id"]]=output(pp[tuple(z["pace"])],float(hp),float(ap))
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
    def comp(s):return {m:measures(s,m) for m in models}
    dm,vm,tm=comp(dev),comp(val),comp(test)
    for data,period in ((vm,"validation_metrics"),(tm,"historical_test_metrics")):
        for k in FIELDS[1:]:
            require(abs(data["baseline"][k]["mae"]-prior["training"][period][experiment["baseline"]][k]["mae"])<1e-9,"V1.8.9 baseline mismatch")
    def obj(m):
        return .25*sum(vm[m][k]["mae"]/vm["baseline"][k]["mae"] for k in ("pace","total","margin"))+.125*sum(vm[m][k]["mae"]/vm["baseline"][k]["mae"] for k in ("home_ppp","away_ppp"))
    ranks=sorted([{"id":m,"objective":obj(m)} for m in models],key=lambda z:z["objective"]);chosen=ranks[0]["id"]
    # Primary selected model and fixed, independent component ablations.
    groups=defaultdict(list)
    for r in test:
        groups[r["group"]].append(r);groups["high_density" if r["high_density"] else "lower_density"].append(r)
    pair=[r for r in test if "score_fixed" in r["pred"]];require(len(pair)==1098,"Common score cohort changed")
    return {"status":"historical_schedule_load_complete","baseline_reproduced":True,"replay_games":len(base),"schedule_games":len(schedule),"candidate_count":len(models),
            "development_n":len(dev),"validation_n":len(val),"historical_test_n":len(test),"selected":chosen,"validation_ranking":ranks,
            "development_metrics":dm,"validation_metrics":vm,"historical_test_metrics":tm,
            "selected_minus_baseline":{k:pd(test,chosen,"baseline",k) for k in FIELDS},
            "fixed_ablations":{m:{k:pd(test,m,"baseline",k) for k in FIELDS} for m in ("pace_all","ppp_all","both_all","both_no_ot","both_interaction")},
            "ot_increment":{k:pd(test,"both_all","both_no_ot",k) for k in FIELDS},
            "interaction_increment":{k:pd(test,"both_interaction","both_all",k) for k in FIELDS},
            "subgroups":{k:{"n":len(s),"metrics":{m:measures(s,m) for m in dict.fromkeys(("baseline",chosen,"both_all"))}} for k,s in groups.items()},
            "same_non_ot":{"n":len(pair),"metrics":{m:score_metrics(pair,m) for m in dict.fromkeys(("baseline",chosen,"score_fixed","prior_blend"))},
                "selected_minus_prior_blend":{k:pd(pair,chosen,"prior_blend",k) for k in ("total","margin")}},
            "notes":experiment["notes"]+["High density: at least one team played four or more prior games in seven days. Subgroups overlap across categories; no subgroup tuning. All intervals exploratory, no multiplicity adjustment. No actual travel, injuries or player fatigue measured."]}
