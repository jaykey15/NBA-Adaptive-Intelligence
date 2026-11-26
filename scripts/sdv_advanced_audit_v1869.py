"""Exact frozen sample recheck and anomaly/venue audit, never fits a model."""
import io,json,hashlib
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from records import PROJECT, read, require, now
from quantitative import save
from historical_quality import full_quality,sample_plan,canonical_digest
from sdv_advanced_audit_v1868 import parse_rows,fetch
from official_final_box_v1869 import compare,dual,get_pdf

REPORT="reports/quantitative/sdv_advanced_audit_v1869_retry1.json"
# Independently inspected official report field facts; tests are not extra random samples.
# Order: min,fgm,fga,fg3m,fg3a,ftm,fta,orb,drb,tov,pts.
SMOKE=[
 ("2025-01-01","DAL","HOU",0,(240,40,75,11,28,8,16,6,32,20,99),(240,42,89,8,25,18,23,4,31,14,110)),
 ("2022-11-18","CHA","CLE",2,(290,44,110,14,44,20,24,17,36,16,122),(290,49,92,8,28,26,32,7,43,20,132)),
 ("2025-12-13","SAS","OKC",0,(240,37,90,13,42,24,32,15,37,19,111),(240,38,92,9,37,24,27,14,37,15,109)),
]
def smoke():
    keys="min fgm fga fg3m fg3a ftm fta orb drb tov pts".split()
    out=[]
    for day,a,h,ot,x,y in SMOKE:
        d=day.replace("-","");u=f"https://statsdmz.nba.com/pdfs/{d}/{d}_{a}{h}.pdf"
        try:
            raw=get_pdf(u);v,p=dual(raw,day,{a,h})
            n=sum(v["teams"][t][k]==val for t,vals in ((a,x),(h,y)) for k,val in zip(keys,vals))
            out.append({"source":u,"fields_matched":n,"fields_checked":22,"ot_matches":v["overtime"]==ot,
                        "page":p,"sha256":hashlib.sha256(raw).hexdigest(),"status":"matched" if n==22 and v["overtime"]==ot else "mismatch"})
        except Exception as e:out.append({"source":u,"status":"unavailable","reason":str(e)[:240]})
    return out

def run(root=PROJECT):
    import pyarrow.parquet as pq
    cfg=read(root/"config/sdv_advanced_scope_v1868.json")
    old=read(root/"config/no_key_historical.json")
    c=read(root/"config/historical_quality_v1862.json")
    oldaudit=read(root/"reports/quantitative/sdv_advanced_audit_v1868_diagnostics.json")
    frozen=read(root/"reports/quantitative/sdv_advanced_sample_v1868.json")
    venue=read(root/"config/sdv_neutral_candidates_v1869.json")
    require(cfg["decision"]=="approved_bounded_raw_asset_research" and cfg["input_assets"]==old["team_assets"],"Exact raw scope required")
    require(all(cfg["limits"][k] is False for k in ("production_active","market_linkage","recurring_refresh","wagering_use")),"Isolation required")
    require(canonical_digest(frozen)==oldaudit["sample_sha256"],"Frozen sample changed")
    out={"version":"1.8.6.9","checked_at_utc":now(),"scope_id":cfg["scope_id"],"sample_sha256":canonical_digest(frozen),
         "production_active":False,"advanced_training_games":0,"raw_rows_persisted":0,"advanced_formal_sample_matches":0,
         "asset_receipts":[],"training_gate":"blocked_until_full_admission","attribution":cfg["attribution"]}
    games=[]
    for asset in cfg["input_assets"]:
        raw=fetch(asset["url"],asset["bytes"])
        require(len(raw)==asset["bytes"] and hashlib.sha256(raw).hexdigest()==asset["sha256"],"Pinned source changed")
        pf=pq.ParquetFile(io.BytesIO(raw));require(0<pf.metadata.num_rows<=3000,"Row cap")
        g,_=parse_rows(pf.read(columns=cfg["allowed_columns"]).to_pylist(),asset["season"])
        games.extend(g);out["asset_receipts"].append({"season":asset["season"],"sha256":asset["sha256"],"games":len(g)})
    require(canonical_digest(games)==frozen["canonical_candidate_sha256"],"Canonical input changed")
    require(sample_plan(games,c["advanced"],c["seed"])==[{k:x[k] for k in ("id","stratum")} for x in frozen["sample"]],"Sample reconstruction differs")
    out["arithmetic_quality"]=full_quality(games,c["advanced"])
    idx={g["id"]:g for g in games}
    out["parser_real_report_smoke"]=smoke()
    if not all(x["status"]=="matched" for x in out["parser_real_report_smoke"]):
        out["status"]="real_pdf_smoke_failed_before_sample_retry"
        save(root/REPORT,out);print(json.dumps(out));return
    # Keep the frozen 60, include anomalies and identified venue candidates separately.
    anomalies={x["id"] for x in oldaudit["diagnostic_anomalies"]}
    vrows=[]
    for item in venue["candidates"]:
        candidates=[g for g in games if g["day"]==item["day"] and {g["home"],g["away"]}==set(item["teams"])]
        require(len(candidates)==1,"Venue candidate identity unresolved")
        vrows.append(dict(item,id=candidates[0]["id"]))
    out["venue_inventory"]={"status":"published_global_and_cup_candidates_reconciled_not_all_arena_rows_verified",
                            "candidates":vrows,"count":len(vrows),
                            "note":"Alternate home-market arenas are not automatically neutral. Full independent season venue schedule coverage still needed before training."}
    sampled=[x["id"] for x in frozen["sample"]]
    extras=sorted((anomalies|{v["id"] for v in vrows})-set(sampled))
    with ThreadPoolExecutor(max_workers=3) as pool:
        results=list(pool.map(lambda id:compare(idx[id],id in anomalies),sampled+extras))
    out["reference_receipts"]=results[:60];out["diagnostic_reference_receipts"]=results[60:]
    out["reference_counts"]=dict(Counter(x["status"] for x in out["reference_receipts"]))
    out["dual_extraction_fields_checked"]=sum(x.get("fields_checked",0) for x in out["reference_receipts"])
    out["dual_extraction_fields_matched"]=sum(x.get("fields_matched",0) for x in out["reference_receipts"])
    out["anomalies"]=[x for x in results if x["id"] in anomalies]
    out["status"]="reconciliation_review_required"
    out["notes"]=["Dual extraction match proves technical field comparison to the same official PDF, not independent underlying data provider.",
                  "The exact game date and teams are checked in the PDF, ID and designated home/away need independent official schedule crosswalk; formal acceptance remains separate.",
                  "No threshold changed; a confirmed official possession gap is estimator limitation, not source error.",
                  "No substitution, no model fit, no deployment."]
    save(root/REPORT,out);print(json.dumps({k:v for k,v in out.items() if k not in ("reference_receipts","diagnostic_reference_receipts")}))
if __name__=="__main__":run()
