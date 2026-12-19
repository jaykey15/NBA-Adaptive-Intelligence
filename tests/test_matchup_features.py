import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from matchup_features import (fg3_clash_adjustment, matchup_features,
                              team_style)

def profile(fg3_freq, opp_fg3_pct, rim_freq, opp_rim_pct, tov, forced,
            oreb, dreb, pace, mins):
    def zones(freq3, pct3, freq_rim, pct_rim):
        return {"zones": {
            "corner_three_proxy": {"frequency": freq3 / 2, "fga": 100, "fgm": pct3 * 100},
            "noncorner_three": {"frequency": freq3 / 2, "fga": 100, "fgm": pct3 * 100},
            "two_0_to_lt4ft": {"frequency": freq_rim, "fga": 100, "fgm": pct_rim * 100}}}
    return {
        "derived_season_fourfactors": {
            "fta_rate": 0.25, "opp_fta_rate": 0.24, "tm_tov_pct": tov,
            "opp_tov_pct": forced, "oreb_pct": oreb, "opp_oreb_pct": 0.25,
            "efg_pct": 0.54, "opp_efg_pct": 0.53},
        "derived_season_advanced": {"dreb_pct": dreb, "pace": pace},
        "shot_zone_profile": {"data": {
            "offense": zones(fg3_freq, 0.36, rim_freq, 0.65),
            "defense": zones(0.40, opp_fg3_pct, 0.25, opp_rim_pct)}},
        "players_from_logs": [
            {"season": {"min": m, "games": 20}} for m in mins],
    }

class MatchupFeaturesTest(unittest.TestCase):
    def test_clash_direction(self):
        home = profile(0.50, 0.39, 0.30, 0.70, 0.11, 0.17, 0.32, 0.76,
                       102, [36, 34, 32, 30, 28, 20, 15, 10])
        away = profile(0.35, 0.33, 0.20, 0.60, 0.17, 0.12, 0.24, 0.70,
                       96, [38, 36, 34, 32, 30, 8, 6, 4])
        out = matchup_features(home, away)
        f = out["features"]
        self.assertGreater(f["fg3_clash"], 0)
        self.assertGreater(f["rim_clash"], 0)
        self.assertGreater(f["tov_clash"], 0)
        self.assertGreater(f["rebound_clash"], 0)
        self.assertEqual(f["pace_diff"], 6)
        self.assertGreater(f["rotation_players_diff"], 0)
        self.assertIn("do not add them to mu", out["note"])
        # fg3 clash enters mu small-weight and capped.
        self.assertGreater(out["mu_adjustment_fg3_clash"], 0)
        self.assertLessEqual(out["mu_adjustment_fg3_clash"], 0.5)

    def test_missing_is_none_not_zero(self):
        out = matchup_features({}, {})
        self.assertTrue(all(v is None for v in out["features"].values()))
        self.assertIsNone(team_style({})["fg3_frequency"])
        self.assertIsNone(out["mu_adjustment_fg3_clash"])

    def test_fg3_adjustment_weight_and_cap(self):
        self.assertAlmostEqual(fg3_clash_adjustment({"fg3_clash": 1.0}), 0.20)
        self.assertEqual(fg3_clash_adjustment({"fg3_clash": 10.0}), 0.5)
        self.assertEqual(fg3_clash_adjustment({"fg3_clash": -10.0}), -0.5)
        self.assertIsNone(fg3_clash_adjustment({"fg3_clash": None}))
        self.assertIsNone(fg3_clash_adjustment({}))

if __name__ == "__main__":
    unittest.main()
