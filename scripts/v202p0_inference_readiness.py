"""Bounded current-season readiness and frozen final-scorer arithmetic parity. No new model search."""
import io,math,json
from collections import Counter,defaultdict
from tempfile import TemporaryDirectory
from pathlib import Path
from records import PROJECT,read,require,now,utc
from v201_injury_and_metadata import blob_sha
from player_availability_v1921_retry2 import get
from historical_training import team
from sdv_advanced_audit_v1868 import parse_rows
from player_admission_v1901 import parse
from player_quality_v190 import reconcile
from sdv_venue_archive_v187 import game_rows,day_of
from pace_efficiency import target
from providers import instant

SCALES={"total":10,"margin":10,"pace":5,"mean_ppp":.1,"gap_ppp":.1}
def infer(base,x,co,mode):
    """Only prediction inputs and fitted coefficients, no target outcome."""
    require(mode in ("direct","struct"),"unsupported selected mode")
    z={}
    for k in SCALES:
        a=list(map(float,x[k]));b=list(map(float,co[k]))
        require(len(a)==16 and len(b)==17 and all(math.isfinite(v) for v in a+b),"score dimensions or nonfinite input")
        z[k]=SCALES[k]*(b[0]+math.fsum(u*v for u,v in zip(a,b[1:])))
    p=float(base["pace"])
    if mode=="direct":
        total=base["total"]+z["total"];margin=base["margin"]+z["margin"]
        h,a=(total+margin)/(2*p),(total-margin)/(2*p)
    else:
        p+=z["pace"];h=base["home_ppp"]+z["mean_ppp"]+z["gap_ppp"];a=base["away_ppp"]+z["mean_ppp"]-z["gap_ppp"]
    require(p>0 and h>0 and a>0 and all(math.isfinite(v) for v in (p,h,a)),"invalid scores")
    return {"pace":p,"home_ppp":h,"away_ppp":a,"total":p*(h+a),"margin":p*(h-a)}

def input_snapshot(cfg):
    import pyarrow.parquet as pq
    assets={a["kind"]:a for a in cfg["assets"]};receipts={}
    def load(k,columns):
        a=assets[k];raw=get(a["url"],a["bytes"],sha=a["sha256"])
        f=pq.ParquetFile(io.BytesIO(raw))
        require(0<f.metadata.num_rows<50000 and set(columns)<=set(f.schema_arrow.names),"snapshot schema or row cap")
        receipts[k]={"sha256":a["sha256"],"bytes":len(raw),"source_rows":f.metadata.num_rows,"retrieved_at_utc":now()}
        return f.read(columns=columns).to_pylist()
    sc=cfg["schedule"];raw=get(sc["url"],sc["bytes"],blob=sc["blob"])
    sched={}
    for g in game_rows(json.loads(raw)):
        gid=str(g["gameId"]).zfill(10)
        if not gid.startswith("00226"):continue
        require(gid not in sched,"duplicate fixture")
        sched[gid]=g
    asof=utc(cfg["snapshot_asof_utc"]);day=cfg["target_day_et"]
    actual_final={gid for gid,g in sched.items() if g["gameStatus"] in (3,"3") and day_of(g["gameDateEst"])<day and instant(g["gameDateTimeUTC"])<asof}
    team_cfg=read(PROJECT/"config/sdv_advanced_scope_v1868.json")
    g,_=parse_rows(load("team",team_cfg["allowed_columns"]),2026)
    idx={z["id"]:z for z in g};missing=actual_final-set(idx);extra=set(idx)-actual_final
    conflicts=[];estimator=Counter();valid=set()
    for gid,z in idx.items():
        ref=sched.get(gid)
        if not ref or gid not in actual_final:continue
        h,a=(team(ref[k+"Team"]["teamTricode"]) for k in ("home","away"))
        if (h,a,z["day"])!=(z["home"],z["away"],day_of(ref["gameDateEst"])):conflicts.append(gid);continue
        if type(ref.get("isNeutral")) not in (int,bool):conflicts.append(gid);continue
        z["venue_type"]="neutral" if ref["isNeutral"] else "home_court"
        try:target(z);valid.add(gid)
        except Exception as e:estimator[str(e)[:100]]+=1
    p_cfg=read(PROJECT/"config/player_scope_v190.json");identity=read(PROJECT/"config/player_admission_v1901.json")["additional_identity_columns"]
    data={};groups={};quality={}
    for k in ("player_game_logs","player_boxscores"):
        rows=load(k,p_cfg["columns"][k]+identity[k])
        data[k],groups[k],quality[k],names,changed=parse(rows,k,2026,idx)
        quality[k]["normalized_minute_notation"]=changed
    rec=reconcile(idx,groups["player_game_logs"],groups["player_boxscores"])
    team_counts=Counter(t for gid in valid for t in (idx[gid]["home"],idx[gid]["away"]))
    fixture=sched.get(cfg["snapshot_target"]);fixture_ok=bool(fixture and set(team(fixture[x+"Team"]["teamTricode"]) for x in ("home","away"))==set(cfg["target_teams"]) and day_of(fixture["gameDateEst"])==day)
    return {"status":"snapshot_compared_not_admitted","assets":receipts,"schedule_sha1":sc["blob"],"schedule_final_asof_count":len(actual_final),"team_games_snapshot":len(idx),"missing_final_game_ids":sorted(missing),"extra_game_ids":sorted(extra),"identity_conflicts":conflicts,"valid_estimator_games":len(valid),"estimator_errors":dict(estimator),"player_parse":quality,"player_reconciliation":rec,"target_fixture_matches_snapshot":fixture_ok,"target_prior_valid_games":{t:team_counts[t] for t in cfg["target_teams"]},"snapshot_consistency_gate":not(missing or extra or conflicts or estimator or rec["mismatches"] or any(q["errors"] for q in quality.values())) and fixture_ok,"actual_prior_acquisition_timestamps_verified":False,"venue_independent_validation":False,"current_training_scope_approved":False,"current_inference_eligible":False,"reason":"Static current-season snapshot only; final availability history, exact prior-data admission time and target game-time roster/cutoff not established."}

def parity():
    import sdv_system_audit_v193 as runner
    import player_score_replay_v193 as replay
    from system_screen_v193 import PARENT,summarize
    counts=Counter();maxerr=0.
    original=replay.apply
    def wrapper(b,x,co,mode):
        nonlocal maxerr
        a=original(b,x,co,mode)
        if mode in ("direct","struct"):
            # Round trip serialized inputs as the actual online interface would.
            inp=json.loads(json.dumps({"base":{k:float(v) for k,v in b.items()},"x":{k:list(map(float,v)) for k,v in x.items()},"co":{k:list(map(float,v)) for k,v in co.items()}}))
            q=infer(inp["base"],inp["x"],inp["co"],mode)
            delta=max(abs(a[k]-q[k]) for k in a)
            require(delta<1e-8,"inference arithmetic parity")
            maxerr=max(maxerr,delta);counts[mode]+=1
        return a
    def screen(common,pool,start,cfg):
        test=[r for r in common if r["season"]==2025]
        require(len(test)==1040,"baseline cohort changed")
        return {"status":"frozen_score_component_parity_complete","historical_n":len(test),"T30":summarize(test,PARENT),"T120":summarize(test,"T120_struct_refit"),"inference_calls":dict(counts),"max_abs_error":maxerr,"new_model_trained":False,"current_season_end_to_end_inference":False}
    replay.apply=wrapper;replay.screen=screen
    with TemporaryDirectory() as tmp:
        runner.REPORT=str(Path(tmp)/"isolated.json")
        r=runner.run(PROJECT)
    return {"status":r.get("status"),"experiment":r.get("player_audit",{}).get("training"),"no_new_algorithm":True}

def run():
    cfg=read(PROJECT/"config/v202p0_inference_scope.json")
    require(all(blob_sha(PROJECT/p)==v for p,v in cfg["pins"].items()),"parent pin changed")
    foundation=read(PROJECT/"config/v20_research_foundation.json")["baseline"]
    require(all(blob_sha(PROJECT/p)==v for p,v in foundation["git_blob_pins"].items()),"frozen baseline changed")
    out={"version":"2.0.2-P0","status":"component_and_current_snapshot_preflight_complete","checked_at_utc":now(),"baseline_pins_verified":len(foundation["git_blob_pins"]),"current_end_to_end_ready":False,"raw_rows_persisted":0,"production_active":False,"training_active":False,"prospective_activation":False}
    for key,fn in (("current_snapshot",lambda:input_snapshot(cfg)),("score_component",parity)):
        try:out[key]=fn()
        except Exception as e:out[key]={"status":"blocked","reason":str(e)[:240]}
    return out
if __name__=="__main__":
    p=PROJECT/"reports/quantitative/v202p0_inference_readiness.json";require(not p.exists(),"immutable receipt")
    try:r=run()
    except Exception as e:r={"version":"2.0.2-P0","status":"blocked","reason":str(e)[:240],"production_active":False}
    p.write_text(json.dumps(r,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
