import sys,unittest
from pathlib import Path
from datetime import datetime,timezone
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from v202p0_shadow_mainline import observed_states,scores
from v202p0_shadow_review import evaluate
class ShadowMainlineTests(unittest.TestCase):
    def test_missing_report_is_unknown(self):
        states,_,n=observed_states({},datetime(2026,11,27,22,tzinfo=timezone.utc),{"MIA":[1]})
        self.assertEqual(states["MIA",1],("UnknownReport","UnknownReport",1.))
        self.assertEqual(n,0)
    def test_unlinked_not_healthy(self):
        v={"printed_report_time_et":"2026-11-27T20:00:00Z","retrieved_at_utc":"2026-11-27T21:00:00Z","statuses":[{"team":"MIA","person_id":None,"status":"Out","count":1}],"unknown_cells":{}}
        s,_,_=observed_states({"trajectory_versions":[v],"rosters":{"MIA":[{"person_id":1}]}},datetime(2026,11,27,22,tzinfo=timezone.utc),{"MIA":[1]})
        self.assertEqual(s["MIA",1][0],"Unlinked")
        self.assertEqual(s["MIA",1][1],"UnknownReport")
    def test_after_cutoff_not_used(self):
        v={"printed_report_time_et":"2026-11-27T21:00:00Z","retrieved_at_utc":"2026-11-27T23:00:00Z","statuses":[]}
        _,_,n=observed_states({"trajectory_versions":[v]},datetime(2026,11,27,22,tzinfo=timezone.utc),{"MIA":[1]})
        self.assertEqual(n,0)
    def test_score_components(self):
        a=scores({"pace":100,"home_ppp":1.2,"away_ppp":1.1,"margin":10,"total":230})
        self.assertEqual(a["home_points"],120)
        self.assertEqual(a["away_points"],110)
