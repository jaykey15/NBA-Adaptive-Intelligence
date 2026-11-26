import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from records import PROJECT,read
from totals_research import probabilities,outcome
from live_dynamic import build
C=read(PROJECT/"config/totals_live_v185.json")["live"]
class TotalsLiveTest(unittest.TestCase):
    def test_probability_push(self):
        p=probabilities(220,19,220)
        self.assertGreater(p["push"],0);self.assertAlmostEqual(p["under"],p["over"]);self.assertAlmostEqual(sum(p.values()),1)
        self.assertAlmostEqual(probabilities(220,19,220.5)["push"],0)
        self.assertEqual(outcome(220,220),"push")
    def test_dynamic_and_missing(self):
        p={"prediction_id":"p","projected_home_score":115,"projected_away_score":110}
        o={"game_id":"g","observation_id":"o","game_status":2,"data_quality":[],"period":2,"game_clock":"PT0M0.00S","source_event_time_utc":"2026-01-01T01:00:00Z","retrieved_at_utc":"2026-01-01T01:00:01Z","sides":{"home":{"score":60,"estimated_possessions":50},"away":{"score":50,"estimated_possessions":50}}}
        x=build(p,o,"2026-01-01T01:00:02Z",C)
        self.assertEqual(x["remaining_minutes"],24);self.assertGreater(x["total"],110);self.assertTrue(0<x["home_probability"]<1)
        self.assertIsNone(build(p,dict(o,period=5),"2026-01-01T01:00:02Z",C))
        self.assertIsNone(build(p,dict(o,data_quality=["stale"]),"2026-01-01T01:00:02Z",C))
        self.assertIsNone(build(p,o,"2026-01-01T01:10:00Z",C))
if __name__=="__main__":unittest.main()
