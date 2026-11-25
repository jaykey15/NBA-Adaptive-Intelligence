import sys,unittest,importlib.util
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from dynamic_ppp_v188 import weights,fit,contrast
from pace_efficiency_v187 import ridge

class TestDynamicPPP(unittest.TestCase):
    def test_contrast(self):
        h,a=contrast(1.2,1,1.3)
        self.assertAlmostEqual(h+a,2.2)
        self.assertAlmostEqual(h-a,.26)
    @unittest.skipUnless(importlib.util.find_spec("numpy"),"optional research dependency")
    def test_weights_and_fit(self):
        import numpy as np
        v={"half_life_days":30,"season_weight":.5}
        w=weights([0,30,30],[2025,2025,2024],2025,v)
        self.assertAlmostEqual(w.mean(),1)
        self.assertAlmostEqual(w[1]/w[0],.5)
        self.assertAlmostEqual(w[2]/w[1],.5)
        x=[[1,0],[0,1],[1,1],[0,0]];y=[3,4,5,2]
        np.testing.assert_allclose(fit(x,y,np.ones(4),20),ridge(x,y,20),rtol=1e-12)
if __name__=="__main__":unittest.main()
