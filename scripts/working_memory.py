"""Operational retrieval limits, not fitted forecasting windows.
Never delete records or use old personnel facts as present facts."""
from datetime import timedelta
from records import utc

RECENT_CASE_DAYS=30
ROLE_MEDIA_DAYS=14
KNOWLEDGE_OBSERVATION_DAYS=30
CASE_LIMIT=3

def recent(stamp,at,days):
    return timedelta(0)<=utc(at)-utc(stamp)<=timedelta(days=days)

def result_recent(ledger,gid,at,days):
    pair=ledger.rows.get("result",{}).get(gid)
    if not pair:return False
    r,receipt=pair
    return utc(receipt)<=utc(at) and recent(r.get("final_at_utc") or r["actual_tipoff_utc"],at,days)

def current_knowledge(ledger,teams,players,topics,at,limit):
    newest={}
    for d,stamp in sorted(ledger.rows["knowledge"].values(),key=lambda row:utc(row[1])):
        if utc(stamp)<=utc(at):
            newest[(d["subject_type"],d["subject"],d["topic"])]=(d,stamp)
    active=[]
    for d,stamp in newest.values():
        if not (d["team"] in teams or d["subject"] in players or d["topic"] in topics):continue
        if d["status"]=="retired" or utc(at)>=utc(d["valid_until_utc"]):continue
        # Only independently validated general tactics can outlive the default
        # game-context window, and only until their explicit validity deadline.
        if not (d["subject_type"]=="tactics" and d["status"]=="validated"):
            if not recent(d["recorded_at_utc"],at,KNOWLEDGE_OBSERVATION_DAYS):continue
            if not result_recent(ledger,d["game_id"],at,KNOWLEDGE_OBSERVATION_DAYS):continue
        active.append((d,stamp))
    active.sort(key=lambda row:(row[0]["status"]=="validated",utc(row[1])),reverse=True)
    return [d for d,_ in active[:limit]]

def bounded_case_index(report,at):
    """Full ledger remains available to build_learning on request; compact daily handoff."""
    rows=[x for x in report["cases"].values() if x["status"]=="reviewed" and recent(x.get("final_at_utc",x["result_receipt_utc"]),at,RECENT_CASE_DAYS)]
    rows.sort(key=lambda x:utc(x["review_receipt_utc"]),reverse=True)
    # Limit the global overview; specific upcoming teams use for_teams on full in-memory report.
    picked={}
    for x in rows:
        picked.setdefault(x["game_id"],x)
    return {**{k:v for k,v in report.items() if k!="cases"},"recent_case_index":[{k:x[k] for k in ("game_id","prediction_id","teams","review_path","correct","margin_error","total_error")} for x in list(picked.values())[:10]],"archive_case_count":len(report["cases"]),"note":"Full counts use all eligible games; recent index capped at ten unique games. Complete reviews/knowledge remain in the immutable ledger; use targeted context or explicit historical research."}
