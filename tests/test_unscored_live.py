import sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from records import encode
from unscored_live import comparisons,targets
class UnscoredLiveTest(unittest.TestCase):
    def test_separate_and_no_partial_quarter_comparison(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);gid="0022600071";p=root/"reports/unscored-research"/gid/"original.json";p.parent.mkdir(parents=True)
            t="2026-11-28T02:47:28Z";at="2026-11-28T04:06:19Z"
            d={"record_type":"unscored_match_research","game_id":gid,"home_team":"SAS","away_team":"LAL","formal_prediction_eligible":False,"recorded_at_utc":t,"chat_estimates":{"home_score":117,"away_score":113,"cumulative_score_path":[{"quarter":1,"home":29,"away":28},{"quarter":2,"home":58,"away":56},{"quarter":3,"home":88,"away":83}]}}
            p.write_bytes(encode(d));self.assertEqual(targets(root,at),{gid:("SAS","LAL")})
            side=lambda scores:{"score":sum(scores),"periods":[{"period":i+1,"score":v} for i,v in enumerate(scores)]}
            o={"game_id":gid,"retrieved_at_utc":at,"observation_id":"x","data_quality":[],"game_status":2,"period":3,"game_clock":"PT09M11.00S","sides":{"home":side([14,24,12]),"away":side([27,27,7])}}
            a=list(comparisons(root,at,[o],{}));self.assertEqual(len(a),1);self.assertFalse(a[0]["formal_score_eligible"]);self.assertEqual(len(a[0]["completed_quarters"]),2);self.assertEqual(a[0]["completed_quarters"][1]["home_margin_delta"],-18)
            self.assertEqual(list(comparisons(root,at,[dict(o,retrieved_at_utc="2026-11-28T02:00:00Z"),dict(o,data_quality=["bad"])],{})),[])
