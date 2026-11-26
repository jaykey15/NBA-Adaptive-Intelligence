"""One-shot V1.8.7 admission and conditional model evaluation.
Uses exact pinned private study inputs only. Preserve all prior audit receipts.
No recurring statistics warehouse or live/market integration.
"""
import io, json, hashlib, urllib.request, re
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from records import PROJECT, read, require, now
from quantitative import save
from historical_quality import full_quality,canonical_digest,sample_plan
from historical_training import team
from sdv_advanced_audit_v1868 import parse_rows,fetch
from official_final_box_v1869 import get_pdf,dual
from pace_efficiency import target
from pace_efficiency_v187 import evaluate,EXCEPTIONS
from sdv_venue_archive_v187 import acquire,scope,pdf_crosscheck
from sdv_venue_labels_v187 import classify
from decoupled_score_v1893 import study
REPORT="reports/quantitative/decoupled_score_v1893.json"

def season_rows(data):
    if "leagueSchedule" in data:
        s=data["leagueSchedule"]
        return [g for d in s["gameDates"] for g in d["games"]]
    for s in data.get("resultSets",[]):
        if s.get("name")=="SeasonGames":
            return [dict(zip(s["headers"],row)) for row in s["rowSet"]]
    raise ValueError("Unrecognized NBA schedule response")

def correct_one(g,receipt,prior):
    # Use the already verified two official PDF copies and exact prior audit;
    # no repeat access or change to the official correction.
    c=prior["correction"]
    require(c["status"]=="official_final_box_overlay_verified_two_pdf_copies" and c["raw_asset_unchanged"],"Prior correction not verified")
    require(c["id"]==g["id"]==receipt["id"]=="0022200323" and c["field"]=="IND.tov","Correction identity changed")
    require(c["source_value"]==15 and c["official_final_box_value"]==16 and len(c["references"])==2 and c["references"][0]["sha256"]==receipt["pdf_sha256"],"Correction provenance changed")
    side="home" if g["home"]=="IND" else "away"
    require(g[side]=="IND" and g[side+"_box"]["tov"]==15,"Pinned original differs")
    g[side+"_box"]["tov"]=16
    return c

def run(root=PROJECT):
    import pyarrow.parquet as pq
    cfg=read(root/"config/sdv_advanced_scope_v1868.json")
    old=read(root/"config/no_key_historical.json")
    qc=read(root/"config/historical_quality_v1862.json")
    sample=read(root/"reports/quantitative/sdv_advanced_sample_v1868.json")
    audit=read(root/"reports/quantitative/sdv_advanced_audit_v1869_retry1.json")
    venue=read(root/"reports/quantitative/sdv_neutral_inventory_v1869.json")
    protocol=read(root/"config/pace_efficiency_v186.json")["protocol"]
    prior=read(root/"reports/quantitative/sdv_advanced_final_v187.json")
    arch=scope(root)
    accepted=read(root/"reports/quantitative/sdv_advanced_final_v187_reconciled_retry1.json")
    require(accepted["status"]=="historical_research_complete" and accepted["venue_gate_passed"] and accepted["admission"]["status"]=="accepted_for_isolated_v187_research_only","Completed V1.8.7 receipt required")
    require(protocol==accepted["admission"]["protocol"],"Protocol changed")
    require(prior["audit_sha256"]==canonical_digest(audit) and prior["raw_digest"]==sample["canonical_candidate_sha256"] and prior["sample_sha256"]==canonical_digest(sample),"Previous receipt digest mismatch")
    require(cfg["decision"]=="approved_bounded_raw_asset_research" and cfg["input_assets"]==old["team_assets"],"Raw scope not authorized")
    require(all(cfg["limits"][k] is False for k in ("production_active","market_linkage","recurring_refresh","wagering_use")),"Isolation required")
    require(canonical_digest(sample)==audit["sample_sha256"],"Frozen sample mismatch")
    require(audit["reference_counts"]=={"dual_extraction_match":59,"mismatch":1} and audit["dual_extraction_fields_checked"]==1320 and audit["dual_extraction_fields_matched"]==1319,"Unexpected reconciliation state")
    require({r["id"] for r in audit["reference_receipts"]}=={r["id"] for r in sample["sample"]},"Reference IDs changed")
    require({r["id"] for r in audit["anomalies"]}==EXCEPTIONS and all(r["fields_matched"]==22 and r["gap_above_12_in_official_reference"] and r["source_possession_gap"]==r["official_possession_gap"] for r in audit["anomalies"]),"Estimator exception evidence insufficient")
    out={"version":"1.8.9.3","checked_at_utc":now(),"scope_id":cfg["scope_id"],"production_active":False,"raw_rows_persisted":0,
         "sample_sha256":canonical_digest(sample),"audit_sha256":canonical_digest(audit),"original_fields_matched":1319,
         "original_matches":59,"advanced_training_games":0,"training":{"status":"blocked"}}
    games=[]
    for a in cfg["input_assets"]:
        raw=fetch(a["url"],a["bytes"])
        require(len(raw)==a["bytes"] and hashlib.sha256(raw).hexdigest()==a["sha256"],"Pinned source changed")
        pf=pq.ParquetFile(io.BytesIO(raw));require(0<pf.metadata.num_rows<=3000,"Row cap")
        g,_=parse_rows(pf.read(columns=cfg["allowed_columns"]).to_pylist(),a["season"]);games.extend(g)
    require(canonical_digest(games)==sample["canonical_candidate_sha256"],"Candidate digest changed")
    require(sample_plan(games,qc["advanced"],qc["seed"])==[{k:x[k] for k in ("id","stratum")} for x in sample["sample"]],"Sample changed")
    out["raw_games"]=len(games);out["raw_digest"]=canonical_digest(games)
    idx={g["id"]:g for g in games};bad=next(r for r in audit["reference_receipts"] if r["status"]=="mismatch")
    require(bad["id"]=="0022200323" and bad["mismatched_fields"]==["IND.tov"],"Unexpected correction")
    try:out["correction"]=correct_one(idx[bad["id"]],bad,prior)
    except Exception as e:out["correction"]={"status":"blocked","reason":str(e)[:300]}
    out["post_overlay_quality"]=full_quality(games,qc["advanced"])
    observed=[]
    for g in games:
        try:target(g)
        except ValueError as e:observed.append((g["id"],str(e)))
    out["estimator_exceptions"]=[{"id":k,"reason":v} for k,v in observed]
    exception_ok=set(observed)=={(k,"Unreconciled possession estimates") for k in EXCEPTIONS}
    out["statistical_gate"]={"corrected_sample_matches":60 if out["correction"]["status"]=="official_final_box_overlay_verified_two_pdf_copies" else 59,
                            "exception_evidence_ok":exception_ok,
                            "arithmetic_pass_except_two":out["post_overlay_quality"]["errors"]=={"Unreconciled possession estimates":2} and out["post_overlay_quality"]["valid_games"]==6148}
    # Independent official fixture and venue audit; no default assumption for other games.
    with ThreadPoolExecutor(max_workers=2) as pool:
        checks=list(pool.map(lambda y:acquire(y,[g for g in games if g["season"]==y],root),qc["advanced"]["expected_seasons"]))
    out["venue_checks"]=[r for _,r in checks]
    prev=read(root/"reports/quantitative/sdv_advanced_final_v187_archive.json")
    require(prev["venue_verified_games"]==6150 and prev["venue_pdf_crosscheck"]["matched"]==77 and prev["venue_pdf_crosscheck"]["n"]==77,"Previous archive audit missing")
    require(all(r.get("sha256")==q.get("sha256") and r["season"]==q["season"] for r,q in zip(out["venue_checks"],prev["venue_checks"])),"Schedule archive SHA-256 changed")
    allv={k:v for data,_ in checks for k,v in data.items()}
    out["venue_verified_games"]=sum(r["matched"] for _,r in checks)
    out["venue_archive_scope"]=arch["scope_id"]
    out["venue_archive_commit"]=arch["commit"]
    out["venue_pdf_crosscheck"]=pdf_crosscheck(audit,allv)
    out["venue_archive_attribution"]=arch["attribution"]
    expected_neutral={x["id"] for x in venue["records"]}
    out["venue_label_reconciliation"]=classify(allv,venue,audit)
    actual_neutral={k for k,v in allv.items() if v["neutral"]}
    out["venue_known_neutral_missing"]=sorted(expected_neutral-actual_neutral)
    out["venue_additional_neutral"]=sorted(actual_neutral-expected_neutral)
    out["venue_gate_passed"]=len(allv)==6150 and all(r["status"]=="matched" for _,r in checks) and expected_neutral<=actual_neutral and out["venue_pdf_crosscheck"]["matched"]==out["venue_pdf_crosscheck"]["n"] and not out["venue_additional_neutral"] and out["venue_label_reconciliation"]["passed"]
    out["status"]="final_admission_blocked"
    if not (out["statistical_gate"]["corrected_sample_matches"]==60 and exception_ok and out["statistical_gate"]["arithmetic_pass_except_two"] and out["venue_gate_passed"]):
        save(root/REPORT,out);print(json.dumps(out));return out
    # Recheck reference identity against official schedule, not guessed URL.
    for r in audit["reference_receipts"]:
        v=allv[r["id"]]
        require(r["official_order"]==[v["away"],v["home"]],"Official sample designated team mismatch")
    for g in games:
        v=allv[g["id"]]
        if g["home"]!=v["home"]:
            g["home"],g["away"]=g["away"],g["home"];g["home_box"],g["away_box"]=g["away_box"],g["home_box"]
        g["venue_type"]="neutral" if v["neutral"] else "home_court"
    # Narrow explicit exception policy: original full-quality result preserved; only
    # independently verified formula exceptions excluded from primary fit.
    out["admission"]={"status":"accepted_for_isolated_v187_research_only","canonical_corrected_games_sha256":canonical_digest(games),
                      "reference_receipt_digest":canonical_digest({"audit":out["audit_sha256"],"correction":out["correction"],"venue_checks":out["venue_checks"],"venue_label_reconciliation":out["venue_label_reconciliation"]}),
                      "raw_file_scope":cfg["scope_id"],"sample_matches_after_overlay":60,
                      "excluded_neutral":len(actual_neutral),"excluded_primary_estimator_exceptions":sorted(EXCEPTIONS),
                      "protocol":protocol,"policy":"Original 12 threshold unchanged; separate exception-aware experiment; no general registry expansion"}
    require(out["admission"]["canonical_corrected_games_sha256"]==accepted["admission"]["canonical_corrected_games_sha256"],"Accepted dataset digest changed")
    require(out["raw_digest"]==accepted["raw_digest"],"Raw dataset digest changed")
    out["parent_receipt_sha256"]=canonical_digest(accepted)
    diagnostics=read(root/"reports/quantitative/pace_diagnostics_v1871.json")
    require(diagnostics["status"]=="historical_diagnostic_complete" and diagnostics["admission"]["canonical_corrected_games_sha256"]==out["admission"]["canonical_corrected_games_sha256"],"V1.8.7.1 receipt missing or changed")
    dynamic=read(root/"reports/quantitative/dynamic_ppp_v188.json")
    require(dynamic["status"]=="historical_dynamic_ppp_complete" and dynamic["admission"]["canonical_corrected_games_sha256"]==out["admission"]["canonical_corrected_games_sha256"],"V1.8.8 receipt missing or changed")
    ff=read(root/"reports/quantitative/four_factors_v189_retry1.json")
    require(ff["status"]=="historical_four_factors_complete" and ff["admission"]["canonical_corrected_games_sha256"]==out["admission"]["canonical_corrected_games_sha256"],"V1.8.9 receipt missing or changed")
    ffconfig=read(root/"config/four_factors_v189.json")
    require(canonical_digest(ffconfig)==ff["experiment_sha256"],"Four factors configuration changed")
    load=read(root/"reports/quantitative/schedule_load_v1891.json")
    require(load["status"]=="historical_schedule_load_complete" and load["admission"]["canonical_corrected_games_sha256"]==out["admission"]["canonical_corrected_games_sha256"],"V1.8.9.1 receipt mismatch")
    out["schedule_parent_sha256"]=canonical_digest(load)
    elo=read(root/"reports/quantitative/elo_ppp_v1892.json")
    require(elo["status"]=="historical_elo_ppp_complete" and elo["admission"]["canonical_corrected_games_sha256"]==out["admission"]["canonical_corrected_games_sha256"],"V1.8.9.2 receipt mismatch")
    require(canonical_digest(read(root/"config/elo_ppp_v1892.json"))==elo["experiment_sha256"],"Elo configuration changed")
    out["elo_parent_sha256"]=canonical_digest(elo)
    experiment=read(root/"config/decoupled_score_v1893.json")
    out["four_factors_parent_sha256"]=canonical_digest(ff)
    out["dynamic_parent_sha256"]=canonical_digest(dynamic)
    out["experiment_sha256"]=canonical_digest(experiment)
    out["diagnostics_parent_sha256"]=canonical_digest(diagnostics)
    out["status"]="admitted_decoupled_score_pending"
    save(root/REPORT,out)
    try:out["training"]=study(games,protocol,read(root/"config/historical_training.json"),elo,experiment,ffconfig)
    except Exception as e:
        out["training"]={"status":"failed","error":type(e).__name__,"detail":str(e)[:300]}
        out["status"]="admitted_training_failed"
        save(root/REPORT,out);print(json.dumps(out));return out
    out["advanced_training_games"]=out["training"]["replay_games"]
    out["status"]="historical_decoupled_score_complete"
    save(root/REPORT,out);print(json.dumps(out));return out
if __name__=="__main__":run()
