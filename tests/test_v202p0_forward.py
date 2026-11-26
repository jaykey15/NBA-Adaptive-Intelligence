import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from v202p0_forward import Strength,validate_prior,final_forward,forward
from elo_ppp_v1892 import strength_features
class ForwardTests(unittest.TestCase):
    def test_target_has_no_labels(self):
        f={"id":"future","day":"2026-11-27","season":2026,"home":"NYK","away":"MIA"}
        validate_prior([{"id":"old","day":"2026-11-26"}],f)
        for g in ({"id":"old","day":f["day"]},{"id":"future","day":"2026-11-26"}):
            with self.assertRaises(ValueError):validate_prior([g],f)
        with self.assertRaises(ValueError):validate_prior([],dict(f,home_score=110))
        with self.assertRaises(ValueError):forward([],f,{}, {},{}, {},{}, {},30,{})
    def test_strength_parity_with_original(self):
        cfg={"minimum_prior_team_games":10,"model":{"elo_initial":1500,"elo_k":20,"elo_home":60,"season_regression":.25}}
        g=[{"id":str(i),"day":d,"season":y,"home":h,"away":a,"home_box":{"pts":p},"away_box":{"pts":q}} for i,(d,y,h,a,p,q) in enumerate([("2025-11-01",2025,"NYK","MIA",110,100),("2025-11-03",2025,"MIA","NYK",112,114),("2026-10-22",2026,"NYK","MIA",100,108),("2026-10-24",2026,"MIA","NYK",113,99)])]
        original=strength_features([{"source_id":x["id"],"date":x["day"],"season":x["season"],"home":x["home"],"away":x["away"],"home_score":x["home_box"]["pts"],"away_score":x["away_box"]["pts"]} for x in g],cfg)
        s=Strength(cfg)
        for x in g:
            s.begin(x["season"])
            for a,b in zip(s.feature(x),original[x["id"]]):self.assertAlmostEqual(a,b,places=12)
            s.update([x])
    def test_weekly_residual_minimum(self):
        f={"id":"future","day":"2026-11-27","season":2026,"home":"NYK","away":"MIA"}
        with self.assertRaises(ValueError):final_forward([],f,{}, {},30)
