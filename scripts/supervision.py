"""Read-only audit accounting for a separate scheduled reviewer.
Identity fields are attestations, not cryptographically authenticated execution proof.
No dispatch or admission changes. Original research and oversight files are append-only.
"""
import hashlib,re
from collections import Counter
from pathlib import Path
from records import read,utc
from execution_quality import STAGES

BASE="reports/automation/supervision"
CORRECTIONS="reports/automation/supervision-corrections"
VERDICTS={"verified","documented_gap","omission","unsupported_claim","not_examined"}
DEFECTS={"omission","unsupported_claim"}
def git_blob(p):
    b=p.read_bytes()
    return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\x00"+b).hexdigest()

def slug(x):return isinstance(x,str) and bool(re.fullmatch(r"[A-Za-z0-9_-]{1,128}",x))
def nonblank(x):return isinstance(x,str) and bool(x.strip())
def under(path,prefix):
    return isinstance(path,str) and path.startswith(prefix+"/") and ".." not in Path(path).parts and path.endswith(".json")

def load_audit(root,path,cfg,gid,phase,pid,teams,record,recorded,t):
    try:
        d=read(path);when=utc(d["checked_at_utc"])
        if (d["version"]!="1.0" or d["game_id"]!=gid or d["phase"]!=phase or d["record_id"]!=pid or d["teams"]!=teams or
            d["reviewer_task_id"]!=cfg["reviewer_task_id"] or d["reviewer_conversation_id"]!=cfg["reviewer_conversation_id"] or
            cfg["reviewer_conversation_id"]==cfg["research_conversation_id"] or
            d["record_blob_sha"]!=git_blob(record) or not re.fullmatch("[0-9a-f]{40}",d["snapshot_sha"]) or
            not utc(recorded)<=when<=t or d.get("synthetic")):return None
        receipt=d.get("research_receipt_path")
        if receipt is not None and (not under(receipt,f"reports/automation/execution/{gid}/{phase}/{pid}") or not (root/receipt).is_file()):return None
        if receipt is None and not nonblank(d.get("receipt_gap")):return None
        a=d["assessment"]
        if not isinstance(a,dict) or set(a)!=set(STAGES[phase]):return None
        for s,x in a.items():
            if x.get("verdict") not in VERDICTS or not nonblank(x.get("finding")):return None
            if x["verdict"]!="not_examined" and not nonblank(x.get("evidence_locator")):return None
            if x["verdict"] in DEFECTS and not nonblank(x.get("repair")):return None
        d["_path"]=path.relative_to(root).as_posix();return d
    except (ValueError,TypeError,KeyError,AttributeError,OSError,IndexError):return None

def valid_recheck(root,d,first,gid,phase,pid):
    # Actual extra evidence must exist; the independent reviewer, not the researcher, re-evaluates.
    try:
        path=d["correction_path"]
        if d["prior_audit_path"]!=first["_path"] or not under(path,f"{CORRECTIONS}/{gid}/{phase}/{pid}"):return False
        c=read(root/path)
        if (c["game_id"],c["phase"],c["record_id"],c["audit_path"])!=(gid,phase,pid,first["_path"]):return False
        if not utc(first["checked_at_utc"])<utc(c["submitted_at_utc"])<=utc(d["checked_at_utc"]):return False
        if not isinstance(c["repairs"],dict) or not c["repairs"]:return False
        for s,x in first["assessment"].items():
            if x["verdict"] in DEFECTS and d["assessment"][s]["verdict"] in ("verified","documented_gap"):
                fix=c["repairs"].get(s,{})
                if not nonblank(fix.get("finding")) or not nonblank(fix.get("evidence_locator")):return False
        return True
    except (ValueError,TypeError,KeyError,AttributeError,OSError):return False

def build(root,ledger,execution,at):
    cfgpath=root/"config/supervision.json"
    if not cfgpath.exists():return {"status":"not_configured"}
    cfg=read(cfgpath);t=utc(at);counts=Counter();byphase={k:Counter() for k in ("pregame","postgame")};queue=[];items=[]
    # The same existing 30-slot cohort. No retrospective selection of successful games.
    for game in execution.get("games",[]):
        gid=game["game_id"];teams=game["teams"]
        if not slug(gid):continue
        result=ledger.rows["result"].get(gid)
        tip=utc(result[0]["actual_tipoff_utc"]) if result and utc(result[1])<=t else utc(game["scheduled_tipoff_utc"])
        deadline=min(tip,utc(game["scheduled_tipoff_utc"]))
        for phase,kind,folder in (("pregame","prediction","predictions"),("postgame","review","reviews")):
            for x in game.get(phase,[]):
                pid=x.get("prediction_id");pair=ledger.rows[kind].get(pid)
                if not slug(pid) or not pair or utc(pair[1])>t:continue
                counters=byphase[phase];counters["eligible_versions"]+=1
                record=root/f"{folder}/{pid}/data.json"
                valid=[]
                for p in sorted((root/BASE/gid/phase/pid).glob("*.json")):
                    d=load_audit(root,p,cfg,gid,phase,pid,teams,record,pair[1],t)
                    if d:valid.append(d)
                    else:counters["invalid_receipts"]+=1
                valid.sort(key=lambda d:(utc(d["checked_at_utc"]),d["_path"]))
                first=next((d for d in valid if d.get("round")==1),None)
                if not first:
                    counters["unreviewed_versions"]+=1
                    items.append({"game_id":gid,"phase":phase,"record_id":pid,"status":"unreviewed"})
                    continue
                counters["reviewed_versions"]+=1
                if phase=="pregame":
                    counters["timely_reviews" if utc(first["checked_at_utc"])<deadline else "late_reviews"]+=1
                latest=first
                for d in valid:
                    if d.get("round")==2 and valid_recheck(root,d,first,gid,phase,pid):
                        latest=d;break
                a=first["assessment"];b=latest["assessment"]
                n=len(a);f=sum(x["verdict"] in DEFECTS for x in a.values());l=sum(x["verdict"] in DEFECTS for x in b.values())
                counters["first_examined_stages"]+=sum(x["verdict"]!="not_examined" for x in a.values())
                counters["first_defects"]+=f;counters["latest_defects"]+=l;counters["required_review_stages"]+=n
                counters["latest_unexamined"]+=sum(x["verdict"]=="not_examined" for x in b.values())
                # Unknown is not resolution. Paired counts use a fixed first-pass defective stage set.
                for s,v in a.items():
                    if v["verdict"] in DEFECTS:
                        counters["first_defective_stages"]+=1
                        if latest is not first and b[s]["verdict"] in ("verified","documented_gap"):
                            counters["independently_resolved"]+=1
                pending=[{"stage":s,"verdict":v["verdict"],"finding":v["finding"],"repair":v.get("repair")} for s,v in b.items() if v["verdict"] in DEFECTS or v["verdict"]=="not_examined"]
                items.append({"game_id":gid,"phase":phase,"record_id":pid,"first_audit":first["_path"],"latest_audit":latest["_path"],"status":"open" if pending else "reviewed_no_open_defect","first_defects":f,"latest_defects":l,"latest_unexamined":sum(v["verdict"]=="not_examined" for v in b.values())})
                if pending:
                    queue.append({"game_id":gid,"phase":phase,"record_id":pid,"audit_path":latest["_path"],"items":pending,"action":"record missed pregame work; no backfill" if phase=="pregame" else "targeted supplemental research at existing postgame opportunity; no overwrite"})
    for p,c in byphase.items():counts.update(c)
    summaries={}
    for p,c in byphase.items():
        n=c["required_review_stages"];v=c["eligible_versions"];defects=c["first_defective_stages"]
        summaries[p]={**dict(c),"independent_audit_coverage":c["reviewed_versions"]/v if v else None,
            "first_pass_defect_rate_per_examined_stage":c["first_defects"]/c["first_examined_stages"] if c["first_examined_stages"] else None,
            "independent_resolution_rate":c["independently_resolved"]/defects if defects else None,
            "timely_coverage":c["timely_reviews"]/v if p=="pregame" and v else None}
    return {"status":"collecting" if execution.get("scheduled_slots_past_tip",0) else "not_started","as_of_utc":at,
        "scope":"same first 30 scheduled slots as execution_quality; versions distinct, games not duplicated",
        "phases":summaries,"items":items,"repair_queue":queue,
        "limitations":["Separate automation configured; self-attributed identity metadata and artifact binding do not prove actual independent reasoning. Verify task run history and source samples.","Unexamined stages and missing formal records are not passes. Report denominator and missing slots in execution_quality.","Before/after independent correction is descriptive, not a causal comparison with single-agent operation.","Existing research task must actually complete supplemental work; no automatic extra dispatch or pregame wait."]}


def review_quality(gid,record_ids,items):
    """Separate archive delivery from independently accepted research, fail closed."""
    if not record_ids:return "not_archived"
    by_id={x["record_id"]:x for x in items if x.get("game_id")==gid and x.get("phase")=="postgame"}
    rows=[by_id.get(pid,{}) for pid in record_ids]
    if any(x.get("latest_defects",0)>0 for x in rows):return "needs_correction"
    if any(x.get("status") in (None,"unreviewed") for x in rows):return "pending_audit"
    if any(x.get("status")!="reviewed_no_open_defect" or x.get("latest_unexamined")!=0 for x in rows):return "audit_incomplete"
    return "accepted"
