import sys, unittest, tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from quantitative import past_results, game_mart, elo, fit_ridge, train_report, predict_ridge, efficiency
from records import encode
from hashlib import sha256
from types import SimpleNamespace
CFG={"elo":{"initial":1500,"k":20,"home_advantage":60,"min_team_games":1},"efficiency":{"margin_sd":13,"min_team_games":5,"max_source_age_hours":36},"training":{"minimum_train_games":60,"minimum_validation_games":20,"minimum_test_games":20,"ridge_lambda":10}}
class QuantTests(unittest.TestCase):
    def record(self):
        return {"game_id":"0020000001","synthetic":False,"actual_tipoff_utc":"2026-11-24T00:00:00Z","final_at_utc":"2026-11-24T03:00:00Z","home_team":"DEN","away_team":"DAL","final_score":{"home":100,"away":90},"overtime_periods":0,"team_stats":{"home":{},"away":{}},"player_actuals":[],"period_scores":[]}
    def test_availability_not_game_date(self):
        r=self.record();l=SimpleNamespace(rows={"result":{r["game_id"]:(r,"2026-11-25T00:00:00Z")}})
        self.assertEqual(past_results(l,"2026-11-24T05:00:00Z"),[])
        self.assertEqual(game_mart(l,"2026-11-25T01:00:00Z")["counts"]["team_games"],2)
        self.assertEqual(past_results(l,"2026-11-25T01:00:00Z",r["game_id"]),[])
    def test_elo_no_invented_history(self):
        self.assertIsNone(elo([], "DEN","DAL",CFG))
        e=elo([(self.record(),"2026-11-25T00:00:00Z")],"DEN","DAL",CFG)
        self.assertGreater(e["home_probability"],.5)
        self.assertIsNone(elo([(self.record(),"2026-11-25T00:00:00Z")],"DEN","BOS",CFG))
    def test_small_sample_block(self):
        self.assertEqual(train_report([],CFG)["status"],"insufficient")
    def test_ridge_intercept(self):
        rs=[{"x":[0,0,0],"margin":10},{"x":[0,0,0],"margin":6}]
        self.assertAlmostEqual(predict_ridge(fit_ridge(rs,"margin",10),[0,0,0]),8)
    def test_packet_point_in_time(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);g={"game_id":"0020000001","home_team":"DEN","away_team":"DAL","scheduled_tipoff_utc":"2026-11-26T03:00:00Z"}
            def profile(o,de):return {"windows":{"season":{"games":10,"off_rating_est":o,"def_rating_est":de,"pace_est":100,"last_date":"2026-11-23"}}}
            data=dict(g,generated_at_utc="2026-11-25T01:00:00Z",sources={"x":{"retrieved_at_utc":"2026-11-25T00:00:00Z"}},home=profile(115,110),away=profile(110,115))
            p=root/"p.json";p.write_bytes(encode(data));ref={"path":"p.json","sha256":sha256(p.read_bytes()).hexdigest()}
            v,status=efficiency(root,ref,g,"2026-11-25T02:00:00Z",CFG)
            self.assertAlmostEqual(v["margin"],5);self.assertAlmostEqual(v["total"],225)
            self.assertEqual(efficiency(root,ref,g,"2026-11-24T02:00:00Z",CFG)[1],"packet_after_cutoff")
            self.assertEqual(efficiency(root,ref,g,"2026-11-26T20:00:00Z",CFG)[1],"source_stale_or_future")
if __name__=="__main__":unittest.main()
