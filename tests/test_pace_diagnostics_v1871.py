import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from pace_diagnostics_v1871 import oracle,oracle_report,select_weight,ADV

class TestPaceDiagnostics(unittest.TestCase):
    def test_oracle_identity(self):
        r={"pace_actual":100,"pace_pred":95,"ppp_actual":[1.2,1.0],"ppp_pred":[1.1,1.1],
           "actual":{"total":220,"margin":20}}
        a=oracle(r)
        self.assertAlmostEqual(a["actual_both"]["total"],220)
        self.assertAlmostEqual(a["actual_both"]["margin"],20)
        self.assertAlmostEqual(a["actual_ppp_only"]["margin"],19)
        self.assertAlmostEqual(oracle_report([r])["metrics"]["actual_both"]["total"]["mae"],0)
    def test_weight_selected_only_from_supplied_validation(self):
        r={"actual":{"margin":5},"pred":{"score_fixed":{"margin":0},ADV:{"margin":10}}}
        best,grid=select_weight([r],"margin")
        self.assertEqual(best["advanced_weight"],.5)
        self.assertEqual(len(grid),11)
        r["pred"][ADV]["margin"]=0
        self.assertEqual(select_weight([r],"margin")[0]["advanced_weight"],0)
if __name__=="__main__":unittest.main()
