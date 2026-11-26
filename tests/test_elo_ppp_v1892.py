import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from elo_ppp_v1892 import orient,split_gap,strength_features
from historical_training import feature_rows

class TestEloPPP(unittest.TestCase):
    def test_contrast_preserves_total(self):
        h,a=split_gap(1.2,1.0,.3)
        self.assertAlmostEqual(h+a,2.2)
        self.assertAlmostEqual(h-a,.3)
        self.assertEqual(orient([1,2,3,4],1),[-1,-2,3,-4])
    def test_score_feature_replay(self):
        cfg={"minimum_prior_team_games":5,"model":{"elo_initial":1500,"elo_home":60,"elo_k":20,"season_regression":.25}}
        g=[dict(source_id=str(i),season=2023,date="2023-11-%02d"%(i+1),home="BOS",away="MIA",home_score=110+i,away_score=100) for i in range(7)]
        s=strength_features(g,cfg);rows=feature_rows(g,cfg)
        self.assertEqual(len(rows),2)
        for r in rows:
            for a,b in zip(s[r["game_id"]],r["x"]):self.assertAlmostEqual(a,b)
        self.assertEqual(s["0"][1:], [0,0,0])
        # Change target game's result: its pregame features must be identical.
        g[-1]["home_score"]=95
        self.assertEqual(strength_features(g,cfg)["6"],s["6"])
if __name__=="__main__":unittest.main()
