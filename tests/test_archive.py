import copy
import socket
import subprocess
import sys
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from analytics import context, refresh, scorecard, summarize
from history_guard import guard
from records import Ledger, PROJECT, encode, read

FIX = PROJECT/"tests/fixtures"
TIMES = {"prediction":"11:40","result":"14:30","review":"14:40","knowledge":"14:50","candidate":"14:50"}


def clock(value):
    return f"2024-01-01T{value}:00Z"


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.db = Ledger(self.root,synthetic=True)

    def put(self,k,change=None,at=None):
        d = read(FIX/f"{k}.json")
        if change:
            change(d)
        with patch("records.now",return_value=clock(at or TIMES[k])):
            return self.db.put(k,d)

    def run_to(self,end):
        for k in TIMES:
            self.put(k)
            if k == end:
                return

    def test_offline_round_trip_all_modules(self):
        with patch.object(socket.socket,"connect",side_effect=AssertionError("network access")):
            self.run_to("candidate")
            refresh(self.db)
            refresh(self.db,check=True)
            ctx = context(self.db,["BOS","WAS"],asof=clock("15:00"))
            self.assertEqual(ctx["knowledge"][0]["status"],"observation")
            self.assertEqual(ctx["similar_reviewed_games"][0]["errors"][0]["code"],"E04")
            report = summarize(self.db,clock("15:00"))
            self.assertEqual(report["sample_games"],1)
            self.assertEqual(report["metrics"]["accuracy"]["value"],1)
            self.assertAlmostEqual(report["metrics"]["brier"]["value"],.09)
            self.assertEqual(report["metrics"]["margin_mae"]["value"],4)
            self.assertEqual(report["metrics"]["total_mae"]["value"],0)
            self.assertEqual(report["games"][0]["player_scores"][0]["covered"],False)
            self.assertEqual(report["error_game_counts"],{"E04":1})
            self.assertEqual(self.db.rows["candidate"]["SYN-R1"][0]["status"],"Proposed")
            self.assertTrue((self.root/"reviews/SYN-G001-v1/report.md").is_file())

    def test_equal_reimport_after_tipoff(self):
        a = self.put("prediction")
        frozen = (a/"receipt.json").read_bytes()
        b = self.put("prediction",at="15:00")
        self.assertEqual(a,b)
        self.assertEqual((a/"receipt.json").read_bytes(),frozen)

    def test_overwrite_rejected(self):
        self.put("prediction")
        with self.assertRaisesRegex(ValueError,"Frozen ID conflict"):
            self.put("prediction",lambda d:d.update(model_name="changed"))

    def test_backdating_cannot_fix_late_ingress(self):
        with self.assertRaisesRegex(ValueError,"tipoff"):
            self.put("prediction",at="12:00")

    def test_leaked_source_after_cutoff(self):
        with self.assertRaisesRegex(ValueError,"time window"):
            self.put("prediction",lambda d:d["source_references"][0].update(retrieved_at_utc=clock("12:30")))

    def test_post_cutoff_market(self):
        def change(d):
            d["market_snapshot"] = {"description":"sim","home_probability":.7,"observed_at_utc":clock("11:26")}
            del d["missing_data"]["/market_snapshot"]
            d["source_references"][0]["covers"].append("market_snapshot")
        with self.assertRaisesRegex(ValueError,"Future quote"):
            self.put("prediction",change)

    def test_premature_result(self):
        self.put("prediction")
        with self.assertRaises(ValueError):
            self.put("result",at="13:00")

    def test_missing_data_reason(self):
        with self.assertRaisesRegex(ValueError,"Missing reasons"):
            self.put("prediction",lambda d:d["missing_data"].clear())

    def test_probabilities(self):
        with self.assertRaisesRegex(ValueError,"sum to one"):
            self.put("prediction",lambda d:d.update(home_win_probability=.4))

    def test_invalid_shape(self):
        with self.assertRaisesRegex(ValueError,"schema"):
            self.put("prediction",lambda d:d.pop("pressure_test_scenarios"))

    def test_synthetic_in_production(self):
        with self.assertRaisesRegex(ValueError,"Dataset mismatch"):
            Ledger(self.root).put("prediction",read(FIX/"prediction.json"))

    def test_result_consistency(self):
        self.put("prediction")
        with self.assertRaisesRegex(ValueError,"Period total"):
            self.put("result",lambda d:d["final_score"].update(home=111))

    def test_missing_parent_and_unchecked_hypothesis(self):
        with self.assertRaisesRegex(ValueError,"existing frozen game"):
            self.put("result")
        self.run_to("result")
        with self.assertRaisesRegex(ValueError,"Unreviewed"):
            self.put("review",lambda d:d["hypothesis_checks"].clear())

    def test_last_version_once_even_if_worse(self):
        self.put("prediction")
        self.put("prediction",lambda d:d.update(prediction_id="v2",home_win_probability=.3,away_win_probability=.7),at="11:58")
        self.put("result")
        report = summarize(self.db.load(),clock("15:00"))
        self.assertEqual(report["sample_games"],1)
        self.assertEqual(report["metrics"]["accuracy"]["value"],0)
        self.assertAlmostEqual(report["metrics"]["brier"]["value"],.49)
        self.assertEqual(report["games"][0]["prediction_id"],"v2")

    def test_early_tipoff_excludes_late_freeze(self):
        self.put("prediction")
        self.put("prediction",lambda d:d.update(prediction_id="v2"),at="11:58")
        self.put("result",lambda d:d.update(actual_tipoff_utc=clock("11:55")))
        report = summarize(self.db.load(),clock("15:00"))
        self.assertEqual(report["late_predictions_excluded"],["v2"])
        self.assertEqual(report["games"][0]["prediction_id"],"SYN-G001-v1")

    def test_context_asof_and_expiry(self):
        self.run_to("knowledge")
        self.db.load()
        early = context(self.db,["BOS","WAS"],asof=clock("14:31"))
        self.assertFalse(early["knowledge"] or early["similar_reviewed_games"])
        after = context(self.db,["BOS","WAS"],asof="2024-02-02T00:00:00Z")
        self.assertFalse(after["knowledge"])
        self.assertEqual(len(after["similar_reviewed_games"]),0)
        archive = context(self.db,["BOS","WAS"],asof="2024-02-02T00:00:00Z",include_archived_cases=True)
        self.assertFalse(archive["knowledge"])
        self.assertEqual(len(archive["similar_reviewed_games"]),1)

    def test_tamper_report(self):
        folder = self.put("prediction")
        (folder/"report.md").write_text("changed")
        with self.assertRaisesRegex(ValueError,"integrity"):
            self.db.load()

    def test_interrupted_refresh_rebuild(self):
        self.run_to("result")
        refresh(self.db)
        (self.root/"reports/latest.md").unlink()
        with self.assertRaisesRegex(ValueError,"Stale derived"):
            refresh(self.db,check=True)
        refresh(self.db)
        refresh(self.db,check=True)

    def test_missing_metric_denominator_and_tie_pick(self):
        def change(d):
            d.update(home_win_probability=.5,away_win_probability=.5,projected_margin=None)
            d["missing_data"]["/projected_margin"] = "synthetic abstention"
        self.put("prediction",change)
        self.put("result")
        m = summarize(self.db.load(),clock("15:00"))["metrics"]
        self.assertEqual(m["accuracy"],{"n":0,"value":None})
        self.assertEqual(m["brier"]["value"],.25)
        self.assertIsNone(m["margin_mae"]["value"])

    def test_unknown_team_and_source(self):
        self.put("prediction")
        with self.assertRaisesRegex(ValueError,"teams mismatch"):
            self.put("result",lambda d:d.update(away_team="LAL"))
        self.put("result")
        with self.assertRaisesRegex(ValueError,"Unknown error source"):
            self.put("review",lambda d:d["errors"][0].update(source_ids=["unknown"]))

    def test_lock(self):
        (self.root/".nba-write.lock").mkdir()
        with self.assertRaisesRegex(ValueError,"Concurrent"):
            self.put("prediction")

    def test_git_history_delete_and_late_first_submission(self):
        import os
        def git(*args):
            return subprocess.check_output(["git",*args],cwd=self.root).decode().strip()
        git("init","-q")
        git("config","user.name","test")
        git("config","user.email","test@example.invalid")
        git("commit","--allow-empty","-qm","baseline")
        base = git("rev-parse","HEAD")
        p = self.put("prediction")
        git("add",".")
        git("commit","-qm","freeze")
        recorded = git("rev-parse","HEAD")
        (p/"report.md").unlink()
        old = os.getcwd()
        try:
            os.chdir(self.root)
            guard(base,clock("11:59"))
            with self.assertRaisesRegex(ValueError,"after tipoff"):
                guard(base,clock("12:30"))
            git("add","-u")
            git("commit","-qm","remove")
            with self.assertRaisesRegex(ValueError,"Archived file"):
                guard(recorded)
        finally:
            os.chdir(old)
