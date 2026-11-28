import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from dual_source_cutover_census import census
class CensusTest(unittest.TestCase):
    def test_text_final_and_missing_pair(self):
        a={"game_id":"0022600001","game_date":"2026-11-25","status":"final","home_team_id":"1","away_team_id":"2"}
        r={"game_id":a["game_id"],"game_date":a["game_date"],"team_id":"1"}
        s=census([r,dict(r,team_id="2")],[a],"2026-11-27")
        self.assertTrue(s["provider_census_pass"])
        self.assertEqual(s["matched_complete_games"],1)
        self.assertFalse(census([], [a],"2026-11-27")["provider_census_pass"])
        self.assertFalse(census([], [dict(a,status="scheduled")],"2026-11-27")["provider_census_pass"])
