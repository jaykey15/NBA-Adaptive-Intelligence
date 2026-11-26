"""Read-only V2.0 foundation preflight; never creates a prospective forecast."""
import hashlib,json
from pathlib import Path
from records import read,require,PROJECT

def blob_sha(raw):
    return hashlib.sha1(("blob "+str(len(raw))+"\0").encode()+raw).hexdigest()

def audit(root=PROJECT):
    cfg=read(root/"config/v20_research_foundation.json")
    require(cfg["version"]=="2.0-research-foundation" and not any(cfg[k] for k in ("production_active","recurring_refresh","market_linkage")),"Research scope")
    pins=cfg["baseline"]["git_blob_pins"]
    require(all(blob_sha((root/p).read_bytes())==h for p,h in pins.items()),"Pinned historical baseline changed")
    old=read(root/"reports/quantitative/system_audit_v193.json")["player_audit"]["training"]
    require(old["selected"]=="frozen_v1924" and not old["priority_gate"] and old["parent_reproduced"],"Research decision receipt mismatch")
    a=old["historical_test_metrics"]["frozen_v1924"]
    for k in ("total","margin"):
        require(a[k]["mae"]==cfg["baseline"][k+"_mae"],"Baseline metric changed")
    assets=cfg["new_information"]["primary"]["assets"]
    require(len(assets)==18 and len({(a["season_end"],a["table"]) for a in assets})==18 and {a["season_end"] for a in assets}==set(range(2022,2028)),"Metadata inventory")
    require(all(a["scope"]=="metadata_only" and a["publisher_digest"].startswith("sha256:") and len(a["publisher_digest"])==71 and a["bytes"]>0 for a in assets),"Metadata gate")
    q=read(root/"reports/quantitative/latest.json")
    mart=read(root/"reports/quantitative/game_mart.json")
    w=read(root/"reports/warehouse/longitudinal.json")["metrics"]
    state=read(root/"SYSTEM_STATE.json")
    free=read(root/"reports/warehouse/free_source_engine.json")["summary"]
    # Existing simple quantitative archives are not V1.9.2.4 forecasts.
    archived=list((root/"warehouse/quant_forecasts").glob("*/*.json"))
    confirmed=0;invalid=0
    for path in archived:
        rp=root/"warehouse/quant_receipts"/path.parent.name/path.name
        if rp.exists():
            d=read(rp)
            if hashlib.sha256(path.read_bytes()).hexdigest()==path.stem==d.get("forecast_sha256"):confirmed+=1
            else:invalid+=1
    return {"status":"foundation_preflight_complete_prospective_blocked",
        "baseline_pins_verified":len(pins),"source_metadata_files":len(assets),
        "source_metadata_bytes":sum(a["bytes"] for a in assets),"new_payload_accessed":False,
        "official_mart":mart["counts"],"warehouse_lineup_verified_games":w["verified_games_with_lineups"],
        "ordinary_quant_archive":{"archived":len(archived),"hash_confirmed":confirmed,"invalid_receipts":invalid,
        "scored_games_reported":q.get("prospective",{}).get("counts",{}).get("scored_games",0),"note":"Hash confirmed is not independently scored; distinct from V1924."},
        "free_source_status":free,"system_validation_status":state["validation_status"],
        "v1924_inference_ready":False,"new_info_admitted":False,"prospective_activation":False,
        "blockers":cfg["prospective"]["blockers"],"no_production_change":True}
if __name__=="__main__":
    print(json.dumps(audit(),ensure_ascii=False,indent=2))
