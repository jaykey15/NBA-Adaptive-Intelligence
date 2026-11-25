import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from archive_result_recovery import recover,clock_minutes,official
class RecoveryTests(unittest.TestCase):
    def test_clock_units(self):
        self.assertEqual(clock_minutes("27:59"),1679)
        self.assertEqual(clock_minutes("PT01M06.00S"),66)
        with self.assertRaises(ValueError):clock_minutes("12:99")
    def test_official_locator(self):
        gid="0022600052"
        self.assertTrue(official("https://www.nba.com/game/det-vs-orl-"+gid+"/box-score",gid,"box"))
        self.assertFalse(official("https://example.org/game/det-vs-orl-"+gid+"/box-score",gid,"box"))
    def test_no_final_no_result(self):
        with self.assertRaises(ValueError):recover("0022600052","ORL","DET",[],[])
    def test_real_archive_readback_when_present(self):
        # Real archive integration check only when fixture already exists; never synthetic production records.
        from records import PROJECT
        from archive_result_recovery import archive_result
        if not (PROJECT/"live/observations/2026-11-25T02-51-20.426638Z-71095809ca719915ef5fe4bd.jsonl").exists():
            self.skipTest("No historical archive fixture")
        d=archive_result(PROJECT,"0022600052","ORL","DET")
        self.assertEqual(d["final_score"],{"home":86,"away":104})
        self.assertEqual(d["actual_tipoff_utc"],"2026-11-25T00:11:14.596Z")
        self.assertEqual(d["final_at_utc"],d["final_time_bounds"]["upper_utc"])
        self.assertGreater(len(d["player_actuals"]),10)
if __name__=="__main__":unittest.main()
