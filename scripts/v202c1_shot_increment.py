"""V2.0.2-C: one spatial feature block, frozen baseline replay, retrospective only."""
import io,json,math,hashlib,re
from collections import Counter,defaultdict
from datetime import date
from statistics import fmean
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from records import PROJECT,read,require,now
from v201_injury_and_metadata import blob_sha
from player_availability_v1921_retry2 import get
from historical_training import team
from system_screen_v193 import PARENT,summarize,paired
from dynamic_ppp_v188 import fit
import sdv_system_audit_v193 as runner
import player_score_replay_v193 as replay
Z=5
def zone(r):
    v=r["shot_value"];d=r["shot_distance"];x=r["x_legacy"];y=r["y_legacy"]
    if v==2 and d is not None and d>=0:
        if d==0 and (x is None or y is None or x==y==0):
            # Missing coordinates remain unknown; exact 0,0 with a named at-rim shot and zero distance is supported.
            if x==y==0 and re.search(r"\b(?:dunk|layup)\b",str(r.get("sub_type") or ""),re.I):return 0
            return None
        return 0 if d<4 else 1 if d<14 else 2
    if v==3 and x is not None and y is not None and (x!=0 or y!=0):
        return 3 if abs(x)>=220 and -60<=y<=90 else 4
    return None
def spatial(games,cfg):
    import pyarrow.parquet as pq
    idx={g["id"]:g for g in games};require(len(idx)==6150,"changed fixed history")
    out={};by=defaultdict(lambda:np.zeros((Z+1,2),dtype=int));tot=defaultdict(Counter);errors=Counter();receipts=[]
    for a in cfg["assets"]:
        require(a["url"]=="https://github.com/sportsdataverse/sportsdataverse-data/releases/download/nba_stats_shots/"+a["name"],"source URL")
        raw=get(a["url"],a["bytes"],sha=a["digest"].split(":")[1])
        f=pq.ParquetFile(io.BytesIO(raw));require(f.metadata.num_rows<=600000,"row cap")
        require(set(cfg["columns"])<=set(f.schema_arrow.names),"shot schema")
        year=int(a["name"][-12:-8])
        cnt=Counter()
        for batch in f.iter_batches(columns=cfg["columns"],batch_size=20000):
            for r in batch.to_pylist():
                gid=str(r["game_id"])
                if gid not in idx:continue
                g=idx[gid]
                if r["shot_value"] not in (2,3):continue
                cnt["attempt_candidates"]+=1
                require(int(r["season"])==g["season"]+1 and int(r["season"])==year,"shot season")
                t=team(r["team_tricode"])
                if t not in (g["home"],g["away"]):errors["unmapped_team"]+=1;continue
                if r["shot_result"] not in ("Made","Missed"):errors["unknown_shot_result"]+=1;continue
                v=int(r["shot_value"]);made=int(r["shot_result"]=="Made");k=(gid,t)
                tot[k].update({"fga":1,"fgm":made,"fg3a":int(v==3),"fg3m":int(v==3)*made})
                z=zone(r);cnt["unknown_zone"]+=int(z is None)
                if z==0 and r["shot_distance"]==0 and r["x_legacy"]==r["y_legacy"]==0:cnt["zero_coordinate_explicit_at_rim"]+=1
                if z is None:cnt["unknown_"+str(v)+"pt"]+=1
                by[k][Z if z is None else z]+=(1,made)
        receipts.append({"name":a["name"],"sha256":a["digest"].split(":")[1],"source_rows":f.metadata.num_rows,"counts":dict(cnt)})
    valid=set();mismatch=Counter();bad=Counter()
    for gid,g in idx.items():
        good=True
        for side in ("home","away"):
            k=(gid,g[side]);b=g[side+"_box"];q=tot[k]
            for c in ("fga","fgm","fg3a","fg3m"):
                if q[c]!=b[c]:mismatch[c]+=1;good=False
            if not q["fga"] or by[k][Z,0]/max(q["fga"],1)>cfg["quality"]["max_unknown_shot_fraction"]:bad["unknown_zone_team_games"]+=1;good=False
        if good:valid.add(gid)
    qc={"fixtures":len(idx),"eligible_games":len(valid),"game_coverage":len(valid)/len(idx),"team_field_mismatch":dict(mismatch),"exclusions":dict(bad),"event_errors":dict(errors),"assets":receipts}
    if qc["game_coverage"]<cfg["quality"]["min_game_coverage"]:return {},qc
    hist=defaultdict(list);days=defaultdict(list)
    for g in games:days[g["day"]].append(g)
    def profile(seq):
        # fixed prior shrinkage: league-like, not fitted on future.
        z=sum(seq,np.zeros((Z+1,2),float));a=z[:Z,0];m=z[:Z,1]
        freq=(a+10)/(a.sum()+10*Z)
        rate=(m+20*np.array([.62,.43,.40,.37,.35]))/(a+20)
        value=np.array([2,2,2,3,3])
        v=rate*value
        return freq,v
    for d,gs in sorted(days.items()):
        for g in gs:
            h,a=g["home"],g["away"];ks=[(g["season"],t) for t in (h,a)]
            if any(len(hist[k])<10 or any(z is None for z in hist[k][-10:]) for k in ks):continue
            h0,a0=([profile([z[i] for z in hist[k][-10:]]) for i in (0,1)] for k in ks)
            def matchup(off,de):
                f,v=off;w,u=de
                # center against team-wide expected shot value to isolate spatial composition.
                return np.r_[f[:-1],v-v@f,w[:-1],u-u@w,float(f@(u-u@w)),float(w@(v-v@f))]
            u=matchup(h0[0],a0[1]);v=matchup(a0[0],h0[1])
            out[g["id"]]={"total":(u+v)/2,"margin":(u-v)/2}
        for g in gs:
            h,a=g["home"],g["away"];gid=g["id"];y=g["season"]
            hist[y,h].append((by[gid,h],by[gid,a]) if gid in valid else None)
            hist[y,a].append((by[gid,a],by[gid,h]) if gid in valid else None)
    return out,qc
def experiment(common,features,start,cfg,qc):
    eligible=[r for r in common if r["id"] in features]
    val0=[r for r in common if r["season"]==2024 and r["day"]>=start];test0=[r for r in common if r["season"]==2025]
    val=[r for r in eligible if r["season"]==2024 and r["day"]>=start];test=[r for r in eligible if r["season"]==2025]
    coverage={"validation":len(val)/len(val0),"historical_test":len(test)/len(test0)}
    ret={"status":"spatial_coverage_blocked","shot_quality":qc,"coverage":coverage,"training":False}
    if min(coverage.values())<cfg["quality"]["min_common_target_coverage"]:return ret
    days=defaultdict(list)
    for r in eligible:days[r["day"]].append(r)
    history=[];results=[];fit_count=0;co=None;week=None
    for d,rs in sorted(days.items()):
        dt=date.fromisoformat(d);n=dt.toordinal();w=tuple(dt.isocalendar()[:2])
        tr=[r for r in history if 0<n-date.fromisoformat(r["day"]).toordinal()<=180]
        if w!=week and len(tr)>=100:
            co={}
            for k in ("total","margin"):
                X=np.array([features[r["id"]][k] for r in tr]);y=np.array([r["actual"][k]-r["pred"][PARENT][k] for r in tr])
                mean=X.mean(axis=0);sd=np.maximum(X.std(axis=0),1e-8)
                co[k]=(mean,sd,fit((X-mean)/sd,y,np.ones(len(y)),20),float(y.mean()))
            fit_count+=1;week=w
        for r in rs:
            if co is None:continue
            pred={PARENT:dict(r["pred"][PARENT]),"same_information_intercept":{},"spatial_increment":{}}
            for k,(m,s,b,z) in co.items():
                p=r["pred"][PARENT][k];x=(features[r["id"]][k]-m)/s
                pred["same_information_intercept"][k]=float(p+z)
                pred["spatial_increment"][k]=float(p+b[0]+x@b[1:])
            # Hold original pace fixed and explicitly derive implied PPP.
            for name in ("same_information_intercept","spatial_increment"):
                x=pred[name];p=pred[PARENT]["pace"];x["pace"]=p
                x["home_ppp"]=(x["total"]+x["margin"])/(2*p);x["away_ppp"]=(x["total"]-x["margin"])/(2*p)
            results.append({**r,"pred":pred})
        history.extend(rs)
    v=[r for r in results if r["season"]==2024 and r["day"]>=start];t=[r for r in results if r["season"]==2025]
    require(v and t,"no eligible fit")
    cov={"validation":len(v)/len(val0),"historical_test":len(t)/len(test0)}
    if min(cov.values())<cfg["quality"]["min_common_target_coverage"]:return {**ret,"coverage":cov,"reason":"fit coverage below fixed threshold"}
    from pace_diagnostics_v1871 import score
    def summary(rows,m):
        o=summarize(rows,m)
        for k in ("home_ppp","away_ppp"):o[k]=score([r["pred"][m][k] for r in rows],[r["actual"][k] for r in rows])
        return o
    models=(PARENT,"same_information_intercept","spatial_increment")
    vm={m:summary(v,m) for m in models};tm={m:summary(t,m) for m in models}
    def improvement(metrics,control):
        return fmean(1-metrics["spatial_increment"][k]["mae"]/metrics[control][k]["mae"] for k in ("total","margin"))
    gate=min(improvement(vm,PARENT),improvement(vm,"same_information_intercept"))>=.02
    return {"status":"historical_spatial_increment_diagnostic_complete","training":True,"shot_quality":qc,"coverage":cov,"validation_n":len(v),"historical_test_n":len(t),"weekly_fit_count":fit_count,"validation_metrics":vm,"historical_test_metrics":tm,"validation_joint_relative_improvement_vs_frozen":improvement(vm,PARENT),"validation_joint_relative_improvement_vs_intercept":improvement(vm,"same_information_intercept"),"historical_test_joint_relative_improvement_vs_frozen":improvement(tm,PARENT),"paired_test_vs_frozen":paired(t,"spatial_increment",PARENT),"paired_test_vs_intercept":paired(t,"spatial_increment","same_information_intercept"),"priority_gate":gate,"independent_test":False,"true_pregame_admission":False,"notes":"Prior-date reconstructed archival data; historical test previously examined; spatial proxy not defender tracking. No production promotion."}
def run():
    cfg=read(PROJECT/"config/v202c1_shot_scope.json")
    require(all(blob_sha(PROJECT/p)==h for p,h in cfg["pins"].items()),"scope pin changed")
    require(cfg["no_recurring"] and cfg["no_production"] and cfg["no_market"] and cfg["raw_rows_persisted"]==0,"isolation")
    require(len(cfg["assets"])==5 and sum(a["bytes"] for a in cfg["assets"])==cfg["max_total_bytes"],"bounded asset scope")
    orig=replay.study
    def wrapped(games,root,parent,bg,receipt,audit_config,lognames):
        features,qc=spatial(games,cfg)
        if not features:return {"status":"shot_source_quality_gate_blocked","shot_quality":qc,"training":False}
        replay.screen=lambda common,pool,start,config:experiment(common,features,start,cfg,qc)
        return orig(games,root,parent,bg,receipt,audit_config,lognames)
    replay.study=wrapped
    with TemporaryDirectory() as tmp:
        runner.REPORT=str(Path(tmp)/"isolated.json")
        r=runner.run(PROJECT)
    return {"version":"2.0.2-C1","status":r.get("status"),"checked_at_utc":now(),"experiment":r.get("player_audit",{}).get("training"),"parent_replay_status":r.get("player_audit",{}).get("status"),"baseline_source_unchanged":True,"production_active":False,"raw_rows_persisted":0,"market_linkage":False}
if __name__=="__main__":
    p=PROJECT/"reports/quantitative/v202c1_shot_increment.json";require(not p.exists(),"immutable receipt exists")
    try:r=run()
    except Exception as e:r={"version":"2.0.2-C1","status":"blocked","reason":str(e)[:250],"production_active":False,"raw_rows_persisted":0}
    p.write_text(json.dumps(r,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
