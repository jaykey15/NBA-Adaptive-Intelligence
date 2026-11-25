import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from pace_efficiency import target,decompose,chronological
class PaceEfficiencyTests(unittest.TestCase):
    def fixture(self,i=0,day="2025-10-01"):
        b={"pts":110,"fgm":40,"fg3m":10,"ftm":20,"fga":85,"fta":23,"orb":10,"drb":32,"tov":13}
        a=dict(b,pts=106,fgm=38)
        return {"id":str(i),"day":day,"home":"A","away":"B","duration_minutes":48,"home_box":b,"away_box":a}
    def test_identity_and_ottime(self):
        a=target(self.fixture());self.assertAlmostEqual(a["regulation_equivalent_total"],216)
        b=target(dict(self.fixture(),duration_minutes=53))
        self.assertAlmostEqual(b["regulation_equivalent_total"],216*48/53)
        self.assertEqual(b["overtime_minutes"],5)
    def test_decomposition(self):
        p={"pace":100,"home_ppp":1.2,"away_ppp":1.1}
        a={"pace":95,"home_ppp":1.1,"away_ppp":1.0}
        v=decompose(p,a)
        self.assertAlmostEqual(v["total_error"],30.5)
        self.assertAlmostEqual(v["pace"]+v["home_efficiency"]+v["away_efficiency"],30.5)
    def test_invalid_box(self):
        g=self.fixture();g["home_box"]["pts"]=999
        with self.assertRaises(ValueError):target(g)
    def test_chronology_no_same_day(self):
        cfg={"ridge_lambda":20,"minimum_prior_team_games":2,"minimum_fit_games":2,"rolling_window_games":30}
        gs=[self.fixture(i,"2025-10-"+str(i+1).zfill(2)) for i in range(3)]
        a=chronological(gs,cfg);self.assertEqual(len(a),1);self.assertEqual(a[0]["id"],"2")
        self.assertIn("opponent_adjusted_team_effects",a[0]["errors"])
        gs[2]["day"]=gs[1]["day"]
        with self.assertRaises(ValueError):chronological(gs,cfg)
if __name__=="__main__":unittest.main()
