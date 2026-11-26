"""V1.9.0.2 oracle diagnostic; never a deployable forecast."""
from collections import defaultdict
from datetime import date
from statistics import fmean
from records import require,read
from player_rotation_v190 import allocate,rotation_error
from dynamic_ppp_v188 import fit
from pace_diagnostics_v1871 import score
from evaluation import paired_delta
from player_parent_replay_v1901 import replay_parent
from player_impact_v1901 import actual_minutes,prior_feature,form,rotation_features,rotation_report

ENDPOINTS=("total","margin")
MODELS=("team_baseline","historical","availability_oracle","minutes_oracle","availability_refit","minutes_refit","historical_change","minutes_change")
FIT_FEATURE={"historical":"learned","availability_refit":"availability","minutes_refit":"minutes","historical_change":"historical_change","minutes_change":"minutes_change"}
FORECAST_FEATURE={**FIT_FEATURE,"availability_oracle":"availability","minutes_oracle":"minutes"}

def design(h,a):return {"total":(h+a)/2,"margin":(h-a)/2}

def delta(seq,a,b,k):
    return paired_delta([(r["day"],abs(r["pred"][a][k]-r["actual"][k])-abs(r["pred"][b][k]-r["actual"][k])) for r in seq])

def make_oracle_rotation(games,boxgroups):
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
                        # Oracle branches may know actual participants or minutes, never current performance.
                        active=sorted(p for p,m in actual.items() if m>0)
                        require(len(active)>=5,"Actual rotation capacity")
                        ox={p:prior_feature(p,t,h,phist,day) for p in active}
                        ow=allocate({p:max(0.,30*(co[0]+np.dot(co[1:],x))) if co is not None else max(0.,30*x[1]) for p,x in ox.items()})
                        am={p:actual[p] for p in active}
                        require(abs(sum(am.values())-240)<1e-8,"Actual normalized minute identity")
                        oforms={p:form(p,phist,day) for p in set(active)|set(pool)|set(h[-1][1])}
                        old=features[g["id"],t]
                        old["availability"]=rotation_features(ow,oforms,h[-1][1])
                        old["minutes"]=rotation_features(am,oforms,h[-1][1])
                        lag=rotation_features(h[-1][1],oforms,h[-1][1])
                        old["historical_change"]=np.r_[old["learned"][:8]-lag[:8],old["learned"][8:]]
                        old["minutes_change"]=np.r_[old["minutes"][:8]-lag[:8],old["minutes"][8:]]
                        observations.append({"season":y,"day":d,"simple":rotation_error(simple,actual),
                                             "learned":rotation_error(learned,actual),
                                             "availability":rotation_error(ow,actual),
                                             "minutes":rotation_error(am,actual),
                                             "unseen_prior_player_minutes":sum(m for p,m in am.items() if not phist[p]),
                                             "candidate_n":len(pool),"actual_n":len(active),"fit_available":co is not None})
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

def study(games,root,parent,boxgroups,receipt,experiment):
    import numpy as np
    require(experiment["production_active"] is False and experiment["variants"]==list(MODELS),"Frozen protocol changed")
    oldtrain=receipt["player_audit"]["training"]
    require(oldtrain["rotation_selected"]=="learned" and oldtrain["selected"]=="form_rotation","Prior selected model changed")
    protocol=parent["admission"]["protocol"]
    cfg=read(root/"config/historical_training.json");ff=read(root/"config/four_factors_v189.json")
    old=read(root/"reports/quantitative/elo_ppp_v1892.json")
    rows=replay_parent(games,protocol,cfg,old,read(root/"config/decoupled_score_v1893.json"),ff)
    selected=parent["training"]["selected"]
    for y,period in ((2024,"validation_metrics"),(2025,"historical_test_metrics")):
        for k in ENDPOINTS:
            a=[r for r in rows if r["season"]==y]
            require(abs(fmean(abs(r["pred"][selected][k]-r["actual"][k]) for r in a)-parent["training"][period][selected][k]["mae"])<1e-9,"Team baseline changed")
    features,obs=make_oracle_rotation(games,boxgroups);rr=rotation_report(obs)
    for y,v in rr.items():
        require(v["team_games"]==oldtrain["rotation"][y]["team_games"],"Rotation coverage changed")
        for m in ("simple","learned"):
            for k,z in v["metrics"][m].items():
                require(abs(z-oldtrain["rotation"][y]["metrics"][m][k])<1e-8,"Rotation baseline changed")
    rot={}
    for y in (2022,2023,2024,2025):
        seq=[x for x in obs if x["season"]==y and x["fit_available"]]
        rot[str(y)]={"team_games":len(seq),"metrics":{m:{k:fmean(x[m][k] for x in seq) for k in
            ("absolute_minute_error","unseen_actual_minutes","expected_minutes_for_nonparticipants")} for m in ("learned","availability","minutes")},
            "unseen_prior_player_minutes":fmean(x["unseen_prior_player_minutes"] for x in seq),
            "availability_minus_learned":paired_delta([(x["day"],x["availability"]["absolute_minute_error"]-x["learned"]["absolute_minute_error"]) for x in seq])}
    idx={g["id"]:g for g in games};by=defaultdict(list)
    for r in rows:by[r["day"]].append(r)
    training=defaultdict(list);allr=[]
    for d,gs in sorted(by.items()):
        day=date.fromisoformat(d).toordinal();fits={}
        for m in FIT_FEATURE:
            seq=[z for z in training[m] if day-z[0]<=180]
            if len(seq)>=100:
                require(max(z[0] for z in seq)<day,"Same-day residual training")
                fits[m]={k:fit([z[1][k] for z in seq],[z[2][k]/10 for z in seq],np.ones(len(seq)),20) for k in ENDPOINTS}
        pending=[]
        for r in gs:
            g=idx[r["id"]];h,a=(features.get((g["id"],g[s])) for s in ("home","away"))
            if h is None or a is None:continue
            base=r["pred"][selected];pred={"team_baseline":{k:base[k] for k in ENDPOINTS}}
            e={k:r["actual"][k]-base[k] for k in ENDPOINTS}
            for m,f in FIT_FEATURE.items():pending.append((m,(day,design(h[f],a[f]),e)))
            for m,f in FORECAST_FEATURE.items():
                co="historical" if m in ("availability_oracle","minutes_oracle") else m
                if co not in fits:continue
                x=design(h[f],a[f])
                pred[m]={k:base[k]+10*float(fits[co][k][0]+x[k]@fits[co][k][1:]) for k in ENDPOINTS}
            if len(pred)==len(MODELS):
                allr.append(dict(day=d,season=r["season"],ot=r["ot"],actual=r["actual"],pred=pred))
        for m,z in pending:training[m].append(z)
    val=[r for r in allr if r["season"]==2024];test=[r for r in allr if r["season"]==2025]
    require(len(val)==1037 and len(test)==1040,"Paired cohort differs")
    def report(seq):
        return {m:{k:score([r["pred"][m][k] for r in seq],[r["actual"][k] for r in seq]) for k in ENDPOINTS} for m in MODELS}
    vm,tm=report(val),report(test)
    for data,period in ((vm,"validation_metrics"),(tm,"historical_test_metrics")):
        for m,n in (("team_baseline","baseline"),("historical","form_rotation")):
            for k in ENDPOINTS:
                for metric in ("mae","rmse","bias"):
                    require(abs(data[m][k][metric]-oldtrain[period][n][k][metric])<1e-8,"Published score baseline mismatch")
    comps=[("availability_oracle","historical"),("minutes_oracle","availability_oracle"),("minutes_oracle","historical"),
           ("availability_refit","availability_oracle"),("minutes_refit","minutes_oracle"),("minutes_refit","availability_refit"),
           ("minutes_refit","team_baseline"),("availability_refit","team_baseline"),("historical_change","historical"),
           ("minutes_change","historical_change"),("minutes_change","minutes_refit"),("minutes_change","team_baseline")]
    return {"status":"historical_player_oracle_complete","baseline_reproduced":True,"validation_n":len(val),"historical_test_n":len(test),
            "rotation":rot,"validation_metrics":vm,"historical_test_metrics":tm,
            "comparisons":{a+"_minus_"+b:{k:delta(test,a,b,k) for k in ENDPOINTS} for a,b in comps},
            "notes":experiment["notes"]+["Availability oracle uses positive-minute actual participation, which can depend on game events and is not true pretip availability. Actual minutes may reflect blowouts, injuries and coaching. Refits use past oracle features; no current game labels in coefficients. Change-centered prior rates probe value representation, not causal player contribution or a proof that player value cannot help."]}
