import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from source_sample import approved_asset,sample
from source_reconcile import unique_fixture,check_game
class CandidateTests(unittest.TestCase):
    def test_permission_precedes_network(self):
        cfg={"assets":[{"id":"x"}]}
        with self.assertRaises(ValueError):sample(cfg,"x","2026-11-25T00:00:00Z",lambda *_:self.fail("network before approval"))
    def test_exact_fixture_unique(self):
        row={"home_team":"DEN","away_team":"DAL","season":2027,"league":"NBA","scheduled_tipoff_utc":"2026-11-25T03:00:00Z"}
        f={**row,"game_id":"0022600054"}
        self.assertEqual(unique_fixture(row,[f]),"0022600054")
        with self.assertRaises(ValueError):unique_fixture(row,[f,{**f,"game_id":"other"}])
    def test_box_periods_and_rotations(self):
        g={"home_team":"DEN","away_team":"DAL","score":{"DEN":100,"DAL":90},"overtime_periods":0,"period_scores":[{"DEN":25,"DAL":22},{"DEN":25,"DAL":23}]*2}
        g["players"]=[{"team":t,"player_id":str(i),"played":True,"seconds":2880,"points":20 if t=="DEN" else 18} for t in ("DEN","DAL") for i in range(5)]
        g["stints"]=[{"team":p["team"],"player_id":p["player_id"],"in_seconds":0,"out_seconds":2880,"matches_box_score":True} for p in g["players"]]
        self.assertTrue(check_game(g)["rotations"])
        g["stints"][0]["out_seconds"]=2879
        with self.assertRaises(ValueError):check_game(g)
    def test_period_conflict(self):
        g={"home_team":"DEN","away_team":"DAL","score":{"DEN":100,"DAL":90},"overtime_periods":0,"period_scores":[{"DEN":25,"DAL":22}]*4}
        with self.assertRaises(ValueError):check_game(g)
