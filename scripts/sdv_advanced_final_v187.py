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
REPORT="reports/quantitative/sdv_advanced_final_v187.json"

def season_rows(data):
    if "leagueSchedule" in data:
        s=data["leagueSchedule"]
        return [g for d in s["gameDates"] for g in d["games"]]
    for s in data.get("resultSets",[]):
        if s.get("name")=="SeasonGames":
            return [dict(zip(s["headers"],row)) for row in s["rowSet"]]
    raise ValueError("Unrecognized NBA schedule response")

def venue_schedule(y,games):
    # Read only official historical fixture identity/venue facts, transiently.
    # One ordinary public request per closed season; stop on errors, no bypass.
    url=f"https://stats.nba.com/stats/scheduleleaguev2?LeagueID=00&Season={y}-{str(y+1)[-2:]}"
    rec={"season":y,"url":url,"status":"unavailable","matched":0}
    try:
        req=urllib.request.Request(url,headers={"User-Agent":"Private-Static-Basketball-Research/1.8.7","Accept":"application/json"})
        with urllib.request.urlopen(req,timeout=20) as resp:raw=resp.read(18000001)
        require(len(raw)<=18000000,"Reference response cap exceeded")
        rows=season_rows(json.loads(raw));idx={}
        for row in rows:
            gid=str(row["gameId"])
            if not gid.startswith("002"+str(y)[-2:]):continue
            require(type(row["isNeutral"]) is bool or type(row["isNeutral"]) is int and row["isNeutral"] in (0,1),"Venue flag missing")
            h=team(row["homeTeam"]["teamTricode"] if isinstance(row.get("homeTeam"),dict) else row["homeTeam_teamTricode"])
            a=team(row["awayTeam"]["teamTricode"] if isinstance(row.get("awayTeam"),dict) else row["awayTeam_teamTricode"])
            ds=str(row["gameDateEst"])
            day=datetime.strptime(ds[:10],"%m/%d/%Y").date().isoformat() if "/" in ds[:10] else ds[:10]
            venue=str(row["arenaName"]).strip();require(venue and venue.lower()!="none","Arena missing")
            require(gid not in idx,"Duplicate official game")
            idx[gid]={"home":h,"away":a,"day":day,"neutral":bool(row["isNeutral"]),"arena":venue}
        expected={g["id"] for g in games}
        require(set(idx)==expected and len(idx)==1230,"Official season coverage differs")
        for g in games:
            x=idx[g["id"]]
            require(x["day"]==g["day"] and {x["home"],x["away"]}=={g["home"],g["away"]},"Official identity differs")
            if g["source_orientation"]=="reciprocal":require(x["home"]==g["home"] and x["away"]==g["away"],"Designated home conflict")
            else:require(x["neutral"],"Unresolved orientation not neutral")
        rec.update(status="matched",matched=len(idx),response_sha256=hashlib.sha256(raw).hexdigest(),
                   neutral_ids=sorted(k for k,v in idx.items() if v["neutral"]),retrieved_at_utc=now())
        return idx,rec
    except Exception as e:
        rec.update(error=type(e).__name__,detail=str(e)[:200],http_status=getattr(e,"code",None))
        return {},rec

def correct_one(g,receipt):
    # Compare official FINAL BOX single PDF and official game book; both dual extracted.
    # Neither copy is used for general source replacement. Original mismatch is retained.
    url=receipt["source_url"];urls=[url,url.replace(".pdf","_book.pdf")]
    versions=[]
    for u in urls:
        raw=get_pdf(u);z,p=dual(raw,g["day"],{g["home"],g["away"]})
        versions.append((z,{"source_url":u,"sha256":hashlib.sha256(raw).hexdigest(),"page":p,"retrieved_at_utc":now()}))
    require(versions[0][1]["sha256"]==receipt["pdf_sha256"],"Official reference changed since audit")
    a,b=versions[0][0],versions[1][0]
    require(all(a[k]==b[k] for k in ("teams","overtime","team_order")),"Official final report and game book disagree")
    diff=[]
    for side in ("home","away"):
        t=g[side]; ref=a["teams"][t]
        require(ref["min"]==g["duration_minutes"]*5,"Official minutes changed")
        for k,v in g[side+"_box"].items():
            if v!=ref[k]:diff.append((side,t,k,v,ref[k]))
    require(len(diff)==1 and diff[0][1:3]==("IND","tov"),"Unexpected differences")
    side,t,key,old,new=diff[0]
    require(type(new) is int and new>=0 and abs(new-old)<=2,"Correction outside single-field scope")
    # This is an in-memory reference-standard overlay, not a claim that a later source update is erroneous.
    g[side+"_box"][key]=new
    return {"id":g["id"],"field":"IND.tov","source_value":old,"official_final_box_value":new,
            "status":"official_final_box_overlay_verified_two_pdf_copies","references":[x[1] for x in versions],
            "raw_asset_unchanged":True,"reference_standard":"official scorer final-box total turnovers"}

def run(root=PROJECT):
    import pyarrow.parquet as pq
    cfg=read(root/"config/sdv_advanced_scope_v1868.json")
    old=read(root/"config/no_key_historical.json")
    qc=read(root/"config/historical_quality_v1862.json")
    sample=read(root/"reports/quantitative/sdv_advanced_sample_v1868.json")
    audit=read(root/"reports/quantitative/sdv_advanced_audit_v1869_retry1.json")
    venue=read(root/"reports/quantitative/sdv_neutral_inventory_v1869.json")
    protocol=read(root/"config/pace_efficiency_v186.json")["protocol"]
    require(cfg["decision"]=="approved_bounded_raw_asset_research" and cfg["input_assets"]==old["team_assets"],"Raw scope not authorized")
    require(all(cfg["limits"][k] is False for k in ("production_active","market_linkage","recurring_refresh","wagering_use")),"Isolation required")
    require(canonical_digest(sample)==audit["sample_sha256"],"Frozen sample mismatch")
    require(audit["reference_counts"]=={"dual_extraction_match":59,"mismatch":1} and audit["dual_extraction_fields_checked"]==1320 and audit["dual_extraction_fields_matched"]==1319,"Unexpected reconciliation state")
    require({r["id"] for r in audit["reference_receipts"]}=={r["id"] for r in sample["sample"]},"Reference IDs changed")
    require({r["id"] for r in audit["anomalies"]}==EXCEPTIONS and all(r["fields_matched"]==22 and r["gap_above_12_in_official_reference"] and r["source_possession_gap"]==r["official_possession_gap"] for r in audit["anomalies"]),"Estimator exception evidence insufficient")
    out={"version":"1.8.7","checked_at_utc":now(),"scope_id":cfg["scope_id"],"production_active":False,"raw_rows_persisted":0,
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
    try:out["correction"]=correct_one(idx[bad["id"]],bad)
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
        checks=list(pool.map(lambda y:venue_schedule(y,[g for g in games if g["season"]==y]),qc["advanced"]["expected_seasons"]))
    out["venue_checks"]=[r for _,r in checks]
    allv={k:v for data,_ in checks for k,v in data.items()}
    out["venue_verified_games"]=len(allv)
    expected_neutral={x["id"] for x in venue["records"]}
    actual_neutral={k for k,v in allv.items() if v["neutral"]}
    out["venue_known_neutral_missing"]=sorted(expected_neutral-actual_neutral)
    out["venue_additional_neutral"]=sorted(actual_neutral-expected_neutral)
    out["venue_gate_passed"]=len(allv)==6150 and expected_neutral<=actual_neutral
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
                      "reference_receipt_digest":canonical_digest({"audit":out["audit_sha256"],"correction":out["correction"],"venue_checks":out["venue_checks"]}),
                      "raw_file_scope":cfg["scope_id"],"sample_matches_after_overlay":60,
                      "excluded_neutral":len(actual_neutral),"excluded_primary_estimator_exceptions":sorted(EXCEPTIONS),
                      "protocol":protocol,"policy":"Original 12 threshold unchanged; separate exception-aware experiment; no general registry expansion"}
    out["status"]="admitted_training_pending"
    save(root/REPORT,out)
    out["training"]=evaluate(games,protocol,read(root/"config/historical_training.json"))
    out["advanced_training_games"]=out["training"]["n"]
    out["status"]="historical_research_complete"
    save(root/REPORT,out);print(json.dumps(out));return out
if __name__=="__main__":run()
