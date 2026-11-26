import sys,unittest,importlib.util
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from player_minutes_v1923 import scenario,variants
@unittest.skipUnless(importlib.util.find_spec("numpy"),"optional research dependency")
class TestProbabilityMinutes(unittest.TestCase):
    def test_scenario_capacity_and_conservation(self):
        import numpy as np
        w={i:float(i+1) for i in range(8)};p={i:.001 for i in w}
        result,repair=scenario(w,p,np.full((64,8),.5))
        self.assertEqual(repair,1);self.assertAlmostEqual(sum(result.values()),240)
        self.assertTrue(all(0<=m<=48 for m in result.values()))
        self.assertEqual(sum(m>0 for m in result.values()),5)
    def test_ratio_and_unconditional(self):
        import numpy as np
        from player_rotation_v190 import allocate
        raw={i:10.+i for i in range(8)};h={i:.5 for i in raw};cond={i:20. for i in raw}
        z,_=variants(raw,cond,h,h,np.full((64,8),.3))
        for p,v in allocate(raw).items():self.assertAlmostEqual(z["ratio"][p],v)
        for w in z.values():self.assertAlmostEqual(sum(w.values()),240)
if __name__=="__main__":unittest.main()
