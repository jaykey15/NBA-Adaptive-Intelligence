import sys,unittest,importlib.util
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from player_dependency_v1911 import pair,signals,active,gate_study,BLOCKS
class TestDependency(unittest.TestCase):
    def test_gate_boundary(self):
        r={"signals":{"churn":.25}}
        self.assertTrue(active(r,{"signal":"churn","threshold":.25}))
        self.assertFalse(active(r,{"signal":"churn","threshold":.26}))
        self.assertFalse(active(r,{"signal":"never","threshold":None}))
        self.assertTrue(active(r,{"signal":"always","threshold":None}))
    @unittest.skipUnless(importlib.util.find_spec("numpy"),"optional research dependency")
    def test_blocks_and_signal(self):
        import numpy as np
        h={"learned":np.zeros(10),"hist_dependency":np.array([.2,.3,.6,1,2,.4])}
        a={"learned":np.zeros(10),"hist_dependency":np.array([.1,.1,.5,0,0,.2])}
        self.assertEqual(len(pair(h,a,"hist",BLOCKS["full"])["total"]),16)
        self.assertEqual(len(pair(h,a,"hist",BLOCKS["no_replacement"])["margin"]),14)
        z=pair(h,a,"hist",BLOCKS["interaction"])
        np.testing.assert_allclose(z["total"][-2:],[.085,.115])
        self.assertAlmostEqual(signals(h,a)["churn"],.3)
        self.assertAlmostEqual(signals(h,a)["lost_shot"],.2)
if __name__=="__main__":unittest.main()
