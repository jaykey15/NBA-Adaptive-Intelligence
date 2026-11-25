"""Daily supply status and result-only summaries for private research."""
from datetime import timedelta

from free_game_feed import optional_results
from providers import instant
from records import encode, now, read
from warehouse_features import schedule_features


def previous_manifest(root, index):
    # The same source manifest is embedded in every team record.
    paths = index.get("team_paths", {})
    if not paths:
        return {}
    return read(root / paths[min(paths)])["source_manifest"]


def track_content_age(meta, prior):
    """A second fetch of identical bytes does not extend the warehouse gate."""
    if prior and (prior.get("url"), prior.get("sha256")) == (meta["url"], meta["sha256"]):
        meta["last_checked_at_utc"] = meta["retrieved_at_utc"]
        meta["retrieved_at_utc"] = prior["retrieved_at_utc"]


def record_free_results(root, registry, at, download):
    from warehouse import digest, save_once

    pointer = root / "warehouse/result_feed/latest.json"
    previous = read(pointer) if pointer.exists() else {}
    rows, attempt = optional_results(registry, at) if download else ([], {"status": "download_not_requested"})
    latest = previous.get("last_usable")
    if rows and attempt["status"] == "available":
        teams = sorted({row["team"] for row in rows})
        summary = {
            "source": attempt["source"], "scope": "result-only team summaries",
            "season_end_year": registry["season_end_year"],
            "games": len(rows) // 2, "last_game_date": max(row["day"] for row in rows),
            "teams": {team: schedule_features(rows, team) for team in teams},
        }
        key = digest(encode(summary))
        path = f"warehouse/result_feed/snapshots/{key}.json"
        save_once(root / path, summary)
        latest = {"path": path, "sha256": key, "retrieved_at_utc": attempt["retrieved_at_utc"],
                  "season_end_year": registry["season_end_year"], "last_game_date": summary["last_game_date"]}
    elif attempt["status"] == "available":
        attempt = {**attempt, "status": "no_eligible_finals"}
    pointer.parent.mkdir(parents=True, exist_ok=True)
    pointer.write_bytes(encode({"attempt": attempt, "last_usable": latest, "checked_at_utc": now(),
                               "season_end_year": registry["season_end_year"]}))
    return rows, attempt


def publish_status(root, registry, index, manifest, missing, free_state, checked_at):
    from warehouse import approved

    assets = {}
    for name, spec in registry["assets"].items():
        source = manifest.get(name)
        expires_at = None
        if source:
            expires_at = instant(source["retrieved_at_utc"]) + timedelta(hours=registry["max_packet_age_hours"])
        permitted = approved(registry, spec)
        if expires_at is None:
            state = "missing"
        elif instant(checked_at) > expires_at:
            state = "stale" if permitted else "blocked_stale_sources"
        else:
            state = "within_retrieval_window"
        assets[name] = {
            "source": spec["source"], "recurring_approved": permitted,
            "last_attempt": missing.get(name, "retrieved" if source else "no_record"),
            "published_sha256": source["sha256"] if source else None,
            "retrieved_at_utc": source["retrieved_at_utc"] if source else None,
            "expires_at_utc": expires_at.isoformat() if expires_at else None, "state": state,
        }
    from observed_finals import observed_finals
    coverage = observed_finals(root, checked_at)
    report = {
        "checked_at_utc": checked_at, "snapshot": index.get("snapshot"),
        "paired_games_in_profiles": index.get("paired_games"), "assets": assets,
        "observed_finals": coverage,
        "free_results_attempt": free_state,
        "result_feed_index": "warehouse/result_feed/latest.json",
        "note": "Age measures source retrieval, not provider publication or last game. Result-only updates cannot renew an advanced-stat snapshot.",
    }
    path = root / "reports/data_supply/latest.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(encode(report))
