"""Compact case bank of *all* eligible reviewed versions, including correct
forecasts. Derived from admitted ledger; not a new rule or formal scorecard."""
from collections import Counter,defaultdict
from records import utc
from analytics import scorecard

def build_learning(ledger,at):
    t=utc(at);cases={};eligible=reviewed=0;games=set();kg=defaultdict(list)
    for k,stamp in ledger.rows["knowledge"].values():
        if utc(stamp)<=t:kg[k["prediction_id"]].append(k)
    for pid,(p,stamp) in sorted(ledger.rows["prediction"].items()):
        if utc(stamp)>t or p.get("synthetic") or p.get("research",{}).get("variant","production")!="production":continue
        pair=ledger.rows["result"].get(p["game_id"])
        if not pair:continue
        result,rs=pair
        if result.get("synthetic") or utc(rs)>t or utc(stamp)>=utc(result["actual_tipoff_utc"]):continue
        eligible+=1;games.add(p["game_id"]);rev=ledger.rows["review"].get(pid);s=scorecard(p,result)
        row={"prediction_id":pid,"game_id":p["game_id"],"teams":[p["home_team"],p["away_team"]],"freeze_utc":stamp,"result_receipt_utc":rs,"final_at_utc":result.get("final_at_utc",result["actual_tipoff_utc"]),"prediction_path":"predictions/"+pid+"/data.json","result_path":"results/"+p["game_id"]+"/data.json","correct":s["correct"],"margin_error":s["margin_error"],"total_error":s["total_error"],"status":"await_review","knowledge_entry_ids":[k["entry_id"] for k in kg[pid]]}
        if rev and utc(rev[1])<=t and not rev[0].get("synthetic"):
            d,rt=rev;reviewed+=1
            a=d["assessment"];hyp=d.get("hypothesis_checks",{})
            ev=d.get("evidence_review") or {}
            row.update(status="reviewed",review_path="reviews/"+pid+"/data.json",review_receipt_utc=rt,
                dimension_verdicts={k:v["verdict"] for k,v in a.items()},
                hypothesis_verdicts={k:v["verdict"] for k,v in hyp.items()},
                supported_findings={k:v["finding"] for k,v in a.items() if v["verdict"]=="supported"},
                unresolved_or_failed_findings={k:v["finding"] for k,v in a.items() if v["verdict"] in ("missed","mixed","unknown")},
                evidence_verdict_counts=dict(Counter(x["verdict"] for x in ev.get("checks",[]))),
                error_codes=sorted({x["code"] for x in d["errors"]}),
                status_note="Single-game review, not a validated causal rule.")
        cases[pid]=row
    return {"eligible_finished_versions":eligible,"reviewed_versions":reviewed,"review_coverage":reviewed/eligible if eligible else None,"unique_finished_games":len(games),"reviewed_winner_correct":sum(x["status"]=="reviewed" and x["correct"]==1 for x in cases.values()),"reviewed_winner_incorrect":sum(x["status"]=="reviewed" and x["correct"]==0 for x in cases.values()),"reviewed_versions_with_explicit_knowledge":sum(x["status"]=="reviewed" and bool(x["knowledge_entry_ids"]) for x in cases.values()),"cases":cases,"note":"Version-level learning coverage; never count multiple versions as independent games. Original reviews remain the evidence; explicit knowledge entries may expire."}

def for_teams(report,teams,exclude=None,limit=3,at=None):
    from working_memory import recent,RECENT_CASE_DAYS
    grouped=defaultdict(list)
    for x in report["cases"].values():
        if x["status"]=="reviewed" and x["game_id"]!=exclude and set(teams)&set(x["teams"]) and (at is None or recent(x["final_at_utc"],at,RECENT_CASE_DAYS)):grouped[x["game_id"]].append(x)
    groups=[]
    for gid,rows in grouped.items():
        rows.sort(key=lambda x:utc(x["freeze_utc"]),reverse=True)
        groups.append({"game_id":gid,"latest_reviewed_version":rows[0],"other_reviewed_versions":[{"prediction_id":x["prediction_id"],"review_path":x["review_path"],"correct":x["correct"],"margin_error":x["margin_error"],"total_error":x["total_error"]} for x in rows[1:]]})
    return sorted(groups,key=lambda g:utc(g["latest_reviewed_version"]["review_receipt_utc"]),reverse=True)[:limit]
