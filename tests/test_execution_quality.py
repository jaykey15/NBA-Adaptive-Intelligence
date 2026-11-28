import json,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
from records import utc
from execution_quality import build,receipt,STAGES,BASE

G="0022600297";P="test-p";T="2026-11-28T22:00:00Z";AT="2026-11-29T01:00:00Z";TEAMS=("WAS","ORL")
def p():
    return {"game_id":G,"home_team":TEAMS[0],"away_team":TEAMS[1],"prediction_id":P,"research":{"variant":"production","sections":{"team_strength":"actual team strength analysis"}},"source_references":[{"source_id":"PACKET"}],"home_win_probability":.55}
def row(status="completed",pointer="/research/sections/team_strength"):
    return {"status":status,"finding":"observed and evaluated","evidence":[{"artifact":"prediction","pointer":pointer,"source_ids":["PACKET"]}],"attempts":[]}
def d(stages):
    return {"version":"1.0","phase":"pregame","game_id":G,"record_id":P,"teams":list(TEAMS),"checked_at_utc":"2026-11-28T21:45:00Z","stages":stages}
def write(root,path,x):
    a=root/path;a.parent.mkdir(parents=True,exist_ok=True);a.write_text(json.dumps(x))
class ExecutionQualityTests(unittest.TestCase):
    def test_missing_stage_not_hidden_and_fake_pointer_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            r=receipt(Path(tmp),d({"02_team_strength":row(),"03_player_lineup":row(pointer="/fake"),"06_media_intelligence":{"status":"evidence_insufficient","finding":"not found","attempts":[]}}),"pregame",G,P,{"prediction":p()},TEAMS,AT,utc(T),{})
            self.assertEqual(r["stages"]["02_team_strength"],"completed")
            self.assertEqual(r["stages"]["03_player_lineup"],"not_executed")
            self.assertEqual(r["stages"]["06_media_intelligence"],"not_executed")
            self.assertEqual(r["unsupported_completion_claims"],1)
            self.assertEqual(r["status"],"needs_correction")
    def test_actual_attempt_distinguished_from_missing(self):
        item={"status":"evidence_insufficient","finding":"media unavailable","attempts":[{"team":"WAS","query_or_page":"WAS coach interview","checked_at_utc":"2026-11-28T21:30:00Z","outcome":"unavailable","detail":"page not accessible"}]}
        with tempfile.TemporaryDirectory() as tmp:
            r=receipt(Path(tmp),d({"06_media_intelligence":item}),"pregame",G,P,{"prediction":p()},TEAMS,AT,utc(T),{})
            self.assertNotEqual(r["stages"]["06_media_intelligence"],"evidence_insufficient")
            doc=p()
            doc["media_intelligence"]={"teams":[{"team":team,"items":[],"phase_checks":[{"phase":phase,"status":"unavailable","query_or_page":team+" "+phase,"checked_at_utc":"2026-11-28T21:30:00Z","detail":"page unavailable"} for phase in ("previous_game_postgame","practice_shootaround","current_pregame","latest_team_news")]} for team in TEAMS]}
            r=receipt(Path(tmp),d({"06_media_intelligence":item}),"pregame",G,P,{"prediction":doc},TEAMS,AT,utc(T),{})
            self.assertEqual(r["stages"]["06_media_intelligence"],"evidence_insufficient")
            item["attempts"][0]["team"]="BOS"
            r=receipt(Path(tmp),d({"06_media_intelligence":item}),"pregame",G,P,{"prediction":doc},TEAMS,AT,utc(T),{})
            self.assertNotEqual(r["stages"]["06_media_intelligence"],"evidence_insufficient")
    def test_cohort_includes_missing_freeze_and_no_false_live_claim(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            write(root,"config/execution_quality.json",{"version":"1.0","start_utc":"2026-11-28T16:00:00Z","target_games":30,"targets":{}})
            g={"game_id":G,"home_team":"WAS","away_team":"ORL","scheduled_tipoff_utc":T,"status_code":3,"status_text":"Final"}
            g2=dict(g,game_id="0022600298",scheduled_tipoff_utc="2026-11-28T23:00:00Z",status_code=2,status_text="In Progress")
            book={"source_url":"https://example.invalid","games":{G:g,g2["game_id"]:g2}}
            ledger=SimpleNamespace(rows={"prediction":{P:(p(),"2026-11-28T21:50:00Z")},"result":{},"review":{}})
            write(root,f"{BASE}/{G}/pregame/{P}/r1.json",d({"02_team_strength":row()}))
            out=build(root,ledger,{"2026-11-29":book},{},AT)
            self.assertEqual(out["scheduled_slots_past_tip"],2)
            self.assertEqual(out["prediction_coverage"],.5)
            self.assertEqual(out["counts"]["confirmed_started"],2)
            self.assertEqual(out["games"][0]["live"]["status"],"missing_ai_receipt")
            self.assertEqual(out["games"][0]["pregame"][0]["status"],"needs_correction")
            self.assertTrue(any(x["status"]=="missed_or_unverified_freeze" for x in out["repair_queue"]))
    def test_late_pregame_attestation_not_accepted(self):
        with tempfile.TemporaryDirectory() as tmp:
            x=d({"02_team_strength":row()});x["checked_at_utc"]="2026-11-28T22:01:00Z"
            q=receipt(Path(tmp),x,"pregame",G,P,{"prediction":p()},TEAMS,AT,utc(T),{})
            self.assertEqual(q["status"],"invalid_receipt")
            self.assertEqual(q["unsupported_completion_claims"],1)
    def test_no_new_gate_or_retroactive_event(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            self.assertEqual(build(root,None,{}, {},AT)["status"],"not_enabled")
            bad=d({"02_team_strength":row()});bad["game_id"]="0022600001"
            self.assertEqual(receipt(root,bad,"pregame",G,P,{"prediction":p()},TEAMS,AT,utc(T),{})["status"],"invalid_receipt")
