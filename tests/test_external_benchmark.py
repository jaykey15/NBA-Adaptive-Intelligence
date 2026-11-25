import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from external_benchmark import parse,match
C={"max_rows":10,"tip_tolerance_seconds":300,"max_age_hours":12,"attribution":"Clutch CC BY 4.0"}
class ExternalBenchmarkTests(unittest.TestCase):
    def test_pre_tip_only_and_fields(self):
        row={"clutch_home_win_prob":.6,"tip_utc":"2026-11-26T00:00:00Z","sealed_at":"2026-11-25T10:00:00Z","status":"scheduled","season_type":"Regular Season","neutral":False,"home":"DEN","away":"DAL","seal_file":"x.json","game_id":"xyz","home_score":118}
        data,skip=parse({"games":[row]},"2026-11-25T11:00:00Z",C)
        self.assertEqual(len(data),1);self.assertNotIn("home_score",data[0])
        self.assertEqual(parse({"games":[row]},"2026-11-26T01:00:00Z",C)[0],[])
        g={"home_team":"DEN","away_team":"DAL","scheduled_tipoff_utc":row["tip_utc"]}
        r={"status":"parsed","upcoming":data}
        self.assertAlmostEqual(match(r,g,"2026-11-25T12:00:00Z",C)["home_probability"],.6)
        self.assertIsNone(match(r,g,"2026-11-25T23:30:00Z",C))
        self.assertIsNone(match({"status":"parsed","upcoming":data*2},g,"2026-11-25T12:00:00Z",C))
if __name__=="__main__":unittest.main()
