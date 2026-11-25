import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from shadow_trial import compute,win_probability,BASE
class ShadowTests(unittest.TestCase):
    def base(self):
        return {"model_name":BASE,"research":{"variant":"production"},"projected_margin":5,"projected_total":231,"home_win_probability":win_probability(5,"normal",13),"evidence_trace":{"items":[{"id":"inj","margin_delta":4},{"id":"other","margin_delta":-1}]}}
    def test_projection(self):
        out=compute(self.base(),["inj"],{"kind":"normal","scale":13})
        self.assertEqual(out["projected_margin"],1)
        self.assertEqual(out["projected_home_score"],116)
        self.assertEqual(out["projected_away_score"],115)
    def test_refuse_wrong_direction(self):
        with self.assertRaises(ValueError):compute(self.base(),["other"],{"kind":"normal","scale":13})
    def test_refuse_mapping_fit_error(self):
        with self.assertRaises(ValueError):compute(self.base(),["inj"],{"kind":"normal","scale":4})
if __name__=="__main__":unittest.main()
