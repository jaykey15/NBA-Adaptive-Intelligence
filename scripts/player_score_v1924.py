"""V1.9.2.4 controlled retrospective player-input and structural score mapping."""
from collections import defaultdict
from datetime import date
from statistics import fmean
from records import require,read
from historical_quality import canonical_digest
from player_impact_v1901 import actual_minutes,prior_feature,form,rotation_features,rotation_report
from player_rotation_v190 import allocate,rotation_error
from player_value_v191 import reference_minutes,responsibility_shares,dependency,identity_vector
from player_minutes_v1923 import keyed_examples,frozen_probabilities
from player_participation_v1922 import build_reports
from player_parent_replay_v1901 import replay_parent
from dynamic_ppp_v188 import fit
from pace_diagnostics_v1871 import score
from player_oracle_v1902 import design,delta
from pace_efficiency import target
import math
FIELDS=("pace","home_ppp","away_ppp","total","margin")
SCALES={"total":10,"margin":10,"pace":5,"mean_ppp":.1,"gap_ppp":.1}
SOURCES=("hist","T120","T30","oracle")
MODELS=("team_baseline","legacy_hist","legacy_oracle",*(f"{s}_{m}_{f}" for m in ("direct","struct") for f in ("fixed","refit") for s in SOURCES),"T120_pace_only","T120_ppp_only","T30_pace_only","T30_ppp_only")
DELAYS=(15,30,60)
def pair(h,a,source):
    import numpy as np
    if source=="legacy_hist":keys=("learned","hist_dependency")
    elif source=="oracle":keys=("minutes","oracle_dependency")
    else:keys=(source+"_rate",source+"_dep")
    u=np.r_[h[keys[0]],h[keys[1]]];v=np.r_[a[keys[0]],a[keys[1]]]
    z=design(u,v)
    return {"total":z["total"],"margin":z["margin"],"pace":z["total"],"mean_ppp":z["total"],"gap_ppp":z["margin"]}

def reconstruct(p,h,a):
    require(p>0 and h>0 and a>0 and all(math.isfinite(x) for x in (p,h,a)),"Invalid rate prediction")
    return {"pace":p,"home_ppp":h,"away_ppp":a,"total":p*(h+a),"margin":p*(h-a)}

def from_scores(p,total,margin):
    return reconstruct(p,(total+margin)/(2*p),(total-margin)/(2*p))

def residual(a,b):
    return {"total":a["total"]-b["total"],"margin":a["margin"]-b["margin"],"pace":a["pace"]-b["pace"],
      "mean_ppp":((a["home_ppp"]+a["away_ppp"])-(b["home_ppp"]+b["away_ppp"]))/2,
      "gap_ppp":((a["home_ppp"]-a["away_ppp"])-(b["home_ppp"]-b["away_ppp"]))/2}

def fit_map(seq):
    import numpy as np
    return {k:fit([z[1][k] for z in seq],[z[2][k]/scale for z in seq],np.ones(len(seq)),20) for k,scale in SCALES.items()}

def apply(b,x,co,mode):
    z={k:SCALES[k]*float(c[0]+x[k]@c[1:]) for k,c in co.items()}
    if mode=="direct":return from_scores(b["pace"],b["total"]+z["total"],b["margin"]+z["margin"])
    p=b["pace"]+(z["pace"] if mode in ("struct","pace_only") else 0)
    h=b["home_ppp"]+(z["mean_ppp"]+z["gap_ppp"] if mode in ("struct","ppp_only") else 0)
    a=b["away_ppp"]+(z["mean_ppp"]-z["gap_ppp"] if mode in ("struct","ppp_only") else 0)
    return reconstruct(p,h,a)

def metrics(rows,m):
    return {k:score([r["pred"][m][k] for r in rows],[r["actual"][k] for r in rows]) for k in FIELDS}
def comparison(rows,a,b):
    return {k:delta(rows,a,b,k) for k in FIELDS}

def make_score_rotation(games,boxgroups,prob):
    import numpy as np
    by=defaultdict(list)
    for g in games:by[g["day"]].append(g)
    teamhist=defaultdict(list);teamcounts=defaultdict(list);phist=defaultdict(list);latest={};samples=[];features={};observations=[]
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
                        oforms={p:form(p,phist,day) for p in set(active)|set(pool)|{p for _,mm in h for p in mm}}
                        old=features[g["id"],t]
                        old["availability"]=rotation_features(ow,oforms,h[-1][1])
                        old["minutes"]=rotation_features(am,oforms,h[-1][1])
                        lag=rotation_features(h[-1][1],oforms,h[-1][1])
                        old["historical_change"]=np.r_[old["learned"][:8]-lag[:8],old["learned"][8:]]
                        old["minutes_change"]=np.r_[old["minutes"][:8]-lag[:8],old["minutes"][8:]]
                        # Reference and responsibility shares are prior team-game history only.
                        ref=reference_minutes(h)
                        prior_counts=teamcounts[y,t][-10:]
                        require(len(prior_counts)==len(h) and all(d0<day for d0,_ in prior_counts),"Reference count chronology")
                        shares=responsibility_shares(prior_counts)
                        for label,allocation in (("hist",learned),("oracle",am)):
                            old[label+"_identity"]=identity_vector(allocation,ref)
                            old[label+"_absolute"]=identity_vector(allocation,{})
                            old[label+"_dependency"]=dependency(allocation,ref,shares,oforms)
                        if y>=2024 and co is not None:
                            raw={p:max(0.,30*(co[0]+np.dot(co[1:],x))) for p,x in X.items()}
                            hist={p:prob[g["id"],t,p]["history"] for p in pool}
                            allocations={"hist":allocate({p:raw[p]*hist[p] for p in pool})}
                            for c in (120,30):
                                for delay in (0,15,30,60):
                                    label=f"T{c}"+(f"_delay{delay}" if delay else "")
                                    allocations[label]=allocate({p:raw[p]*prob[g["id"],t,p][c,delay]/max(.05,hist[p]) for p in pool})
                            old["new_rotation_errors"]={k:rotation_error(w,actual) for k,w in allocations.items()}
                            for label,w in allocations.items():
                                old[label+"_rate"]=rotation_features(w,oforms,h[-1][1])
                                old[label+"_dep"]=dependency(w,ref,shares,oforms)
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
                teamcounts[y,t].append((day,{row["key"][2]:(row["counts"][1],row["counts"][8]) for row in q if row["active"]}))
                for row in q:
                    p=row["key"][2];m=row["seconds"]/60
                    if row["active"] and m>0:
                        latest[p]=t;c=row["counts"]
                        phist[p].append((day,m,np.array([c[i] for i in (13,1,5,8,7,11,9,10)])))
    return features,observations

def study(games,root,parent,bg,receipt,config,lognames):
    require(config["variants"]==list(MODELS) and config["production_active"] is False,"Frozen protocol changed")
    old=read(root/"reports/quantitative/player_minutes_v1923.json");ot=old["player_audit"]["training"]
    pc=read(root/"config/player_participation_v1922.json")
    pr=read(root/"reports/quantitative/player_participation_v1922.json");pt=pr["player_audit"]["training"]
    require(old["status"]=="historical_probability_minutes_complete" and ot["selected_report"]=={"30":"T30_ratio","120":"T120_ratio"} and ot["selected_history"]=="history_direct","Minutes parent not admitted")
    require(old["player_audit"]["experiment_sha256"]==canonical_digest(read(root/"config/player_minutes_v1923.json")),"Minute protocol changed")
    require(pr["player_audit"]["experiment_sha256"]==canonical_digest(pc) and old["player_audit"]["corrected_box_sha256"]==receipt["player_audit"]["canonical_corrected_box_sha256"],"Parent data changed")
    idx,sel,versions,audit=build_reports(root,games,pc)
    rows,keys,cov=keyed_examples(games,bg,lognames,idx,sel,versions)
    for y,z in cov.items():
        for k,v in z.items():require(abs(v-pt["candidate_coverage"][y][k])<1e-8,"Candidate coverage changed")
    prob=frozen_probabilities(rows,keys,pt);del rows,keys,versions
    features,obs=make_score_rotation(games,bg,prob);rr=rotation_report(obs)
    for y,z in rr.items():
        prev=receipt["player_audit"]["training"]["rotation"][y]
        require(z["team_games"]==prev["team_games"],"Rotation cohort changed")
        for m in ("simple","learned"):
            for k,v in z["metrics"][m].items():require(abs(v-prev["metrics"][m][k])<1e-8,"Rotation metric changed")
    new=[v["new_rotation_errors"] for (gid,t),v in features.items() if idx[gid]["season"]==2025 and "new_rotation_errors" in v]
    require(len(new)==2288,"New rotation cohort changed")
    for s,m in (("hist","history_direct"),("T120","T120_ratio"),("T30","T30_ratio")):
        for k in ("absolute_minute_error","unseen_actual_minutes","expected_minutes_for_nonparticipants"):
            require(abs(fmean(x[s][k] for x in new)-ot["historical_test_metrics"][m][k])<1e-8,"New rotation metric changed")
    protocol=parent["admission"]["protocol"];cfg=read(root/"config/historical_training.json");ff=read(root/"config/four_factors_v189.json")
    prev=read(root/"reports/quantitative/elo_ppp_v1892.json")
    rows=replay_parent(games,protocol,cfg,prev,read(root/"config/decoupled_score_v1893.json"),ff)
    chosen=parent["training"]["selected"];gmap={g["id"]:g for g in games};by=defaultdict(list)
    for r in rows:by[r["day"]].append(r)
    # Legacy map has exact V1.9.1.1 prior cohort. Matched refits use only 2024+
    # features from the frozen probability model, never retrospective predictions on its development set.
    history=defaultdict(list);matched=defaultdict(list);legacy={};fresh={};lw=None;fw=None;count=0;allr=[];common=[]
    for d,gs in sorted(by.items()):
        dt=date.fromisoformat(d);day=dt.toordinal();week=tuple(dt.isocalendar()[:2])
        oldseq=[z for z in history["legacy_hist"] if day-z[0]<=180]
        newseq=[z for z in matched["legacy_hist"] if day-z[0]<=180]
        if len(oldseq)>=100 and week!=lw:
            legacy={s:fit_map([z for z in history[s] if day-z[0]<=180]) for s in ("legacy_hist","oracle")}
            lw=week;count+=1
        if len(newseq)>=100 and week!=fw:
            fresh={}
            for s in ("legacy_hist",*SOURCES):
                seq=[z for z in matched[s] if day-z[0]<=180]
                require(len(seq)==len(newseq) and max(z[0] for z in seq)<day,"Matched refit chronology")
                fresh[s]=fit_map(seq)
            fw=week
        pending=[];newpending=[]
        for r in gs:
            g=gmap[r["id"]];h,a=(features.get((g["id"],g[s])) for s in ("home","away"))
            if h is None or a is None:continue
            b0=r["pred"][chosen];b=reconstruct(r["pace"],b0["home_ppp"],b0["away_ppp"])
            a0=r["actual"];a1=reconstruct(target(g)["pace"],a0["home_ppp"],a0["away_ppp"])
            for k in ("total","margin"):
                require(abs(a1[k]-a0[k])<1e-8 and abs(b[k]-b0[k])<1e-8,"Score identity")
            e=residual(a1,b);x={s:pair(h,a,s) for s in ("legacy_hist","oracle")}
            pending.extend((s,(day,v,e)) for s,v in x.items())
            if len(oldseq)>=100 and legacy:
                out={"team_baseline":b,"legacy_hist":apply(b,x["legacy_hist"],legacy["legacy_hist"],"direct"),"legacy_oracle":apply(b,x["oracle"],legacy["oracle"],"direct")}
                row={"day":d,"season":r["season"],"ot":r["ot"],"actual":a1,"pred":out};allr.append(row)
                if "hist_rate" in h and "hist_rate" in a:
                    x.update({s:pair(h,a,s) for s in SOURCES if s!="oracle"})
                    newpending.extend((s,(day,v,e)) for s,v in x.items())
                    if len(newseq)>=100 and fresh:
                        # fixed inputs all share the original historical mapping; refit inputs use same dates.
                        for mode in ("direct","struct"):
                            out["matched_legacy_"+mode]=apply(b,x["legacy_hist"],fresh["legacy_hist"],mode)
                            for s in SOURCES:
                                out[f"{s}_{mode}_fixed"]=apply(b,x[s],legacy["legacy_hist"],mode)
                                out[f"{s}_{mode}_refit"]=apply(b,x[s],fresh[s],mode)
                        for c in (120,30):
                            s=f"T{c}"
                            for mode in ("pace_only","ppp_only"):out[f"{s}_{mode}"]=apply(b,x[s],fresh[s],mode)
                            for delay in DELAYS:
                                xd=pair(h,a,f"{s}_delay{delay}")
                                for mode in ("direct","struct"):
                                    for f,co in (("fixed",legacy["legacy_hist"]),("refit",fresh[s])):
                                        out[f"{s}_{mode}_{f}_delay{delay}"]=apply(b,xd,co,mode)
                        common.append(row)
            elif "hist_rate" in h and "hist_rate" in a:
                x.update({s:pair(h,a,s) for s in SOURCES if s!="oracle"})
                newpending.extend((s,(day,v,e)) for s,v in x.items())
        for s,z in pending:history[s].append(z)
        for s,z in newpending:matched[s].append(z)
    # Verify exact old V1.9.1.1 direct score mapping on its full cohort.
    oldreport=read(root/"reports/quantitative/player_dependency_v1911.json")["player_audit"]["training"]
    for y,period,n in ((2024,"validation_metrics",1037),(2025,"historical_test_metrics",1040)):
        seq=[r for r in allr if r["season"]==y];require(len(seq)==n and count==88,"Legacy cohort changed")
        for m,oldm in (("team_baseline","team_baseline"),("legacy_hist","hist_full"),("legacy_oracle","oracle_full")):
            v=metrics(seq,m)
            for k in ("total","margin"):
                for z in ("mae","rmse","bias"):require(abs(v[k][z]-oldreport[period][oldm][k][z])<1e-8,"Legacy score mapping changed")
    val=[r for r in common if r["season"]==2024 and r["day"]>=pt["split"]["selection_start"]]
    test=[r for r in common if r["season"]==2025];require(len(test)==1040 and len(val)>=100,"Matched cohort changed")
    models=[*MODELS,"matched_legacy_direct","matched_legacy_struct"]
    vm={m:metrics(val,m) for m in models};tm={m:metrics(test,m) for m in models}
    obj=lambda m:fmean(vm[m][k]["mae"]/vm["team_baseline"][k]["mae"] for k in ("total","margin"))
    hist=["team_baseline","legacy_hist","matched_legacy_direct","matched_legacy_struct",*(m for m in MODELS if m.startswith("hist_"))]
    best_hist=min(hist,key=obj);selected={};comparisons={};delays={}
    for c in (120,30):
        s=f"T{c}";opts=[m for m in MODELS if m.startswith(s+"_") and m.endswith(("_fixed","_refit"))]
        m=min(opts,key=obj);selected[str(c)]=m
        comparisons[str(c)]={"selected_vs_team":comparison(test,m,"team_baseline"),"selected_vs_best_history":comparison(test,m,best_hist)}
        for mode in ("direct","struct"):
            for f in ("fixed","refit"):
                model=f"{s}_{mode}_{f}";base=f"hist_{mode}_{f}"
                comparisons[str(c)][model+"_minus_"+base]=comparison(test,model,base)
                if f=="refit":comparisons[str(c)][model+"_minus_fixed"]=comparison(test,model,f"{s}_{mode}_fixed")
        delays[str(c)]={str(d):{"metrics":metrics(test,m+f"_delay{d}"),"vs_history":comparison(test,m+f"_delay{d}",best_hist)} for d in DELAYS}
    eligible=hist+[m for m in MODELS if m.startswith(("T120_","T30_")) and m.endswith(("_fixed","_refit"))]
    winner=min(eligible,key=obj);nonot=[r for r in test if r["ot"]==0]
    return {"status":"historical_player_score_increment_complete","legacy_reproduced":True,"probability_reproduced":True,"rotation_reproduced":True,
      "legacy_validation_n":1037,"validation_selection_n":len(val),"historical_test_n":len(test),"models":models,"validation_metrics":vm,"historical_test_metrics":tm,
      "selected_history":best_hist,"selected_report":selected,"selected_overall":winner,"validation_ranking":[{"model":m,"objective":obj(m)} for m in sorted(eligible,key=obj)],
      "comparisons":comparisons,"T30_minus_T120":comparison(test,selected["30"],selected["120"]),"selected_vs_team":comparison(test,winner,"team_baseline"),"delay_sensitivity":delays,
      "non_ot":{"n":len(nonot),"metrics":{m:metrics(nonot,m) for m in dict.fromkeys(("team_baseline",best_hist,*selected.values(),"oracle_struct_refit"))}},
      "true_pregame_admission":False,"production_active":False,"notes":config["notes"]}
