"""Regression tests for the 1.1 research, evaluation and paper-only contracts."""
import copy
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
from io import StringIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import ingest
from analytics import scorecard, summarize
from evaluation import baselines, calibrate, evaluate, metrics, paired_delta
from governance import compare, validate_entry, verify_approval
from market import simulate
from records import Ledger, PROJECT, encode, leaves, read
from research import SECTIONS, narrative, quality_report, recheck

FIX = PROJECT/"tests/fixtures"
def sample(kind):
    return read(FIX/f"{kind}.json")

def time(h):
    return f"2024-01-01T{h}:00Z"

def missing(d):
    d["missing_data"]={key:"not available in synthetic fixture" for key,val in leaves(d) if val is None}

def expanded():
    d=sample("prediction")
    d.update(system_version="1.1.0",schema_version="1.1")
    check={"classification":"hypothesis","finding":"synthetic review","status":"partial","source_ids":["fixture"],"locator":"test"}
    scenario={"team":"BOS","trigger":"measured condition","mechanism":"shot quality","observable":"points","home_probability":None,"home_margin":None,"source_ids":["fixture"]}
    d["research"]={"windows":{side:dict.fromkeys(("season","last10","last5","home","away")) for side in ("home","away")},
        "players":None,"sections":{k:k for k in SECTIONS},"original_scenarios":{k:scenario for k in
        ("A_normal","B_favorite_cold","C_favorite_paint","D_star_limited","E_role_breakout","F_pace")},
        "audit":{"reviewer":"tester","reviewed_at_utc":time("11:28"),"checks":{k:check.copy() for k in
        ("game_identity","player_affiliation","injury_time","metric_definitions","source_mapping","narrative_consistency")}},
        "context_flags":dict(favorite="BOS",home_b2b=False,away_b2b=True,key_absence=True,pace_band="slow"),
        "variant":"production","candidate_rule_id":None,"two_way_odds":dict(home_decimal=2.,away_decimal=2.5,source_id="fixture",observed_at_utc=time("11:20"))}
    d["analysis_markdown"]=narrative(d)
    missing(d)
    return d


def quote(qid,t):
    book={"bid":.55,"ask":.58,"bid_size":10,"ask_size":10,"last":None}
    d={"quote_id":qid,"game_id":"SYN-G001","market_id":"test","synthetic":True,"source_url":"https://example.invalid/book",
       "observed_at_utc":time(t),"period":1,"remaining_seconds":600,"current_score":{"home":3,"away":2},
       "team_fouls":{"home":0,"away":1},"key_player_status":None,"quote_type":"book","prices":{"home":book.copy(),"away":book.copy()},
       "fee_per_contract":.01,"slippage_per_contract":.02}
    missing(d)
    return d


class Upgrade(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.db=Ledger(self.root,True)

    def put(self,k,d,t):
        with patch("records.now",return_value=time(t)):
            return self.db.put(k,d)

    def baseline_rows(self):
        p=expanded()
        r=sample("result")
        self.db.rows["prediction"][p["prediction_id"]]=(p,time("11:40"))
        self.db.rows["result"][r["game_id"]]=(r,time("14:30"))
        return p,r

    def test_schema_11_render_and_audit(self):
        d=expanded(); self.put("prediction",d,"11:40")
        self.assertEqual(self.db.load().rows["prediction"][d["prediction_id"]][0],d)
        self.assertEqual(quality_report(d)["research_quality"],"incomplete")
        self.assertIn("10. 最终报告格式",narrative(d))

    def test_reject_changed_narrative(self):
        d=expanded(); d["analysis_markdown"]+=" different"
        with self.assertRaisesRegex(ValueError,"canonical"): self.put("prediction",d,"11:40")

    def test_reject_missing_original_scenario_and_future_odds(self):
        d=expanded(); d["research"]["two_way_odds"]["observed_at_utc"]=time("11:55")
        with self.assertRaisesRegex(ValueError,"cutoff"): self.put("prediction",d,"11:40")
        del d["research"]["original_scenarios"]["D_star_limited"]
        with self.assertRaisesRegex(ValueError,"schema"): self.put("prediction",d,"11:40")

    def test_version_cannot_downgrade_validation(self):
        d=sample("prediction"); d["system_version"]="1.1.0"
        with self.assertRaisesRegex(ValueError,"schema"): self.put("prediction",d,"11:40")

    def test_review_for_new_prediction_needs_six_checks(self):
        self.put("prediction",expanded(),"11:40");self.put("result",sample("result"),"14:30")
        r=sample("review")
        with self.assertRaisesRegex(ValueError,"six"): self.put("review",r,"14:40")
        r["original_scenario_checks"]={k:r["assessment"]["pressure"] for k in expanded()["research"]["original_scenarios"]}
        self.put("review",r,"14:40")

    def test_independent_claim_comparison(self):
        p,r=self.baseline_rows()
        obs={"path":"/home_team","observed":"WAS","source_url":"https://example.invalid/independent",
             "retrieved_at_utc":time("11:50"),"locator":"home column","grade":"third_party"}
        d={"audit_id":"a1","prediction_id":p["prediction_id"],"game_id":p["game_id"],"synthetic":True,
           "reviewer":"reader","method":"second_source","observations":[obs]}
        self.assertEqual(recheck(self.db,d,time("11:51"))["observations"][0]["verdict"],"conflict")
        obs.update(path="/venue",source_url=p["source_references"][0]["url"])
        with self.assertRaisesRegex(ValueError,"repeats"): recheck(self.db,d,time("11:51"))

    def test_first_last_shadow_separation(self):
        p,r=self.baseline_rows()
        for key,pval,t,variant in (("p2",.3,"11:50","production"),("p3",.99,"11:55","challenger")):
            alt=copy.deepcopy(p);alt.update(prediction_id=key,home_win_probability=pval,away_win_probability=1-pval)
            alt["research"]["variant"]=variant
            self.db.rows["prediction"][key]=(alt,time(t))
        out=evaluate(self.db,time("15:00"))
        self.assertEqual(out["cohorts"]["latest"]["games"],["p2"])
        self.assertEqual(out["cohorts"]["first"]["games"],[p["prediction_id"]])
        self.assertEqual(summarize(self.db,time("15:00"))["games"][0]["prediction_id"],"p2")
        self.assertAlmostEqual(out["cohorts"]["latest"]["metrics"]["brier"]["value"],.49)
        self.assertEqual(out["paired_baselines"]["latest/market_devig"]["game_ids"],[r["game_id"]])
        self.assertIn("pace_band=slow",out["strata"])

    def test_temporal_baselines_and_units(self):
        p,r=self.baseline_rows()
        hist=copy.deepcopy(r);hist.update(game_id="earlier",actual_tipoff_utc=time("07:00"),final_at_utc=time("10:00"))
        self.db.rows["result"]["earlier"]=(hist,time("11:26"))
        self.assertIsNone(baselines(self.db,p)["elo"])
        self.db.rows["result"]["earlier"]=(hist,time("11:20"))
        for side in ("home","away"):
            p["team_form"][side]["season"]={"off_rating":110,"def_rating":110,"pace":100}
        out=baselines(self.db,p)
        self.assertGreater(out["elo"],.5);self.assertEqual(out["historical_home_rate"],1)
        self.assertEqual(out["efficiency"],.5);self.assertAlmostEqual(out["market_devig"],.5/.9)

    def test_metric_definitions(self):
        p,r=self.baseline_rows(); m=metrics([scorecard(p,r)])
        self.assertAlmostEqual(m["log_loss"]["value"],.35667494394)
        self.assertAlmostEqual(m["ece_10_equal_width"]["value"],.3)
        self.assertEqual(m["margin_rmse"]["value"],4)
        self.assertEqual(m["score_interval_coverage"],{"n":2,"value":1})
        self.assertEqual(m["player_interval_coverage"],{"n":4,"value":.75})
        self.assertIsNone(paired_delta([("same",-.1),("same",-.2)])["ci95"])

    def test_calibration_holdout_and_embargo(self):
        base=datetime(2023,1,1,tzinfo=timezone.utc)
        def fmt(t): return t.isoformat().replace("+00:00","Z")
        rows=[]
        for i in range(150):
            t=base+timedelta(days=i)
            rows.append({"probability":.8,"home_win":i%2,"game_id":str(i),"tip":fmt(t),
                         "result_known":fmt(t+timedelta(hours=4)),"cutoff":fmt(t-timedelta(hours=2))})
        out=calibrate(rows);self.assertEqual(out["status"],"eligible_for_review")
        self.assertFalse(out["active"]);self.assertEqual(out["split_n"],[90,30,30])
        rows[0]["result_known"]=fmt(base+timedelta(days=130))
        self.assertEqual(calibrate(rows)["split_n"][0],89)
        self.assertEqual(calibrate(rows[:5])["status"],"insufficient")

    def test_paper_fill_costs_and_latency(self):
        self.put("quote",quote("entry","12:01"),"14:00")
        q=quote("exit","12:05");q["prices"]["home"].update(bid=.7,ask=.72)
        self.put("quote",q,"14:00");self.db.load()
        args=(self.db,"SYN-G001","test","home",time("12:00"),time("12:04"),2)
        self.assertEqual(simulate(*args,2,15)["status"],"entry_unfilled")
        self.assertAlmostEqual(simulate(*args,2,60)["pnl"],2*(.7-.02-.01-.58-.02-.01))
        self.assertEqual(simulate(*args[:6],20,2,60)["status"],"entry_unfilled")
        self.assertEqual(simulate(*args[:5],None,2,2,60)["status"],"awaiting_settlement")

    def test_market_reject_crossed_book(self):
        q=quote("q","12:01");q["prices"]["home"]["bid"]=.99
        with self.assertRaisesRegex(ValueError,"Crossed"): self.put("quote",q,"14:00")

    def test_study_and_negative_evidence_gate(self):
        for kind,t in (("prediction","11:40"),("result","14:30"),("review","14:40"),("candidate","14:50")):
            self.put(kind,sample(kind),t)
        study={"synthetic":True,"study_id":"trial1","rule_id":"SYN-R1","registered_at_utc":time("15:00"),
               "test_start_utc":"2024-01-02T00:00:00Z","test_end_utc":"2024-02-01T00:00:00Z",
               "baseline_model":"A","challenger_model":"B","primary":"brier","minimum_pairs":2,
               "maximum_brier_harm":0,"maximum_margin_harm":1,"maximum_total_harm":1,
               "development_games":["SYN-G001"],"hypothesis":"test primary endpoint"}
        self.put("study",study,"15:01"); self.db.load()
        self.assertFalse(compare(self.db,study,time("16:00"))["eligible"])
        decision={"synthetic":True,"decision_id":"d1","study_id":"trial1","action":"validate","previous_decision":None,
                  "rationale":"review","approval_url":"https://github.com/jaykey15/NBA-Adaptive-Intelligence/pull/1#pullrequestreview-2",
                  "approved_by":"jaykey15"}
        with self.assertRaisesRegex(ValueError,"insufficient"): self.put("decision",decision,"16:00")
        decision["action"]="reject"; self.put("decision",decision,"16:00")
        decision.update(decision_id="d2",action="rollback",previous_decision="d1")
        with self.assertRaisesRegex(ValueError,"validated rule"): self.put("decision",decision,"16:01")

    def test_approval_cannot_be_forged_by_name(self):
        d={"approval_url":"https://github.com/jaykey15/NBA-Adaptive-Intelligence/pull/2#pullrequestreview-4","approved_by":"jaykey15"}
        fake=SimpleNamespace(returncode=0,stdout=json.dumps({"user":{"login":"someone"},"state":"APPROVED","body":"ok"}))
        with patch("governance.subprocess.run",return_value=fake),self.assertRaisesRegex(ValueError,"Approval"):
            verify_approval(d)

    def test_inbox_bad_and_good_publish_separate_status(self):
        orig=os.getcwd();os.chdir(self.root);self.addCleanup(os.chdir,orig)
        Path("inbox").mkdir();Path("inbox/bad.json").write_text("oops")
        Path("inbox/good.json").write_bytes(encode({"kind":"prediction","data":expanded()}))
        with patch.dict(os.environ,{"REQUEST_FILE":""}),patch("ingest.Ledger",return_value=self.db),patch(
                "records.now",return_value=time("11:40")),redirect_stdout(StringIO()):
            self.assertEqual(ingest.run(),["bad.json"]);self.assertEqual(ingest.run(),[])
        self.assertEqual(read("reports/imports/good.json")["status"],"success")
        self.assertEqual(read("reports/imports/bad.json")["status"],"failed")

    def test_study_exact_pairing_and_decision_chain(self):
        p,r=self.baseline_rows()
        study={"study_id":"trial","rule_id":"candidate","development_games":["dev"],"baseline_model":"old",
            "challenger_model":"new","registered_at_utc":time("00:00"),"test_start_utc":"2024-01-02T00:00:00Z",
            "test_end_utc":"2024-01-06T00:00:00Z","minimum_pairs":2,"primary":"brier",
            "maximum_brier_harm":0,"maximum_margin_harm":0,"maximum_total_harm":0}
        self.db.rows["study"]["trial"]=(study,time("00:00"))
        for day in range(2,5):
            def at(h): return f"2024-01-0{day}T{h}:00Z"
            g=str(day)
            result=dict(r,game_id=g,actual_tipoff_utc=at("12:00"),final_at_utc=at("14:00"))
            self.db.rows["result"][g]=(result,at("14:10"))
            for model,pr,lane,stamp in (("old",.3,"production","11:35"),("new",.8,"challenger","11:40")):
                forecast=copy.deepcopy(p)
                forecast.update(game_id=g,prediction_id=g+model,model_name=model,home_win_probability=pr,
                                data_cutoff_utc=at("11:15" if day==4 and lane=="challenger" else "11:20"))
                forecast["research"].update(variant=lane,candidate_rule_id="candidate" if lane=="challenger" else None)
                self.db.rows["prediction"][g+model]=(forecast,at(stamp))
        end="2024-01-07T00:00:00Z"
        out=compare(self.db,study,end)
        self.assertTrue(out["eligible"]);self.assertEqual(len(out["pairs"]),2)
        self.assertEqual(out["unpaired_or_missing_metrics"],["4"])
        d=dict(decision_id="d1",previous_decision=None,action="validate",study_id="trial",approved_by="jaykey15")
        validate_entry(self.db,"decision",d,end)
        self.db.rows["decision"]["d1"]=(d,end)
        for action in ("deprecate","rollback"):
            validate_entry(self.db,"decision",dict(d,decision_id="d2",previous_decision="d1",action=action),"2024-01-08T00:00:00Z")

    def test_paper_settlement_and_nonexecutable_quote(self):
        _,r=self.baseline_rows()
        q=quote("entry","12:01")
        self.db.rows["quote"]["entry"]=(q,time("15:00"))
        args=(self.db,r["game_id"],"test","home",time("12:00"),None,1,2,65)
        self.assertAlmostEqual(simulate(*args)["pnl"],.39)
        q["quote_type"]="indicative"
        self.assertEqual(simulate(*args)["status"],"entry_unfilled")

    def test_positive_owner_approval_binds_digest(self):
        import hashlib
        d={"approved_by":"jaykey15","action":"rollback"}
        digest=hashlib.sha256(encode(d)).hexdigest()
        d["approval_url"]="https://github.com/jaykey15/NBA-Adaptive-Intelligence/pull/2#pullrequestreview-4"
        reply={"user":{"login":"jaykey15"},"state":"APPROVED","body":"NBA-APPROVE "+digest}
        with patch("governance.subprocess.run",return_value=SimpleNamespace(returncode=0,stdout=json.dumps(reply))):
            verify_approval(d)
            with self.assertRaisesRegex(ValueError,"Approval"): verify_approval(dict(d,action="reject"))

    @unittest.skipUnless(os.name=="posix","GitHub runner integration uses bash")
    def test_cloud_retry_non_fast_forward_publication(self):
        import subprocess
        def run(args,cwd=None,env=None):
            return subprocess.run(args,cwd=cwd,env=env,text=True,capture_output=True,check=True)
        remote=self.root/"remote.git"
        repo=self.root/"client"
        run(["git","init","--bare","-q",str(remote)])
        run(["git","init","-q","-b","main",str(repo)])
        for name in ("predictions","results","reviews","knowledge","evolution","market","reports","calibration","scripts"):
            folder=repo/name; folder.mkdir()
            (folder/".gitkeep").touch()
        (repo/"SYSTEM_STATE.json").write_text("{}")
        (repo/"scripts/ingest.py").write_text("from pathlib import Path\nPath('reports/published').write_text('ready')\n")
        (repo/"scripts/nba.py").write_text("from pathlib import Path\nassert Path('reports/published').exists()\n")
        run(["git","add","."],repo)
        run(["git","-c","user.name=Test","-c","user.email=t@example.invalid","commit","-qm","base"],repo)
        run(["git","remote","add","origin",str(remote)],repo)
        run(["git","push","origin","main"],repo)
        hook=remote/"hooks/pre-receive"
        hook.write_text("#!/bin/sh\nif [ ! -f rejected_once ]; then touch rejected_once; exit 1; fi\n")
        hook.chmod(0o755)
        run(["bash",str(PROJECT/"scripts/cloud_import.sh")],repo,dict(os.environ,GITHUB_REF_NAME="main",GITHUB_RUN_ID="unit"))
        self.assertTrue((remote/"rejected_once").exists())
        self.assertEqual(run(["git","show","main:reports/published"],remote).stdout,"ready")
