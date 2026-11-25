"""Recurring supply, as-of data and separation from the formal ledger."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from data_supply import record_free_results, track_content_age
from history_guard import protected
from observed_finals import observed_finals, side_coverage
from records import encode, read
from warehouse import build

AT = "2026-11-25T03:00:00Z"
OLD = "2026-11-23T03:00:00Z"


class SupplyTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.cfg = {"season_end_year": 2027, "max_packet_age_hours": 36,
                    "sources": {"s": {"status": "permission_pending"}},
                    "assets": {"team_log": {"source": "s", "url": "https://example.test/teams.csv"}}}
        self.save("config/warehouse.json", self.cfg)
        self.index = {"team_paths": {"ATL": "warehouse/teams/ATL/ref.json"}, "initial_snapshot_imported": True,
                      "snapshot": "warehouse/snapshots/ref.json", "paired_games": 258}
        self.save("warehouse/index.json", self.index)
        self.save("warehouse/teams/ATL/ref.json", {"source_manifest": {
            "team_log": {"url": "https://example.test/teams.csv", "retrieved_at_utc": OLD, "sha256": "ab" * 32}}})

    def save(self, path, value):
        target = self.root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(encode(value))

    def run_build(self, feed):
        with patch("warehouse.now", return_value=AT), patch("data_supply.optional_results", return_value=feed) as fetch:
            build(self.root, download=True)
            fetch.assert_called_once()

    def test_pending_advanced_does_not_starve_results_or_renew_previous_snapshot(self):
        sides = [("BOS", "WAS", True, 110, 98), ("WAS", "BOS", False, 98, 110)]
        rows = [{"team": t, "opponent": opp, "home": home, "game_id": "bdl-1", "day": "2026-11-22",
                 "win": p > q, "stats": {"pts": p}, "opponent_stats": {"pts": q}} for t, opp, home, p, q in sides]
        feed = rows, {"status": "available", "source": "https://example.test/games", "retrieved_at_utc": AT}
        index_path = self.root / "warehouse/result_feed/latest.json"
        for _ in range(2):
            self.run_build(feed)
        last = read(index_path)["last_usable"]
        snapshot = read(self.root / last["path"])
        self.assertEqual(snapshot["games"], 1)
        self.assertEqual(snapshot["teams"]["BOS"]["recent5"]["mean_margin"], 12)
        self.assertTrue(protected(last["path"]))
        self.assertEqual(len(list((index_path.parent / "snapshots").glob("*.json"))), 1)
        for attempt, status in [({"status": "failed"}, "failed"), (feed[1], "no_eligible_finals")]:
            self.run_build(([], attempt))
            self.assertEqual(read(index_path)["last_usable"], last)
            self.assertEqual(read(index_path)["attempt"]["status"], status)
        self.assertEqual(read(self.root / "warehouse/index.json"), self.index)
        row = read(self.root / "reports/data_supply/latest.json")["assets"]["team_log"]
        self.assertEqual((row["state"], row["retrieved_at_utc"]), ("blocked_stale_sources", OLD))

    def test_unchanged_bytes_and_changed_source(self):
        prior = {"url": "old", "sha256": "a", "retrieved_at_utc": OLD}
        for url, sha, expected in [("old", "a", OLD), ("old", "b", AT), ("other", "a", AT)]:
            meta = {"url": url, "sha256": sha, "retrieved_at_utc": AT}
            track_content_age(meta, prior)
            self.assertEqual(meta["retrieved_at_utc"], expected)

    def test_core_download_failure_preserves_last_usable_profile(self):
        self.cfg["sources"]["s"] = {"status": "approved", "permission_reference": "synthetic",
                                    "scope": "private_noncommercial_research_database"}
        self.cfg["assets"]["extra"] = {"source": "s", "url": "example/extra"}
        self.save("config/warehouse.json", self.cfg)
        def fetch(asset, reg):
            if asset["url"].endswith("csv"):
                raise TimeoutError("unreachable")
            return [{}], {"url": "example/extra", "sha256": "c", "retrieved_at_utc": AT}
        with patch("warehouse.load_asset", side_effect=fetch):
            self.run_build(([], {"status": "failed"}))
        self.assertEqual(read(self.root / "warehouse/index.json"), self.index)
        assets = read(self.root / "reports/data_supply/latest.json")["assets"]
        self.assertIn("download_failed", assets["team_log"]["last_attempt"])
        self.assertEqual(assets["extra"]["last_attempt"], "retrieved_not_published_incomplete_refresh")

    def test_offline_does_not_attempt_fetch(self):
        with patch("data_supply.optional_results", side_effect=AssertionError):
            rows, state = record_free_results(self.root, self.cfg, AT, False)
        self.assertEqual((rows, state["status"]), ([], "download_not_requested"))

    def test_cutoff_revision_and_withdrawn_final(self):
        side = {"score": 100, "periods": [{"period": n, "score": 25} for n in range(1, 5)],
                "players": [{"id": 1, "statistics": {"points": 100}}]}
        base = {"game_id": "game", "period": 4, "sides": {"home": side, "away": side},
                "sources": [], "data_quality": []}
        folder = self.root / "live/observations"
        folder.mkdir(parents=True)
        with (folder / "batch.jsonl").open("w") as stream:
            for hour, status in [(1, 2), (2, 3), (3, 3), (4, 2)]:
                obs = {**base, "game_status": status, "observation_id": str(hour),
                       "retrieved_at_utc": f"2026-11-25T0{hour}:00:00Z"}
                print(json.dumps(obs), file=stream)
        for hour, expected in [(1, None), (2, "2"), (3, "3"), (4, None)]:
            games = observed_finals(self.root, f"2026-11-25T0{hour}:00:00Z")["games"]
            self.assertEqual(games.get("game", {}).get("observation_id"), expected)
        side["periods"].append({"period": 5, "score": 4})
        self.assertIsNone(side_coverage(side, 5)["period_scores"])
        side["score"] = 104
        self.assertEqual(side_coverage(side, 5)["period_scores"], [25, 25, 25, 25, 4])
        self.assertFalse(side_coverage(side, 5)["player_points_reconcile"])
