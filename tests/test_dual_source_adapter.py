import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from dual_source_adapter import exact_lineup,aggregate_lineup,CORE
class AdapterTests(unittest.TestCase):
    def test_exact_only(self):
        self.assertEqual(exact_lineup("A|B|C|D|E",set("12345"),dict(zip("12345","ABCDE"))),tuple("12345"))
        with self.assertRaises(ValueError):exact_lineup("A|B|C|D|X",set("12345"),dict(zip("12345","ABCDE")))
    def test_separate_denominators(self):
        r=aggregate_lineup({("1",tuple("12345")):[dict(game_id="0022600001",poss_team=10,poss_opp=8,pts_team=12,pts_opp=8,secs_played=300)]})[0]
        self.assertEqual(r["off_rating"],120);self.assertEqual(r["def_rating"],100);self.assertEqual(r["net_rating"],20)
    def test_seven_keys(self):self.assertEqual(len(CORE),7)
