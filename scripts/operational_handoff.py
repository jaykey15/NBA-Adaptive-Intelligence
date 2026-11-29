"""Free deterministic handoff: objective audit, coverage, and time-safe evidence retrieval.

This report is derived, not an immutable forecast or a formal AI tactical review.
"""
from collections import Counter
from datetime import timedelta
from providers import instant


def capture_due(game, at, last, predicted, verified, cfg):
    age=at-instant(game["scheduled_tipoff_utc"])
    if game.get("disposition") or any(x in game["status_text"].lower() for x in ("postpon","cancel","suspend")):
        return False
    if age < -timedelta(minutes=10):
        return False
    # Retry incomplete final evidence, even after a Final observation. No unbounded polling.
    if predicted and not verified:
        return age <= timedelta(hours=cfg.get("unverified_result_retry_hours",72))
    if age > timedelta(hours=cfg["correction_hours"]):
        return False
    return not last or last.get("game_status")!=3 or at-instant(last["retrieved_at_utc"])>=timedelta(hours=3)


def prior_results(ledger, teams, asof, limit=5):
    """Only admitted results already available at the research cutoff, never future results."""
    at=instant(asof)
    from working_memory import result_recent,RECENT_CASE_DAYS
    items=[]
    for gid,(r,stamp) in ledger.rows["result"].items():
        if not result_recent(ledger,gid,asof,RECENT_CASE_DAYS):continue
        if not set(teams)&{r["home_team"],r["away_team"]} or instant(stamp)>at or instant(r["final_at_utc"])>at:
            continue
        items.append({"game_id":gid,"home_team":r["home_team"],"away_team":r["away_team"],
                      "final_score":r["final_score"],"period_scores":r["period_scores"],
                      "team_stats":r["team_stats"],"final_at_utc":r["final_at_utc"],"final_time_bounds":r.get("final_time_bounds"),
                      "result_recorded_at_utc":stamp,"source_references":r["source_references"],
                      "scope":"verified single-game observation; not a general team rule"})
    return sorted(items,key=lambda r:(r["final_at_utc"],r["game_id"]),reverse=True)[:limit]


def predictive_progress(learning,audits,shadow,books,at):
    """Derived operational learning evidence, not trial activation or model promotion.

    Formal results use the latest eligible version per game. Shadow scores stay
    separated by cutoff and estimand; never compare them to full-game AI scores.
    Missing, stale and unverified schedule states do not become successful freezes.
    """
    from math import isfinite
    from statistics import fmean
    from evaluation import paired_delta
    asof=instant(at)
    cases=learning["cases"]
    selected={}
    for gid,g in audits.items():
        valid=[v for v in g["versions"] if v["eligible"] and
               v["prediction_id"] in cases and cases[v["prediction_id"]]["game_id"]==gid]
        if valid:
            selected[gid]=max(valid,key=lambda v:instant(cases[v["prediction_id"]]["freeze_utc"]))
    def metric(values):
        vals=[v for v in values if isinstance(v,(int,float)) and isfinite(v)]
        return {"n":len(vals),"value":fmean(vals) if vals else None}
    rows=[v["scorecard"] for v in selected.values()]
    formal={"games":len(rows),"milestones":{str(n):len(rows)>=n for n in (30,100,1000)},
            "accuracy":metric([r.get("correct") for r in rows]),
            "brier":metric([r.get("brier") for r in rows]),
            "margin_mae":metric([abs(r["margin_error"]) if r.get("margin_error") is not None else None for r in rows]),
            "total_mae":metric([abs(r["total_error"]) if r.get("total_error") is not None else None for r in rows]),
            "reviewed_latest_games":sum(cases[v["prediction_id"]]["status"]=="reviewed" for v in selected.values()),
            "error_games":dict(Counter(code for v in selected.values() for code in set(cases[v["prediction_id"]].get("error_codes",[])))),
            "knowledge_linked_games":sum(bool(cases[v["prediction_id"]].get("knowledge_entry_ids")) for v in selected.values())}
    # Rolling schedule census: deduplicate games, take freshest valid source book.
    schedule={};stale_dates=[]
    for day,book in books.items():
        if book.get("coverage_stale") or not book.get("source_url") or not book.get("retrieved_at_utc"):
            stale_dates.append(day);continue
        stamp=instant(book["retrieved_at_utc"])
        if stamp>asof:stale_dates.append(day);continue
        for gid,g in book["games"].items():
            if gid not in schedule or stamp>schedule[gid][0]:
                schedule[gid]=(stamp,g)
    started=[];unverified=[];due=[]
    for gid,(_,g) in schedule.items():
        if g.get("disposition") or any(s in g.get("status_text","").lower() for s in ("postpon","cancel","suspend")):continue
        tip=instant(g["scheduled_tipoff_utc"])
        if gid in audits or g.get("status_code") in (2,3):started.append(gid)
        elif tip<=asof:unverified.append(gid)
        elif tip-asof<=timedelta(minutes=60):due.append(gid)
    # Only official result-backed freezes are confirmed here. The live coverage
    # upper bound treats unresolved started games as possible, never proven.
    confirmed=sum(gid in selected for gid in started)
    known_no_eligible=sum(gid in audits and gid not in selected for gid in started)
    coverage={"observed_started_games":len(started),"confirmed_eligible_finished_games":confirmed,
              "result_backed_without_eligible_prediction":known_no_eligible,
              "started_unresolved_games":len(started)-confirmed-known_no_eligible,
              "confirmed_coverage_lower_bound":confirmed/len(started) if started else None,
              "scheduled_past_unverified_games":len(unverified),"due_within_60m_games":len(due),
              "stale_or_unavailable_dates":sorted(stale_dates),
              "note":"Rolling schedule subset, not complete season denominator; unresolved games are not misses or successes. See reliability for initial freeze status."}
    stages={}
    for stage in ("early","T120","T30"):
        candidates=[x for x in shadow["items"] if x["stage"]==stage and x["status"]=="numeric_review_ready"]
        counts=Counter(x["game_id"] for x in candidates)
        pairs=[]
        for x in candidates:
            r=x.get("review") or {}
            if counts[x["game_id"]]!=1 or r.get("actual_tip_verified") is not True or r.get("formal_scoring") is not False or r.get("independent_trial") is not False:continue
            if r.get("game_id")!=x["game_id"] or r.get("stage")!=stage:continue
            pairs.append(r)
        stage_report={"paired_games":len(pairs),"status":"descriptive_only" if pairs else "await_valid_pair","metrics":{}}
        for k in ("margin","total"):
            valid=[]
            for r in pairs:
                a=r["team_only_errors"][k]["absolute"];b=r["player_adjusted_errors"][k]["absolute"]
                if all(isinstance(v,(int,float)) and isfinite(v) and v>=0 for v in (a,b)):
                    valid.append((r["actual_tipoff_utc"][:10],a,b))
            base=metric([a for _,a,b in valid]);adjusted=metric([b for _,a,b in valid])
            stage_report["metrics"][k]={"team_only_mae":base,"player_adjusted_mae":adjusted,
                "paired_delta":paired_delta([(d,b-a) for d,a,b in valid]),
                "relative_improvement":(base["value"]-adjusted["value"])/base["value"] if base["value"] else None}
        stages[stage]=stage_report
    return {"as_of_utc":at,"formal":formal,"coverage":coverage,
            "personnel_shadow_by_stage":stages,
            "ai_increment":{"status":"not_established","reason":"Requires separately frozen same-cutoff same-estimand independent comparator; formal full-game AI and regulation-equivalent shadow are not interchangeable."},
            "independent_300_game_trial":{"status":"not_inferred_from_operational_counts","note":"Consult registered trial activation and terminal evaluation; cumulative formal games are not independent paired test games."},
            "next_priority":"stabilize_real_coverage_and_first_shadow_result" if not any(x["paired_games"] for x in stages.values()) else "evaluate_paired_errors_and_repeated_research_failures",
            "note":"Read-only derived evidence. No new schedules, source access, AI calls, prediction records or rule changes."}


def build_handoff(root,books,ledger,observations,forecasts,at):
    from analytics import context,scorecard
    from records import read
    all_predictions=ledger.rows["prediction"]
    known_results=ledger.rows["result"]
    reviews=ledger.rows["review"]
    days, tasks, audits, contexts={},{},{},{}
    asof=instant(at)
    brief_path=root/"warehouse/research_index.json"
    briefs=read(brief_path).get("games",{}) if brief_path.exists() else {}
    for day,b in sorted(books.items()):
        path=root/"jobs"/(day+".json")
        queue=read(path) if path.exists() else {}
        games=[g for g in b["games"].values() if not g.get("disposition")]
        summary=Counter()
        for g in games:
            gid=g["game_id"]
            ps=sorted([(p,t) for p,t in all_predictions.values() if p["game_id"]==gid
                       and p.get("research",{}).get("variant","production")=="production"],key=lambda v:instant(v[1]))
            initial=queue.get(gid+"-initial",{}).get("state","not_indexed")
            summary[initial]+=1
            for phase in ("initial","injury","lineup","review"):
                key=gid+"-"+phase
                if key in queue:
                    tasks[key]=dict(queue[key],prediction_ids=[p["prediction_id"] for p,_ in ps],
                                    result_available=gid in known_results)
            # Context packets are prepared for every not-yet-started matchup, even before its job is due.
            if asof<instant(g["scheduled_tipoff_utc"]) and g.get("status_code") not in (2,3):
                c=context(ledger,(g["home_team"],g["away_team"]),asof=at)
                from warehouse import latest_packets
                contexts[gid]={"game_lock":{k:g[k] for k in ("game_id","home_team","away_team","scheduled_tipoff_utc")},"longitudinal_catalog":"reports/warehouse/longitudinal.json" if (root/"reports/warehouse/longitudinal.json").exists() else None,"research_brief":briefs.get(gid),"match_packet":latest_packets(root).get(gid),"teams":[g["home_team"],g["away_team"]],"as_of_utc":at,
                    "knowledge":c["knowledge"],"prior_role_transitions":c["prior_role_transitions"],"prior_media_intelligence":c["prior_media_intelligence"],"reviewed_cases":c["similar_reviewed_games"],
                    "recent_verified_games":c["recent_verified_games"],"source_audits":c["source_audits"],
                    "knowledge_entry_ids":[k["entry_id"] for k in c["knowledge"]],
                    "note":"Recheck current roster/injuries; past observations are not universal rules."}
        days[day]={"schedule_count":len(games) if b.get("source_url") else None,
                   "coverage_stale":bool(b.get("coverage_stale")),"initial_states":dict(summary)}
    # Every admitted result is scored separately for every eligible frozen production version.
    # Retain outstanding review/knowledge work even if the game has left the rolling schedule.
    for gid,(r,receipt) in sorted(known_results.items()):
        if instant(receipt)>asof:
            continue
        ps=[(p,t) for p,t in all_predictions.values() if p["game_id"]==gid and
            p.get("research",{}).get("variant","production")=="production"]
        versions=[]
        for p,t in sorted(ps,key=lambda v:instant(v[1])):
            pid=p["prediction_id"]
            eligible=instant(t)<instant(r["actual_tipoff_utc"])
            fs=[f for f in forecasts if f["pregame_prediction_id"]==pid and
                f["current_observation_id"] in observations and
                instant(r["actual_tipoff_utc"])<=instant(f["generated_at_utc"])<instant(r.get("final_time_bounds",{}).get("lower_utc",r["final_at_utc"]))]
            readback=[]
            if pid in reviews:
                c=context(ledger,(p["home_team"],p["away_team"]),asof=at)
                readback=[{"entry_id":k["entry_id"],"sources":k["source_references"]}
                          for k in c["knowledge"] if k["prediction_id"]==pid]
            versions.append({"prediction_id":pid,"eligible":eligible,
                "scorecard":scorecard(p,r) if eligible else None,
                "formal_review_present":pid in reviews,
                "knowledge_readback":readback,
                "knowledge_records_exist":any(k["prediction_id"]==pid for k,_ in ledger.rows["knowledge"].values()),
                "observed_checkpoints":sorted({f["checkpoint"] for f in fs}) if eligible else [],
                "missing_regulation_checkpoints":[f"Q{i}_end" for i in (1,2,3) if not any(f["checkpoint"]==f"Q{i}_end" for f in fs)] if eligible else [],
                "tactical_causality":"requires evidence-based external AI review; not inferred by arithmetic"})
        if versions:
            audits[gid]={"result_receipt_utc":receipt,"final_score":r["final_score"],
                         "actual_tipoff_utc":r["actual_tipoff_utc"],"final_at_utc":r["final_at_utc"],"final_time_bounds":r.get("final_time_bounds"),
                         "sources":r["source_references"],"versions":versions}
    from shadow_feedback import build as build_shadow,feedback_for_teams
    shadow=build_shadow(root,ledger,observations,at)
    for gid,c in contexts.items():
        c["quantitative_shadow_current"]=[x for x in shadow["items"] if x["game_id"]==gid and x["status"]=="await_result"]
        c["quantitative_shadow_prior_feedback"]=[x for x in feedback_for_teams(shadow,c["teams"]) if x["game_id"]!=gid]
    from learning_feedback import build_learning,for_teams
    from working_memory import bounded_case_index,recent,RECENT_CASE_DAYS
    learning=build_learning(ledger,at)
    for gid,c in contexts.items():
        c["review_learning_cases"]=for_teams(learning,c["teams"],gid,at=at)
        c["quantitative_shadow_prior_feedback"]=[x for x in c["quantitative_shadow_prior_feedback"] if recent(x["result_receipt_utc"],at,RECENT_CASE_DAYS)][:3]
    from execution_quality import build as build_execution_quality
    try:
        execution=build_execution_quality(root,ledger,books,observations,at)
    except (ValueError,TypeError,KeyError,AttributeError,OSError,IndexError) as exc:
        # A quality-report fault is visible, but must not block data capture or valid admission.
        execution={"status":"audit_error","error":str(exc),"note":"Execution quality unknown; repair audit, not forecast gate."}
    from supervision import build as build_supervision
    try:supervision=build_supervision(root,ledger,execution,at)
    except (ValueError,TypeError,KeyError,AttributeError,OSError,IndexError) as exc:
        supervision={"status":"audit_error","error":str(exc)}
    # Keep objective defects visible even when independent oversight has not run.
    repair_items={}
    for path in sorted((root/"jobs/research-repair").glob("backlog-*.json")):
        for item in read(path).get("items",[]):
            repair_items[item["id"]]=dict(item)
    for game in execution.get("games",[]):
        for item in game.get("postgame",[]):
            for stage in item.get("repair_stages",[]):
                pid=item["prediction_id"]
                key=f"{pid}:{stage}"
                repair_items.setdefault(key,{"id":key,"game_id":game["game_id"],"record_id":pid,
                    "stage":stage,"status":"OPEN","source":item.get("receipt_path"),
                    "origin":"execution_quality","requires_independent_verification":True})
    repair_loop={"items":list(repair_items.values()),"open_count":len(repair_items),
                 "status":"registration_only","note":"No automatic closure or dispatch; independent verification required."}
    return {"generated_at_utc":at,"research_repair":repair_loop,"supervision":supervision,"execution_quality":execution,"mode":"external_ai_plus_free_deterministic_tools","quantitative_shadow":shadow,"learning_coverage":bounded_case_index(learning,at),
            "predictive_progress":predictive_progress(learning,audits,shadow,books,at),
            "daily_coverage":days,"tasks":tasks,"pregame_contexts":contexts,"postgame_numeric_audits":audits,
            "limitations":["No paid API calls; external ChatGPT performs deep research.",
                           "Numeric audits do not substitute for formal reviews or new knowledge.",
                           "Missing live checkpoints are not backfilled."]} 
