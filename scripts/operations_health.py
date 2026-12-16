"""Operational diagnostics and explicitly degraded secondary scoreboard observations."""
from collections import Counter
from providers import instant
from dayfeed import ALIASES
from livegame import ident, observe
from clock_source import align


def secondary_observation(game, envelope, retrieved, max_age):
    """Display-only fallback; never eligible for a live forecast or official result."""
    comp = envelope["payload"]["header"]["competitions"][0]
    if str(comp["id"]) != str(game.get("espn_event_id")):
        raise ValueError("Secondary game identity mismatch")
    sides = {}
    for row in comp["competitors"]:
        side = row["homeAway"]
        name = row["team"]["abbreviation"]
        if side not in ("home", "away") or side in sides:
            raise ValueError("Invalid secondary teams")
        if ALIASES.get(name, name) != game[side+"_team"]:
            raise ValueError("Secondary team mismatch")
        score = row.get("score")
        if score is not None:
            if not str(score).isdigit():
                raise ValueError("Invalid secondary score")
            score = int(score)
        sides[side+"Team"] = {"teamTricode":game[side+"_team"],"score":score}
    if len(sides)!=2:
        raise ValueError("Missing secondary teams")
    status = comp["status"]
    state = {"pre":1,"in":2,"post":3}.get(status["type"].get("state"))
    if state is None:
        raise ValueError("Unknown secondary status")
    clock = status.get("displayClock")
    try:
        minutes, seconds = clock.split(":")
        m, s = int(minutes), float(seconds)
        clock = f"PT{m}M{s}S" if m>=0 and 0<=s<60 else None
    except (AttributeError, ValueError):
        clock = None
    board = dict(sides, gameId=game["game_id"], gameStatus=state,
                 period=status.get("period"), gameClock=clock,
                 gameStatusText=status["type"].get("description"))
    obs = observe(game, board, None, None, retrieved, max_age)
    obs["sources"] = [{k:envelope[k] for k in ("source_url","retrieved_at_utc")}]
    obs["data_quality"].append("secondary_scoreboard_only")
    if state==2 and align(obs,envelope,game):
        if obs["lag_seconds"]<=max_age:
            obs["data_quality"].remove("unknown_or_stale_event_time")
    obs["observation_id"]=ident([obs["observation_id"],obs["data_quality"],obs.get("clock_evidence")])
    return obs


def health(run, books, active, latest, queues, cfg, api_configured=False):
    at=instant(run["checked_at_utc"])
    freshness={}
    for g in active:
        gid=g["game_id"]
        if g.get("status_code")==3 or latest.get(gid,{}).get("game_status")==3:
            continue
        o=latest.get(gid)
        age=(at-instant(o["retrieved_at_utc"])).total_seconds() if o else None
        quality=o.get("data_quality",[]) if o else []
        from live_readiness import readiness
        gate=readiness(o,run["checked_at_utc"],cfg["stale_seconds"])
        freshness[gid]={"last_observation_utc":o["retrieved_at_utc"] if o else None,
                        "observation_age_seconds":age,
                        "status":gate["status"],"event_age_seconds":gate["event_age_seconds"],
                        "quality":quality}
    counts=Counter(t["state"] for q in queues for t in q.values())
    schedule_age={day:(at-instant(b["retrieved_at_utc"])).total_seconds() if b.get("retrieved_at_utc") else None for day,b in books.items()}
    return {"heartbeat_utc":run["checked_at_utc"],"schedule_age_seconds":schedule_age,
            "active_observation_health":freshness,"queue_counts":dict(counts),
            "research_executor":"optional_api_configured" if api_configured else "external_ai_required",
            "api_configuration_verified_by_call":any(x.get("state")=="frozen" for x in run.get("api_outcomes",[])),
            "needs_attention":bool(run.get("packet_recovery",{}).get("status") in ("cooldown","blocked","disabled","unavailable") or run.get("stale_dates") or any(v["status"]!="fresh" for v in freshness.values()) or counts["awaiting_verified_result"] or counts["missed"]),
            "note":"Snapshot only; compare heartbeat with current UTC independently. Cron is best effort, not a realtime SLA."}
