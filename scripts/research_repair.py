"""Conservative repair projection. Never infer independent verification from a research receipt."""
from collections import Counter
from records import read

def build(root, execution, supervision):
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
    counts=dict(Counter(x["status"] for x in items.values()))
    return {"items":list(items.values()),"open_count":len(items),"counts":counts,
            "status":"registration_only","note":"No automatic closure or dispatch; independent verification required."}
