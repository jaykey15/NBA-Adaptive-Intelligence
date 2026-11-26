import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from risk_adjusted_paper import daily_metrics, normalize_reference

class RiskAdjustedPaperTests(unittest.TestCase):
    dates=["2026-01-01","2026-01-02","2026-01-03","2026-01-04"]
    def test_reference_rescaling(self):
        r=normalize_reference()
        self.assertEqual(r["initial_virtual_units"],100)
        self.assertAlmostEqual(r["scenarios"]["0.03"]["residual_flat"]["ending_units"],98.63130385744675)
        self.assertIsNone(r["scenarios"]["0.03"]["residual_flat"]["daily_expected_shortfall_95"])
        self.assertEqual(r["scenarios"]["0.03"]["zero_exposure_no_participation"]["ending_units"],100)
    def test_drawdown_and_streak(self):
        m=daily_metrics(zip(self.dates,[2,-3,-1,0]),self.dates)["metrics"]
        self.assertEqual(m["ending_units"],98)
        self.assertEqual(m["max_daily_close_drawdown_units"],4)
        self.assertAlmostEqual(m["max_daily_close_drawdown_fraction"],4/102)
        self.assertEqual(m["max_consecutive_negative_days"],2)
        self.assertAlmostEqual(m["daily_expected_shortfall_95_units"],3)
    def test_missing_not_zero(self):
        r=daily_metrics([(self.dates[0],0),(self.dates[1],None)],self.dates)
        self.assertEqual(r["status"],"incomplete")
        self.assertEqual(r["coverage"],.25)
        self.assertIsNone(r["metrics"])
    def test_explicit_no_exposure(self):
        m=daily_metrics(zip(self.dates,[0]*4),self.dates)["metrics"]
        self.assertEqual(m["ending_units"],100)
        self.assertEqual(m["daily_expected_shortfall_95_units"],0)
    def test_duplicate_invalid(self):
        with self.assertRaises(ValueError):daily_metrics([(self.dates[0],0)]*2,self.dates)
    def test_nonfinite_invalid(self):
        with self.assertRaises(ValueError):daily_metrics([(self.dates[0],float("nan"))],self.dates)
    def test_negative_balance_invalid(self):
        with self.assertRaises(ValueError):daily_metrics(zip(self.dates,[-101,0,0,0]),self.dates)
