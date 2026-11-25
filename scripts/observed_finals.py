"""Time-bounded lookup of final observations in the existing private live archive."""
import argparse
import json

from providers import instant
from records import PROJECT, encode, now


def side_coverage(side, period):
    score = side.get("score")
    periods = side.get("periods") or []
    period_map = {p["period"]: p.get("score") for p in periods if type(p.get("period")) is int}
    valid_periods = (
        type(period) is int and period >= 4 and len(period_map) == len(periods) == period
        and set(period_map) == set(range(1, period + 1))
        and all(type(x) is int and x >= 0 for x in period_map.values())
        and sum(period_map.values()) == score
    )
    players = side.get("players") or []
    player_points = [(p.get("statistics") or {}).get("points") for p in players]
    ids = [p.get("id") for p in players]
    points_reconcile = (
        bool(players) and all(ids) and len(set(ids)) == len(ids)
        and all(type(points) is int and points >= 0 for points in player_points)
        and sum(player_points) == score
    )
    return {"reported_score": score, "period_scores": [period_map[i] for i in range(1, period + 1)] if valid_periods else None,
            "player_rows": len(players), "player_points_reconcile": points_reconcile}


def observed_finals(root, cutoff):
    latest = {}
    at = instant(cutoff)
    for path in sorted((root / "live/observations").glob("*.jsonl")):
        with path.open(encoding="utf-8") as stream:
            for line in stream:
                if not line.strip():
                    continue
                obs = json.loads(line)
                received = instant(obs["retrieved_at_utc"])
                if received > at:
                    continue
                gid = obs["game_id"]
                if gid not in latest or received >= latest[gid][0]:
                    latest[gid] = (received, path, obs)
    games = {}
    for gid, (_, path, obs) in sorted(latest.items()):
        if obs["game_status"] != 3:
            continue
        games[gid] = {
            "observation_id": obs["observation_id"], "batch_path": path.relative_to(root).as_posix(),
            "retrieved_at_utc": obs["retrieved_at_utc"], "sources": obs["sources"],
            "data_quality": obs["data_quality"],
            "sides": {side: side_coverage(obs["sides"][side], obs.get("period")) for side in ("home", "away")},
        }
    return {"as_of_utc": cutoff, "games": games,
            "scope": "Final observations only. Reconciled period and player point totals indicate coverage. Formal result admission, actual clocks, and complete PBP require separate verification."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--as-of", help="Observation retrieval cutoff (UTC)")
    args = parser.parse_args()
    print(encode(observed_finals(PROJECT, args.as_of or now())).decode(), end="")
