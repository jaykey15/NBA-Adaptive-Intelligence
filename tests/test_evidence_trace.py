import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from evidence_trace import validate_prediction,validate_review,numeric_outcome
def fixture():
    x={"id":"E1","modules":["strength"],"anchor_paths":["/home/net"],"source_ids":["PACKET"],"media_item_ids":[],"target":"margin","impact":"supports_home","margin_delta":2,"numeric_test":{"result_path":"/final_score/home","operator":"ge","threshold":110}}
    return {"projected_margin":7,"source_references":[{"source_id":"PACKET"}],"data_utilization":{"modules":[{"module":"strength","values":{"/home/net":5}}]},"evidence_trace":{"items":[x],"margin_accounting":{"mode":"quantified","baseline_margin":5,"final_margin":7,"baseline_source_ids":["PACKET"]}}}
class TraceTests(unittest.TestCase):
    def test_margin_reconciles(self):
        d=fixture();validate_prediction(d);d["projected_margin"]=8
        with self.assertRaises(ValueError):validate_prediction(d)
    def test_missing_media_and_source_rejected(self):
        d=fixture();d["source_references"].append({"source_id":"NEWS"})
        with self.assertRaises(ValueError):validate_prediction(d)
        d["evidence_trace"]["items"][0]["source_ids"].append("NEWS")
        d["media_intelligence"]={"teams":[{"items":[{"id":"M1","source_ids":["NEWS"],"application":"context_only"}]}]}
        with self.assertRaises(ValueError):validate_prediction(d)
        d["evidence_trace"]["items"][0]["media_item_ids"]=["M1"]
        with self.assertRaises(ValueError):validate_prediction(d)
    def test_review_numeric_exact(self):
        p=fixture();r={"final_score":{"home":112}}
        x={"item_id":"E1","source_ids":["BOX"],"media_item_ids":[],"actual_result_paths":["/final_score/home"],"verdict":"supported","numeric_result":{"status":"met","actual":112}}
        d={"source_references":[{"source_id":"BOX"}],"evidence_review":{"checks":[x]}}
        validate_review(d,p,r);x["numeric_result"]["actual"]=111
        with self.assertRaises(ValueError):validate_review(d,p,r)
    def test_unknown_and_coverage(self):
        self.assertEqual(numeric_outcome({"result_path":"/team_stats/home/pace","operator":"ge","threshold":99},{"team_stats":{"home":None}}),{"status":"unavailable"})
        p=fixture()
        with self.assertRaises(ValueError):validate_review({"source_references":[],"evidence_review":{"checks":[]}},p,{})
