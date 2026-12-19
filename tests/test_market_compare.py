import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from market_compare import (compare_books, divergence_review, line_movement,
                            parse_action_network)

PAYLOAD = {"games": [{
    "start_time": "2026-12-19T23:00:00.000Z", "home_team_id": 158,
    "away_team_id": 176,
    "teams": [{"id": 158, "abbr": "CHA"}, {"id": 176, "abbr": "POR"}],
    "markets": {
        "15": {"event": {
            "moneyline": [{"side": "away", "odds": -175},
                          {"side": "home", "odds": 147}],
            "spread": [{"side": "away", "value": -4.5, "odds": -110},
                       {"side": "home", "value": 4.5, "odds": -110}],
            "total": [{"side": "over", "value": 210.5, "odds": -114},
                      {"side": "under", "value": 210.5, "odds": -111}]}},
        "30": {"event": {
            "moneyline": [{"side": "home", "odds": 156},
                          {"side": "away", "odds": -186}],
            "spread": [{"side": "away", "value": -5.5, "odds": -111},
                       {"side": "home", "value": 5.5, "odds": -111}],
            "total": [{"side": "over", "value": 210.5, "odds": -116},
                      {"side": "under", "value": 210.5, "odds": -111}]}}}}]}


class MarketCompareTest(unittest.TestCase):
    def test_parse_and_compare(self):
        parsed = parse_action_network(PAYLOAD)
        entry = parsed["POR@CHA"]
        self.assertEqual(len(entry["books"]), 2)
        comp = compare_books(entry["books"])
        self.assertEqual(comp["books_count"], 2)
        self.assertTrue(0.37 < comp["consensus_home_probability_devigged"] < 0.41)
        self.assertEqual(comp["best_home_price"]["moneyline"], 156)
        self.assertEqual(comp["best_away_price"]["moneyline"], -175)
        self.assertEqual(comp["spread_home_range"], [4.5, 5.5])
        self.assertEqual(comp["total_median"], 210.5)

    def test_line_movement(self):
        hist = [{"generated_at_utc": "t1",
                 "consensus_home_probability_devigged": 0.40,
                 "spread_home_median": 4.5, "total_median": 210.5},
                {"generated_at_utc": "t2",
                 "consensus_home_probability_devigged": 0.45,
                 "spread_home_median": 3.5, "total_median": 211.5}]
        move = line_movement(hist)
        self.assertEqual(move["direction"], "toward_home")
        self.assertAlmostEqual(move["consensus_home_probability_move"], 0.05)
        self.assertEqual(move["spread_home_move"], -1.0)
        self.assertIsNone(line_movement(hist[:1])["movement"])

    def test_divergence_review(self):
        comp = compare_books(parse_action_network(PAYLOAD)["POR@CHA"]["books"])
        flagged = divergence_review(0.60, comp, model_mu=2.0)
        self.assertTrue(flagged["flagged"])
        self.assertTrue(flagged["opposite_favorite"])
        self.assertIn("sos_schedule_strength", flagged["review_checklist"])
        calm = divergence_review(
            comp["consensus_home_probability_devigged"], comp)
        self.assertFalse(calm["flagged"])
        self.assertEqual(calm["review_checklist"], [])
        self.assertIsNone(divergence_review(None, comp)["flagged"])


if __name__ == "__main__":
    unittest.main()
