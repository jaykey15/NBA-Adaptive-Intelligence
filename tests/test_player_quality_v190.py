import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from player_quality_v190 import seconds,counts,LOG
class TestPlayerQuality(unittest.TestCase):
    def test_seconds(self):
        self.assertEqual(seconds("32:01"),1921)
        self.assertEqual(seconds("PT32M1S"),1921)
        self.assertIsNone(seconds(""))
        with self.assertRaises(ValueError):seconds("32:99")
    def test_counts(self):
        row=dict(zip(LOG,[5,10,2,4,3,4,1,2,4,1,0,2,1,15,-8]))
        self.assertEqual(counts(row,LOG)[13],15)
        row["pts"]=16
        with self.assertRaises(ValueError):counts(row,LOG)
if __name__=="__main__":unittest.main()
