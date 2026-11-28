"""Separate observed comparisons for previously archived unscored chat research.
No forecast, model update, scorecard, paid API, or retrospective pregame freeze.
"""
import re
from pathlib import Path
from records import PROJECT,Ledger,read,encode,now,utc
from livegame import rows,ident

def archives(root,asof):
    for p in sorted((root/"reports/unscored-research").glob("*/*.json")):
        try:
            d=read(p);gid=d["game_id"];a=d["chat_estimates"]
            if (not re.fullmatch(r"\d{10}",gid) or p.parent.name!=gid or
                d["record_type"]!="unscored_match_research" or d["formal_prediction_eligible"] is not False or
                utc(d["recorded_at_utc"])>utc(asof) or not d["home_team"] or not d["away_team"] or
                not isinstance(a["cumulative_score_path"],list)):continue
            yield p,d
        except (KeyError,ValueError,TypeError,OSError):
            continue

def targets(root,asof):
    return {d["game_id"]:(d["home_team"],d["away_team"]) for _,d in archives(root,asof)}

def comparisons(root,asof,observations,results):
    for p,d in archives(root,asof):
        gid=d["game_id"]; recorded=utc(d["recorded_at_utc"])
        expected={q["quarter"]:q for q in d["chat_estimates"]["cumulative_score_path"]}
        for o in observations:
            if o["game_id"]!=gid or o.get("synthetic") or o.get("data_quality") or not recorded<=utc(o["retrieved_at_utc"])<=utc(asof):continue
            if o.get("game_status") not in (2,3):continue
            sides=o["sides"];period=o["period"];out=[]
            # Only completed regulation quarters, never compare a partial period to a final quarter.
            completed=min(4,period if o.get("game_status")==3 or o.get("game_clock") in ("PT00M00.00S","PT0M0S") else period-1)
            for q in range(1,completed+1):
                if q not in expected:continue
                actual={s:sum(v["score"] for v in sides[s]["periods"] if 1<=v["period"]<=q) for s in ("home","away")}
                exp={s:expected[q][s] for s in ("home","away")}
                out.append({"quarter":q,"observed":actual,"archived_estimate":exp,"delta":{s:actual[s]-exp[s] for s in actual},"home_margin_delta":actual["home"]-actual["away"]-exp["home"]+exp["away"]})
            yield {"record_type":"unscored_live_comparison","game_id":gid,"archive_path":p.relative_to(root).as_posix(),"archive_recorded_at_utc":d["recorded_at_utc"],"observation_id":o["observation_id"],"observed_at_utc":o["retrieved_at_utc"],"period":period,"clock":o["game_clock"],"score":{s:sides[s]["score"] for s in ("home","away")},"completed_quarters":out,"formal_score_eligible":False,"limitation":"Archive timestamp is not independently verified pretip. Descriptive comparison only; no training, formal scoring or new forecast."}
        if gid in results:
            r,stamp=results[gid]
            if utc(stamp)>utc(asof) or utc(stamp)<recorded or r.get("synthetic") or (r["home_team"],r["away_team"])!=(d["home_team"],d["away_team"]):continue
            yield {"record_type":"unscored_final_comparison","game_id":gid,"archive_path":p.relative_to(root).as_posix(),"result_receipt_utc":stamp,"final_score":r["final_score"],"archived_estimate":{"home":d["chat_estimates"]["home_score"],"away":d["chat_estimates"]["away_score"]},"formal_score_eligible":False,"limitation":"Verified result, but archive is not a verified pregame forecast; never count toward predictive accuracy or learning."}

def publish(root=PROJECT,asof=None):
    asof=asof or now()
    records=list(comparisons(root,asof,list(rows(root/"live/observations")),Ledger(root).load().rows["result"]))
    count=0
    for d in records:
        p=root/"reports/unscored-live"/d["game_id"]/(ident(d)+".json")
        raw=encode(d);p.parent.mkdir(parents=True,exist_ok=True)
        if p.exists():
            if p.read_bytes()!=raw:raise ValueError("Unscored observation identity conflict")
        else:p.write_bytes(raw);count+=1
    return count

if __name__=="__main__":
    print("Unscored comparison records added:",publish())
