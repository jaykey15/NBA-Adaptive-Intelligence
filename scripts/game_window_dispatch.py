"""Existing courtside tick -> existing private PR #3 event. No new polling,
no paid API. A dispatch is a delivery attempt, not a prediction receipt."""
import argparse,hashlib,json,subprocess
from collections import defaultdict
from datetime import timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from records import PROJECT,Ledger,read,now,encode,utc,require
from reliability import lease,receipt_state,review_due_at
from providers import instant

# Operational limits, not forecast parameters. A second delivery is the only retry.
MAX_ATTEMPTS=2
GRACE_MINUTES={"pregame":25,"pretip":10,"postgame":60}
DENSE_THRESHOLD=4
MIN_RETRY_LEAD=8

def outcome_path(key,attempt,at):
    token=hashlib.sha256(f"{key}|{attempt}|{at}".encode()).hexdigest()[:24]
    return "jobs/dispatch-outcomes/"+token+".json"

def outcome(root,key,prior,t,tip):
    """An operational receipt only; never evidence of a frozen forecast."""
    if not prior or not prior.get("outcome_path"):return None
    try:
        at=prior["dispatched_at_utc"];attempt=prior.get("attempt",1)
        path=outcome_path(key,attempt,at)
        if prior["outcome_path"]!=path:return None
        d=read(root/path);checked=utc(d["checked_at_utc"])
        if d["dispatch_key"]!=key or d["attempt"]!=attempt or not utc(at)<=checked<=t:return None
        if d.get("status") not in ("no_material_change","blocked_source","blocked_terminal","capacity","retryable"):return None
        if not isinstance(d.get("reason"),str) or not d["reason"].strip():return None
        if d["status"]=="no_material_change":
            if prior["phase"]!="pretip" or not instant(tip)-timedelta(minutes=25)<=checked<instant(tip):return None
            if sorted(d.get("prediction_ids",[]))!=sorted(prior.get("prediction_ids",[])) or not d.get("prediction_ids"):return None
            if not isinstance(d.get("source_urls"),list) or not d["source_urls"] or not all(isinstance(u,str) and u.startswith("https://") for u in d["source_urls"]):return None
        return d
    except (KeyError,ValueError,TypeError,OSError):return None

def select(root,ledger,books,at,previous,requests=None):
    t=utc(at);requests=receipt_state(root) if requests is None else requests
    sent=dict(previous.get("dispatched",{}));batch=[];bygame=defaultdict(list);states={};coverage={};fresh_books=0
    for p,stamp in ledger.rows["prediction"].values():
        if utc(stamp)<=t and p.get("research",{}).get("variant","production")=="production" and not p.get("synthetic"):
            bygame[p["game_id"]].append((p,stamp))
    def pending(gid,kind,pids=()):
        return any(x["kind"]==kind and x["game_id"]==gid and x["state"]=="pending" and (not pids or x["id"] in pids) for x in requests.values())
    def recent_import_block(gid,phase,prior,extra):
        # Only failures from this dispatch's time window and target, never a historical
        # failure on an old version or another stage. Inactive version is correctable.
        for name,r in requests.items():
            if r.get("game_id")!=gid or r.get("state")!="failed":continue
            kind="review" if phase=="postgame" else "prediction"
            if r.get("kind")!=kind:continue
            if phase=="postgame" and r.get("id") not in extra.get("review_prediction_ids",[]):continue
            try:
                if Path(name).name!=name:continue
                data=read(root/"inbox"/name)["data"]
                when=utc(data["reviewed_at_utc" if kind=="review" else "prediction_created_at_utc"])
                if not utc(prior["dispatched_at_utc"])<=when<=t:continue
            except (KeyError,ValueError,TypeError,OSError):continue
            error=str(r.get("error") or "").lower()
            if "inactive version" in error:continue
            if r.get("classification")=="source_blocked" or "original inputs stale" in error or "original source stale" in error:
                return ("blocked_source",name)
            if r.get("classification")=="terminal":return ("blocked_terminal",name)
        return None
    def packet_readiness(gid,tip,extra):
        # In the deployed research pipeline, do not spend an AI call on a
        # known inadmissible packet. Independently verify the immutable input.
        if not (root/"config/research_pipeline.json").exists():return ("within_age_limit",None)
        try:
            from warehouse import digest
            from research_brief import full_packet_status,make_brief,brief_matches
            item=read(root/"warehouse/research_index.json")["games"][gid]
            meta=item["packet"];path=root/meta["path"]
            if not meta["path"].startswith("match_packets/"+gid+"/") or path.stem!=meta["sha256"] or digest(path.read_bytes())!=path.stem:return ("blocked_packet_integrity",None)
            pkt=read(path)
            if (pkt["game_id"],pkt["scheduled_tipoff_utc"],pkt["home_team"],pkt["away_team"])!=(gid,tip,extra["home_team"],extra["away_team"]):return ("blocked_packet_identity",None)
            cfg=read(root/"config/warehouse.json")
            status=full_packet_status(pkt,at,cfg["max_packet_age_hours"])
            if status!="within_age_limit":return (status,None)
            briefpath=root/item["path"]
            if not item["path"].startswith("research_briefs/"+gid+"/") or digest(briefpath.read_bytes())!=item["sha256"] or not brief_matches(read(briefpath),make_brief(pkt,path.stem)):return ("blocked_brief_integrity",None)
            return (status,pkt["generated_at_utc"])
        except (KeyError,ValueError,TypeError,OSError):return ("blocked_missing_packet_or_brief",None)
    def state(gid,phase,status,**extra):
        states[gid+":"+phase]={"game_id":gid,"phase":phase,"status":status,**extra}
    def add(gid,phase,tip,**extra):
        key=gid+":"+phase+(":"+tip if phase!="postgame" else "")
        task_id=gid+{"pregame":"-initial","pretip":"-lineup","postgame":"-review"}[phase]
        prior=sent.get(key);attempt=1
        # Check actual completion in callers; live leases/pending imports are never redelivered.
        if lease(root,task_id,at):
            state(gid,phase,"claimed");return
        packet_generated=None
        if phase=="pregame":
            readiness,packet_generated=packet_readiness(gid,tip,extra)
            if readiness!="within_age_limit":
                state(gid,phase,"blocked_source",reason=readiness);return
        if prior:
            recovered=bool(phase=="pregame" and packet_generated and utc(packet_generated)>utc(prior["dispatched_at_utc"]))
            receipt=outcome(root,key,prior,t,tip)
            if receipt and receipt["status"]=="no_material_change" and sorted(extra.get("prediction_ids",[]))==sorted(receipt["prediction_ids"]):
                state(gid,phase,"checked_no_change",outcome_path=prior["outcome_path"]);return
            if receipt and receipt["status"] in ("blocked_source","blocked_terminal") and not (receipt["status"]=="blocked_source" and recovered):
                state(gid,phase,receipt["status"],reason=receipt["reason"]);return
            blocked=recent_import_block(gid,phase,prior,extra)
            if blocked and not (blocked[0]=="blocked_source" and recovered):
                state(gid,phase,blocked[0],request=blocked[1]);return
            # A frozen review subset can finish while remaining versions still need work.
            attempt=prior.get("attempt",1)+1
            if attempt>MAX_ATTEMPTS:
                state(gid,phase,"retry_exhausted",attempts=attempt-1);return
            if phase!="postgame" and instant(tip)-t<timedelta(minutes=MIN_RETRY_LEAD):
                state(gid,phase,"insufficient_retry_time");return
            if not receipt and t-utc(prior["dispatched_at_utc"])<timedelta(minutes=GRACE_MINUTES[phase]):
                state(gid,phase,"awaiting_completion",attempts=attempt-1);return
        row={"game_id":gid,"phase":phase,"task_id":task_id,"scheduled_tipoff_utc":tip,"dispatch_key":key,
             "attempt":attempt,"outcome_path":outcome_path(key,attempt,at),**extra}
        batch.append(row);state(gid,phase,"dispatch_due",attempt=attempt)
    games={}
    for book in books:
        if not book.get("source_url") or book.get("coverage_stale") or not book.get("retrieved_at_utc"):continue
        age=t-instant(book["retrieved_at_utc"])
        if not timedelta(0)<=age<=timedelta(minutes=90):continue
        fresh_books+=1
        for gid,g in book["games"].items():
            if not g.get("disposition") and not any(s in g.get("status_text","").lower() for s in ("postpon","cancel","suspend")):games[gid]=g
    # Start dense slates earlier, inside the already authorized T-120 window.
    def versions_before(gid,tip):
        return [(p,s) for p,s in bygame[gid] if utc(s)<instant(tip)]
    unfrozen=[g for gid,g in games.items()
              if gid not in ledger.rows["result"] and g.get("status_code") not in (2,3)
              and timedelta(0)<instant(g["scheduled_tipoff_utc"])-t<=timedelta(minutes=120)
              and not versions_before(gid,g["scheduled_tipoff_utc"])]
    dense=len(unfrozen)>=DENSE_THRESHOLD
    # The owner-approved operational 30-slot trial uses the already legal T-120 window.
    # Outside the trial keep the original sparse/dense behavior. A stale/missing audit
    # cannot make a valid forecast ineligible.
    trial_early=False
    try:
        cfg=read(root/"config/execution_quality.json")
        from execution_quality import cohort_slots
        slots,_=cohort_slots(root,{},at,cfg)
        trial_early=(t>=utc(cfg["start_utc"]) and len(slots)<cfg["target_games"] and cfg.get("initial_dispatch_window_minutes")==120)
    except (OSError,ValueError,KeyError,TypeError,AttributeError):pass
    initial_minutes=120 if dense or trial_early else 60
    for gid,g in sorted(games.items(),key=lambda x:(x[1]["scheduled_tipoff_utc"],x[0])):
        tip=g["scheduled_tipoff_utc"];until=instant(tip)-t
        result=ledger.rows["result"].get(gid)
        actual=result[0]["actual_tipoff_utc"] if result else tip
        versions=versions_before(gid,actual)
        started=bool(result) or g.get("status_code") in (2,3) or until<=timedelta(0)
        if versions:state(gid,"pregame","frozen",prediction_ids=[p["prediction_id"] for p,_ in versions])
        elif started:
            key = gid+":pregame:"+tip
            prior = sent.get(key)
            receipts = []
            if prior:
                for item in prior.get("history",[])+[prior]:
                    rec = outcome(root,key,item,t,tip)
                    if rec:
                        receipts.append(rec["status"])
            state(gid,"pregame","missed",prior_dispatch_record=bool(prior),
                  last_dispatch_utc=prior.get("dispatched_at_utc") if prior else None,dispatch_attempts=prior.get("attempt",1) if prior else 0,
                  outcomes=receipts,transport_status=("no_matching_dispatch" if not prior else
                  "outcome_without_freeze" if receipts else "no_outcome_or_freeze"))
        elif until>timedelta(minutes=initial_minutes):state(gid,"pregame","scheduled")
        if started:
            if not versions:state(gid,"pretip","not_applicable_no_initial")
            elif any(instant(tip)-timedelta(minutes=25)<=utc(p["data_cutoff_utc"])<instant(actual) for p,_ in versions):
                state(gid,"pretip","frozen_recent")
            else:
                key=gid+":pretip:"+tip;prior=sent.get(key)
                checked=outcome(root,key,prior,t,tip)
                if checked and checked["status"]=="no_material_change" and sorted(checked["prediction_ids"])==sorted(p["prediction_id"] for p,_ in versions):
                    state(gid,"pretip","checked_no_change",outcome_path=prior["outcome_path"])
                else:state(gid,"pretip","missed")
            continue
        already_dispatched=gid+":pregame:"+tip in sent
        if until>timedelta(minutes=initial_minutes) and not versions and not (already_dispatched and until<=timedelta(minutes=120)):continue
        if not versions:
            if pending(gid,"prediction"):state(gid,"pregame","pending_import")
            else:add(gid,"pregame",tip,home_team=g["home_team"],away_team=g["away_team"])
        elif until<=timedelta(minutes=25):
            if any(utc(p["data_cutoff_utc"])>=instant(tip)-timedelta(minutes=25) for p,_ in versions):
                state(gid,"pretip","frozen_recent")
            elif pending(gid,"prediction"):state(gid,"pretip","pending_import")
            elif lease(root,gid+"-initial",at):state(gid,"pretip","claimed_initial")
            else:add(gid,"pretip",tip,home_team=g["home_team"],away_team=g["away_team"],prediction_ids=[p["prediction_id"] for p,_ in versions])
    # Under heavy pregame load, use existing later ticks for non-urgent reviews.
    busy=sum(x["phase"]=="pregame" and x["status"] in ("dispatch_due","awaiting_completion","claimed","pending_import") for x in states.values())>=DENSE_THRESHOLD
    # Result-backed review backlog is not limited to today's slate.
    shadow_path=root/"reports/automation/handoff.json"
    shadow=read(shadow_path).get("quantitative_shadow",{}) if shadow_path.exists() else {}
    for gid,(result,stamp) in sorted(ledger.rows["result"].items()):
        if utc(stamp)>t or result.get("synthetic"):continue
        eligible=[(p,s) for p,s in bygame[gid] if utc(s)<utc(result["actual_tipoff_utc"])]
        missing=[p["prediction_id"] for p,s in eligible if p["prediction_id"] not in ledger.rows["review"] or utc(ledger.rows["review"][p["prediction_id"]][1])>t]
        ready=[x["stage"] for x in shadow.get("items",[]) if x["game_id"]==gid and x["status"]=="numeric_review_ready" and instant(x["result_receipt_utc"])<=t]
        shadow_needed=bool(ready and not (root/"reports/quantitative/shadow"/gid/"ai-feedback.md").exists())
        if not missing and not shadow_needed:
            if eligible:state(gid,"postgame","reviewed")
            continue
        if missing and (pending(gid,"review",missing) or any(lease(root,pid+"-review",at) for pid in missing)):
            state(gid,"postgame","pending_or_claimed");continue
        due=review_due_at(result,stamp)
        if t<due:
            state(gid,"postgame","waiting_media",review_not_before_utc=due.isoformat().replace("+00:00","Z"));continue
        if busy and t-utc(stamp)<timedelta(hours=18):
            state(gid,"postgame","deferred_for_pregame");continue
        tip=eligible[0][0]["scheduled_tipoff_utc"] if eligible else result["actual_tipoff_utc"]
        add(gid,"postgame",tip,home_team=result["home_team"],away_team=result["away_team"],review_prediction_ids=missing,shadow_feedback_stages=ready if shadow_needed else [],result_receipt_utc=stamp,review_not_before_utc=due.isoformat().replace("+00:00","Z"))
    # A bounded repair-only event uses the existing PR transport, never a new timer.
    repair_batch=[]
    if not batch and not any(x["phase"] in ("pregame","pretip") and x["status"] in ("claimed","awaiting_completion","pending_import","claimed_initial") for x in states.values()):
        try:
            handoff=read(root/"reports/automation/handoff.json")
            candidates=defaultdict(list)
            from research_repair import build as repair_projection
            current_repair=repair_projection(root,handoff.get("execution_quality",{}),handoff.get("supervision",{}),at)
            for item in current_repair.get("items",[]):
                if item.get("status")=="OPEN":
                    candidates[item["record_id"]].append(item)
            for pid,items in sorted(candidates.items()):
                key=pid+":repair";prior=sent.get(key)
                if pid not in ledger.rows["review"] or lease(root,pid+"-repair",at):continue
                attempt=1 if not prior else prior.get("attempt",1)+1
                if attempt>MAX_ATTEMPTS:continue
                if prior and t-utc(prior["dispatched_at_utc"])<timedelta(hours=2):continue
                row={"record_id":pid,"game_id":items[0]["game_id"],"task_id":pid+"-repair",
                     "dispatch_key":key,"attempt":attempt,"items":items}
                repair_batch.append(row)
                sent[key]={"dispatched_at_utc":at,"game_id":row["game_id"],"phase":"repair",
                           "task_id":row["task_id"],"attempt":attempt}
                break
        except (OSError,ValueError,KeyError,TypeError):pass
    batch.sort(key=lambda a:({"pregame":0,"pretip":1,"postgame":2}[a["phase"]],a["scheduled_tipoff_utc"],a["game_id"]))
    for x in batch:
        key=x["dispatch_key"];prior=sent.get(key,{})
        sent[key]={"dispatched_at_utc":at,"game_id":x["game_id"],"phase":x["phase"],"task_id":x["task_id"],
                   "attempt":x["attempt"],"outcome_path":x["outcome_path"],
                   "prediction_ids":x.get("prediction_ids",[]),
                   "history":prior.get("history",[])+([{"dispatched_at_utc":prior["dispatched_at_utc"],"attempt":prior.get("attempt",1),"outcome_path":prior.get("outcome_path")}] if prior else [])}
    for gid,g in games.items():
        day=instant(g["scheduled_tipoff_utc"]).astimezone(ZoneInfo("Asia/Shanghai")).date().isoformat()
        d=coverage.setdefault(day,{"scheduled":0,"frozen":0,"missed":0,"not_frozen_yet":0})
        d["scheduled"]+=1
        status=states.get(gid+":pregame",{}).get("status")
        d["frozen" if status=="frozen" else "missed" if status=="missed" else "not_frozen_yet"]+=1
    return {"version":1,"kind":"repair_only" if repair_batch else "due_games","repair_batch":repair_batch,"generated_at_utc":at,"dispatched":sent,"batch":batch,
            "capacity":{"dense_slate":dense,"trial_early_dispatch":trial_early,"initial_window_minutes":initial_minutes,"unfrozen_next_120":len(unfrozen)},
            "reconciliation":{"fresh_schedule_books":fresh_books,"daily":coverage,"phases":states}}

def main():
    p=argparse.ArgumentParser();p.add_argument("--previous",type=Path,required=True);p.add_argument("--output",type=Path,required=True);p.add_argument("--report",type=Path);a=p.parse_args()
    prev=read(a.previous);require(prev["version"]==1 and isinstance(prev["dispatched"],dict),"unknown transport manifest")
    at=now();cfg=read(PROJECT/"config/operations.json");day=utc(at).astimezone(ZoneInfo(cfg["timezone"])).date()
    paths=[PROJECT/"schedules"/((day+timedelta(days=i)).isoformat()+".json") for i in (-1,0,1)]
    led=Ledger(PROJECT).load();require(not led.synthetic,"real ledger required")
    out=select(PROJECT,led,[read(x) for x in paths if x.exists()],at,prev)
    from ai_final import dispatch_links
    dispatch_links(out)
    report={"generated_at_utc":at,"capacity":out["capacity"],"reconciliation":out["reconciliation"],
            "delivery_candidates":len(out["batch"]),"repair_delivery_candidates":len(out.get("repair_batch",[])),"note":"Candidate delivery is not completion; actual freeze and review ledger remains authoritative."}
    for key, item in out["reconciliation"]["phases"].items():
        if item.get("prior_dispatch_record") and item["status"]=="missed":
            print(f"::warning::Dispatched without eligible freeze: {key}")
        if item["phase"] == "pregame" and item["status"] in ("blocked_source","retry_exhausted","insufficient_retry_time"):
            print(f"::warning::Initial freeze still missing for {key}: {item['status']}")
    if a.report:
        a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_bytes(encode(report))
    print("Dispatch reconciliation: "+json.dumps(report,ensure_ascii=False,sort_keys=True))
    if not out["batch"] and not out.get("repair_batch"):print("No newly due NBA work; no event.");return
    out["main_sha"]=subprocess.check_output(["git","rev-parse","HEAD"],cwd=PROJECT,text=True).strip()
    a.output.write_bytes(encode(out));print("New due-game batch: "+str(len(out["batch"])))
if __name__=="__main__":main()
