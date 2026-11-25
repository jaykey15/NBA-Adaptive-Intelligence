import sys,unittest,importlib.util
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from decoupled_score_v1893 import reconstruct,pair_design,shared_fit,gap_fit
from dynamic_ppp_v188 import fit

class TestDecoupled(unittest.TestCase):
    def test_reconstruction(self):
        x=reconstruct({"total":225.5,"margin":-3.5})
        self.assertAlmostEqual(x["home_score"],111)
        self.assertAlmostEqual(x["away_score"],114.5)
        with self.assertRaises(ValueError):reconstruct({"total":3,"margin":4})
    @unittest.skipUnless(importlib.util.find_spec("numpy"),"optional research dependency")
    def test_equivalent_penalty_and_loss(self):
        import numpy as np
        x=np.array([[1,2],[3,4],[1,-2],[2,1],[0,1],[3,-2]],float)
        y=np.array([1.1,1.2,.9,1.3,1.05,.95]);w=np.array([.8,1,1.2])
        m,d=pair_design(x);ym=(y[::2]+y[1::2])/2;yd=(y[::2]-y[1::2])/2
        np.testing.assert_allclose(shared_fit(m,d,ym,yd,w,10),fit(x,y,np.repeat(w,2),20),atol=1e-12)
        self.assertEqual(len(gap_fit(d,yd,w,10)),2)
if __name__=="__main__":unittest.main()
