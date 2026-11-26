"""V1.9.1.1 low-dimensional dependency ablations and pregame gates."""
from collections import defaultdict
from datetime import date
from statistics import fmean
from records import require,read
from player_value_v191 import make_value_rotation,rotation_report
from player_parent_replay_v1901 import replay_parent
from dynamic_ppp_v188 import fit
from pace_diagnostics_v1871 import score
from player_oracle_v1902 import design,delta
ENDPOINTS=("total","margin")
BLOCKS={"base":[],"full":[0,1,2,3,4,5],"shot":[0],"assist":[1],"replacement":[3,4],"concentration":[2],"churn":[5],"no_shot":[1,2,3,4,5],"no_assist":[0,2,3,4,5],"no_replacement":[0,1,2,5],"no_concentration":[0,1,3,4,5],"no_churn":[0,1,2,3,4],"interaction":[0,1,2,3,4,5,6,7]}
def pair(h,a,source,cols):
    import numpy as np
    key="learned" if source=="hist" else "minutes"
    def side(s):
        d=s[source+"_dependency"]
        z=np.r_[d,d[2]*d[0],d[2]*d[1]]
        return np.r_[s[key],z[cols]]
    return design(side(h),side(a))
def signals(h,a):
    x,y=h["hist_dependency"],a["hist_dependency"]
    return {"churn":float((x[5]+y[5])/2),"lost_shot":float(max(x[0],y[0])),"lost_assist":float(max(x[1],y[1]))}
def active(row,g):
    if g["signal"]=="always":return True
    if g["signal"]=="never":return False
    return row["signals"][g["signal"]]>=g["threshold"]
def metrics(rows,m):
    return {k:score([r["pred"][m][k] for r in rows],[r["actual"][k] for r in rows]) for k in ENDPOINTS}
def gate_study(val,test,config,base):
    # Apply the already fitted historical full correction, never actual minutes.
    candidates=[{"signal":"never","threshold":None},{"signal":"always","threshold":None}]
    for name,thresholds in config["signals"].items():
        candidates.extend({"signal":name,"threshold":t} for t in thresholds)
    results=[];b=metrics(val,base)
    for i,g in enumerate(candidates):
        key=base+"_gate_"+str(i)
        for r in val+test:r["pred"][key]=r["pred"]["hist_full"] if active(r,g) else r["pred"][base]
        n=sum(active(r,g) for r in val); eligible=g["signal"] in ("never","always") or (n>=config["minimum_validation_activation"] and len(val)-n>=config["minimum_validation_inactive"])
        vm=metrics(val,key);obj=fmean(vm[k]["mae"]/b[k]["mae"] for k in ENDPOINTS)
        results.append(dict(g,id=key,validation_active=n,eligible=eligible,objective=obj,validation=vm))
    chosen=min((g for g in results if g["eligible"]),key=lambda g:g["objective"])
    # Freeze selection before examining test metrics.
    for g in results:
        g["historical_test_active"]=sum(active(r,g) for r in test);g["historical_test"]=metrics(test,g["id"])
    groups={}
    for label,s in (("active",[r for r in test if active(r,chosen)]),("inactive",[r for r in test if not active(r,chosen)])):
        if s:groups[label]={"n":len(s),"metrics":{m:metrics(s,m) for m in (base,"hist_full",chosen["id"])}}
    return {"base":base,"selected":chosen,"candidates":results,"subgroups":groups,
      "selected_minus_never":{k:delta(test,chosen["id"],base,k) for k in ENDPOINTS},
      "selected_minus_always":{k:delta(test,chosen["id"],"hist_full",k) for k in ENDPOINTS}}
def study(games,root,parent,boxgroups,receipt,experiment):
    import numpy as np
    require(experiment["production_active"] is False and experiment["blocks"]==BLOCKS,"Frozen protocol changed")
    previous=read(root/"reports/quantitative/player_value_v191.json")
    require(previous["status"]=="historical_player_value_complete","Parent incomplete")
    oldtrain=previous["player_audit"]["training"]
    protocol=parent["admission"]["protocol"]
    cfg=read(root/"config/historical_training.json");ff=read(root/"config/four_factors_v189.json")
    old=read(root/"reports/quantitative/elo_ppp_v1892.json")
    rows=replay_parent(games,protocol,cfg,old,read(root/"config/decoupled_score_v1893.json"),ff)
    selected=parent["training"]["selected"]
    features,obs=make_value_rotation(games,boxgroups);rr=rotation_report(obs)
    for y,v in rr.items():
        p=receipt["player_audit"]["training"]["rotation"][y]
        require(v["team_games"]==p["team_games"],"Rotation cohort changed")
        for m in ("simple","learned"):
            for k,z in v["metrics"][m].items():require(abs(z-p["metrics"][m][k])<1e-8,"Rotation baseline changed")
    specs={s+"_"+b:(s,cols) for s in ("hist","oracle") for b,cols in BLOCKS.items()}
    models=["team_baseline",*specs];idx={g["id"]:g for g in games};by=defaultdict(list)
    for r in rows:by[r["day"]].append(r)
    history=defaultdict(list);allr=[];weekly={};lastweek=None;fit_count=0
    for d,gs in sorted(by.items()):
        dt=date.fromisoformat(d);day=dt.toordinal();week=tuple(dt.isocalendar()[:2])
        seq=[z for z in history["hist_base"] if day-z[0]<=180]
        eligible=len(seq)>=100
        if eligible and week!=lastweek:
            weekly={}
            for m in specs:
                s=[z for z in history[m] if day-z[0]<=180]
                require(len(s)==len(seq) and max(z[0] for z in s)<day,"Prior fit chronology")
                weekly[m]={k:fit([z[1][k] for z in s],[z[2][k]/10 for z in s],np.ones(len(s)),20) for k in ENDPOINTS}
            lastweek=week;fit_count+=1
        pending=[]
        for r in gs:
            g=idx[r["id"]];h,a=(features.get((g["id"],g[s])) for s in ("home","away"))
            if h is None or a is None:continue
            base=r["pred"][selected];e={k:r["actual"][k]-base[k] for k in ENDPOINTS}
            f={m:pair(h,a,s,cols) for m,(s,cols) in specs.items()}
            pending.extend((m,(day,x,e)) for m,x in f.items())
            if eligible and weekly:
                pred={"team_baseline":{k:base[k] for k in ENDPOINTS}}
                for m,co in weekly.items():pred[m]={k:base[k]+10*float(co[k][0]+f[m][k]@co[k][1:]) for k in ENDPOINTS}
                allr.append(dict(day=d,season=r["season"],actual=r["actual"],pred=pred,signals=signals(h,a)))
        for m,z in pending:history[m].append(z)
    val=[r for r in allr if r["season"]==2024];test=[r for r in allr if r["season"]==2025]
    require(len(val)==1037 and len(test)==1040 and fit_count==88,"Cohort or update count changed")
    vm={m:metrics(val,m) for m in models};tm={m:metrics(test,m) for m in models}
    for data,period in ((vm,"validation_metrics"),(tm,"historical_test_metrics")):
        for m,n in (("team_baseline","team_baseline"),("hist_base","historical_weekly"),("oracle_base","minutes_weekly_oracle"),("hist_full","dependency_historical"),("oracle_full","dependency_oracle")):
            for k in ENDPOINTS:
                for metric in ("mae","rmse","bias"):
                    require(abs(data[m][k][metric]-oldtrain[period][n][k][metric])<1e-8,"V1.9.1 baseline changed")
    comparisons={}
    for s in ("hist","oracle"):
        for b in ("shot","assist","replacement","concentration","churn"):
            for a,z in ((s+"_"+b,s+"_base"),(s+"_full",s+"_no_"+b)):
                comparisons[a+"_minus_"+z]={k:delta(test,a,z,k) for k in ENDPOINTS}
        for a,z in ((s+"_full",s+"_base"),(s+"_interaction",s+"_full")):
            comparisons[a+"_minus_"+z]={k:delta(test,a,z,k) for k in ENDPOINTS}
    gate_team=gate_study(val,test,experiment["gate"],"team_baseline")
    gate_increment=gate_study(val,test,experiment["gate"],"hist_base")
    return {"status":"historical_player_dependency_complete","baseline_reproduced":True,"weekly_fit_count":fit_count,"candidate_count":len(models),
      "validation_n":len(val),"historical_test_n":len(test),"validation_metrics":vm,"historical_test_metrics":tm,"comparisons":comparisons,
      "gates":{"whole_player_correction":gate_team,"incremental_dependency":gate_increment},"notes":experiment["notes"]}
