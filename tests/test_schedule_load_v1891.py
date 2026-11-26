import sys,unittest,importlib.util
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from schedule_load_v1891 import side_features,load_block,schedule_features
class TestScheduleLoad(unittest.TestCase):
    def test_dates_and_ot(self):
        self.assertEqual(side_features([],100),[0,7/3,1,0,0,0,0])
        x=side_features([(93,2025,53),(96,2025,48),(99,2025,53)],100)
        self.assertEqual(x,[1,0,0,2/3,3/4,3/8,1])
        with self.assertRaises(ValueError):side_features([(100,2025,48)],100)
    @unittest.skipUnless(importlib.util.find_spec("numpy"),"optional research dependency")
    def test_orientation(self):
        import numpy as np
        h=np.array([1,0,0,1,1,1,1]);a=np.zeros(7);b=["rest","density","ot","interaction"]
        np.testing.assert_array_equal(load_block(h,a,b,True),load_block(a,h,b,True))
        self.assertFalse(np.array_equal(load_block(h,a,b),load_block(a,h,b)))
    @unittest.skipUnless(importlib.util.find_spec("numpy"),"optional research dependency")
    def test_excluded_games_still_count(self):
        gs=[dict(id="a",day="2025-10-21",season=2025,home="A",away="B",duration_minutes=53,venue_type="neutral"),
            dict(id="b",day="2025-10-22",season=2025,home="C",away="A",duration_minutes=48,venue_type="home_court")]
        a=schedule_features(gs)
        self.assertEqual(a["b"][2],"away_only_b2b");self.assertEqual(a["b"][1][-1],.5)
        self.assertEqual(a["a"][0][0],0)
if __name__=="__main__":unittest.main()
