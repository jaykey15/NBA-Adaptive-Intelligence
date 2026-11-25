import sys,unittest
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from blowout import probs,interval,assess,distribution,quarter_draws,gate
class BlowoutTests(unittest.TestCase):
    def test_tail_direction_exact_threshold(self):
        self.assertEqual(probs([-20,-10,0,10,20]),{"home_ge10":.4,"home_ge20":.2,"away_ge10":.4,"away_ge20":.2})
        self.assertEqual(interval([0,10,20]),[2,10,18])
    def test_empty_history_no_fake_numbers(self):
        l=SimpleNamespace(rows={"prediction":{},"result":{}})
        d=distribution(l,{"data_cutoff_utc":"2026-11-25T00:00:00Z","rule_version":"1.0.0","projected_margin":12})
        self.assertEqual(d["sample_games"],0)
        self.assertTrue(all(v is None for v in d["margin_probabilities"].values()))
        self.assertTrue(all(v is None for x in d["quarter_margin_distributions"].values() for v in x.values()))
    def test_single_vs_cumulative(self):
        rows=[{"center":4,"quarters":[1,2,3,4]}]
        self.assertEqual(quarter_draws(rows,8,"Q2",False),[3])
        self.assertEqual(quarter_draws(rows,8,"Q2",True),[5])
    def test_admission_requires_module(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/"config").mkdir();(root/"config/blowout.json").write_text("{}")
            with self.assertRaises(ValueError):gate(SimpleNamespace(root=root),{})
    def test_small_history_no_gate(self):
        a,_=assess([])
        self.assertFalse(a["active"])
        self.assertEqual(a["status"],"insufficient_history")
