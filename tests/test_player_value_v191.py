import sys,unittest,importlib.util
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from player_value_v191 import reference_minutes,responsibility_shares,identity_vector,dependency,fit_joint,predict_joint,pair_features
class TestPlayerValue(unittest.TestCase):
    def test_reference(self):
        h=[(1,{i:48. for i in range(5)}),(2,{i:48. for i in range(1,6)})]
        r=reference_minutes(h)
        self.assertAlmostEqual(sum(r.values()),240);self.assertEqual(r[0],24)
        d=identity_vector(h[1][1],r);self.assertAlmostEqual(sum(d.values()),0)
        self.assertEqual(d,{0:-.5,5:.5})
        self.assertEqual(responsibility_shares([(1,{1:(8,2),2:(2,8)})]),{1:[.8,.2],2:[.2,.8]})
    @unittest.skipUnless(importlib.util.find_spec("numpy"),"optional research dependency")
    def test_dependency_and_unseen_identity(self):
        import numpy as np
        from dynamic_ppp_v188 import fit
        ref={p:48. for p in range(5)};w={p:48. for p in range(1,6)}
        f={p:np.ones(8) for p in range(6)}
        d=dependency(w,ref,{0:[.3,.4]},f)
        np.testing.assert_allclose(d,[.3,.4,1,0,0,.4])
        seq=[(i,{"total":(np.array([float(i)]),{})},{"total":2*i+1}) for i in range(1,5)]
        co=fit_joint(seq,"total",2)
        base=fit([[float(i)] for i in range(1,5)],[(2*i+1)/10 for i in range(1,5)],np.ones(4),20)
        np.testing.assert_allclose(co[0],base,atol=1e-12)
        self.assertAlmostEqual(predict_joint(co,(np.array([2.]),{999:1})),base[0]+2*base[1])
if __name__=="__main__":unittest.main()
