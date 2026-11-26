"""Read-only V2.0.2-A evidence and pretip freeze readiness; no model fit or acquisition."""
import hashlib,json,re
from collections import Counter
from datetime import timedelta
from pathlib import Path
from records import PROJECT,read,require,now,utc
from v201_injury_and_metadata import blob_sha

def sha(raw):return hashlib.sha256(raw).hexdigest()
def stamp(t):return utc(t)
def check_source_receipt(source,fixture,cutoff,allowed_scopes):
    require(source["game_id"]==fixture["game_id"],"source fixture mismatch")
    require(source["scope_id"] in allowed_scopes,"source scope not authorized")
    require(source["kind"] in ("schedule","injury","roster","role","prior_completed_game"),"source kind")
    require(str(source["source_url"]).startswith("https://"),"source URL")
    require(re.fullmatch(r"[0-9a-f]{64}",source["sha256"]) is not None,"source digest missing")
    require(stamp(source["retrieved_at_utc"])<=cutoff,"late source")
    if source.get("published_at_utc"):
        require(stamp(source["published_at_utc"])<=stamp(source["retrieved_at_utc"]),"publication after retrieval")
        require(source.get("publication_evidence"),"unsubstantiated publication claim")
    if source["kind"]=="prior_completed_game":
        require(stamp(source["final_at_utc"])<=stamp(source["admitted_at_utc"])<=cutoff,"prior result not admitted before cutoff")
        require(source.get("prior_game_id")!=fixture["game_id"],"target-game leakage")
    return True

def validate_manifest(manifest,receipt,actual_tip,allowed_scopes,raw):
    """Structural checker only; caller must verify source bytes and trusted remote receipt/actual tip evidence independently."""
    f=manifest["fixture"];gid=f["game_id"];require(re.fullmatch(r"002\d{7}",gid) is not None,"not regular season fixture")
    require(f["home_team"]!=f["away_team"],"teams")
    lead=manifest["lead_minutes"];require(lead in (120,30),"cutoff not registered")
    cutoff=stamp(manifest["cutoff_utc"]);scheduled=stamp(f["scheduled_tipoff_utc"])
    require(cutoff==scheduled-timedelta(minutes=lead),"cutoff does not match frozen schedule")
    require(stamp(f["schedule_observed_at_utc"])<=cutoff,"schedule observed late")
    require(cutoff<=stamp(manifest["created_at_utc"])<=stamp(receipt["remote_readback_at_utc"])<stamp(actual_tip["actual_tipoff_utc"]),"freeze order fails")
    require(actual_tip["game_id"]==gid and actual_tip.get("source_url") and actual_tip.get("event_id"),"unverified actual tip identity")
    require(receipt["manifest_sha256"]==sha(raw),"manifest digest mismatch")
    require(json.loads(raw)==manifest,"manifest content mismatch")
    require(receipt.get("remote_commit_sha") and re.fullmatch(r"[0-9a-f]{40}",receipt["remote_commit_sha"]),"remote commit missing")
    sources=manifest["sources"];require(sources,"no sources")
    for s in sources:check_source_receipt(s,f,cutoff,allowed_scopes)
    require({"schedule","injury","roster"}<=set(s["kind"] for s in sources),"required source kinds missing")
    require(manifest["status_semantics"]=="unknown_not_available","missing status treated as available")
    return {"structural_pass":True,"independent_source_bytes_verified":False,"independent_remote_receipt_verified":False,"independent_actual_tip_verified":False,"eligible_for_scoring":False}

def archive(root):
    forecasts=list((root/"warehouse/quant_forecasts").glob("*/*.json"))
    result=[]
    for p in sorted(forecasts):
        z={"game_id":p.parent.name,"path":str(p.relative_to(root)),"status":"unconfirmed"}
        try:
            f=read(p);require(f["game_id"]==p.parent.name and sha(p.read_bytes())==p.stem,"forecast identity/digest")
            c=stamp(f["data_cutoff_utc"]);t=stamp(f["scheduled_tipoff_utc"]);created=stamp(f["created_at_utc"])
            z.update(cutoff_before_scheduled_tip=c<t,created_after_cutoff=created>=c,lead_minutes=(t-c).total_seconds()/60)
            pkt=f.get("packet") or {};pp=root/pkt["path"]
            require(pp.is_file() and pp.is_relative_to(root) and sha(pp.read_bytes())==pkt["sha256"],"packet hash unavailable")
            data=read(pp);require(data["game_id"]==f["game_id"],"packet fixture")
            ss=data.get("sources") or {}
            z["packet_source_count"]=len(ss)
            z["source_timestamp_before_cutoff"]=bool(ss) and all(stamp(s["retrieved_at_utc"])<=c for s in ss.values())
            z["source_rights_statuses"]=sorted({s.get("rights_status","unknown") for s in ss.values()})
            z["strict_current_training_scope_verified"]=False
            rp=root/"warehouse/quant_receipts"/p.parent.name/p.name
            if rp.is_file():
                rec=read(rp);require(rec["forecast_sha256"]==p.stem and rec["source_path"]==z["path"],"remote receipt mismatch")
                rb=stamp(rec["remote_readback_at_utc"])
                z["receipt_pre_scheduled_tip"]=created<=rb<t
                z["receipt_present_hash_match"]=True
                z["status"]="recorded_pre_scheduled_tip" if z["receipt_pre_scheduled_tip"] else "late_or_invalid_receipt"
            z["registered_T30_or_T120"]=abs(z["lead_minutes"]-30)<1e-6 or abs(z["lead_minutes"]-120)<1e-6
            z["v1924_forecast"]=False
            z["actual_tip_independently_verified_for_this_receipt"]=False
            z["strict_eligible"]=False
        except Exception as e:z["status"]="unresolved";z["reason"]=str(e)[:180]
        result.append(z)
    return result

def run(root=PROJECT):
    cfg=read(root/"config/v202a_screening.json")
    require(all(blob_sha(root/p)==v for p,v in cfg["pins"].items()),"evidence pin changed")
    require(not cfg["training_active"] and not cfg["production_active"] and not cfg["market_linkage"] and cfg["raw_rows_persisted"]==0,"isolation")
    foundation=read(root/"config/v20_research_foundation.json")
    pins=foundation["baseline"]["git_blob_pins"]
    require(all(blob_sha(root/p)==v for p,v in pins.items()),"frozen model changed")
    final=read(root/"reports/quantitative/v201_final_admission.json")
    require(final["status"]=="bounded_diagnostic_stage_closed_partial_grades" and not final["new_feature_training_authorized"],"final scope")
    q=read(root/"reports/quantitative/game_mart.json")["counts"]
    w=read(root/"reports/warehouse/longitudinal.json")["metrics"]
    f=read(root/"reports/warehouse/free_source_engine.json")["summary"]
    items=archive(root)
    return {"version":"2.0.2-A","status":"information_screen_and_archive_preflight_complete","checked_at_utc":now(),"baseline_pins_verified":len(pins),"baseline":foundation["baseline"],"blocks":cfg["blocks"],"new_blocks_training_eligible":0,"final_grades":final["grades"],"current_mart":q,"current_verified_lineup_games":w["verified_games_with_lineups"],"free_source_scope":f,"legacy_archive":{"count":len(items),"statuses":dict(Counter(x["status"] for x in items)),"receipt_hash_match":sum(x.get("receipt_present_hash_match",False) for x in items),"all_packet_source_times_pre_cutoff":sum(x.get("source_timestamp_before_cutoff",False) for x in items),"registered_cutoffs":sum(x.get("registered_T30_or_T120",False) for x in items),"strict_eligible":0,"items":items},"capture_validator_implemented":True,"capture_activated":False,"new_source_payload_accessed":False,"v1924_current_inference_ready":False,"prospective_activation":False,"training_active":False,"production_active":False,"raw_rows_persisted":0}
if __name__=="__main__":
    out=PROJECT/"reports/quantitative/v202a_screening.json"
    require(not out.exists(),"immutable receipt exists")
    try:r=run()
    except Exception as e:r={"version":"2.0.2-A","status":"blocked","reason":str(e)[:200],"training_active":False,"production_active":False}
    out.write_text(json.dumps(r,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
