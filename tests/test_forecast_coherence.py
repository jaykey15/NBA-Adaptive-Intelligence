import json
import pathlib
import sys
import unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from forecast_coherence import check_forecast

class TestForecastCoherence(unittest.TestCase):
    def setUp(self):
        self.good=dict(projected_home_score=118,projected_away_score=112,projected_total=230,projected_margin=6,home_win_probability=.678,away_win_probability=.322)
    def test_consistent(self):
        self.assertEqual(check_forecast(self.good)["status"],"consistent")
    def test_wrong_total_margin_probability(self):
        self.good.update(projected_total=225,projected_margin=-6,away_win_probability=.4)
        self.assertEqual(len(check_forecast(self.good)["errors"]),3)
    def test_skew_is_warning(self):
        self.good.update(home_win_probability=.48,away_win_probability=.52)
        self.assertEqual(check_forecast(self.good)["status"],"review")
    def test_unknown(self):
        self.assertEqual(check_forecast({})["status"],"review")
    def test_invalid_number(self):
        self.good["home_win_probability"]=float("nan")
        self.assertEqual(check_forecast(self.good)["status"],"error")
    def test_fixture_integrity(self):
        d=ROOT/"tests"/"fixtures"
        q=json.loads((d/"ai_reasoning_questions_v202.json").read_text(encoding="utf-8"))
        a=json.loads((d/"ai_reasoning_answers_v202.json").read_text(encoding="utf-8"))
        self.assertEqual(len(q),60)
        self.assertEqual(len({x["id"] for x in q}),60)
        self.assertEqual({x["id"] for x in q},{x["id"] for x in a})
        self.assertEqual(sum(x["split"]=="development" for x in q),36)
        self.assertEqual(sum(x["split"]=="candidate_holdout" for x in q),24)
        self.assertTrue(all(x["synthetic"] and "expected" not in x for x in q))
