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
    return {"generated_at_utc":at,"mode":"external_ai_plus_free_deterministic_tools","quantitative_shadow":shadow,"learning_coverage":bounded_case_index(learning,at),
            "daily_coverage":days,"tasks":tasks,"pregame_contexts":contexts,"postgame_numeric_audits":audits,
            "limitations":["No paid API calls; external ChatGPT performs deep research.",
                           "Numeric audits do not substitute for formal reviews or new knowledge.",
                           "Missing live checkpoints are not backfilled."]} 
