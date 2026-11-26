import sys,unittest,tempfile,hashlib,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from shadow_feedback import shadow_targets,build,error_components
from records import encode
from types import SimpleNamespace
class ShadowFeedbackTests(unittest.TestCase):
    def make(self,root):
        d=root/"reports/quantitative/shadow/0022600064";d.mkdir(parents=True)
        a={"fixture":{"game_id":"0022600064","home_team":"NYK","away_team":"MIA","scheduled_tipoff_utc":"2026-11-28T00:00Z"},"forecast_created":True,"shadow_only":True,"eligible_for_scoring":False,"stage":"early","data_cutoff_utc":"2026-11-26T08:00Z","created_at_utc":"2026-11-26T08:01Z","team_only":{"margin":5,"total":220},"player_adjusted":{"margin":4,"total":222},"delta":{"margin":-1,"total":2},"candidate_states":{},"current_injury_data_incomplete":True}
        p=d/"early.json";p.write_bytes(encode(a));q=d/"early_readback.json"
        q.write_bytes(encode({"source_path":str(p.relative_to(root)),"sha256":hashlib.sha256(p.read_bytes()).hexdigest(),"forecast_created":True,"predicted_and_readback_before_scheduled_tip":True,"remote_readback_at_utc":"2026-11-26T08:02Z"}))
        return p
    def test_shadow_only_result_target_and_future_exclusion(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);p=self.make(root)
            self.assertEqual(shadow_targets(root,"2026-11-26T09:00Z"),{"0022600064":("NYK","MIA")})
            self.assertEqual(shadow_targets(root,"2026-11-26T08:00Z"),{})
            p.write_text("{}");self.assertEqual(shadow_targets(root,"2026-11-26T09:00Z"),{})
    def test_shadow_result_feedback_not_formal(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);self.make(root)
            result={"game_id":"0022600064","home_team":"NYK","away_team":"MIA","actual_tipoff_utc":"2026-11-28T00:10Z","final_score":{"home":112,"away":108},"overtime_periods":0,"synthetic":False,"source_references":[]}
            led=SimpleNamespace(rows={"result":{"0022600064":(result,"2026-11-28T03:00Z")}})
            j=build(root,led,{},"2026-11-28T04:00Z");self.assertEqual(j["numeric_reviews_ready"],1)
            self.assertFalse(j["formal_scoring"]);self.assertEqual(j["items"][0]["review"]["player_adjustment_absolute_error_delta"]["margin"],-1)
            self.assertIsNone(j["items"][0]["decomposition"])
    def test_exact_error_decomposition(self):
        d=error_components({"pace":100,"home_ppp":1.15,"away_ppp":1.05},{"pace":98,"home_ppp":1.1,"away_ppp":1.12})
        self.assertAlmostEqual(d["margin"]["margin_error"],11.96)
        self.assertAlmostEqual(d["total"]["total_error"],2.44)
