import sys,unittest,importlib.util
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
if importlib.util.find_spec('numpy'):
    import numpy as np
    from system_screen_v193 import inputs,correlation,oracle_diagnostic
@unittest.skipUnless(importlib.util.find_spec('numpy'),'optional research dependency')
class TestSystemScreen(unittest.TestCase):
    def test_feature_blocks(self):
        b={"pace":100,"home_ppp":1.1,"away_ppp":1.0,"total":210,"margin":10}
        h={k:np.arange(16.) for k in ("total","margin")}
        n={k:h[k]+2 for k in h}
        x=inputs(b,h,n)
        self.assertEqual(x["total"]["full"].shape,(37,))
        np.testing.assert_allclose(x["margin"]["delta"][-16:],2)
        np.testing.assert_allclose(x["total"]["team"],[100,1.1,1,210,10])
        self.assertIsNone(correlation([1,1],[2,3]))
        self.assertAlmostEqual(correlation([1,2,3],[3,2,1]),-1)
    def test_oracle_identity(self):
        a={"pace":100,"home_ppp":1.2,"away_ppp":1.,"total":220,"margin":20}
        p={"pace":98,"home_ppp":1.1,"away_ppp":1.,"total":205.8,"margin":9.8}
        o=oracle_diagnostic([{"actual":a,"pred":{"T30_direct_refit":p}}])
        for k in ("total","margin"):self.assertAlmostEqual(o["both"][k]["mae"],0)
if __name__=="__main__":unittest.main()
