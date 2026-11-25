import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from player_rotation_v190 import PriorRotation,allocate,rotation_error

class TestRotation(unittest.TestCase):
    def test_allocation(self):
        a=allocate({i:(100 if i==0 else 1) for i in range(8)})
        self.assertAlmostEqual(sum(a.values()),240);self.assertEqual(a[0],48)
        self.assertLessEqual(max(a.values()),48)
    def test_prior_only(self):
        r=PriorRotation()
        for d in range(1,6):
            r.update_day(d,[(2024,"BOS",{i:30 for i in range(8)})])
        with self.assertRaises(ValueError):r.predict("BOS",5,2024)
        q=r.predict("BOS",6,2024);self.assertAlmostEqual(sum(q.values()),240)
        r.update_day(6,[(2024,"NYK",{0:30})])
        self.assertNotIn(0,r.predict("BOS",7,2024))
        self.assertEqual(rotation_error({1:40},{2:30})["unseen_actual_minutes"],30)
if __name__=="__main__":unittest.main()
