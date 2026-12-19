"""Synthetic ESPN injury-feed tests; never publish fixture data."""
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from injury_feed import parse
from warehouse import injury_timeline

PAYLOAD = {"timestamp": "2026-11-25T01:00:00Z", "injuries": [
    {"id": "2", "displayName": "Boston Celtics", "injuries": [
        {"status": "Out", "date": "2026-11-24T22:07Z",
         "athlete": {"displayName": "Fixture Player"},
         "details": {"type": "Ankle", "location": "Leg", "detail": "Sprain",
                     "side": "Left", "returnDate": "2026-11-28"}},
        {"status": "", "date": "2026-11-24T22:07Z",
         "athlete": {"displayName": "No Status"}, "details": {}},
    ]},
    {"id": "99", "displayName": "Unknown Team", "injuries": [
        {"status": "Out", "date": "2026-11-24T22:07Z",
         "athlete": {"displayName": "Ghost"}, "details": {}},
    ]},
]}


class InjuryFeedTests(unittest.TestCase):
    def test_parse_normalizes_and_skips_unknown(self):
        rows = parse(PAYLOAD)
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual(row["team"], "BOS")
        self.assertEqual(row["current_status"], "Out")
        self.assertEqual(row["match_method"], "espn_team_snapshot")
        self.assertEqual(row["game_id"], "")
        self.assertIn("Ankle", row["reason"])

    def test_snapshot_rows_enter_packet_timeline_by_team(self):
        g = dict(game_id="0020000001", home_team="BOS", away_team="WAS")
        res = injury_timeline(parse(PAYLOAD), g, "2026-11-25T02:00:00Z")
        self.assertEqual(res["teams"]["BOS"][0]["latest"]["status"], "Out")
        self.assertEqual(res["unmatched_or_invalid_rows"], 0)


if __name__ == "__main__":
    unittest.main()
