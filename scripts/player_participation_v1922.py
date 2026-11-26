"""V1.9.2.2 nominal historical participation probability; never a pretip certification."""
import io,math
from bisect import bisect_right
from collections import defaultdict,Counter
from datetime import datetime,timedelta
from statistics import fmean
from records import require,read
from historical_quality import canonical_digest
from historical_training import team
from player_availability_v1921_retry2 import schedule,get,eastern,namekey,norm,STATUS
from player_impact_v1901 import actual_minutes
STATES=("Available","Probable","Questionable","Doubtful","Out","NotListed","UnknownReport","NotSubmitted","Unlinked")
MODELS=("history_frequency","history_logistic","status_logistic","combined","trajectory")
CUTOFFS=(120,30)
DELAYS=(0,15,30,60)

def choose(clocks,tip,cutoff,delay):
    target=tip-timedelta(minutes=cutoff);i=bisect_right(clocks,target-timedelta(minutes=delay))-1
    if i<0 or target-clocks[i]>timedelta(hours=24):return None,None
    previous=clocks[i-1] if i>0 and target-clocks[i-1]<=timedelta(hours=24) else None
    return clocks[i],previous

def build_reports(root,games,config):
    import pyarrow.parquet as pq
    scope=read(root/"config/player_availability_scope_v1921.json")
    table=read(root/"reports/quantitative/player_availability_v1921_table.json")
    audit=read(root/"reports/quantitative/player_availability_v1921_retry2.json")
    require(table["all_sample_table_fields_passed"] and table["sample_counts"]=={"match":20} and table["matched_rows"]==208,"Table sample not admitted")
    require(table["parent_sha256"]==canonical_digest(audit) and table["scope_sha256"]==canonical_digest(scope)==config["parent_scope_sha256"],"Scope or receipt changed")
    require(all(config[k] is False for k in ("production_active","market_linkage","recurring_refresh")),"Research isolation")
    idx,cl,_=schedule(root,games);require(cl=={"valid_scheduled_tip":6150},"Schedule regression")
    versions=defaultdict(dict);selected={};audit_counts={};coverage=defaultdict(Counter)
    for a in scope["assets"]:
        y=a["season"];require(a["url"]==f"https://github.com/sportsdataverse/sportsdataverse-data/releases/download/nba_stats_injury_report/injury_report_{y+1}.parquet","URL")
        pf=pq.ParquetFile(io.BytesIO(get(a["url"],a["bytes"],sha=a["sha256"])))
        require(pf.metadata.num_rows<=scope["limits"]["max_rows_per_season"],"Asset row cap")
        clocks=set()
        for b in pf.iter_batches(columns=["report_datetime"],batch_size=20000):
            for row in b.to_pylist():clocks.add(eastern(row["report_datetime"]))
        clocks=sorted(clocks);needed=defaultdict(set)
        for gid,g in idx.items():
            if g["season"]!=y:continue
            for c in CUTOFFS:
                for d in DELAYS:
                    z=choose(clocks,g["tip"],c,d);selected[gid,c,d]=z
                    needed[gid].update(t for t in z if t is not None)
        ct=Counter()
        for b in pf.iter_batches(columns=scope["columns"],batch_size=20000):
            for row in b.to_pylist():
                gid=str(row["game_id"] or "").zfill(10)
                if gid not in needed:continue
                ts=eastern(row["report_datetime"])
                if ts not in needed[gid]:continue
                g=idx[gid];require(int(row["season"])==y+1 and str(row["game_date"])[:10]==g["day"],"Date/season")
                require(team(row["away_team_abbr"])==g["away"] and team(row["home_team_abbr"])==g["home"],"Matchup")
                t=g["team_ids"][int(row["team_id"])];n=namekey(row["report_player_name"] or "");s=row["current_status"]
                if not n and str(row["reason"]).strip().upper()=="NOT YET SUBMITTED":s="NotSubmitted"
                else:require(n and s in STATUS,"Invalid status")
                p=row["person_id"];p=int(p) if p is not None else None
                q=versions[gid,ts].setdefault(t,{})
                require(n not in q,"Duplicate report row")
                q[n]=(s,p);ct["selected_version_rows"]+=1
        for gid,g in idx.items():
            if g["season"]!=y:continue
            for c in CUTOFFS:
                for d in DELAYS:
                    z=selected[gid,c,d][0];k=(c,d,y);coverage[k]["games"]+=1
                    if z is not None and (gid,z) in versions:coverage[k]["latest_game_present"]+=1
        audit_counts[str(y)]={"sha256":a["sha256"],"source_rows":pf.metadata.num_rows,**ct}
    for c in CUTOFFS:
        for y in range(2021,2026):
            require(coverage[c,0,y]["latest_game_present"]==audit["player_audit"]["league_version_comparison"][str(c)][str(y)]["game_in_latest_league_version"],"Nominal coverage changed")
    return idx,selected,versions,{"partitions":audit_counts,"game_coverage":{f"T{c}_delay{d}_{y}":dict(z) for (c,d,y),z in coverage.items()},"table_receipt_sha256":canonical_digest(table)}

def team_report(rows,prior):
    # prior is built ONLY from earlier game dates. Retrospective source IDs
    # are not used to expand the pool or supply an identity.
    if rows is None:return {}, "UnknownReport",0
    if any(s=="NotSubmitted" for s,_ in rows.values()):return {},"NotSubmitted",0
    linked={};unlinked=0
    for n,(s,p) in rows.items():
        ids=prior.get(n,set())
        if len(ids)!=1:unlinked+=1;continue
        q=next(iter(ids))
        if p is not None and p!=q:unlinked+=1;continue
        require(q not in linked,"Multiple reported names for one prior ID")
        linked[q]=s
    return linked,"Unlinked" if unlinked else "NotListed",unlinked

def encode(s):return [float(s==x) for x in STATES]
def report_features(gid,t,p,c,d,idx,selected,versions,prior,cache):
    ts,prev=selected[gid,c,d]
    def get_state(z):
        if z is None:return "UnknownReport"
        k=(gid,t,z)
        if k not in cache:cache[k]=team_report(versions.get((gid,z),{}).get(t),prior)
        linked,missing,_=cache[k]
        return linked.get(p,missing)
    current,previous=get_state(ts),get_state(prev)
    target=idx[gid]["tip"]-timedelta(minutes=c)
    age=min(1.,(target-ts).total_seconds()/86400) if ts is not None else 1.
    return current,previous,age

def examples(games,boxgroups,lognames,idx,selected,versions):
    by=defaultdict(list)
    for g in games:by[g["day"]].append(g)
    history=defaultdict(list);latest={};last={};names=defaultdict(lambda:defaultdict(set))
    rows=[];coverage=defaultdict(Counter)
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
                        rows.append((y,day,int(p in actual),base,info))
                pending.append((g,t,actual,q))
        # No target-day player identities, outcomes, or minutes are exposed until every example is constructed.
        for g,t,a,q in pending:
            y=g["season"];history[y,t].append((ordinal,a))
            for p in a:
                latest[p]=t;last[p]=ordinal
            for row in q:
                k=row["key"]
                if k in lognames:names[y,t][norm(lognames[k]["name"])].add(k[2])
    return rows,{str(y):dict(v) for y,v in coverage.items()}

def matrix(rows,c,d,model):
    import numpy as np
    x=[]
    for _,_,_,h,infos in rows:
        s,p,age=infos[c,d]
        if model=="history_logistic":z=h
        elif model=="status_logistic":z=encode(s)
        elif model=="combined":z=h+encode(s)
        elif model=="trajectory":z=h+encode(s)+encode(p)+[age,float(s!=p)]
        elif model=="history_frequency":z=[h[0]]
        else:raise ValueError("Unknown model")
        x.append(z)
    return np.asarray(x,dtype=float)
def sigmoid(z):
    import numpy as np
    return 1/(1+np.exp(-np.clip(z,-30,30)))
def logit(p):
    import numpy as np
    p=np.clip(p,.001,.999);return np.log(p/(1-p))
def logistic(x,y,lam=10):
    import numpy as np
    x=np.column_stack([np.ones(len(x)),x]);co=np.zeros(x.shape[1]);pen=np.r_[0.,np.full(x.shape[1]-1,lam)]
    for _ in range(80):
        p=sigmoid(x@co);w=np.maximum(p*(1-p),1e-9);grad=x.T@(p-y)+pen*co
        h=x.T@(w[:,None]*x)+np.diag(pen+1e-10)
        step=np.linalg.solve(h,grad);co-=step
        if np.max(np.abs(step))<1e-8:break
    require(np.all(np.isfinite(co)) and np.max(np.abs(step))<1e-5,"Logistic fit did not converge")
    return co
def pred(x,co):
    import numpy as np
    return np.clip(sigmoid(co[0]+x@co[1:]),.001,.999)
def losses(y,p):
    import numpy as np
    p=np.clip(p,.001,.999)
    return {"brier":(p-y)**2,"log_loss":-(y*np.log(p)+(1-y)*np.log1p(-p))}
def metrics(y,p):
    import numpy as np
    if not len(y):return {"n":0}
    z=losses(y,p);bins=[]
    for i in range(10):
        mask=(p>=i/10)&(p<(i+1)/10 if i<9 else p<=1)
        if mask.any():bins.append({"bin":i,"n":int(mask.sum()),"mean_probability":float(p[mask].mean()),"observed_rate":float(y[mask].mean())})
    return {"n":len(y),"brier":float(z["brier"].mean()),"log_loss":float(z["log_loss"].mean()),"observed_rate":float(y.mean()),"mean_probability":float(p.mean()),
            "ece10":sum(b["n"]*abs(b["mean_probability"]-b["observed_rate"]) for b in bins)/len(y),"reliability":bins}
def paired(y,a,b,days):
    import numpy as np
    from random import Random
    q=losses(y,a);r=losses(y,b);out={}
    for k in q:
        dd=q[k]-r[k];by=defaultdict(lambda:[0.,0])
        for d,v in zip(days,dd):by[d][0]+=float(v);by[d][1]+=1
        groups=list(by.values());rng=Random(419);draw=[]
        for _ in range(1000):
            s=rng.choices(groups,k=len(groups));draw.append(sum(v[0] for v in s)/sum(v[1] for v in s))
        draw.sort();out[k]={"mean":float(dd.mean()),"ci95":[draw[24],draw[974]],"days":len(groups),"n":len(y)}
    return out
def train(rows,config):
    import numpy as np
    dev=[r for r in rows if r[0] in (2021,2022,2023)];val=[r for r in rows if r[0]==2024];test=[r for r in rows if r[0]==2025]
    dates=sorted({r[1] for r in val});split=dates[len(dates)//2]
    cal=[r for r in val if r[1]<split];sel=[r for r in val if r[1]>=split]
    require(all((dev,cal,sel,test)) and max(r[1] for r in dev)<min(r[1] for r in cal)<=max(r[1] for r in cal)<min(r[1] for r in sel)<=max(r[1] for r in sel)<min(r[1] for r in test),"Split chronology")
    labels=lambda rs:np.array([r[2] for r in rs],float)
    yt=labels(test);days=[r[1] for r in test];out={};selected_probs={}
    for c in CUTOFFS:
        fits={};cals={};rank=[];validation={};test_metrics={};predictions={}
        for m in MODELS:
            co=None if m=="history_frequency" else logistic(matrix(dev,c,0,m),labels(dev))
            fits[m]=co
            def raw(rs,d): 
                x=matrix(rs,c,d,m);return x[:,0] if co is None else pred(x,co)
            cp=raw(cal,0);cc=logistic(logit(cp)[:,None],labels(cal),lam=.01);cals[m]=cc
            for method in ("raw","platt"):
                a=raw(sel,0);b=raw(test,0)
                if method=="platt":a=pred(logit(a)[:,None],cc);b=pred(logit(b)[:,None],cc)
                key=m+"_"+method;v=metrics(labels(sel),a);validation[key]=v
                rank.append((v["brier"],v["log_loss"],key));predictions[key]=b;test_metrics[key]=metrics(yt,b)
        rank.sort();winner=rank[0][2];best_history=next(k for _,__,k in rank if k.startswith("history_"));best_report=next(k for _,__,k in rank if not k.startswith("history_"))
        m,method=winner.rsplit("_",1);selected_probs[c]=predictions[winner]
        def stress(key,d):
            m,method=key.rsplit("_",1);x=matrix(test,c,d,m);co=fits[m]
            p=x[:,0] if co is None else pred(x,co)
            return pred(logit(p)[:,None],cals[m]) if method=="platt" else p
        delays={}
        for d in DELAYS:
            p=stress(winner,d);rp=stress(best_report,d);ss=Counter(r[4][c,d][0] for r in test)
            delays[str(d)]={"selected":metrics(yt,p),"best_report":metrics(yt,rp),"state_counts":dict(ss),
             "best_report_minus_best_history":paired(yt,rp,predictions[best_history],days),"selected_minus_nominal":paired(yt,p,predictions[winner],days)}
        status={}
        for s in STATES:
            mask=np.array([r[4][c,0][0]==s for r in test])
            if mask.any():status[s]=metrics(yt[mask],predictions[best_report][mask])
        out[str(c)]={"selected":winner,"best_history":best_history,"best_report":best_report,
          "validation_ranking":[{"model":k,"brier":a,"log_loss":b} for a,b,k in rank],"validation_metrics":validation,"test_metrics":test_metrics,
          "status_rates":status,"delays":delays,"comparisons":{
           "selected_minus_frequency":paired(yt,predictions[winner],predictions["history_frequency_raw"],days),
           "best_report_minus_best_history":paired(yt,predictions[best_report],predictions[best_history],days),
           "combined_raw_minus_history_logistic_raw":paired(yt,predictions["combined_raw"],predictions["history_logistic_raw"],days),
           "trajectory_raw_minus_combined_raw":paired(yt,predictions["trajectory_raw"],predictions["combined_raw"],days)}}
    return {"status":"historical_participation_probability_complete","split":{"development":len(dev),"calibration":len(cal),"selection":len(sel),"test":len(test),"selection_start":split},
       "cutoffs":out,"T30_minus_T120":paired(yt,selected_probs[30],selected_probs[120],days),
       "true_pregame_admission":False,"minutes_integration":False,"production_active":False}
def study(games,root,parent,bg,receipt,config,lognames):
    require(config["cutoffs"]==list(CUTOFFS) and config["release_delays"]==list(DELAYS) and config["fit"]["models"]==list(MODELS),"Frozen protocol changed")
    idx,selected,versions,audit=build_reports(root,games,config)
    rows,cov=examples(games,bg,lognames,idx,selected,versions)
    result=train(rows,config);result["candidate_coverage"]=cov;result["report_audit"]=audit;result["notes"]=config["notes"]
    return result
