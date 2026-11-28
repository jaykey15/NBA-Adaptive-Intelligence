"""Isolated dual-source qualification. Public metadata only until actual source-scope approval.
No source rows, production packets, forecasts or training are written.
"""
import argparse
from collections import Counter
from pathlib import Path
import hashlib, json, math
from records import PROJECT, read, require, now
from source_inventory import inventory
from warehouse import FIELDS, pair_games, aggregate, counts, team
from warehouse_features import shot_zones
from free_source_engine import normalize, summaries
from source_sample import approved_asset

CORE=("team_log","player_log","team_advanced","team_fourfactors","player_advanced","lineups","shots")

def blob(path):
    raw=path.read_bytes()
    return hashlib.sha1(("blob %d\0"%len(raw)).encode()+raw).hexdigest()

def fixed_reference(root,cfg):
    for p,sha in cfg["reference_pins"].items():
        require(blob(root/p)==sha,"Reference pin changed: "+p)
    cohort=read(root/"config/v201_data_admission.json")["reference_cohort"]["sample"]
    events=read(root/"reports/quantitative/v201_event_quality_r3.json")["games"]
    boxes=read(root/"reports/quantitative/sdv_advanced_audit_v1869_retry1.json")["reference_receipts"]
    ids={g["id"] for g in cohort}
    require(len(cohort)==len(ids)==len(events)==len(boxes)==60,"Fixed denominator")
    require(ids=={g["id"] for g in events}=={g["id"] for g in boxes},"Reference cohort mismatch")
    return {"fixed_games":60,"extra_overtime":sum(g["stratum"]=="extra_overtime" for g in cohort),
            "official_event_reference_verified":sum(g["reference"]["reference_status"]=="verified" for g in events),
            "official_box_receipt_status":dict(Counter(g["status"] for g in boxes)),
            "box_exception_game_ids":[g["id"] for g in boxes if g["status"]!="dual_extraction_match"],
            "new_candidate_games_compared":0,"note":"Existing official receipts are fixed references, not new candidate results."}

def normalize_team(row,abbreviations):
    tid=str(row["team_id"]);opp=str(row["opp_team_id"])
    require(tid in abbreviations and opp in abbreviations and tid!=opp,"Team key mismatch")
    require(type(row["home"]) is bool and type(row["win"]) is bool,"Unknown venue or win flag")
    return {"game_id":str(row["game_id"]).zfill(10),"team_id":tid,"team_abbreviation":team(abbreviations[tid]),
            "game_date":str(row["game_date"])[:10],"matchup":abbreviations[tid]+(" vs. " if row["home"] else " @ ")+abbreviations[opp],
            "wl":"W" if row["win"] else "L","min":row["min"],**counts(row,FIELDS)}

def derived_team_rows(rows,abbreviations,cutoff):
    paired=pair_games([normalize_team(r,abbreviations) for r in rows],cutoff)
    # Existing estimate retains the existing explicit definition. It is NOT the
    # publisher's official counted possession statistic.
    return {t:aggregate([r for r in paired if r["team"]==t]) for t in sorted({r["team"] for r in paired})}

def normalize_shot(row):
    require(row["is_field_goal"] is True,"Not a field attempt")
    require(row["team_id"] is not None and row["action_id"] is not None,"Unknown shot identity")
    require(row["shot_result"] in ("Made","Missed") and row["shot_value"] in (2,3),"Invalid shot")
    return {"game_id":str(row["game_id"]).zfill(10),"team_id":str(row["team_id"]),"game_event_id":row["action_id"],
            "shot_result":row["shot_result"],"shot_value":row["shot_value"],"shot_distance":row["shot_distance"],
            "x_legacy":row["x"],"y_legacy":row["y"]}

def check_rotations(rows):
    spec={"kind":"rotation","mapping":{"game":"game_id","team":"team_id","player":"player_id","start":"in_time","end":"out_time","verified":"matches_box_score"}}
    groups,errors=normalize(rows,spec,"NBA","2026-11-28")
    return summaries("rotation",groups,errors)

def audit(root=PROJECT):
    cfg=read(root/"config/dual_source_probe_20261128.json")
    require(not any(cfg["limits"].values()),"Probe scope changed")
    reference=fixed_reference(root,cfg)
    at=now()
    m=inventory(cfg,at)
    registry=read(root/"config/source_candidates.json")
    known={a["id"]:a for a in registry["assets"]}
    for item in m["assets"]:
        try:
            approved_asset(registry,known[item["id"]],at)
            item["existing_payload_scope"]="approved_asset_present_but_not_used_in_metadata_probe"
        except (ValueError,KeyError,TypeError):
            item["existing_payload_scope"]="blocked_unapproved_asset"
    return {"checked_at_utc":at,"mode":cfg["mode"],"reference":reference,"inventory":m,
            "core_required":list(CORE),"core_numeric_layers_passed":0,"candidate_payload_downloads":0,
            "production_imports":0,"decision":"blocked_pending_candidate_payload_scope_and_numeric_validation",
            "note":"HEAD and release metadata only. No numerical admission or actual seven-core supply claim."}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    result=audit()
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    print("DUAL_SOURCE_PROBE "+json.dumps(result,separators=(",",":")))
