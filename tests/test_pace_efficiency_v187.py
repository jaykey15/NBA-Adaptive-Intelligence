import sys,unittest,importlib.util
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from pace_efficiency_v187 import ridge
from quantitative import fit_ridge
from sdv_advanced_final_v187 import season_rows

class TestV187(unittest.TestCase):
    @unittest.skipUnless(importlib.util.find_spec('numpy'), 'Optional offline numerical dependency')
    def test_ridge_equivalent(self):
        x=[[1,0],[0,1],[1,1],[0,0]];y=[3,5,7,2]
        ref=fit_ridge([dict(x=a,y=b) for a,b in zip(x,y)],"y",20)
        for a,b in zip(ridge(x,y,20),ref):self.assertAlmostEqual(a,b,places=10)
    def test_schedule_shapes(self):
        a={"gameId":"0022100001","isNeutral":False}
        self.assertEqual(season_rows({"leagueSchedule":{"gameDates":[{"games":[a]}]}}),[a])
        self.assertEqual(season_rows({"resultSets":[{"name":"SeasonGames","headers":list(a),"rowSet":[list(a.values())]}]}),[a])
        with self.assertRaises(ValueError):season_rows({})
if __name__=="__main__":unittest.main()
