import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from records import PROJECT,read
from no_key_historical import parse_rows,exact_int
CFG=read(PROJECT/"config/historical_training.json")
class NoKeyTest(unittest.TestCase):
    def rows(self):
        a={"game_id":"0022100001","game_date":"2021-10-19","team_abbreviation":"DEN","matchup":"DEN vs. DAL","wl":"W","pts":110,"season_type":"Regular Season"}
        b=dict(a,team_abbreviation="DAL",matchup="DAL @ DEN",wl="L",pts=100)
        return [a,b]
    def test_normalized_pair(self):
        g,e=parse_rows(self.rows(),2021,CFG)
        self.assertEqual(g[0]["home"],"DEN");self.assertEqual(g[0]["home_score"],110);self.assertEqual(e,{})
    def test_duplicate_and_conflict(self):
        a,b=self.rows()
        with self.assertRaises(ValueError):parse_rows([a,b,a],2021,CFG)
        with self.assertRaises(ValueError):parse_rows([a,dict(b,matchup="DAL @ LAL")],2021,CFG)
    def test_excludes_cup_final_and_postseason(self):
        a,b=self.rows()
        g,e=parse_rows([a,b,dict(a,game_id="0062100001"),dict(a,game_id="0042100001",season_type="Playoffs")],2021,CFG)
        self.assertEqual(len(g),1);self.assertEqual(e,{"non_regular_id":2})
        with self.assertRaises(ValueError):parse_rows([dict(a,season_type="Playoffs"),b],2021,CFG)
        g,_=parse_rows([dict(a,season_type="regular"),dict(b,season_type="regular")],2021,CFG)
        self.assertEqual(len(g),1)
    def test_integer(self):
        self.assertEqual(exact_int(110.0),110)
        with self.assertRaises(ValueError):exact_int(110.1)
if __name__=="__main__":unittest.main()
