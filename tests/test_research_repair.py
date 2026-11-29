import json
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from research_repair import build

class ResearchRepairTests(unittest.TestCase):
    def test_submission_with_limits_is_not_verification(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            pid="0022600300-v202-initial"
            stage="home_tactics_coach_lineup"
            source="receipt.json"
            def write(path, data):
                p=root/path
                p.parent.mkdir(parents=True,exist_ok=True)
                p.write_text(json.dumps(data))
            write("jobs/research-repair/backlog-test.json",{"items":[{"id":pid+":"+stage,"record_id":pid,"game_id":"0022600300","stage":stage,"source":source}]})
            at="2026-11-29T15:00:00Z"
            def status():
                return build(root,{}, {},at)["items"][0]["status"]
            self.assertEqual(status(),"OPEN")
            path="reports/research-supplements/"+pid+"/test.json"
            record={"record_id":pid,"game_id":"0022600300","submitted_at_utc":"2026-11-29T14:00:00Z","source_receipt_path":source,"repairs":{stage:{"finding":"Observed lineup change","evidence_locator":"","unresolved_reason":"Coverage unknown"}}}
            write(path,record)
            self.assertEqual(status(),"OPEN")
            record["repairs"][stage]["evidence_locator"]="Official book, Q3"
            record["source_receipt_path"]="wrong.json"
            write(path,record)
            self.assertEqual(status(),"OPEN")
            record["source_receipt_path"]=source
            record["submitted_at_utc"]="2026-11-30T00:00:00Z"
            write(path,record)
            self.assertEqual(status(),"OPEN")
            record["submitted_at_utc"]="2026-11-29T14:00:00Z"
            write(path,record)
            self.assertEqual(status(),"SUBMITTED")
            self.assertEqual(build(root,{}, {},at)["open_count"],1)
