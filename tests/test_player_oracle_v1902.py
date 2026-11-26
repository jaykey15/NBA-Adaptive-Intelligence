import sys,unittest,importlib.util
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from player_oracle_v1902 import design
from player_rotation_v190 import allocate,rotation_error
from player_impact_v1901 import form

class TestPlayerOracle(unittest.TestCase):
    def test_oracle_uses_only_participant_pool(self):
        actual={i:30. for i in range(8)}
        w=allocate({p:1 for p in actual})
        self.assertEqual(set(w),set(actual));self.assertAlmostEqual(sum(w.values()),240)
        self.assertEqual(rotation_error(w,actual)["expected_minutes_for_nonparticipants"],0)
        self.assertEqual(rotation_error(actual,actual)["absolute_minute_error"],0)
    @unittest.skipUnless(importlib.util.find_spec("numpy"),"optional research dependency")
    def test_design_and_form_cutoff(self):
        import numpy as np
        from collections import defaultdict
        z=design(np.array([1.,3.]),np.array([3.,1.]))
        np.testing.assert_array_equal(z["total"],[2.,2.]);np.testing.assert_array_equal(z["margin"],[-1.,1.])
        hist=defaultdict(list);self.assertAlmostEqual(form(1,hist,10)[0],.45)
        hist[1].append((10,30,np.zeros(8)))
        with self.assertRaises(ValueError):form(1,hist,10)
if __name__=="__main__":unittest.main()
