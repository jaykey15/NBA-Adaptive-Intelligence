import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from market_residual import fit,predict,allocate,paper_plan,paper_run
from records import PROJECT,read
C=read(PROJECT/"config/market_residual.json")["paper"]
class ResidualTests(unittest.TestCase):
    def test_fit_offset(self):
        rows=[{"open":{"p":.6},"math":{"p":.6},"features":[0.,0.,0.,0.],"y":int(i<60)} for i in range(100)]
        b=fit(rows,"residual",25)
        self.assertAlmostEqual(predict(rows[0],b,"residual"),.6,places=6)
    def test_allocation(self):
        a=allocate([100.,1.,1.],3.,2.)
        self.assertAlmostEqual(sum(a),3);self.assertAlmostEqual(a[0],2)
        self.assertTrue(all(x<=2 for x in a))
    def test_paper_loss_cap_and_label_free_plan(self):
        p=[(.9,.7),(.7,.6),(.3,.4)]
        side,a=paper_plan(p,"residual_confidence_weighted",C)
        self.assertEqual(side,[True,True,False])
        self.assertAlmostEqual(sum(a),3)
        rows=[{"day":"2025-10-01","y":int(not h),"residual":{"p":x},"open":{"p":m}} for h,(x,m) in zip(side,p)]
        report,_=paper_run(rows,"residual_confidence_weighted",.05,C)
        self.assertAlmostEqual(report["net_virtual_units"],-3)
        self.assertEqual(report["correct"],0)
    def test_uniform_and_weighted_same_exposure(self):
        p=[(.8,.7),(.65,.6),(.52,.51)]
        s,a=paper_plan(p,"residual_flat",C);t,b=paper_plan(p,"residual_disagreement_weighted",C)
        self.assertEqual(s,t);self.assertAlmostEqual(sum(a),sum(b));self.assertNotEqual(a,b)
if __name__=="__main__":unittest.main()
