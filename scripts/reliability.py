"""Derived durable work queue. Actual ledger receipts, not prose, decide completion.
Claims are external CAS leases; this report never admits a prediction or rewrites evidence.
"""
import hashlib
from collections import Counter
from datetime import timedelta
from pathlib import Path
from records import read,encode,utc,now,KEYS,path_for
from providers import instant

# Delay only deep AI review, never verified result admission or arithmetic.
POSTGAME_MEDIA_WAIT_MINUTES=120

def review_due_at(result,receipt):
    """Verified final upper bound, or receipt as conservative legacy fallback."""
    anchor=(result.get("final_time_bounds") or {}).get("upper_utc") or result.get("final_at_utc") or receipt
    return utc(anchor)+timedelta(minutes=POSTGAME_MEDIA_WAIT_MINUTES)

def classify(error):
    e=str(error or "").lower()
    if any(x in e for x in ("missed tipoff","already completed","observed actual start","frozen id conflict","inactive version")):return "terminal"
    if any(x in e for x in ("permission","stale source","stale_sources","expired")):return "source_blocked"
    if any(x in e for x in ("earlier linked review","unknown candidate","missing linked game","concurrent writer","timeout","temporarily","503","502","429","network","connection")):return "retryable"
    return "requires_correction"

def receipt_state(root):
    out={}
    for p in sorted((root/"inbox").glob("*.json")):
        try:
            d=read(p);q=d["data"];kind=d["kind"]
            id=q.get("prediction_id") if kind in ("prediction","review") else q.get("entry_id") if kind=="knowledge" else q.get("rule_id") if kind=="candidate" else q.get("study_id") if kind=="study" else q.get("game_id")
            rp=root/"reports/imports"/p.name;r=read(rp) if rp.exists() else {}
            digest=hashlib.sha256(p.read_bytes()).hexdigest()
            state=r.get("status") if r.get("digest")==digest else "pending"
            resolution=None
            if state=="failed":
                bundle=root/path_for(kind,q)
                if (bundle/"data.json").is_file() and (bundle/"receipt.json").is_file():
                    formal=read(bundle/"data.json"); receipt=read(bundle/"receipt.json")
                    if receipt.get("kind")==kind and receipt.get("data_sha256")==hashlib.sha256(encode(formal)).hexdigest():
                        exact=encode(formal)==encode(q)
                        mapping_fixed=(kind=="review" and r.get("error")=="Missing source mapping for assessment" and any("assessment" in s.get("covers",[]) for s in formal.get("source_references",[])))
                        resolution={"status":"resolved_exact" if exact else "mapping_defect_resolved" if mapping_fixed else "formal_exists_needs_reconciliation","bundle":bundle.relative_to(root).as_posix(),"receipt":receipt}
            out[p.name]={"kind":kind,"id":id,"game_id":q.get("game_id"),"state":state,"attempt_count":r.get("attempt_count",1) if r.get("digest")==digest else 0,"resolution":resolution,"classification":classify(r.get("error")) if state=="failed" else None,"error":r.get("error") if state=="failed" else None}
        except (ValueError,KeyError,TypeError,OSError):continue
    return out

def lease(root,key,at):
    path=root/"jobs/claims"/(key+".json")
    if not path.exists():return None
    try:
        d=read(path)
        if d["task_id"]!=key or not d["owner"] or not utc(d["claimed_at_utc"])<=utc(at)<utc(d["expires_at_utc"]) or utc(d["expires_at_utc"])-utc(d["claimed_at_utc"])>timedelta(minutes=60):return None
        return d
    except (KeyError,ValueError,TypeError,OSError):return None

def build(root,ledger,books,at):
    t=utc(at);rec=receipt_state(root);tasks={};daily={}
    p=list(ledger.rows["prediction"].values())
    for day,b in sorted(books.items()):
        if not b.get("source_url") or b.get("coverage_stale"):daily[day]={"status":"schedule_unknown"};continue
        games=[g for g in b["games"].values() if not g.get("disposition") and not any(s in g.get("status_text","").lower() for s in ("postpon","cancel","suspend"))]
        closed=covered=0
        for g in games:
            gid=g["game_id"];tip=instant(g["scheduled_tipoff_utc"])
            result=ledger.rows["result"].get(gid)
            actual=utc(result[0]["actual_tipoff_utc"]) if result else tip
            versions=[(x,s) for x,s in p if x["game_id"]==gid and x.get("research",{}).get("variant","production")=="production" and utc(s)<actual]
            started=t>=tip or g.get("status_code") in (2,3) or result is not None
            if started:closed+=1;covered+=bool(versions)
            if not started and tip-t<=timedelta(minutes=120) and not versions:
                key=gid+"-initial";pending=[n for n,r in rec.items() if r["kind"]=="prediction" and r["game_id"]==gid and r["state"]=="pending"]
                claim=lease(root,key,at)
                tasks[key]={"type":"initial","game_id":gid,"priority":0,"deadline_utc":g["scheduled_tipoff_utc"],"state":"pending_import" if pending else "claimed" if claim else "due","claim":claim,"pending_requests":pending}
        daily[day]={"status":"schedule_indexed","scheduled_games":len(games),"started_games":closed,"started_with_eligible_freeze":covered,"missed_unique_games":closed-covered,"coverage":covered/closed if closed else None}
    for gid,(r,stamp) in ledger.rows["result"].items():
        for x,s in p:
            pid=x["prediction_id"]
            if x["game_id"]!=gid or x.get("research",{}).get("variant","production")!="production" or utc(s)>=utc(r["actual_tipoff_utc"]):continue
            if pid in ledger.rows["review"]:continue
            key=pid+"-review";pending=[n for n,z in rec.items() if z["kind"]=="review" and z["id"]==pid and z["state"]=="pending"];claim=lease(root,key,at)
            due=review_due_at(r,stamp)
            tasks[key]={"type":"review","game_id":gid,"prediction_id":pid,"priority":1,"state":"pending_import" if pending else "claimed" if claim else "waiting_media" if t<due else "due","review_not_before_utc":due.isoformat().replace("+00:00","Z"),"claim":claim,"pending_requests":pending,"result_receipt_utc":stamp,"age_hours":round((t-utc(stamp)).total_seconds()/3600,3),"overdue":t-utc(stamp)>timedelta(hours=24)}
    health_path=root/"reports/automation/latest.json";health=read(health_path) if health_path.exists() else {}
    heartbeat=health.get("checked_at_utc");age=(t-utc(heartbeat)).total_seconds() if heartbeat else None
    return {"version":"1.6.2","generated_at_utc":at,"heartbeat_utc":heartbeat,"heartbeat_age_seconds":age,"heartbeat_status":"unknown" if age is None else "stale" if age>3600 else "fresh","daily_unique_game_coverage":daily,"tasks":dict(sorted(tasks.items(),key=lambda x:(x[1]["priority"],x[1].get("deadline_utc",x[1].get("result_receipt_utc","")),x[0]))),"inbox":rec,"retryable_imports":[n for n,z in rec.items() if z["state"]=="failed" and z["classification"]=="retryable" and z["attempt_count"]<3],"summary":{"due":sum(x["state"]=="due" for x in tasks.values()),"pending_import":sum(x["state"]=="pending_import" for x in tasks.values()),"claimed":sum(x["state"]=="claimed" for x in tasks.values()),"reviews_overdue":sum(x.get("overdue",False) for x in tasks.values()),"failed_request_classes":dict(Counter(x["classification"] for x in rec.values() if x["state"]=="failed"))},"limitations":["Rolling schedule only for daily coverage; all admitted results considered for review regardless of age.","Current real UTC and official schedule must be rechecked before any external executor claims or freezes.","A CAS lease is advisory coordination, not permission to backdate or bypass validation."]}
def publish(root,ledger,books,at):
    d=build(root,ledger,books,at);p=root/"reports/automation/reliability.json";p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(encode(d));return d
