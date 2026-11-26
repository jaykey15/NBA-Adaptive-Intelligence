"""Real fixed-fixture inference interface; no substitute prediction.
A future independently adjudicated, pre-cutoff admission record must pin a reviewed
in-memory loader and its exact evidence manifest. No raw rows persist. No receipt
currently exists: scheduled workflow publishes an explicit blocked attempt instead.
"""
import argparse,hashlib,importlib,json,math,re
from datetime import timedelta
from records import PROJECT,read,require,now,utc,encode
from providers import instant
from v201_injury_and_metadata import blob_sha
from historical_quality import canonical_digest
from v202p0_forward import forward,validate_prior
from player_participation_v1922 import STATES

def evidence_hash(path):
    p=PROJECT/path
    require(p.is_file(),"evidence missing: "+path)
    return hashlib.sha256(p.read_bytes()).hexdigest()

def validate_capture(c,lead,capture,receipt):
    f=c["fixture"];cut=utc(next(x["cutoff_utc"] for x in c["cutoffs"] if x["lead"]==lead));tip=utc(f["scheduled_tipoff_utc"])
    require(capture["fixture"]==f and capture["lead_minutes"]==lead and instant(capture["cutoff_utc"])==cut,"capture fixture or cutoff")
    require(capture.get("registered_cutoff_capture_complete") is True and capture.get("trajectory_capture_complete") is True,"incomplete observed trajectory")
    require(capture.get("acquisition_by_cutoff") is True,"late capture")
    require(instant(capture["started_at_utc"])<cut<=instant(capture["created_at_utc"])<=instant(receipt["remote_readback_at_utc"])<tip,"capture readback chronology")
    require(instant(capture["source_capture_finished_utc"])<=cut,"source capture late")
    require(receipt["registered_cutoff_capture_complete"] is True and receipt["readback_before_scheduled_tip"] is True,"capture readback incomplete")
    require(receipt["source_path"]==f"reports/quantitative/v202p0_T{lead}.json","capture path")
    require(evidence_hash(receipt["source_path"])==receipt["manifest_sha256"],"capture hash differs")
    for label in ("roster_MIA","roster_NYK","injury_index","injury_pdf","injury_pdf_previous"):
        x=capture["sources"][label];require(instant(x["retrieved_at_utc"])<=cut and re.fullmatch("[a-f0-9]{64}",x["sha256"]),"source late or unhashed")
    require(len(capture["sources"]["schedule"])==2 and all(instant(x["retrieved_at_utc"])<=cut and re.fullmatch("[a-f0-9]{64}",x["sha256"]) for x in capture["sources"]["schedule"]),"schedule evidence incomplete")
    vs=capture["trajectory_versions"]
    require(len(vs)==2 and cut-timedelta(hours=24)<=instant(vs[1]["printed_report_time_et"])<instant(vs[0]["printed_report_time_et"])<=cut,"two-version clock order")
    require(all(instant(q["printed_report_time_et"])<=instant(q["retrieved_at_utc"])<=cut and q["both_teams_present"] and not any(q[k] for k in ("unknown_cells","unlinked_names","not_submitted")) for q in vs),"invalid observed version")
    return cut,tip

def infer_admitted(c,lead,capture,receipt,a,bundle):
    cut,tip=validate_capture(c,lead,capture,receipt)
    require(cut<=utc(now())<tip,"not actual pretip inference window")
    require(a["target_game_id"]==c["fixture"]["game_id"] and a["approval_scope"]=="bounded_one_fixture_exact_v1924" and a["model"]=="V1.9.2.4","admission scope")
    require(instant(a["admitted_at_utc"])<=cut,"prior bundle admission late")
    require(a["historical_actual_publication_verified"] is True and a["historical_actual_acquisition_verified"] is True,"historical point-in-time evidence unavailable")
    gates=("complete_prior_games","player_fields_admitted","prior_result_times_admitted","trajectory_inputs_admitted","source_scope_admitted")
    require(all(a["gates"].get(k) is True for k in gates),"missing independent admission gates")
    for e in a["evidence"]:
        require(evidence_hash(e["path"])==e["sha256"] and instant(e["observed_at_utc"])<=cut,"admission evidence hash/time")
    require(len(a["evidence"])>0,"no admission evidence")
    games=bundle["games"];bg=bundle["bg"];info=dict(bundle["report_info"])
    f=c["fixture"];fixture={"id":f["game_id"],"day":f["game_day_et"],"season":2026,"home":f["home_team"],"away":f["away_team"]}
    validate_prior(games,fixture)
    ids={g["id"] for g in games}
    require(ids==set(a["expected_prior_game_ids"]) and set(bundle["prior_result_admission"])==ids,"complete prior-game ID set")
    require(all(instant(t)<=cut for t in bundle["prior_result_admission"].values()),"late prior result admission")
    require(max(g["day"] for g in games if g["season"]==2026)==a["last_prior_game_day_et"],"last admitted date mismatch")
    require(set(bg)=={(g["id"],t) for g in games for t in (g["home"],g["away"])},"player group coverage")
    # Validate exact hashes of admitted inputs, including player groups and historical trajectories.
    require(canonical_digest(games)==a["digests"]["games"],"team digest")
    require(canonical_digest(sorted((list(k),v) for k,v in bg.items()))==a["digests"]["player_groups"],"player digest")
    require(canonical_digest(sorted((list(k),v) for k,v in info.items()))==a["digests"]["historical_report_info"],"history trajectory digest")
    require(all(k[0] in ids and len(k)==4 and k[3] in (120,30) and v[0] in STATES and v[1] in STATES and 0<=v[2]<=1 for k,v in info.items()),"invalid historical trajectory input")
    # Preserve original historical candidate pool, not the observed roster as a replacement.
    pools=bundle["target_candidate_pool"]
    require(set(pools)=={fixture["home"],fixture["away"]},"target pool teams")
    for t,pids in pools.items():
        roster={p["person_id"] for p in capture["rosters"][t]}
        require(len(pids)>=5 and len(pids)==len(set(pids)) and set(pids)<=roster,"candidate roster identity not verified")
        version_states=[]
        for q in capture["trajectory_versions"]:
            rows=[x for x in q["statuses"] if x["team"]==t]
            require(all(x["status"] in STATES[:5] and x["person_id"] in roster and x["count"]==1 for x in rows),"unknown or ambiguous official row")
            linked={x["person_id"]:x["status"] for x in rows}
            require(len(linked)==len(rows),"duplicate injury person")
            version_states.append(linked)
        age=(cut-instant(capture["trajectory_versions"][0]["printed_report_time_et"])).total_seconds()/86400
        for p in pids:info[fixture["id"],t,p,lead]=(version_states[0].get(p,"NotListed"),version_states[1].get(p,"NotListed"),age)
    # Reuse exact frozen model parameters, not loader-supplied coefficients.
    coefs=read(PROJECT/"reports/quantitative/v202p0_inference_bridge.json")["parity"]["derived_frozen_probability_coefficients"]
    proto=read(PROJECT/"reports/quantitative/sdv_advanced_final_v187_reconciled_retry1.json")["admission"]["protocol"]
    result=forward(games,fixture,bg,info,coefs,proto,read(PROJECT/"config/historical_training.json"),read(PROJECT/"config/four_factors_v189.json"),lead,{**a["gates"],"fixture_roster_cutoff_verified":True})
    at=utc(now());require(cut<=at<tip,"inference finished late")
    require(result["model"]==("T30_direct_refit" if lead==30 else "T120_struct_refit") and result["target_game_labels_used"] is False,"selected recipe mismatch")
    require(all(math.isfinite(v) for v in result["scores"].values()),"invalid result")
    return {"status":"quantitative_forecast_created_pending_remote_readback","forecast_created":True,"fixture":f,"lead_minutes":lead,"model":"V1.9.2.4","result":result,"score_definition":"48-minute regulation-equivalent; no calibrated full-game win probability","data_cutoff_utc":cut.isoformat().replace("+00:00","Z"),"created_at_utc":now(),"source_manifest_sha256":receipt["manifest_sha256"],"prior_bundle_evidence":a["evidence"],"bundle_digests":a["digests"],"actual_tip_verified":False,"eligible_for_scoring":False,"production":False,"new_model":False,"raw_rows_persisted":0}

def attempt(c,lead):
    path=PROJECT/c["admission_path"]
    require(path.is_file(),"no independently admitted complete prior bundle; historical release evidence still missing")
    a=read(path)
    # Loader reviewed and pinned in an independently created admission record; no arbitrary path or raw file import.
    module=a["loader_module"]
    require(re.fullmatch("v202p0_admitted_[a-z0-9_]+",module) and blob_sha(PROJECT/"scripts"/(module+".py"))==a["loader_blob_sha1"],"unreviewed loader")
    capture=read(PROJECT/f"reports/quantitative/v202p0_T{lead}.json")
    receipt=read(PROJECT/f"reports/quantitative/v202p0_T{lead}_readback.json")
    validate_capture(c,lead,capture,receipt)
    require(a["historical_actual_publication_verified"] is True and a["historical_actual_acquisition_verified"] is True,"historical timing blocked")
    require(instant(a["admitted_at_utc"])<=instant(capture["cutoff_utc"]),"admission late")
    bundle=importlib.import_module(module).load_admitted_in_memory(a,lead)
    return infer_admitted(c,lead,capture,receipt,a,bundle)

def main():
    p=argparse.ArgumentParser();p.add_argument("--lead",type=int,choices=(120,30),required=True);args=p.parse_args();lead=args.lead
    c=read(PROJECT/"config/v202p0_pretip_execution.json")
    require(all(blob_sha(PROJECT/p)==v for p,v in c["pins"].items()),"pin changed")
    out=PROJECT/f"reports/quantitative/v202p0_T{lead}_inference_attempt.json"
    require(not out.exists(),"immutable inference attempt")
    try:r=attempt(c,lead)
    except Exception as e:r={"status":"blocked_no_forecast","reason":str(e)[:300],"forecast_created":False,"fixture":c["fixture"],"lead_minutes":lead,"created_at_utc":now(),"eligible_for_scoring":False,"actual_tip_verified":False,"production":False,"raw_rows_persisted":0}
    out.write_bytes(encode(r))
if __name__=="__main__":main()
