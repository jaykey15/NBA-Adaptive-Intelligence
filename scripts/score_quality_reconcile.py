"""One-time score-only reference spot check; no advanced payload or new training."""
import json
from collections import Counter
from records import PROJECT,read,require,now
from quantitative import save
from no_key_historical import load_asset
from historical_quality import canonical_digest

def compare(root=PROJECT):
    sample=read(root/"reports/historical/score_quality_sample_v1862.json")
    cfg=read(root/"config/score_quality_reference_v1862.json")
    sd=read(root/"config/no_key_historical.json");p=read(root/"config/historical_training.json")
    require(sd["source_review"]["decision"]=="bounded_static_research_only","Score scope not available")
    ref={x["game_id"]:x for x in cfg["references"]};plan={x["game_id"]:x for x in sample["sample"]}
    require(len(ref)==len(cfg["references"])==len(plan)==len(sample["sample"]) and set(ref)==set(plan),"Reference/sample identity mismatch")
    key=canonical_digest({"sample":sample,"references":cfg,"assets":sd["team_assets"]})
    path=root/"reports/historical/score_quality_receipts_v1862"/(key+".json")
    if path.exists():return read(path)
    counts=Counter();receipts=[]
    for a in sd["team_assets"]:
        g,v=load_asset(a,sd["limits"],p);require(v["complete"],"Incomplete score season")
        idx={x["source_id"].split(":")[-1]:x for x in g}
        for gid,s in plan.items():
            if s["season"]!=a["season"]:continue
            q=ref[gid];require(q["source_url"].startswith("https://www.nba.com/game/") and gid in q["source_url"],"Invalid reference URL")
            x=idx.get(gid);require(x is not None,"Fixed sample missing")
            require(all(q[k]==s[k] for k in ("game_id","season","day","home","away")),"Reference fixture differs from frozen plan")
            fields={"date":x["date"]==q["day"],"home":x.get("venue_known",True) and x["home"]==q["home"],"away":x.get("venue_known",True) and x["away"]==q["away"],"home_score":x["home_score"]==q["home_score"],"away_score":x["away_score"]==q["away_score"]}
            status="matched" if all(fields.values()) else "mismatch"
            counts[status]+=1
            receipts.append({"game_id":gid,"source_url":q["source_url"],"checks":fields,"status":status})
    require(len(receipts)==len(plan),"Missing sample result")
    out={"status":"score_spot_check_complete" if counts["matched"]==len(plan) else "score_spot_check_failed","created_at_utc":now(),"version":cfg["version"],"sample_sha256":canonical_digest(sample),"reference_sha256":canonical_digest(cfg),"sample_frozen_commit":cfg["sample_commit"],"n":len(plan),"counts":dict(counts),"receipts":receipts,"raw_source_score_rows_persisted":0,"advanced_validation":False,"training_performed":False,"notes":["NBA.com game-summary reference is independent extraction, not a different underlying data provider.","Ten sampled score facts only; no conclusions about advanced fields, no new model training or production use.","Exact page retrieval timestamp unavailable; review date recorded; no prospective time claim."]}
    save(path,out);print(json.dumps(out));return out
if __name__=="__main__":compare()
