"""Read actual public candidate files once and test PACKET/BRIEF contracts in a temporary root."""
import tempfile,json
from pathlib import Path
from datetime import timedelta
from records import PROJECT,read,encode,now,require,utc
from dual_source_supply import assemble
from warehouse import prepare_packet,packet_file,pair_games
from warehouse_features import schedule_features
from research_brief import build_index,full_packet_status,ptr,make_brief,MODULES
from quantitative import efficiency

def run():
    config=read(PROJECT/"config/dual_source_supply.json")
    data,profiles,manifest,quality,at,cutoff=assemble(PROJECT,config,"audit")
    pairs=pair_games(data["team_log"],cutoff)
    fixtures={}
    for f in sorted((PROJECT/"schedules").glob("????-??-??.json")):
        b=read(f)
        if b.get("coverage_stale"):continue
        for g in b["games"].values():
            if g.get("disposition") or g.get("status_code") in (2,3) or not utc(at)<utc(g["scheduled_tipoff_utc"])<=utc(at)+timedelta(days=3):continue
            fixtures[g["game_id"]]=g
    require(fixtures,"No actual future fixture for integration test")
    checks=[]
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp);(root/"warehouse").mkdir()
        packets={}
        for g in fixtures.values():
            pkt=prepare_packet(g,profiles,manifest,at,{},cutoff_day=cutoff)
            pkt["coverage_status"]="candidate_validation_only_not_production";pkt["candidate_validation_only"]=True;pkt["dual_source_quality"]=quality
            pkt["fixture_context"]={t:{"log_based":schedule_features(pairs,t,utc(g["scheduled_tipoff_utc"]).date().isoformat())} for t in (g["home_team"],g["away_team"])}
            packets[g["game_id"]]=packet_file(root,pkt)
        (root/"warehouse/index.json").write_bytes(encode({"generated_at_utc":at,"packets":packets}))
        idx=build_index(root,at)
        for gid,item in idx["games"].items():
            pkt=read(root/packets[gid]["path"]);brief=read(root/item["path"])
            require(brief==make_brief(pkt,packets[gid]["sha256"]),"Brief mismatch")
            for module,values in brief["required_anchors"].items():
                for k,v in values.items():require(ptr(pkt,k)==v,"Anchor mismatch")
            for side in ("home","away"):
                require(any(x.startswith("/"+side+"/derived_season_advanced/") for x in brief["required_anchors"]["strength"]),"Derived strength missing")
            require(full_packet_status(pkt,at)=="blocked_candidate_packet","Candidate packet unexpectedly eligible")
            q,status=efficiency(root,packets[gid],fixtures[gid],at,{})
            require(q is None and status=="candidate_packet_not_admitted","Candidate entered quantitative forecast")
            checks.append({"id":gid,"modules_populated":item["populated_modules"],"module_count":len(MODULES),"brief_anchor_count":sum(len(v) for v in brief["required_anchors"].values()),"packet_gate":item["full_packet_status"],"quantitative_gate":status,"source_keys":sorted(pkt["sources"])})
    return {"checked_at_utc":at,"core_rows":quality["conversion"]["core_rows"],"recent_schedule":quality["recent_schedule"],"team_issues":quality["team_issues"],"blockers":quality["blockers"],"fixtures_checked":len(checks),"checks":checks,"production_imports":0,"prediction_count":0}
if __name__=="__main__":print("DUAL_SUPPLY_RESULT "+json.dumps(run(),separators=(",",":"),allow_nan=False))
