import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from context_feed import injury_impact, normalize_name, packet_context, parse_lineups
from supplemental_archive import age_hours, as_of


class NameNormalizeTest(unittest.TestCase):
    def test_accent_and_suffix(self):
        self.assertEqual(normalize_name("Luka Dončić"), normalize_name("Luka Doncic"))
        self.assertEqual(normalize_name("Gary Payton II"), "gary payton")

    def test_injury_weight_matches_accented(self):
        weights = {normalize_name("Luka Dončić"): {
            "player_name": "Luka Dončić", "mpg": 35.0, "ppg": 30.0,
            "impact_points": 5.0}}
        rows = [{"team": "LAL", "report_player_name": "Luka Doncic",
                 "current_status": "Out"}]
        out = injury_impact(rows, weights)
        self.assertEqual(out["LAL"]["expected_absence_cost_points"], 5.0)
        self.assertEqual(out["LAL"]["unweighted_players"], [])


def lineup_html(teams_sides):
    parts = []
    for abbrev, side in teams_sides:
        parts.append(f'<span class="lineup__abbr">{abbrev}</span>')
        parts.append(
            f'<ul class="lineup__list is-{side}">'
            f'<span class="lineup__status is-confirmed">Confirmed Lineup</span>'
            f'<li class="lineup__player is-pct-play-100">'
            f'<div class="lineup__pos">PG</div>'
            f'<a title="Player {abbrev}">P</a></li></ul>')
    return "".join(parts)


class LineupValidationTest(unittest.TestCase):
    def test_valid_pair(self):
        out = parse_lineups(lineup_html([("POR", "visit"), ("CHA", "home")]))
        self.assertEqual(sorted(out), ["CHA", "POR"])

    def test_count_mismatch_raises(self):
        html = lineup_html([("POR", "visit"), ("CHA", "home")])
        html += '<span class="lineup__abbr">LAL</span>'
        with self.assertRaises(ValueError):
            parse_lineups(html)

    def test_side_alternation_raises(self):
        with self.assertRaises(ValueError):
            parse_lineups(lineup_html([("POR", "home"), ("CHA", "visit")]))


class SnapshotAgeTest(unittest.TestCase):
    def test_age_and_warning(self):
        context = {"teams": {}, "odds": {}, "market_compare": {},
                   "generated_at_utc": "2026-12-19T00:00:00Z"}
        game = {"home_team": "CHA", "away_team": "POR",
                "scheduled_tipoff_utc": "2026-12-20T00:00:00Z"}
        out = packet_context(context, game)
        self.assertEqual(out["context_age_hours_at_tipoff"], 24.0)
        self.assertIn("over_12h", out["freshness_warning"])


class ArchiveAsOfTest(unittest.TestCase):
    HISTORY = [
        {"path": "warehouse/supplemental/a.json",
         "generated_at_utc": "2026-12-19T09:25:00Z", "status": "published"},
        {"path": None, "generated_at_utc": "2026-12-19T19:25:00Z",
         "status": "fetch_failed_no_snapshot"},
        {"path": "warehouse/supplemental/b.json",
         "generated_at_utc": "2026-12-19T21:25:00Z", "status": "published",
         "context_generated_at_utc": "2026-12-19T09:25:00Z"},
    ]

    def test_as_of(self):
        self.assertEqual(as_of(self.HISTORY, "2026-12-19T12:00:00Z")["path"],
                         "warehouse/supplemental/a.json")
        self.assertIsNone(as_of(self.HISTORY, "2026-12-19T20:00:00Z")["path"])
        self.assertIsNone(as_of(self.HISTORY, "2026-12-18T00:00:00Z"))

    def test_carried_age_uses_original_context_time(self):
        entry = as_of(self.HISTORY, "2026-12-20T00:00:00Z")
        self.assertEqual(age_hours(entry, "2026-12-20T00:00:00Z"), 14.6)


if __name__ == "__main__":
    unittest.main()
