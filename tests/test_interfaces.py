import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import ingest
import nba
from analytics import context
from records import Ledger, PROJECT, encode, read

FIX = PROJECT/"tests/fixtures"


class InterfaceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.db = Ledger(self.root,True)

    def cli(self,args,time):
        out = io.StringIO()
        with patch("nba.Ledger",return_value=self.db),patch("sys.argv",["nba",*args]),patch(
                "records.now",return_value=f"2024-01-01T{time}:00Z"),redirect_stdout(out):
            nba.main()
        return out.getvalue()

    def test_cli_workflow(self):
        stages = [("prediction","11:40"),("result","14:30"),("review","14:40"),
                  ("knowledge","14:50"),("candidate","14:51")]
        for kind,time in stages:
            self.cli(["import",kind,str(FIX/f"{kind}.json")],time)
        p = json.loads(self.cli(["show","prediction","SYN-G001-v1"],"15:00"))
        self.assertEqual(p,read(FIX/"prediction.json"))
        card = json.loads(self.cli(["score","SYN-G001-v1"],"15:00"))
        self.assertTrue(card["eligible_pregame"])
        self.assertEqual(card["margin_error"],4)
        ctx = json.loads(self.cli(["context","BOS","WAS","--as-of","2024-01-01T15:00:00Z"],"15:00"))
        self.assertEqual(ctx["similar_reviewed_games"][0]["prediction_id"],"SYN-G001-v1")
        self.assertEqual(self.cli(["check"],"15:00").strip(),"OK")

    def test_inbox_dispatch_same_request_twice(self):
        orig = os.getcwd()
        self.addCleanup(os.chdir,orig)
        os.chdir(self.root)
        Path("inbox").mkdir()
        Path("event.json").write_bytes(encode({}))
        request = {"kind":"prediction","data":read(FIX/"prediction.json")}
        Path("inbox/p.json").write_bytes(encode(request))
        with patch.dict(os.environ,{"REQUEST_FILE":"p.json","GITHUB_EVENT_PATH":"event.json"}),patch(
                "ingest.Ledger",return_value=self.db),patch("records.now",return_value="2024-01-01T11:40:00Z"),redirect_stdout(io.StringIO()):
            ingest.run()
            ingest.run()
        self.assertEqual(read("SYSTEM_STATE.json")["counts"]["prediction"],1)

    def test_orphan_payload_rejected(self):
        target = self.root/"predictions"
        target.mkdir()
        (target/"loose.json").write_text("{}")
        with self.assertRaisesRegex(ValueError,"Unrecognized"):
            self.db.load()

    def test_null_publication_requires_real_observation(self):
        p = read(FIX/"prediction.json")
        p["source_references"][0]["published_at_utc"] = None
        p["missing_data"]["/source_references/0/published_at_utc"] = "无公告时间"
        with patch("records.now",return_value="2024-01-01T11:40:00Z"):
            self.db.put("prediction",p)
        self.assertEqual(len(self.db.load().rows["prediction"]),1)

    def test_wrong_ot_regulation(self):
        self.cli(["import","prediction",str(FIX/"prediction.json")],"11:40")
        r = read(FIX/"result.json")
        r["overtime_periods"]=1
        r["period_scores"].append({"home":5,"away":3})
        r["final_score"]={"home":115,"away":111}
        with self.assertRaisesRegex(ValueError,"tie"):
            self.db.put("result",r)

    def test_cannot_promote_single_game_rule(self):
        c = read(FIX/"candidate.json")
        c["status"] = "Validated"
        with self.assertRaisesRegex(ValueError,"schema"):
            self.db.put("candidate",c)

    def test_expired_replacement_does_not_resurrect_prior_knowledge(self):
        for k,t in [("prediction","11:40"),("result","14:30"),("review","14:40"),("knowledge","14:50")]:
            self.cli(["import",k,str(FIX/f"{k}.json")],t)
        d = read(FIX/"knowledge.json")
        d.update(entry_id="new",valid_until_utc="2024-01-01T16:00:00Z")
        with patch("records.now",return_value="2024-01-01T15:00:00Z"):
            self.db.put("knowledge",d)
        response = context(self.db.load(),["BOS","WAS"],asof="2024-01-02T00:00:00Z")
        self.assertFalse(response["knowledge"])
