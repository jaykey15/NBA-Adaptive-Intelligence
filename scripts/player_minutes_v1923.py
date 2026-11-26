"""V1.9.2.3 matched rotation minute diagnostics with frozen probability models."""
import hashlib
from collections import defaultdict,Counter
from datetime import date,datetime
from statistics import fmean
from records import require,read
from historical_quality import canonical_digest
from player_participation_v1922 import build_reports,report_features,norm,matrix,logistic,pred,metrics
from player_impact_v1901 import actual_minutes,prior_feature,rotation_report
from player_rotation_v190 import allocate,rotation_error
from dynamic_ppp_v188 import fit
from evaluation import paired_delta
CUTOFFS=(120,30)
DELAYS=(0,15,30,60)
METHODS=("direct","ratio","hurdle","scenario")
MODELS=("simple","learned","history_direct","history_hurdle","history_scenario",*(f"T{c}_{m}" for c in CUTOFFS for m in METHODS),"oracle")

def frozen_probabilities(rows,keys,receipt):
    import numpy as np
    dev=[r for r in rows if r[0]<=2023]
    test=[r for r in rows if r[0]==2025]
    evaluated=[i for i,r in enumerate(rows) if r[0]>=2024]
    rr=[rows[i] for i in evaluated];kk=[keys[i] for i in evaluated];mask=np.array([r[0]==2025 for r in rr])
    y=np.array([r[2] for r in dev],float);yt=np.array([r[2] for r in test],float)
    require(len(dev)==receipt["split"]["development"] and len(test)==receipt["split"]["test"],"Probability cohort changed")
    out={k:{} for k in kk}
    co=logistic(matrix(dev,120,0,"history_logistic"),y)
    p=pred(matrix(rr,120,0,"history_logistic"),co)
    def check(p,m):
        v=metrics(yt,p[mask])
        for k in ("brier","log_loss","ece10","mean_probability"):require(abs(v[k]-m[k])<1e-10,"Probability baseline changed: "+k)
    check(p,receipt["cutoffs"]["120"]["test_metrics"]["history_logistic_raw"])
    for k,v in zip(kk,p):out[k]["history"]=float(v)
    for c in CUTOFFS:
        old=receipt["cutoffs"][str(c)]
        require(old["selected"]=="trajectory_raw" and old["best_history"]=="history_logistic_raw","Frozen model changed")
        co=logistic(matrix(dev,c,0,"trajectory"),y)
        for d in DELAYS:
            p=pred(matrix(rr,c,d,"trajectory"),co)
            check(p,old["delays"][str(d)]["selected"])
            for k,v in zip(kk,p):out[k][c,d]=float(v)
    return out

def scenario(weights,probs,uniform):
    import numpy as np
    ps=sorted(weights);p=np.array([probs[i] for i in ps]);w=np.array([weights[i] for i in ps])
    active=uniform<p;repair=active.sum(axis=1)<5
    # Independent Bernoulli draws are a diagnostic approximation, not roster samples.
    for j in np.flatnonzero(repair):
        for k in sorted(range(len(ps)),key=lambda k:(-p[k],ps[k])):
            if not active[j,k]:active[j,k]=True
            if active[j].sum()>=5:break
    remaining=np.full(len(active),240.);open_=active.copy();out=np.zeros_like(active,dtype=float)
    for _ in range(len(ps)+1):
        ww=open_*w;den=ww.sum(axis=1);n=open_.sum(axis=1)
        shares=np.divide(ww,den[:,None],out=np.zeros_like(ww),where=den[:,None]>0)
        zero=(den==0)&(n>0)
        shares[zero]=open_[zero]/n[zero,None]
        prop=remaining[:,None]*shares;sat=(prop>48)&open_
        done=~sat.any(axis=1)
        out[done]+=prop[done];remaining[done]=0;open_[done]=False
        out[sat]=48;remaining-=48*sat.sum(axis=1);open_[sat]=False
        if not open_.any():break
    require(np.allclose(out.sum(axis=1),240,atol=1e-8) and np.all((out>=-1e-8)&(out<=48+1e-8)),"Scenario minutes invalid")
    return dict(zip(ps,out.mean(axis=0).tolist())),float(repair.mean())

def variants(raw,cond,hist,p,uniform,methods=METHODS):
    out={};repair=None
    if "direct" in methods:out["direct"]=allocate({k:raw[k]*p[k] for k in raw})
    if "ratio" in methods:out["ratio"]=allocate({k:raw[k]*p[k]/max(.05,hist[k]) for k in raw})
    if "hurdle" in methods:out["hurdle"]=allocate({k:cond[k]*p[k] for k in raw})
    if "scenario" in methods:out["scenario"],repair=scenario(cond,p,uniform)
    return out,repair

def error(w,a,core):
    e=rotation_error(w,a)
    e["core_abs_sum"]=sum(abs(w.get(p,0)-a.get(p,0)) for p in core)
    e["core_n"]=len(core)
    e["core_bias_sum"]=sum(w.get(p,0)-a.get(p,0) for p in core)
    return e

def make_minutes(games,bg,prob,draws):
    import numpy as np
    by=defaultdict(list)
    for g in games:by[g["day"]].append(g)
    teamhist=defaultdict(list);phist=defaultdict(list);latest={};samples=[];observations=[]
    for d,gs in sorted(by.items()):
        day=date.fromisoformat(d).toordinal()
        train=[z for z in samples if day-z[0]<=180];co=None;cc=None
        if len(train)>=200:
            co=fit([z[1] for z in train],[z[2]/30 for z in train],np.ones(len(train)),10)
            pos=[z for z in train if z[2]>0]
            if len(pos)>=200:cc=fit([z[1] for z in pos],[z[2]/30 for z in pos],np.ones(len(pos)),10)
        pending=[]
        for g in gs:
            y=g["season"]
            for s in ("home","away"):
                t=g[s];gid=g["id"];q=bg[gid,t];actual=actual_minutes(q,g["duration_minutes"]);h=teamhist[y,t][-10:]
                if len(h)<5:continue
                pool=sorted({p for _,m in h for p,v in m.items() if v>0 and latest.get(p)==t})
                if len(pool)<5:continue
                X={p:prior_feature(p,t,h,phist,day) for p in pool}
                simple=allocate({p:max(0.,30*v[1]) for p,v in X.items()})
                raw={p:max(0.,30*(co[0]+np.dot(co[1:],x))) for p,x in X.items()} if co is not None else {p:max(0.,30*v[1]) for p,v in X.items()}
                learned=allocate(raw) if co is not None else simple
                o={"season":y,"day":d,"simple":rotation_error(simple,actual),"learned":rotation_error(learned,actual),"candidate_n":len(pool),"actual_n":sum(m>0 for m in actual.values()),"fit_available":co is not None}
                if y>=2024 and co is not None:
                    require(cc is not None,"Conditional minutes fit missing")
                    require(all((gid,t,p) in prob for p in pool),"Candidate probability missing")
                    cond={p:max(0.,min(48.,30*(cc[0]+np.dot(cc[1:],x)))) for p,x in X.items()}
                    hist={p:prob[gid,t,p]["history"] for p in pool}
                    # Fixed common random numbers across all probabilities/delays.
                    seed=int.from_bytes(hashlib.sha256((gid+t).encode()).digest()[:8],"big")
                    uniform=np.random.default_rng(seed).random((draws,len(pool)))
                    core={p for p,x in X.items() if x[0]*30>=20}
                    models={"simple":simple,"learned":learned};rep={}
                    v,z=variants(raw,cond,hist,hist,uniform,("direct","hurdle","scenario"))
                    models.update({"history_"+m:w for m,w in v.items()});rep["history_scenario"]=z
                    for c in CUTOFFS:
                        for delay in DELAYS:
                            p={k:prob[gid,t,k][c,delay] for k in pool}
                            v,z=variants(raw,cond,hist,p,uniform)
                            prefix=f"T{c}"+(f"_delay{delay}" if delay else "")
                            models.update({prefix+"_"+m:w for m,w in v.items()});rep[prefix+"_scenario"]=z
                    # Reproduce V1.9.0.2 oracle, including previously unseen participants.
                    active=sorted(p for p,m in actual.items() if m>0)
                    ox={p:prior_feature(p,t,h,phist,day) for p in active}
                    models["oracle"]=allocate({p:max(0.,30*(co[0]+np.dot(co[1:],x))) for p,x in ox.items()})
                    o["evaluation"]={m:error(w,actual,core) for m,w in models.items()}
                    o["repairs"]=rep
                observations.append(o)
                pending.extend((day,v,actual.get(p,0.)) for p,v in X.items())
        samples.extend(pending)
        for g in gs:
            y=g["season"]
            for t in (g["home"],g["away"]):
                q=bg[g["id"],t];actual=actual_minutes(q,g["duration_minutes"]);teamhist[y,t].append((day,actual))
                for row in q:
                    p=row["key"][2];m=row["seconds"]/60
                    if row["active"] and m>0:
                        latest[p]=t;z=row["counts"];phist[p].append((day,m,np.array([z[i] for i in (13,1,5,8,7,11,9,10)])))
    return observations

def summarize(rows,m):
    a=[r["evaluation"][m] for r in rows]
    core=sum(x["core_n"] for x in a)
    out={k:fmean(x[k] for x in a) for k in ("absolute_minute_error","unseen_actual_minutes","expected_minutes_for_nonparticipants")}
    out.update(n=len(rows),core_candidate_n=core,core_mae=sum(x["core_abs_sum"] for x in a)/core,core_bias=sum(x["core_bias_sum"] for x in a)/core)
    if "scenario" in m:out["scenario_capacity_repair_fraction"]=fmean(r["repairs"][m] for r in rows)
    return out
def compare(rows,a,b):
    return {k:paired_delta([(r["day"],r["evaluation"][a][k]-r["evaluation"][b][k]) for r in rows]) for k in ("absolute_minute_error","expected_minutes_for_nonparticipants")}

def keyed_examples(games,boxgroups,lognames,idx,selected,versions):
    by=defaultdict(list)
    for g in games:by[g["day"]].append(g)
    history=defaultdict(list);latest={};last={};names=defaultdict(lambda:defaultdict(set))
    rows=[];keys=[];coverage=defaultdict(Counter)
    for day,gs in sorted(by.items()):
        ordinal=datetime.fromisoformat(day).date().toordinal();pending=[];cache={}
        for g in gs:
            gid=g["id"];y=g["season"]
            for t in (g["home"],g["away"]):
                q=boxgroups[gid,t];actual={p:m for p,m in actual_minutes(q,g["duration_minutes"]).items() if m>0}
                h=history[y,t][-10:];cov=coverage[y];cov["team_games"]+=1;cov["all_actual_players"]+=len(actual)
                pool=sorted({p for _,a in h for p in a if latest.get(p)==t}) if len(h)>=5 else []
                if len(pool)>=5:
                    cov["eligible_team_games"]+=1;cov["eligible_actual_players"]+=len(actual)
                    cov["actual_players_in_pool"]+=len(set(pool)&actual.keys())
                    cov["actual_minutes_in_pool"]+=sum(actual.get(p,0) for p in pool)
                    cov["candidates"]+=len(pool)
                    for p in pool:
                        minutes=[a.get(p,0.) for _,a in h];n=len(h);f=(sum(m>0 for m in minutes)+1)/(n+2)
                        base=[f,float(minutes[-1]>0),fmean(minutes)/30,min(30,ordinal-last[p])/30,n/10,len(pool)/20]
                        require(last[p]<ordinal,"History leaked")
                        info={}
                        for c in CUTOFFS:
                            for d in DELAYS:info[c,d]=report_features(gid,t,p,c,d,idx,selected,versions,names[y,t],cache)
                        rows.append((y,day,int(p in actual),base,info));keys.append((gid,t,p))
                pending.append((g,t,actual,q))
        # No target-day player identities, outcomes, or minutes are exposed until every example is constructed.
        for g,t,a,q in pending:
            y=g["season"];history[y,t].append((ordinal,a))
            for p in a:
                latest[p]=t;last[p]=ordinal
            for row in q:
                k=row["key"]
                if k in lognames:names[y,t][norm(lognames[k]["name"])].add(k[2])
    return rows,keys,{str(y):dict(v) for y,v in coverage.items()}

def study(games,root,parent,bg,receipt,config,lognames):
    require(list(MODELS)==config["models"] and config["minutes"]["scenario_draws"]==64,"Frozen model list")
    old=read(root/"reports/quantitative/player_participation_v1922.json")
    oldtrain=old["player_audit"]["training"];pc=read(root/"config/player_participation_v1922.json")
    require(old["status"]=="historical_participation_probability_complete" and old["player_audit"]["experiment_sha256"]==canonical_digest(pc),"Probability parent changed")
    require(old["player_audit"]["corrected_box_sha256"]==receipt["player_audit"]["canonical_corrected_box_sha256"],"Player digest changed")
    idx,selected,versions,audit=build_reports(root,games,pc)
    rows,keys,cov=keyed_examples(games,bg,lognames,idx,selected,versions)
    for y,z in cov.items():
        for k,v in z.items():require(abs(v-oldtrain["candidate_coverage"][y][k])<1e-8,"Candidate coverage changed")
    prob=frozen_probabilities(rows,keys,oldtrain)
    del rows,keys,versions
    obs=make_minutes(games,bg,prob,config["minutes"]["scenario_draws"]);rr=rotation_report(obs)
    for y,z in rr.items():
        a=receipt["player_audit"]["training"]["rotation"][y]
        require(z["team_games"]==a["team_games"],"Rotation sample changed")
        for m in ("simple","learned"):
            for k,v in z["metrics"][m].items():require(abs(v-a["metrics"][m][k])<1e-8,"Rotation parent mismatch")
    val=[r for r in obs if r["season"]==2024 and r["fit_available"]];test=[r for r in obs if r["season"]==2025 and r["fit_available"]]
    require(len(val)==2280 and len(test)==2288 and all("evaluation" in r for r in val+test),"Matched rotation cohort changed")
    sel=[r for r in val if r["day"]>=oldtrain["split"]["selection_start"]]
    require(sel,"Empty selection period")
    validation={m:summarize(sel,m) for m in MODELS};tm={m:summarize(test,m) for m in MODELS}
    prior=read(root/"reports/quantitative/player_oracle_v1902.json")["player_audit"]["training"]["rotation"]["2025"]["metrics"]["availability"]
    require(abs(tm["oracle"]["absolute_minute_error"]-prior["absolute_minute_error"])<1e-8,"Oracle baseline changed")
    best_hist=min(("learned","history_direct","history_hurdle","history_scenario"),key=lambda m:validation[m]["absolute_minute_error"])
    chosen={};delays={};comparisons={}
    for c in CUTOFFS:
        m=min((f"T{c}_{m}" for m in METHODS),key=lambda m:validation[m]["absolute_minute_error"])
        chosen[str(c)]=m
        comparisons[str(c)]={"vs_learned":compare(test,m,"learned"),"vs_selected_history":compare(test,m,best_hist)}
        method=m.split("_",1)[1]
        delays[str(c)]={str(d):{"metrics":summarize(test,f"T{c}"+(f"_delay{d}" if d else "")+"_"+method),
            "vs_learned":compare(test,f"T{c}"+(f"_delay{d}" if d else "")+"_"+method,"learned")} for d in DELAYS}
    return {"status":"historical_probability_minutes_complete","baseline_reproduced":True,"probability_reproduced":True,"validation_team_games":len(val),"selection_team_games":len(sel),"test_team_games":len(test),
        "selected_history":best_hist,"selected_report":chosen,"selection_metrics":validation,"historical_test_metrics":tm,
        "comparisons":comparisons,"T30_minus_T120":compare(test,chosen["30"],chosen["120"]),"delay_sensitivity":delays,"candidate_coverage":cov,
        "true_pregame_admission":False,"score_integration":False,"production_active":False,"notes":config["notes"]}
