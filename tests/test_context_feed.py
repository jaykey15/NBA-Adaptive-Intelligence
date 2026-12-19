import sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from context_feed import (impact_points, injury_impact, parse_lineups,
                          parse_odds, parse_player_weights, schedule_context)


class ContextFeedTest(unittest.TestCase):
    def test_impact_formula(self):
        self.assertEqual(impact_points(36.4, 36.1), 5.64)
        self.assertEqual(impact_points(12, 4), 0.4)
        self.assertIsNone(impact_points(None, 10))

    def test_parse_player_weights(self):
        payload = {"categories": [{"name": "general", "names": ["gamesPlayed", "avgMinutes"]},
                                  {"name": "offensive", "names": ["avgPoints"]}],
                   "athletes": [{"athlete": {"displayName": "Star Player"},
                                 "categories": [{"name": "general", "values": [20, 34.0]},
                                                {"name": "offensive", "values": [28.0]}]}]}
        weights = parse_player_weights(payload)
        self.assertEqual(weights["star player"]["impact_points"], 4.63)

    def test_injury_impact_caps_and_factors(self):
        weights = {"star player": {"player_name": "Star Player", "mpg": 34, "ppg": 28,
                                   "impact_points": 4.63}}
        rows = [{"team": "LAL", "report_player_name": "Star Player", "current_status": "Out"},
                {"team": "LAL", "report_player_name": "Unknown Guy", "current_status": "Day-To-Day"}]
        out = injury_impact(rows, weights)["LAL"]
        self.assertEqual(out["expected_absence_cost_points"], 4.63)
        self.assertEqual(out["unweighted_players"], ["Unknown Guy"])

    def test_parse_lineups(self):
        html = ('<div class="lineup__abbr">NYK</div><div class="lineup__abbr">WAS</div>'
                '<ul class="lineup__list is-visit">'
                '<li class="lineup__status is-expected"><div></div>Expected Lineup </li>'
                '<li class="lineup__player is-pct-play-50" title="Questionable">'
                '<div class="lineup__pos">PG</div><a title="A Guard" href="#">A Guard</a></li>'
                '<li class="lineup__player is-pct-play-0 has-injury-status" title="Out">'
                '<div class="lineup__pos">C</div><a title="Out Big" href="#">Out Big</a></li></ul>'
                '<ul class="lineup__list is-home">'
                '<li class="lineup__status is-confirmed"><div></div>Confirmed Lineup </li>'
                '<li class="lineup__player is-pct-play-75" title="Probable">'
                '<div class="lineup__pos">SG</div><a title="B Wing" href="#">B Wing</a></li></ul>')
        out = parse_lineups(html)
        self.assertEqual(out["NYK"]["lineup_status"], "expected")
        self.assertEqual(out["NYK"]["questionable_proxy"], ["A Guard"])
        self.assertEqual(len(out["NYK"]["starters"]), 1)  # pct-0 ruled out excluded
        self.assertEqual(out["WAS"]["probable_proxy"], ["B Wing"])

    def test_schedule_context_rest(self):
        events = [{"home_team": "LAL", "away_team": "MIN", "tipoff_utc": "2026-12-19T03:00:00Z"},
                  {"home_team": "DEN", "away_team": "LAL", "tipoff_utc": "2026-12-20T02:00:00Z"}]
        out = schedule_context(events, "2026-12-20T02:00:00Z")["LAL"]
        self.assertEqual(out["rest_hours"], 23.0)
        self.assertTrue(out["back_to_back"])

    def test_parse_odds_devig(self):
        summary = {"pickcenter": [{"provider": {"name": "DraftKings"}, "details": "ATL -4.5",
                                   "spread": -4.5, "overUnder": 219.5,
                                   "homeTeamOdds": {"moneyLine": -166},
                                   "awayTeamOdds": {"moneyLine": 139}}]}
        out = parse_odds(summary, "ATL", "ORL")
        self.assertAlmostEqual(out["home_implied_probability_devigged"], 0.5986, places=3)
        self.assertIsNone(parse_odds({}, "ATL", "ORL"))


if __name__ == "__main__":
    unittest.main()
