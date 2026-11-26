"""V1.9.1 game-level player identity, reference replacement and dependency research."""
from collections import defaultdict
from datetime import date
from statistics import fmean
from records import require,read
from player_rotation_v190 import allocate,rotation_error
from player_impact_v1901 import actual_minutes,prior_feature,form,rotation_features,rotation_report
from player_parent_replay_v1901 import replay_parent
from dynamic_ppp_v188 import fit
from pace_diagnostics_v1871 import score
from evaluation import paired_delta
from player_oracle_v1902 import design,delta

ENDPOINTS=("total","margin")
MODELS=("team_baseline","historical_daily","minutes_daily_oracle","historical_weekly","minutes_weekly_oracle","dependency_historical","dependency_oracle","identity_historical","identity_oracle","identity_oracle_to_historical","identity_dependency_historical","identity_dependency_oracle","identity_strong_oracle","identity_absolute_oracle")
# source, dependency included, identity type, identity penalty
SPECS={
 "historical_weekly":("hist",False,None,2),
 "minutes_weekly_oracle":("oracle",False,None,2),
 "dependency_historical":("hist",True,None,2),
 "dependency_oracle":("oracle",True,None,2),
 "identity_historical":("hist",False,"identity",2),
 "identity_oracle":("oracle",False,"identity",2),
 "identity_dependency_historical":("hist",True,"identity",2),
 "identity_dependency_oracle":("oracle",True,"identity",2),
 "identity_strong_oracle":("oracle",False,"identity",20),
 "identity_absolute_oracle":("oracle",False,"absolute",2)}
HISTORICAL=("team_baseline","historical_daily","historical_weekly","dependency_historical","identity_historical","identity_oracle_to_historical","identity_dependency_historical")

def reference_minutes(history):
    ref=defaultdict(float)
    for _,m in history:
        for p,v in m.items():ref[p]+=v/len(history)
    require(abs(sum(ref.values())-240)<1e-8,"Reference minute conservation")
    return dict(ref)

def responsibility_shares(history):
    from collections import defaultdict
    c=defaultdict(lambda:[0.,0.])
    for _,g in history:
        for p,(f,a) in g.items():c[p][0]+=f;c[p][1]+=a
    totals=[sum(v[i] for v in c.values()) for i in (0,1)]
    return {p:[v[i]/totals[i] if totals[i]>0 else 0. for i in (0,1)] for p,v in c.items()}

def identity_vector(w,ref):
    return {p:(w.get(p,0)-ref.get(p,0))/48 for p in sorted(w.keys()|ref.keys()) if abs(w.get(p,0)-ref.get(p,0))>1e-10}

def dependency(w,ref,shares,forms):
    import numpy as np
    lost=[0.,0.];net=np.zeros(2);turn=0.
    for p in w.keys()|ref.keys():
        d=w.get(p,0)-ref.get(p,0);v=ref.get(p,0)
        if d<0 and v>0:
            for i in (0,1):lost[i]+=shares.get(p,[0.,0.])[i]*(-d/v)
        net+=d*forms[p][[0,3]]/240
        turn+=abs(d)
    return np.array([*lost,sum(sorted(ref.values(),reverse=True)[:5])/240,net[0]/.15,net[1]/.05,turn/240])

def pair_features(h,a,source,dep,ident):
    import numpy as np
    key="learned" if source=="hist" else "minutes"
    u=h[key];v=a[key]
    if dep:u=np.r_[u,h[source+"_dependency"]];v=np.r_[v,a[source+"_dependency"]]
    low=design(u,v)
    if ident:
        x=h[source+"_"+ident];y=a[source+"_"+ident]
        sparse={k:{p:(x.get(p,0)+sign*y.get(p,0))/2 for p in sorted(x.keys()|y.keys())} for k,sign in (("total",1),("margin",-1))}
    else:sparse={k:{} for k in ENDPOINTS}
    return {k:(low[k],sparse[k]) for k in ENDPOINTS}

def fit_joint(seq,k,penalty):
    import numpy as np
    low=len(seq[0][1][k][0]);ids=sorted({p for _,x,_ in seq for p,v in x[k][1].items() if abs(v)>1e-12})
    ix={p:i+1+low for i,p in enumerate(ids)}
    x=np.zeros((len(seq),1+low+len(ids)));x[:,0]=1
    for i,(_,z,_) in enumerate(seq):
        a,b=z[k];x[i,1:1+low]=a
        for p,v in b.items():
            if p in ix:x[i,ix[p]]=v
    y=np.asarray([e[k]/10 for _,_,e in seq]);d=np.r_[0.,np.full(low,20.),np.full(len(ids),penalty)]
    gram=x.T@x;gram.flat[::len(d)+1]+=d
    return np.linalg.solve(gram,x.T@y),ix,low

def predict_joint(model,feat):
    co,ix,low=model;a,b=feat
    return float(co[0]+a@co[1:1+low]+sum(co[ix[p]]*v for p,v in b.items() if p in ix))

def make_value_rotation(games,boxgroups):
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

def study(games,root,parent,boxgroups,receipt,experiment):
    import numpy as np
    require(experiment["production_active"] is False and experiment["models"]==list(MODELS),"Frozen protocol changed")
    oracle=read(root/"reports/quantitative/player_oracle_v1902.json")
    oldtrain=oracle["player_audit"]["training"]
    require(oracle["status"]=="historical_player_oracle_complete" and oldtrain["baseline_reproduced"],"Oracle parent incomplete")
    protocol=parent["admission"]["protocol"]
    cfg=read(root/"config/historical_training.json");ff=read(root/"config/four_factors_v189.json")
    old=read(root/"reports/quantitative/elo_ppp_v1892.json")
    rows=replay_parent(games,protocol,cfg,old,read(root/"config/decoupled_score_v1893.json"),ff)
    selected=parent["training"]["selected"]
    features,obs=make_value_rotation(games,boxgroups);rr=rotation_report(obs)
    for y,v in rr.items():
        require(v["team_games"]==receipt["player_audit"]["training"]["rotation"][y]["team_games"],"Rotation cohort changed")
        for m in ("simple","learned"):
            for k,z in v["metrics"][m].items():
                require(abs(z-receipt["player_audit"]["training"]["rotation"][y]["metrics"][m][k])<1e-8,"Rotation baseline changed")
    idx={g["id"]:g for g in games};by=defaultdict(list)
    for r in rows:by[r["day"]].append(r)
    training=defaultdict(list);allr=[];weekly={};lastweek=None;fit_count=0
    for d,gs in sorted(by.items()):
        dt=date.fromisoformat(d);day=dt.toordinal();week=tuple(dt.isocalendar()[:2])
        # The exact daily parent control defines eligibility. Weekly fits are
        # updated on first day in each week with adequate earlier observations.
        seq=[z for z in training["historical_weekly"] if day-z[0]<=180]
        daily={}
        if len(seq)>=100:
            for m,w in (("historical_daily","historical_weekly"),("minutes_daily_oracle","minutes_weekly_oracle")):
                s=[z for z in training[w] if day-z[0]<=180]
                daily[m]={k:fit([z[1][k][0] for z in s],[z[2][k]/10 for z in s],np.ones(len(s)),20) for k in ENDPOINTS}
            if week!=lastweek:
                weekly={}
                for m,(_,_,_,penalty) in SPECS.items():
                    s=[z for z in training[m] if day-z[0]<=180]
                    require(len(s)==len(seq) and max(z[0] for z in s)<day,"Fit cohort or chronology changed")
                    weekly[m]={k:fit_joint(s,k,penalty) for k in ENDPOINTS}
                lastweek=week;fit_count+=1
        pending=[]
        for r in gs:
            g=idx[r["id"]];h,a=(features.get((g["id"],g[s])) for s in ("home","away"))
            if h is None or a is None:continue
            base=r["pred"][selected];pred={"team_baseline":{k:base[k] for k in ENDPOINTS}}
            e={k:r["actual"][k]-base[k] for k in ENDPOINTS}
            f={m:pair_features(h,a,source,dep,ident) for m,(source,dep,ident,_) in SPECS.items()}
            for m,x in f.items():pending.append((m,(day,x,e)))
            if daily and weekly:
                for m,w in (("historical_daily","historical_weekly"),("minutes_daily_oracle","minutes_weekly_oracle")):
                    pred[m]={k:base[k]+10*float(daily[m][k][0]+f[w][k][0]@daily[m][k][1:]) for k in ENDPOINTS}
                for m,co in weekly.items():
                    pred[m]={k:base[k]+10*predict_joint(co[k],f[m][k]) for k in ENDPOINTS}
                pred["identity_oracle_to_historical"]={k:base[k]+10*predict_joint(weekly["identity_oracle"][k],f["identity_historical"][k]) for k in ENDPOINTS}
                require(set(pred)==set(MODELS),"Incomplete candidates")
                # This grouping is based on predicted rotation change only, not the actual outcome.
                churn=(h["hist_dependency"][-1]+a["hist_dependency"][-1])/2
                allr.append(dict(day=d,season=r["season"],ot=r["ot"],actual=r["actual"],pred=pred,churn=float(churn)))
        for m,z in pending:training[m].append(z)
    val=[r for r in allr if r["season"]==2024];test=[r for r in allr if r["season"]==2025]
    require(len(val)==1037 and len(test)==1040,"Paired cohort changed")
    def report(seq):
        return {m:{k:score([r["pred"][m][k] for r in seq],[r["actual"][k] for r in seq]) for k in ENDPOINTS} for m in MODELS}
    vm,tm=report(val),report(test)
    for data,period in ((vm,"validation_metrics"),(tm,"historical_test_metrics")):
        for m,n in (("team_baseline","team_baseline"),("historical_daily","historical"),("minutes_daily_oracle","minutes_refit")):
            for k in ENDPOINTS:
                for metric in ("mae","rmse","bias"):
                    require(abs(data[m][k][metric]-oldtrain[period][n][k][metric])<1e-8,"Oracle baseline changed")
    obj=lambda m:fmean(vm[m][k]["mae"]/vm["team_baseline"][k]["mae"] for k in ENDPOINTS)
    rank=sorted([{"id":m,"objective":obj(m)} for m in HISTORICAL],key=lambda a:a["objective"]);chosen=rank[0]["id"]
    comps=[("historical_weekly","historical_daily"),("minutes_weekly_oracle","minutes_daily_oracle"),
           ("dependency_historical","historical_weekly"),("dependency_oracle","minutes_weekly_oracle"),
           ("identity_historical","historical_weekly"),("identity_oracle","minutes_weekly_oracle"),
           ("identity_oracle_to_historical","identity_historical"),("identity_oracle","identity_oracle_to_historical"),
           ("identity_dependency_historical","identity_historical"),("identity_dependency_oracle","identity_oracle"),
           ("identity_strong_oracle","identity_oracle"),("identity_absolute_oracle","identity_oracle"),
           ("identity_oracle","team_baseline"),("identity_dependency_oracle","team_baseline"),
           (chosen,"team_baseline"),(chosen,"historical_daily")]
    groups={"predicted_change_low":[r for r in test if r["churn"]<.25],"predicted_change_high":[r for r in test if r["churn"]>=.25]}
    return {"status":"historical_player_value_complete","baseline_reproduced":True,"weekly_fit_count":fit_count,
            "validation_n":len(val),"historical_test_n":len(test),"candidate_count":len(MODELS),"selected_historical":chosen,
            "validation_ranking":rank,"validation_metrics":vm,"historical_test_metrics":tm,
            "comparisons":{a+"_minus_"+b:{k:delta(test,a,b,k) for k in ENDPOINTS} for a,b in comps},
            "subgroups":{k:{"n":len(s),"metrics":report(s)} for k,s in groups.items() if s},
            "notes":experiment["notes"]+["Weekly refresh begins on first eligible observed day with >=100 prior rows. Identity models augment the same 10 lagged rate/rotation features; dependency adds six features. Predicted churn subgroup threshold .25 is prespecified, half-sum of home and away L1 minute change divided by 240, not actual lineup change. No causal individual values or rankings."]}
