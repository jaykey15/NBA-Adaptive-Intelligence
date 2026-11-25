import unittest,sys,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from reliability import classify,lease
from analytics import player_key,scorecard
from records import encode
class ReliabilityTests(unittest.TestCase):
    def test_failure_classes(self):
        self.assertEqual(classify("Missed tipoff while freezing"),"terminal")
        self.assertEqual(classify("Unknown candidate"),"retryable")
        self.assertEqual(classify("Source permission pending"),"source_blocked")
        self.assertEqual(classify("schema invalid"),"requires_correction")
    def test_expired_claim(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);p=root/"jobs/claims/g-initial.json";p.parent.mkdir(parents=True)
            p.write_bytes(encode({"task_id":"g-initial","owner":"worker","claimed_at_utc":"2026-11-25T00:00:00Z","expires_at_utc":"2026-11-25T00:30:00Z"}))
            self.assertIsNotNone(lease(root,"g-initial","2026-11-25T00:10:00Z"))
            self.assertIsNone(lease(root,"g-initial","2026-11-25T00:30:00Z"))
    def test_jokic_identity(self):
        self.assertEqual(player_key("Nikola Jokić"),player_key("Nikola Jokic"))
        p={"game_id":"g","prediction_id":"p","home_win_probability":.65,"projected_home_score":118,"projected_away_score":113,"projected_margin":5,"projected_total":231,"score_intervals":{"home":None,"away":None},"player_projections":[{"team":"DEN","player":"Nikola Jokic","points":[22,35],"rebounds":[9,17],"assists":[6,13],"minutes":[31,39]}]}
        r={"final_score":{"home":101,"away":120},"player_actuals":[{"team":"DEN","player":"Nikola Jokić","points":18,"rebounds":11,"assists":5,"minutes":32.5}]}
        self.assertEqual(len(scorecard(p,r)["player_scores"]),4)
        r["player_actuals"].append(dict(r["player_actuals"][0],player="Nikola Jókic"))
        self.assertEqual(scorecard(p,r)["player_scores"],[])
if __name__=="__main__":unittest.main()
