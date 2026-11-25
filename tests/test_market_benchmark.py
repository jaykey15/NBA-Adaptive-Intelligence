import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from market_benchmark import devig,report_pair,historical_parse,embedded
class MarketBenchmarkTests(unittest.TestCase):
    def test_devig(self):
        self.assertAlmostEqual(devig(1.5,3.),2/3)
        with self.assertRaises(ValueError):devig(1,2)
    def test_paired_missing_and_tie(self):
        a={"day":"2025-01-01","y":1,"margin":5,"total":220,"a":{"p":.7,"margin":4,"total":219},"b":{"p":.5,"margin":6,"total":221}}
        b=dict(a,day="2025-01-02",b={"p":None})
        x=report_pair([a,b],"a","b")
        self.assertEqual(x["probability"]["a"]["n"],1)
        self.assertEqual(x["paired_accuracy"]["n"],0)
        self.assertAlmostEqual(x["paired_delta"]["brier"]["value"],-.16)
        self.assertEqual(x["margin"]["n"],1)
    def test_historical_parse(self):
        raw=("game_id,date_et,season,season_type,home_team,away_team,home_score,away_score,open_home_win_prob,close_home_win_prob,open_spread_home,close_spread_home,open_total,close_total\n"
             "a,2025-01-01,2024-25,regular,Denver Nuggets,Dallas Mavericks,110,100,.6,.7,-4,-5,220,221\n").encode()
        rows,meta=historical_parse(raw,{"season":2024},10)
        self.assertEqual(rows[("2025-01-01","DEN","DAL")]["close"]["margin"],5)
        self.assertEqual(meta["valid_regular"],1)
        with self.assertRaises(ValueError):historical_parse(raw+raw.split(b"\n")[1]+b"\n",{"season":2024},10)
    def test_legacy_not_strict(self):
        p={"data_cutoff_utc":"2026-11-24T22:00:00Z","research":{"two_way_odds":{"source_id":"M","observed_at_utc":"2026-11-24T21:50:00Z","home_decimal":1.5,"away_decimal":3.}},
           "source_references":[{"source_id":"M","url":"https://example.com","covers":["market_snapshot"],"retrieved_at_utc":"2026-11-24T21:50:00Z"}]}
        q,status=embedded(p,"2026-11-24T22:01:00Z",{"actual_tipoff_utc":"2026-11-25T00:00:00Z"},{})
        self.assertEqual(status,"legacy_effective_time_unverified")
        self.assertAlmostEqual(q["p"],2/3)
if __name__=="__main__":unittest.main()
