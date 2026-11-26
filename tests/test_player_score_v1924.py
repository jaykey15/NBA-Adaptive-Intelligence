import sys,unittest,importlib.util
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from player_score_v1924 import reconstruct,from_scores,residual,pair,apply,SCALES
class TestScoreMapping(unittest.TestCase):
    def test_identities(self):
        b=reconstruct(100,1.12,1.08);a=from_scores(100,220,4)
        for k in b:self.assertAlmostEqual(a[k],b[k])
        self.assertAlmostEqual(residual(reconstruct(105,1.13,1.07),b)["pace"],5)
    @unittest.skipUnless(importlib.util.find_spec("numpy"),"optional research dependency")
    def test_controls(self):
        import numpy as np
        b=reconstruct(100,1.1,1.0);x={k:np.array([0.]) for k in SCALES};co={k:np.array([1.,0.]) for k in SCALES}
        p=apply(b,x,co,"pace_only");q=apply(b,x,co,"ppp_only");a=apply(b,x,co,"direct")
        self.assertEqual(p["pace"],105);self.assertEqual(p["home_ppp"],b["home_ppp"])
        self.assertEqual(q["pace"],100);self.assertAlmostEqual(q["home_ppp"],1.3)
        self.assertEqual(a["pace"],100);self.assertAlmostEqual(a["total"],220)
        h={"learned":np.ones(10),"hist_dependency":np.ones(6)};z=pair(h,h,"legacy_hist")
        self.assertEqual(len(z["total"]),16);self.assertTrue(np.all(z["margin"]==0))
if __name__=="__main__":unittest.main()
