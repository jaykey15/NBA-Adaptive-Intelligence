"""Existing courtside tick -> existing private PR #3 event. No new polling,
no paid API. A dispatch is a delivery attempt, not a prediction receipt."""
import argparse,json,subprocess
from collections import defaultdict
from datetime import timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from records import PROJECT,Ledger,read,now,encode,utc,require
from reliability import lease,receipt_state
from providers import instant

def select(root,ledger,books,at,previous,requests=None):
    t=utc(at);requests=receipt_state(root) if requests is None else requests
    sent=dict(previous.get("dispatched",{}));batch=[];bygame=defaultdict(list)
    for p,stamp in ledger.rows["prediction"].values():
        if utc(stamp)<=t and p.get("research",{}).get("variant","production")=="production" and not p.get("synthetic"):
            bygame[p["game_id"]].append((p,stamp))
    def pending(gid,kind,pids=()):
        return any(x["kind"]==kind and x["game_id"]==gid and x["state"]=="pending" and (not pids or x["id"] in pids) for x in requests.values())
    def add(gid,phase,tip,**extra):
        key=gid+":"+phase+(":"+tip if phase!="postgame" else "")
        if key in sent:return
        # A prior unexpired lease or pending import is never another dispatch.
        task_id=gid+{"pregame":"-initial","pretip":"-lineup","postgame":"-review"}[phase]
        if lease(root,task_id,at):return
        row={"game_id":gid,"phase":phase,"task_id":task_id,"scheduled_tipoff_utc":tip,"dispatch_key":key,**extra}
        batch.append(row)
    games={}
    for book in books:
        if not book.get("source_url") or book.get("coverage_stale") or not book.get("retrieved_at_utc"):continue
        age=t-instant(book["retrieved_at_utc"])
        if not timedelta(0)<=age<=timedelta(minutes=90):continue
        for gid,g in book["games"].items():
            if not g.get("disposition") and not any(s in g.get("status_text","").lower() for s in ("postpon","cancel","suspend")):games[gid]=g
    for gid,g in sorted(games.items(),key=lambda x:(x[1]["scheduled_tipoff_utc"],x[0])):
        if gid in ledger.rows["result"] or g.get("status_code") in (2,3):continue
        tip=g["scheduled_tipoff_utc"];until=instant(tip)-t
        if not timedelta(0)<until<=timedelta(minutes=60):continue
        versions=[(p,s) for p,s in bygame[gid] if utc(s)<instant(tip)]
        if not versions:
            if not pending(gid,"prediction"):add(gid,"pregame",tip,home_team=g["home_team"],away_team=g["away_team"])
        elif until<=timedelta(minutes=25) and not pending(gid,"prediction") and not lease(root,gid+"-initial",at):
            if not any(utc(p["data_cutoff_utc"])>=instant(tip)-timedelta(minutes=25) for p,_ in versions):
                add(gid,"pretip",tip,home_team=g["home_team"],away_team=g["away_team"],prediction_ids=[p["prediction_id"] for p,_ in versions])
    # Result-backed review backlog is not limited to today's slate.
    shadow_path=root/"reports/automation/handoff.json"
    shadow=read(shadow_path).get("quantitative_shadow",{}) if shadow_path.exists() else {}
    for gid,(result,stamp) in sorted(ledger.rows["result"].items()):
        if utc(stamp)>t or result.get("synthetic"):continue
        eligible=[(p,s) for p,s in bygame[gid] if utc(s)<utc(result["actual_tipoff_utc"])]
        missing=[p["prediction_id"] for p,s in eligible if p["prediction_id"] not in ledger.rows["review"]]
        ready=[x["stage"] for x in shadow.get("items",[]) if x["game_id"]==gid and x["status"]=="numeric_review_ready" and instant(x["result_receipt_utc"])<=t]
        shadow_needed=bool(ready and not (root/"reports/quantitative/shadow"/gid/"ai-feedback.md").exists())
        if not missing and not shadow_needed:continue
        if missing and (pending(gid,"review",missing) or any(lease(root,pid+"-review",at) for pid in missing)):continue
        tip=eligible[0][0]["scheduled_tipoff_utc"] if eligible else result["actual_tipoff_utc"]
        add(gid,"postgame",tip,home_team=result["home_team"],away_team=result["away_team"],review_prediction_ids=missing,shadow_feedback_stages=ready if shadow_needed else [],result_receipt_utc=stamp)
    batch.sort(key=lambda a:({"pregame":0,"pretip":1,"postgame":2}[a["phase"]],a["scheduled_tipoff_utc"],a["game_id"]))
    for x in batch:sent[x["dispatch_key"]]={"dispatched_at_utc":at,"game_id":x["game_id"],"phase":x["phase"],"task_id":x["task_id"]}
    return {"version":1,"kind":"due_games","generated_at_utc":at,"dispatched":sent,"batch":batch}

def main():
    p=argparse.ArgumentParser();p.add_argument("--previous",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    prev=read(a.previous);require(prev["version"]==1 and isinstance(prev["dispatched"],dict),"unknown transport manifest")
    at=now();cfg=read(PROJECT/"config/operations.json");day=utc(at).astimezone(ZoneInfo(cfg["timezone"])).date()
    paths=[PROJECT/"schedules"/((day+timedelta(days=i)).isoformat()+".json") for i in (-1,0,1)]
    led=Ledger(PROJECT).load();require(not led.synthetic,"real ledger required")
    out=select(PROJECT,led,[read(x) for x in paths if x.exists()],at,prev)
    if not out["batch"]:print("No newly due NBA work; no event.");return
    out["main_sha"]=subprocess.check_output(["git","rev-parse","HEAD"],cwd=PROJECT,text=True).strip()
    a.output.write_bytes(encode(out));print("New due-game batch: "+str(len(out["batch"])))
if __name__=="__main__":main()
