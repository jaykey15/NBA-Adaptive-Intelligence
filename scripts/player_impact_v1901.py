"""V1.9.0.1 rotation forecasts and forward-only score residual tests.
No target-game participant or minute features; no real pre-tip roster claim."""
from collections import defaultdict,Counter
from datetime import date
from statistics import fmean
from records import require,read
from player_rotation_v190 import allocate,rotation_error
from dynamic_ppp_v188 import fit
from pace_diagnostics_v1871 import score
from evaluation import paired_delta
from player_parent_replay_v1901 import replay_parent

def actual_minutes(rows,duration):
    # Scale observed team seconds to regulation-equivalent total, preserving relative minutes.
    # Small rounding error is already bounded by admission.
    s=sum(q["seconds"] for q in rows if q["active"])
    require(s>0,"Empty team minutes")
    return {q["key"][2]:240*q["seconds"]/s for q in rows if q["active"]}

def prior_feature(p,team,history,playerhist,day):
    import numpy as np
    games=history[-10:];mins=[g.get(p,0.) for _,g in games]
    decay=np.array([.9**i for i in reversed(range(len(mins)))])
    last=playerhist[p][-10:]
    require(all(v[0]<day for v in last),"Future player form")
    return [fmean(mins)/30,float(decay@mins/decay.sum())/30,mins[-1]/30,
            sum(m>0 for m in mins)/len(mins),min(14,day-last[-1][0])/7 if last else 2.,
            min(240,sum(m for d,m,_ in last if day-d<=7))/120]

def form(p,hist,day):
    import numpy as np
    # Rates per minute, fixed priors, no +/-; 60 pseudo-minutes stabilizes players with sparse history.
    z=hist[p][-10:];require(all(v[0]<day for v in z),"Future player rate")
    centers=np.array([.45,.36,.09,.10,.08,.05,.025,.015])
    s=sum(v[1] for v in z)
    counts=np.sum([v[2] for v in z],axis=0) if z else np.zeros(8)
    return (counts+60*centers)/(s+60)

def rotation_features(w,forms,last):
    import numpy as np
    # Weighted rate vector; predicted replacement/continuity and concentration.
    rates=sum((m*forms[p] for p,m in w.items()),np.zeros(8))/240
    change=sum(abs(w.get(p,0)-last.get(p,0)) for p in w.keys()|last.keys())/240
    concentration=sum(sorted(w.values(),reverse=True)[:5])/240
    return np.r_[rates/np.array([.15,.12,.06,.05,.05,.04,.02,.02]),change,concentration]

def make_rotation(games,boxgroups):
    import numpy as np
    by=defaultdict(list)
    for g in games:by[g["day"]].append(g)
    teamhist=defaultdict(list);phist=defaultdict(list);latest={};samples=[];features={};observations=[]
    # Each team-day prediction made before any update; training candidate labels are delayed.
    for d,gs in sorted(by.items()):
        day=date.fromisoformat(d).toordinal()
        train=[z for z in samples if day-z[0]<=180]
        co=None
        if len(train)>=200:
            co=fit([z[1] for z in train],[z[2]/30 for z in train],np.ones(len(train)),10)
        pending=[]
        for g in gs:
            y=g["season"]
            for s in ("home","away"):
                t=g[s];q=boxgroups[g["id"],t];actual=actual_minutes(q,g["duration_minutes"])
                h=teamhist[y,t][-10:]
                if len(h)>=5:
                    pool=sorted({p for _,m in h for p,v in m.items() if v>0 and latest.get(p)==t})
                    if len(pool)>=5:
                        X={p:prior_feature(p,t,h,phist,day) for p in pool}
                        simple=allocate({p:max(0.,30*v[1]) for p,v in X.items()})
                        learned=allocate({p:max(0.,30*(co[0]+np.dot(co[1:],x))) for p,x in X.items()}) if co is not None else simple
                        forms={p:form(p,phist,day) for p in pool}
                        # Compare static historical minute weighting and newly fitted weighting.
                        # "Form" baseline rates and continuity indicators are computed separately.
                        features[g["id"],t]={"simple":rotation_features(simple,forms,h[-1][1]),
                                             "learned":rotation_features(learned,forms,h[-1][1])}
                        observations.append({"season":y,"day":d,"simple":rotation_error(simple,actual),
                                             "learned":rotation_error(learned,actual),"candidate_n":len(pool),
                                             "actual_n":sum(m>0 for m in actual.values()),"fit_available":co is not None})
                        pending.extend((day,v,actual.get(p,0.)) for p,v in X.items())
                # Current-game results are read here for delayed history/labels only.
        samples.extend(pending)
        for g in gs:
            y=g["season"]
            for s in ("home","away"):
                t=g[s];q=boxgroups[g["id"],t];actual=actual_minutes(q,g["duration_minutes"])
                teamhist[y,t].append((day,actual))
                for row in q:
                    p=row["key"][2];m=row["seconds"]/60
                    if row["active"] and m>0:
                        latest[p]=t;c=row["counts"]
                        phist[p].append((day,m,np.array([c[i] for i in (13,1,5,8,7,11,9,10)])))
    return features,observations

def rotation_report(obs):
    result={}
    for y in (2022,2023,2024,2025):
        r=[x for x in obs if x["season"]==y and x["fit_available"]]
        require(r,"No rotation evaluation")
        result[str(y)]={"team_games":len(r),"metrics":{m:{k:fmean(x[m][k] for x in r) for k in
            ("absolute_minute_error","unseen_actual_minutes","expected_minutes_for_nonparticipants")} for m in ("simple","learned")},
            "average_candidates":fmean(x["candidate_n"] for x in r),"average_actual_players":fmean(x["actual_n"] for x in r),
            "learned_minus_simple_abs_minute_error":paired_delta([(x["day"],x["learned"]["absolute_minute_error"]-x["simple"]["absolute_minute_error"]) for x in r])}
    return result

def study(games,root,parent,boxgroups):
    import numpy as np
    protocol=parent["admission"]["protocol"]
    cfg=read(root/"config/historical_training.json");ff=read(root/"config/four_factors_v189.json")
    old=read(root/"reports/quantitative/elo_ppp_v1892.json")
    experiment=read(root/"config/decoupled_score_v1893.json")
    rows=replay_parent(games,protocol,cfg,old,experiment,ff)
    selected=parent["training"]["selected"]
    for y,period in ((2024,"validation_metrics"),(2025,"historical_test_metrics")):
        for k in ("total","margin"):
            a=[r for r in rows if r["season"]==y]
            require(abs(fmean(abs(r["pred"][selected][k]-r["actual"][k]) for r in a)-parent["training"][period][selected][k]["mae"])<1e-9,"Parent replay changed")
    features,obs=make_rotation(games,boxgroups)
    rr=rotation_report(obs)
    rotation_choice=min(("simple","learned"),key=lambda m:rr["2024"]["metrics"][m]["absolute_minute_error"])
    idx={g["id"]:g for g in games};by=defaultdict(list)
    for r in rows:by[r["day"]].append(r)
    variants={"baseline":None,"form_only":(slice(0,8),rotation_choice),"rotation_only":(slice(8,10),rotation_choice),
              "form_rotation":(slice(0,10),rotation_choice),"form_rotation_simple":(slice(0,10),"simple")}
    training=defaultdict(list);allr=[]
    for d,gs in sorted(by.items()):
        day=date.fromisoformat(d).toordinal()
        fits={}
        for m,spec in variants.items():
            if spec is None:continue
            seq=[z for z in training[m] if day-z[0]<=180]
            if len(seq)>=100:
                fits[m]={k:fit([z[1][k] for z in seq],[z[2][k]/10 for z in seq],np.ones(len(seq)),20) for k in ("total","margin")}
        pending=[]
        for r in gs:
            g=idx[r["id"]];h,a=(features.get((g["id"],g[s])) for s in ("home","away"))
            if h is None or a is None:continue
            base=r["pred"][selected];pred={"baseline":{k:base[k] for k in ("total","margin")}}
            for m,spec in variants.items():
                if spec is None:continue
                sl,rot=spec;u,v=h[rot][sl],a[rot][sl]
                x={"total":(u+v)/2,"margin":(u-v)/2}
                e={k:r["actual"][k]-base[k] for k in ("total","margin")}
                pending.append((m,(day,x,e)))
                if m in fits:
                    pred[m]={k:base[k]+10*float(fits[m][k][0]+x[k]@fits[m][k][1:]) for k in ("total","margin")}
            if len(pred)==len(variants):allr.append(dict(day=d,season=r["season"],ot=r["ot"],actual=r["actual"],pred=pred))
        for m,z in pending:training[m].append(z)
    val=[r for r in allr if r["season"]==2024];test=[r for r in allr if r["season"]==2025]
    require(len(val)>=1000 and len(test)>=1000,"Insufficient paired player-feature coverage")
    def report(rows):
        return {m:{k:score([r["pred"][m][k] for r in rows],[r["actual"][k] for r in rows]) for k in ("total","margin")} for m in variants}
    vm,tm=report(val),report(test)
    chosen=min(variants,key=lambda m:fmean(vm[m][k]["mae"]/vm["baseline"][k]["mae"] for k in ("total","margin")))
    return {"status":"historical_player_rotation_and_score_complete","parent_reproduced":True,
            "rotation":rr,"rotation_selected":rotation_choice,"validation_games":len(val),"historical_test_games":len(test),
            "selected":chosen,"validation_metrics":vm,"historical_test_metrics":tm,
            "selected_minus_baseline":{k:paired_delta([(r["day"],abs(r["pred"][chosen][k]-r["actual"][k])-abs(r["pred"]["baseline"][k]-r["actual"][k])) for r in test]) for k in ("total","margin")},
            "notes":["All candidates from earlier observed team appearances; no confirmed pre-tip roster. Actual target minutes are only labels. Regulation-equivalent minutes, not exact regulation minutes of OT games.",
            "Rotation supervised ridge trained on prior 180 days of historical candidate labels; score residual fits use only earlier forward-generated baseline forecasts and historical player features. Rotation choice by 2024-25 minute error; score choice by 2024-25 equal relative MAEs. Historical test previously examined; no independent forecast claims. No plus-minus, no causal on/off, no raw rows persisted."]}
