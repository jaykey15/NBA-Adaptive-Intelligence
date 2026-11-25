import sys,unittest,importlib.util
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from four_factors_v189 import profiles,feature_block,cols,multifit
from dynamic_ppp_v188 import fit

@unittest.skipUnless(importlib.util.find_spec("numpy"),"optional research dependency")
class TestFourFactors(unittest.TestCase):
    def test_profile_and_leakage(self):
        import numpy as np
        c=np.array([.53,.25,.13,.25])
        a=c+.1;b=c-.1
        o,d=profiles([(10,a,b)],70,c,60,5)
        np.testing.assert_allclose(o,(.5*a+5*c)/5.5)
        np.testing.assert_allclose(d,(.5*b+5*c)/5.5)
        with self.assertRaises(ValueError):profiles([(70,a,b)],70,c,60,5)
    def test_feature_and_ablation(self):
        import numpy as np
        np.testing.assert_allclose(feature_block([2,3],[3,4],np.array([1,1]),np.array([1,1])),[1,2,2,2,3,6])
        self.assertEqual(cols({"blocks":[1],"interaction":False},2),[0,1,5,6])
        self.assertEqual(cols({"blocks":[1],"interaction":True},2),[0,1,5,6,7])
    def test_multifit(self):
        import numpy as np
        x=np.array([[1,0],[0,1],[1,1],[0,0]],float)
        y=np.array([[1,2],[3,4],[5,6],[7,8]],float);w=np.array([.8,1,1.2,1])
        m=multifit(x,y,w,20)
        for i in range(2):np.testing.assert_allclose(m[:,i],fit(x,y[:,i],w,20),atol=1e-12)
if __name__=="__main__":unittest.main()
