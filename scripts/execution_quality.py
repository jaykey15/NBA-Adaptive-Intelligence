"""Non-blocking execution receipts for existing research stages, not a new predictor.
Checks artifact binding and attempted coverage, NOT truth of attributed reasoning or external search.
Missing or invalid receipts remain visible; no forecast/review admission or automatic retry changes.
"""
from collections import Counter,defaultdict
from datetime import timedelta
from pathlib import Path
import re
from records import read,utc
from research_brief import ptr
from reliability import review_due_at
from live_readiness import readiness

BASE="reports/automation/execution"
STAGES={
 "pregame":("01_data_audit","02_team_strength","03_player_lineup","04_tactical_matchup","05_schedule_context","06_media_intelligence","07_probability_model","08_blowout_analysis","09_adversarial_review","10_final_synthesis","knowledge_reuse"),
 "live":("current_score_clock","completed_period_comparison","hypothesis_and_counterevidence","remaining_path"),
 "postgame":("result_and_numeric","players_and_quarters","home_tactics_coach_lineup","away_tactics_coach_lineup","home_key_plays","away_key_plays","home_role_and_fallback","away_role_and_fallback","home_media","away_media","pressure_and_evidence_review","error_attribution","knowledge_and_next_test")
}
STATUS={"completed","evidence_insufficient","partial","not_executed"}
OUTCOMES={"found","searched_no_relevant","unavailable","not_yet_released","conflict"}
# Reuse existing formal fields; no new mandatory forecast or review schema.
PRED={
 "01_data_audit":("/data_utilization","/matchup_scope","/research/audit"),
 "02_team_strength":("/team_form","/research/windows","/research/sections/team_strength"),
 "03_player_lineup":("/player_projections","/projected_lineups","/role_transition","/research/sections/personnel"),
 "04_tactical_matchup":("/key_matchup_hypotheses","/research/sections/tactics","/evidence_trace"),
 "05_schedule_context":("/schedule_context","/research/sections/schedule"),
 "06_media_intelligence":("/media_intelligence",),
 "07_probability_model":("/home_win_probability","/projected_margin","/projected_total","/research/sections/prediction","/evidence_trace/margin_accounting"),
 "08_blowout_analysis":("/blowout_analysis","/research/original_scenarios"),
 "09_adversarial_review":("/research/sections/counterargument","/pressure_test_scenarios","/research/original_scenarios"),
 "10_final_synthesis":("/projected_home_score","/projected_away_score","/quarter_projections","/research/sections/conclusion","/primary_risk_factors"),
 "knowledge_reuse":("/evidence_trace","/research/sections","/source_references")
}
REVIEW={
 "result_and_numeric":("/assessment/winner","/assessment/score","/assessment/margin","/assessment/total"),
 "players_and_quarters":("/assessment/players","/assessment/quarters"),
 "home_tactics_coach_lineup":("/assessment/tactics","/assessment/players","/assessment/quarters"),
 "away_tactics_coach_lineup":("/assessment/tactics","/assessment/players","/assessment/quarters"),
 "home_key_plays":("/assessment/tactics","/evidence_review"),
 "away_key_plays":("/assessment/tactics","/evidence_review"),
 "home_role_and_fallback":("/role_transition_review","/assessment/tactics","/hypothesis_checks"),
 "away_role_and_fallback":("/role_transition_review","/assessment/tactics","/hypothesis_checks"),
 "home_media":("/media_intelligence/teams",),
 "away_media":("/media_intelligence/teams",),
 "pressure_and_evidence_review":("/scenario_checks","/original_scenario_checks","/evidence_review","/hypothesis_checks"),
 "error_attribution":("/errors","/assessment"),
 "knowledge_and_next_test":("/evidence_review","/assessment","/hypothesis_checks")
}
def nonblank(x):return isinstance(x,str) and bool(x.strip())
def slug(x):return isinstance(x,str) and re.fullmatch(r"[A-Za-z0-9_-]{1,128}",x)
def scalar(x):return x is not None and not isinstance(x,(dict,list)) and (not isinstance(x,str) or bool(x.strip()))
def ts(x):return utc(x)
def stamp(x):return x.isoformat().replace("+00:00","Z")
def prefix(path,allowed):return any(path==p or path.startswith(p+"/") for p in allowed)

def valid_attempt(a,teams,stage,checked,cutoff):
    try:
        side=teams[0] if stage.startswith("home_") else teams[1] if stage.startswith("away_") else None
        return (isinstance(a,dict) and a.get("team") in ({side} if side else set(teams)|{"both"}) and
                nonblank(a["query_or_page"]) and nonblank(a["detail"]) and a["outcome"] in OUTCOMES and
                ts(a["checked_at_utc"])<=min(checked,cutoff))
    except (ValueError,TypeError,KeyError,AttributeError):return False

def media_attempt_coverage(phase,stage,docs,teams,cutoff):
    """Reuse mandatory actual media phase checks, not a generic failed search assertion."""
    if phase=="pregame" and stage=="06_media_intelligence":
        doc=docs["prediction"];sides=teams
        required={"previous_game_postgame","practice_shootaround","current_pregame","latest_team_news"}
    elif phase=="postgame" and stage in ("home_media","away_media"):
        doc=docs["review"];sides=(teams[0 if stage=="home_media" else 1],)
        required={"postgame_coach","postgame_player","postgame_team_news","independent_reporting"}
    else:return None
    media={x["team"]:x for x in doc.get("media_intelligence",{}).get("teams",[])}
    checks_complete=True;interviews_complete=True;gap=False
    for side in sides:
        m=media.get(side,{})
        checks=m.get("phase_checks",[])
        try:
            valid=[c for c in checks if c.get("status") in OUTCOMES and nonblank(c.get("query_or_page")) and nonblank(c.get("detail")) and ts(c["checked_at_utc"])<=cutoff]
            checks_complete &= {c["phase"] for c in valid}==required and len(valid)==len(required)
            gap |= any(c["status"]!="found" for c in valid)
            items=m.get("items",[])
            roles={i.get("role") for i in items if i.get("evidence_type") in ("direct_statement","attributed_reporting") and i.get("event_time_status")=="confirmed" and i.get("source_ids")}
            interviews_complete &= {"coach","player"}<=roles
            gap |= not {"coach","player"}<=roles
        except (ValueError,KeyError,TypeError,AttributeError):
            checks_complete=False;interviews_complete=False
    return checks_complete,interviews_complete,gap

def get_event(root,e,cache):
    p=e.get("path","")
    if not isinstance(p,str) or not re.fullmatch(r"live/events/[A-Za-z0-9_.-]+\.jsonl",p):return None
    if p not in cache:
        import json
        cache[p]={}
        with (root/p).open(encoding="utf-8") as stream:
            for line in stream:
                row=json.loads(line)
                if row.get("event_id") and row.get("revision"):
                    cache[p][(row["event_id"],row["revision"])]=row
    return cache[p].get((e.get("event_id"),e.get("revision")))

def anchor(root,e,docs,stage,phase,gid,teams,cutoff,cache):
    try:
        kind=e["artifact"];path=e["pointer"]
        if not isinstance(path,str) or not path.startswith("/") or path=="/":return False
        doc=get_event(root,e,cache) if kind=="event" else docs.get(kind)
        if not doc or doc.get("game_id")!=gid or doc.get("synthetic"):return False
        if kind=="event":
            if phase=="pregame" or not path.startswith("/action/") or ts(doc["retrieved_at_utc"])>cutoff:return False
            side=teams[0] if stage.startswith("home_") else teams[1] if stage.startswith("away_") else None
            if side and doc.get("action",{}).get("teamTricode")!=side:return False
        elif kind=="prediction":
            if phase=="pregame" and not prefix(path,PRED[stage]):return False
            if phase=="live" and stage=="completed_period_comparison" and not prefix(path,("/quarter_projections","/live_contract")):return False
        elif kind=="review":
            if phase!="postgame" or not prefix(path,REVIEW[stage]):return False
            if stage in ("home_media","away_media"):
                parts=path.split("/")
                if len(parts)<5:return False
                team=doc["media_intelligence"]["teams"][int(parts[3])]
                if team["team"]!=teams[0 if stage=="home_media" else 1]:return False
        elif kind=="result":
            if phase!="postgame":return False
        elif kind=="observation":
            if phase=="pregame" or ts(doc["retrieved_at_utc"])>cutoff:return False
        else:return False
        if not scalar(ptr(doc,path)):return False
        ids=e.get("source_ids",[])
        if not isinstance(ids,list) or any(not isinstance(i,str) for i in ids):return False
        refs={x.get("source_id") for x in doc.get("source_references",[])}
        return set(ids)<=refs and (not refs or bool(ids))
    except (OSError,ValueError,TypeError,KeyError,IndexError,AttributeError):return False

def duplicated_team_findings(items):
    """Exact duplicate substantive team findings are a review-quality warning, not proof of false facts."""
    groups=defaultdict(list)
    for stage in ("home_tactics_coach_lineup","away_tactics_coach_lineup","home_role_and_fallback","away_role_and_fallback"):
        row=items.get(stage,{})
        if isinstance(row,dict) and row.get("status") in ("completed","partial") and nonblank(row.get("finding")):
            groups[" ".join(row["finding"].split())].append(stage)
    return {stage for stages in groups.values() if len(stages)>1 for stage in stages}

def receipt(root,d,phase,gid,rid,docs,teams,at,cutoff,cache):
    """Audit rather than accept a self-declared overall status; missing rows fail visibly."""
    issues=[];states={};claimed_invalid=0
    try:
        checked=ts(d["checked_at_utc"])
        if (d["version"]!="1.0" or d["phase"]!=phase or d["game_id"]!=gid or d["record_id"]!=rid or
            checked>ts(at) or d.get("teams")!=list(teams) or d.get("synthetic")):raise ValueError("identity/time mismatch")
        if phase=="pregame" and checked>cutoff:raise ValueError("late pregame attestation")
        if phase=="live":
            o=docs["observation"]
            if checked<ts(o["retrieved_at_utc"]) or checked>=cutoff:raise ValueError("not contemporaneous")
        items=d["stages"]
        if not isinstance(items,dict):raise ValueError("stage object missing")
    except (ValueError,TypeError,KeyError,AttributeError):
        items=d.get("stages",{}) if isinstance(d,dict) else {}
        claims=sum(isinstance(v,dict) and v.get("status")=="completed" for v in items.values()) if isinstance(items,dict) else 0
        return {"status":"invalid_receipt","stages":dict.fromkeys(STAGES[phase],"not_executed"),"issues":["invalid receipt identity, time or shape"],"unsupported_completion_claims":claims,"repair_stages":list(STAGES[phase]),"attempt_coverage":0.0}
    duplicates=duplicated_team_findings(items) if phase=="postgame" else set()
    for stage in STAGES[phase]:
        r=items.get(stage,{})
        if not isinstance(r,dict):r={}
        status=r.get("status","not_executed")
        if not isinstance(status,str) or status not in STATUS:status="not_executed"
        evidence=r.get("evidence",[]);attempts=r.get("attempts",[])
        if not isinstance(evidence,list):evidence=[]
        if not isinstance(attempts,list):attempts=[]
        good=[e for e in evidence if isinstance(e,dict) and anchor(root,e,docs,stage,phase,gid,teams,min(checked,cutoff),cache)]
        searched=[a for a in attempts if valid_attempt(a,teams,stage,checked,cutoff)]
        valid=nonblank(r.get("finding")) and len(good)==len(evidence) and len(searched)==len(attempts)
        media=media_attempt_coverage(phase,stage,docs,teams,min(checked,cutoff))
        if status=="completed":
            valid=valid and bool(good)
            # A current scoreboard conclusion must be bound to the actual contemporaneous observation.
            if phase=="live" and stage=="current_score_clock":
                actual_pointers={e["pointer"] for e in good if e["artifact"]=="observation"}
                valid=valid and {"/sides/home/score","/sides/away/score","/game_clock"}<=actual_pointers and readiness(docs["observation"],d["checked_at_utc"])["usable_for_current_live_analysis"]
            if phase=="live" and stage=="completed_period_comparison":
                valid=valid and any(e["artifact"]=="prediction" for e in good) and any(e["artifact"]=="observation" and "/periods/" in e["pointer"] for e in good)
            # Key-play completion requires an actual located PBP event; if unavailable, mark the gap.
            if phase=="postgame" and stage.endswith("_key_plays"):
                valid=valid and len({e.get("event_id") for e in good if e["artifact"]=="event"})>=2
            if media is not None:valid=valid and media[0] and media[1]
            if stage in duplicates:valid=False
            if not valid:claimed_invalid+=1
        elif status=="evidence_insufficient":
            valid=valid and (media[0] and media[2] if media is not None else bool(searched) and any(a["outcome"]!="found" for a in searched))
            if phase=="pregame" and stage=="knowledge_reuse":valid=valid and set(teams)<={a["team"] for a in searched}
        elif status=="partial":valid=valid and bool(good or searched)
        else:valid=True
        if not valid:
            issues.append(stage+": unsupported "+status)
            status="partial" if good or searched else "not_executed"
        if stage in duplicates:issues.append(stage+": duplicated substantive team finding; distinct analysis required")
        states[stage]=status
    if set(items)-set(STAGES[phase]):issues.append("unexpected stage names")
    pending=[k for k,v in states.items() if v in ("partial","not_executed")]
    return {"status":"needs_correction" if pending or issues else "coverage_documented","stages":states,"issues":issues,
            "unsupported_completion_claims":claimed_invalid,"repair_stages":pending,
            "attempt_coverage":sum(v in ("completed","evidence_insufficient") for v in states.values())/len(states),
            "evidence_complete":all(v=="completed" for v in states.values())}

def audit_record(root,phase,gid,rid,docs,teams,at,cutoff,cache):
    if not slug(gid) or not slug(rid):return {"status":"invalid_identity","stages":dict.fromkeys(STAGES[phase],"not_executed")}
    folder=root/BASE/gid/phase/rid
    candidates=[]
    for p in sorted(folder.glob("*.json")):
        try:
            d=read(p);when=ts(d["checked_at_utc"])
            if when<=ts(at):candidates.append((when,p,d))
        except (ValueError,TypeError,KeyError,AttributeError,OSError):
            candidates.append((ts(at),p,{}))
    if not candidates:return {"status":"missing_receipt","stages":dict.fromkeys(STAGES[phase],"not_executed"),"repair_stages":list(STAGES[phase]),"unsupported_completion_claims":0,"attempt_coverage":0.0}
    when,p,d=max(candidates,key=lambda x:(x[0],str(x[1])))
    out=receipt(root,d,phase,gid,rid,docs,teams,at,cutoff,cache)
    out["receipt_path"]=p.relative_to(root).as_posix()
    # Keep earlier attempts immutable and visible; don't hide unsupported claims by appending a correction.
    out["receipt_attempts"]=len(candidates)
    out["prior_unsupported_completion_claims"]=sum(receipt(root,x,phase,gid,rid,docs,teams,at,cutoff,cache)["unsupported_completion_claims"] for _,q,x in candidates if q!=p)
    return out

def cohort_slots(root,books,at,cfg):
    t=ts(at);start=ts(cfg['start_utc'])
    # Use archived books, not just today's rolling window; missing date coverage is explicit.
    allbooks={}
    for p in sorted((root/"schedules").glob("????-??-??.json")):
        try:allbooks[p.stem]=read(p)
        except (OSError,ValueError):allbooks[p.stem]={"coverage_stale":True}
    allbooks.update(books);games={};gaps=[]
    from zoneinfo import ZoneInfo
    zone=ZoneInfo("Asia/Shanghai")
    day=start.astimezone(zone).date();end=t.astimezone(zone).date()
    while day<=end:
        key=day.isoformat();b=allbooks.get(key,{})
        if not b.get("source_url") or b.get("coverage_stale"):gaps.append(key)
        day+=timedelta(days=1)
    for b in allbooks.values():
        if not b.get("source_url"):continue
        for gid,g in b.get("games",{}).items():
            if g.get("disposition") or any(s in g.get("status_text","").lower() for s in ("postpon","cancel","suspend")):continue
            tip=ts(g["scheduled_tipoff_utc"])
            if start<=tip<=t:games[gid]=g
    slots=sorted(games.items(),key=lambda x:(ts(x[1]["scheduled_tipoff_utc"]),x[0]))[:cfg["target_games"]]
    if len(slots)==cfg["target_games"]:
        last_day=ts(slots[-1][1]["scheduled_tipoff_utc"]).astimezone(zone).date().isoformat()
        gaps=[d for d in gaps if d<=last_day]
    return slots,gaps

def compare_existing_baselines(root,ledger,rows,at,model="efficiency"):
    """Reuse actual independently archived predictions; no model or historical backfill.
    Same immutable statistics packet, baseline cutoff no later than AI, both pretip.
    Not an equal-information experiment or proof of causal AI increment.
    """
    import hashlib,math
    from statistics import fmean
    counts=Counter();pairs=[]
    for row in rows:
        gid=row["game_id"]
        if not row.get("verified_result") or not row.get("pregame"):continue
        r,known=ledger.rows["result"][gid];tip=ts(r["actual_tipoff_utc"])
        if ts(known)>ts(at):continue
        counts["result_and_ai_games"]+=1
        ids=[x["prediction_id"] for x in row["pregame"]]
        pid=min(ids,key=lambda k:ts(ledger.rows["prediction"][k][1]))
        p,freeze=ledger.rows["prediction"][pid]
        path_candidates=sorted((root/"warehouse/quant_forecasts"/gid).glob("*.json"))
        if len(path_candidates)!=1:
            counts["missing_or_ambiguous_baseline"]+=1;continue
        path=path_candidates[0]
        try:
            q=read(path);rp=root/"warehouse/quant_receipts"/gid/path.name
            receipt=read(rp);sha=hashlib.sha256(path.read_bytes()).hexdigest()
            if sha!=path.stem or receipt["forecast_sha256"]!=sha or receipt["source_path"]!=path.relative_to(root).as_posix():
                counts["invalid_baseline_receipt"]+=1;continue
            v=q["models"].get(model)
            if not v:counts[model+"_unavailable"]+=1;continue
            if not (q["game_id"]==gid and (q["home_team"],q["away_team"])==(p["home_team"],p["away_team"])==(r["home_team"],r["away_team"]) and
                ts(q["data_cutoff_utc"])<=ts(q["created_at_utc"])<=ts(receipt["remote_readback_at_utc"])<tip and
                ts(q["data_cutoff_utc"])<=ts(p["data_cutoff_utc"])<=ts(freeze)<tip):
                counts["identity_or_timing_mismatch"]+=1;continue
            if not p.get("data_utilization",{}).get("packet_sha256") or v.get("packet_sha256")!=p["data_utilization"]["packet_sha256"]:
                counts["different_packet"]+=1;continue
            h,a=r["final_score"]["home"],r["final_score"]["away"];y=int(h>a)
            ai=(p["projected_margin"],p["projected_total"],p["home_win_probability"])
            base=(v["margin"],v["total"],v["home_probability"])
            if not all(isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x) for x in ai+base) or not 0<=ai[2]<=1 or not 0<=base[2]<=1:
                counts["missing_numeric_fields"]+=1;continue
            ae=(abs(ai[0]-(h-a)),abs(ai[1]-(h+a)),(ai[2]-y)**2)
            be=(abs(base[0]-(h-a)),abs(base[1]-(h+a)),(base[2]-y)**2)
            pairs.append({"game_id":gid,"prediction_id":pid,"baseline_path":path.relative_to(root).as_posix(),
                "ai_cutoff_utc":p["data_cutoff_utc"],"baseline_cutoff_utc":q["data_cutoff_utc"],"same_cutoff":ts(q["data_cutoff_utc"])==ts(p["data_cutoff_utc"]),
                "ai_errors":dict(zip(("margin_mae","total_mae","brier"),ae)),"baseline_errors":dict(zip(("margin_mae","total_mae","brier"),be))})
        except (OSError,ValueError,KeyError,TypeError,AttributeError):
            counts["invalid_or_missing_baseline"]+=1
    def summarize(ps):
        return {"n":len(ps),"metrics":{k:{"ai":fmean(x["ai_errors"][k] for x in ps) if ps else None,
            "baseline":fmean(x["baseline_errors"][k] for x in ps) if ps else None,
            "paired_delta_ai_minus_baseline":fmean(x["ai_errors"][k]-x["baseline_errors"][k] for x in ps) if ps else None}
            for k in ("margin_mae","total_mae","brier")}}
    return {"status":"descriptive_only" if pairs else "no_eligible_pairs","eligibility_counts":dict(counts),
        "same_packet_baseline_no_later_cutoff":summarize(pairs),"exact_same_cutoff_subset":summarize([x for x in pairs if x["same_cutoff"]]),
        "pairs":pairs,"note":"First eligible AI versus independently frozen efficiency baseline. Different cutoff/extra information can explain differences; no causal claim, no market advantage, no independent 300-game test."}

def build(root,ledger,books,observations,at):
    cp=root/"config/execution_quality.json"
    if not cp.exists():return {"status":"not_enabled"}
    cfg=read(cp);t=ts(at);start=ts(cfg["start_utc"]);cache={}
    slots,gaps=cohort_slots(root,books,at,cfg)
    preds=defaultdict(list)
    for pid,(p,when) in ledger.rows["prediction"].items():
        if not p.get("synthetic") and p.get("research",{}).get("variant","production")=="production" and ts(when)<=t:
            preds[p["game_id"]].append((pid,p,when))
    obs=defaultdict(list)
    for oid,o in observations.items():
        if not o.get("synthetic") and o.get("game_status")==2 and ts(o["retrieved_at_utc"])<=t:
            obs[o["game_id"]].append((oid,o))
    rows=[];counts=Counter();stages=Counter();repairs=[]
    for gid,g in slots:
        teams=(g["home_team"],g["away_team"]);tip=ts(g["scheduled_tipoff_utc"])
        pair=ledger.rows["result"].get(gid)
        if pair and (pair[0].get("synthetic") or ts(pair[1])>t):pair=None
        result=pair[0] if pair else None;actual=ts(result["actual_tipoff_utc"]) if result else tip
        confirmed=bool(result or obs[gid] or g.get("status_code") in (2,3))
        versions=[(pid,p,when) for pid,p,when in preds[gid] if ts(when)<actual]
        row={"game_id":gid,"teams":list(teams),"scheduled_tipoff_utc":g["scheduled_tipoff_utc"],"start_confirmed":confirmed,
             "formal_freeze":bool(versions),"verified_result":bool(result),"pregame":[],"postgame":[]}
        if confirmed:counts["confirmed_started"]+=1
        else:counts["start_unverified"]+=1
        if versions:counts["with_freeze"]+=1
        else:counts["no_freeze"]+=1
        if result:counts["verified_results"]+=1
        def add_quality(phase,rid,q):
            stages.update(q["stages"].values());counts["unsupported_completion_claims"]+=q.get("unsupported_completion_claims",0)+q.get("prior_unsupported_completion_claims",0)
            if q["status"]!="coverage_documented":
                repairs.append({"game_id":gid,"phase":phase,"record_id":rid,"status":q["status"],"stages":q.get("repair_stages",list(STAGES[phase])),"action":"correct current work before delivery; later append evidence-linked supplemental observation, never backdate or overwrite frozen records"})
        if not versions:
            stages.update(["not_executed"]*len(STAGES["pregame"]))
            repairs.append({"game_id":gid,"phase":"pregame","status":"missed_or_unverified_freeze","action":"diagnose omission; no retrospective freeze"})
        for pid,p,when in versions:
            q=audit_record(root,"pregame",gid,pid,{"prediction":p},teams,at,min(actual,ts(when)),cache)
            # Known archived direct meetings before the original freeze; not proof of full schedule coverage.
            refs={x.get("source_id"):x for x in p.get("source_references",[])}
            missing=[]
            for prior_id,(prior,known) in ledger.rows["result"].items():
                if prior_id==gid or prior_id[:5]!=gid[:5] or prior.get("synthetic"):continue
                if {prior.get("home_team"),prior.get("away_team")}!=set(teams):continue
                if ts(known)>ts(when) or ts(prior["final_at_utc"])>ts(when):continue
                linked=any(prior_id in str(refs.get(sid,{}).get("url","")) and prior_id in str(item.get("finding",""))
                    for item in p.get("evidence_trace",{}).get("items",[]) for sid in item.get("source_ids",[]))
                if not linked:missing.append(prior_id)
            if missing:
                q["known_direct_meetings_missing"]=sorted(missing)
                q["issues"]=q.get("issues",[])+["04_tactical_matchup: known direct meeting lacks linked evidence"]
                q["stages"]["04_tactical_matchup"]="partial"
                q["repair_stages"]=sorted(set(q.get("repair_stages",[]))|{"04_tactical_matchup"})
                q["status"]="needs_correction"
                q["evidence_complete"]=False
                q["attempt_coverage"]=sum(v in ("completed","evidence_insufficient") for v in q["stages"].values())/len(q["stages"])
            row["pregame"].append({"prediction_id":pid,**q});add_quality("pregame",pid,q)
        # Only actual live AI receipts count; deterministic observations are not AI reviews.
        live=[]
        bound=ts((result.get("final_time_bounds") or {}).get("lower_utc",result["final_at_utc"])) if result else t+timedelta(seconds=1)
        for oid,o in obs[gid]:
            if not (root/BASE/gid/"live"/oid).is_dir():continue
            eligible_versions=[v for v in versions if ts(v[2])<=ts(o["retrieved_at_utc"])]
            docs={"observation":o}
            if eligible_versions:docs["prediction"]=max(eligible_versions,key=lambda v:ts(v[2]))[1]
            q=audit_record(root,"live",gid,oid,docs,teams,at,bound,cache)
            live.append({"observation_id":oid,**q})
        if live:
            live.sort(key=lambda q:q.get("receipt_path",""))
            row["live"]=live
            for q in live:add_quality("live",q["observation_id"],q)
            counts["live_receipt_games"]+=1
        else:
            row["live"]={"status":"missing_ai_receipt","observations":len(obs[gid])}
            if confirmed:
                stages.update(["not_executed"]*len(STAGES["live"]))
                repairs.append({"game_id":gid,"phase":"live","status":"missing_ai_receipt","action":"retain actual observations; no retrospective live claim; use next existing live research opportunity"})
        if result and versions:
            due=review_due_at(result,pair[1]);eligible=t>=due
            if eligible:counts["review_due_games"]+=1
            admitted=0
            for pid,p,when in versions:
                rv=ledger.rows["review"].get(pid)
                if rv and ts(rv[1])<=t:
                    admitted+=1
                    q=audit_record(root,"postgame",gid,pid,{"prediction":p,"review":rv[0],"result":result},teams,at,t,cache)
                    row["postgame"].append({"prediction_id":pid,**q});add_quality("postgame",pid,q)
                else:
                    row["postgame"].append({"prediction_id":pid,"status":"due_missing_review" if eligible else "waiting_media","due_utc":stamp(due)})
                    if eligible:
                        stages.update(["not_executed"]*len(STAGES["postgame"]))
                        repairs.append({"game_id":gid,"phase":"postgame","record_id":pid,"status":"due_missing_review","action":"existing result-backed review queue; no additional schedule"})
            if eligible and admitted==len(versions):counts["review_admitted_games"]+=1
        elif not result:row["postgame_status"]="awaiting_verified_result"
        else:row["postgame_status"]="no_eligible_prediction"
        rows.append(row)
    n=len(rows);total=sum(stages.values());due=counts["review_due_games"]
    return {"version":cfg["version"],"as_of_utc":at,"start_utc":cfg["start_utc"],"target_games":cfg["target_games"],
            "status":"not_started" if t<start else "collecting" if n<cfg["target_games"] else "cohort_reached_pending_acceptance",
            "scheduled_slots_past_tip":n,"schedule_coverage_gaps":gaps,"counts":dict(counts),"stage_status_counts":dict(stages),
            "prediction_coverage":counts["with_freeze"]/n if n else None,
            "stage_attempt_coverage":(stages["completed"]+stages["evidence_insufficient"])/total if total else None,
            "eligible_review_admission_coverage":counts["review_admitted_games"]/due if due else None,
            "targets":cfg["targets"],"games":rows,"repair_queue":repairs,
            "paired_operational_comparison":compare_existing_baselines(root,ledger,rows,at),
            "limitations":["Consecutive scheduled slots; unverified starts and missing books remain explicit; not an accuracy or causal validation cohort.",
                           "Receipts are attributed attestations with machine-checked locators, not proof of external search or semantic research quality.",
                           "No admission change, no automatic extra AI dispatch. Correct gaps during existing execution; preserve frozen records and append actual later research.",
                           "Review coverage is formal admission, separate from execution quality. Live capture is not live AI execution."]}

