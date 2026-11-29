"""Conservative repair projection. Never infer independent verification from a research receipt."""
from collections import Counter
from records import read,utc
from reliability import lease
from supervision import slug

def build(root, execution, supervision, at):
    items={}
    for path in sorted((root/"jobs/research-repair").glob("backlog-*.json")):
        for item in read(path).get("items",[]):
            items[item["id"]]=dict(item,status="OPEN")
    for game in execution.get("games",[]):
        for row in game.get("postgame",[]):
            for stage in row.get("repair_stages",[]):
                pid=row["prediction_id"]
                key=f"{pid}:{stage}"
                items.setdefault(key,{"id":key,"game_id":game["game_id"],"record_id":pid,
                    "stage":stage,"status":"OPEN","source":row.get("receipt_path"),
                    "origin":"execution_quality","requires_independent_verification":True})
    for row in supervision.get("repair_queue",[]):
        if row.get("phase")!="postgame":continue
        for defect in row.get("items",[]):
            pid=row["record_id"];stage=defect["stage"];key=f"{pid}:{stage}"
            item=items.setdefault(key,{"id":key,"game_id":row["game_id"],"record_id":pid,
                "stage":stage,"status":"OPEN","origin":"supervision","requires_independent_verification":True})
            item["audit_path"]=row["audit_path"]
            item["finding"]=defect.get("finding")
            item["repair"]=defect.get("repair")
    for item in items.values():
        pid=item["record_id"]
        if not slug(pid):continue
        claim=lease(root,pid+"-repair",at)
        if claim:item.update(status="CLAIMED",claim=claim)
        for path in sorted((root/"reports/research-supplements"/pid).glob("*.json")):
            try:
                d=read(path)
                if d["record_id"]!=pid or d["game_id"]!=item["game_id"] or utc(d["submitted_at_utc"])>utc(at):continue
                fix=d["repairs"][item["stage"]]
                if not all(isinstance(fix.get(k),str) and fix[k].strip() for k in ("finding","evidence_locator")):continue
                if item.get("source") and d.get("source_receipt_path")!=item["source"]:continue
                item.update(status="SUBMITTED",supplement=str(path.relative_to(root)),
                            unresolved_reason=fix.get("unresolved_reason"))
            except (OSError,ValueError,KeyError,TypeError,AttributeError):continue
    # A validated supervision projection is the only closure authority.
    for row in supervision.get("items",[]):
        if row.get("phase")!="postgame" or not row.get("first_audit"):continue
        try:
            first=read(root/row["first_audit"])
            latest=read(root/row["latest_audit"])
            for stage, verdict in latest["assessment"].items():
                key=f'{row["record_id"]}:{stage}'
                if key not in items:continue
                if latest.get("round")==2 and first["assessment"][stage]["verdict"] in ("omission","unsupported_claim") and verdict["verdict"]=="verified":
                    items[key].update(status="VERIFIED",verification=row["latest_audit"])
                elif latest.get("round")==2 and verdict["verdict"] in ("omission","unsupported_claim"):
                    items[key].update(status="REJECTED",verification=row["latest_audit"])
        except (OSError,ValueError,KeyError,TypeError):continue
    counts=dict(Counter(x["status"] for x in items.values()))
    return {"items":list(items.values()),"open_count":sum(x["status"]!="VERIFIED" for x in items.values()),"counts":counts,
            "status":"verification_projection","note":"Submitted evidence is not verification; expired claims reopen unless evidence exists."}
