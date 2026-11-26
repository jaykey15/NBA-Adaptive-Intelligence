"""Exact V1.9.2.4 replay, with transient V1.9.3 same-cohort audit hooks."""
from player_score_v1924 import *
from system_screen_v193 import inputs as screen_inputs, screen

def study(games,root,parent,bg,receipt,config,lognames):
    audit_config=config
    config=read(root/"config/player_score_v1924.json")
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
    history=defaultdict(list);matched=defaultdict(list);legacy={};fresh={};lw=None;fw=None;count=0;allr=[];common=[];screen_pool={}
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
            if "hist_rate" in h and "hist_rate" in a:
                require(r["id"] not in screen_pool,"Duplicate screen game")
                screen_pool[r["id"]]={"day":d,"ordinal":day,"base":b,"actual":a1,"x":screen_inputs(b,x["legacy_hist"],pair(h,a,"T30"))}
            if len(oldseq)>=100 and legacy:
                out={"team_baseline":b,"legacy_hist":apply(b,x["legacy_hist"],legacy["legacy_hist"],"direct"),"legacy_oracle":apply(b,x["oracle"],legacy["oracle"],"direct")}
                row={"id":r["id"],"day":d,"season":r["season"],"ot":r["ot"],"actual":a1,"pred":out};allr.append(row)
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
    p=read(root/"reports/quantitative/player_score_v1924.json")
    require(p["status"]=="historical_player_score_increment_complete" and p["player_audit"]["experiment_sha256"]==canonical_digest(config),"V1924 receipt changed")
    prev=p["player_audit"]["training"]
    require(winner==prev["selected_overall"] and selected==prev["selected_report"] and best_hist==prev["selected_history"] and len(val)==prev["validation_selection_n"],"V1924 selection mismatch")
    for a,key in ((vm,"validation_metrics"),(tm,"historical_test_metrics")):
        for m in models:
            for k in FIELDS:
                for z in ("mae","rmse","bias"):
                    require(abs(a[m][k][z]-prev[key][m][k][z])<1e-8,"V1924 metric replay changed")
    result=screen(common,screen_pool,pt["split"]["selection_start"],audit_config)
    result.update(parent_reproduced=True,parent_sha256=canonical_digest(p),parent_selected=winner,raw_rows_persisted=0,notes=audit_config["notes"])
    return result
