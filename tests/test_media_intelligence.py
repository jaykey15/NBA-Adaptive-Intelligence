import unittest,sys
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from media_intelligence import validate,prior_media,CHANNELS
AT="2026-11-25T02:00:00Z"
def team(t):
    return {"team":t,"checks":[{"channel":c,"status":"searched_no_relevant","checked_at_utc":AT} for c in sorted(CHANNELS)],"items":[]}
def fixture():
    return {"source_references":[{"source_id":"S","covers":["media_intelligence"],"retrieved_at_utc":AT,"grade":"official"}],
        "media_intelligence":{"teams":[team("BOS"),team("WAS")]}}
class MediaTests(unittest.TestCase):
    def test_both_teams_and_no_findings(self):
        d=fixture();validate(d,("BOS","WAS"),AT)
        d["media_intelligence"]["teams"].pop()
        with self.assertRaises(ValueError):validate(d,("BOS","WAS"),AT)
    def test_future_search(self):
        d=fixture();d["media_intelligence"]["teams"][0]["checks"][0]["checked_at_utc"]="2026-11-25T03:00:00Z"
        with self.assertRaises(ValueError):validate(d,("BOS","WAS"),AT)
    def test_statement_not_fact(self):
        d=fixture();t=d["media_intelligence"]["teams"][0];t["checks"][0]["status"]="found"
        x={"id":"A","source_ids":["S"],"observed_at_utc":AT,"event_time_status":"confirmed","evidence_type":"direct_statement","application":"verified_fact","topic":"tactics"}
        t["items"]=[x]
        with self.assertRaises(ValueError):validate(d,("BOS","WAS"),AT)
        x["application"]="conditional_hypothesis";validate(d,("BOS","WAS"),AT)
        x["event_time_status"]="uncertain"
        with self.assertRaises(ValueError):validate(d,("BOS","WAS"),AT)
    def test_postgame_checks_and_context_cutoff(self):
        d=fixture();d["media_intelligence"]["pregame_checks"]=[]
        validate(d,("BOS","WAS"),AT,"postgame",AT,fixture())
        d.update(game_id="g",prediction_id="p")
        l=SimpleNamespace(rows={"review":{"p":(d,"2026-11-25T03:00:00Z")}})
        self.assertEqual(prior_media(l,["BOS"],AT),[])
        self.assertEqual(len(prior_media(l,["BOS"],"2026-11-25T04:00:00Z")),1)

class TemporalCoverageTests(unittest.TestCase):
    def test_missing_phase_and_unpublished(self):
        from media_intelligence import validate_phases,PRE_PHASES
        d=fixture()
        with self.assertRaises(ValueError):validate_phases(d,"pregame",AT)
        for t in d["media_intelligence"]["teams"]:
            t["phase_checks"]=[{"phase":x,"status":"not_yet_released","checked_at_utc":AT,"source_ids":[]} for x in sorted(PRE_PHASES)]
        validate_phases(d,"pregame",AT)
        d["media_intelligence"]["teams"][0]["phase_checks"][0]["status"]="found"
        with self.assertRaises(ValueError):validate_phases(d,"pregame",AT)
    def test_postgame_search_after_final(self):
        from media_intelligence import validate_phases,POST_PHASES
        d=fixture()
        for t in d["media_intelligence"]["teams"]:
            t["phase_checks"]=[{"phase":x,"status":"unavailable","checked_at_utc":AT,"source_ids":[]} for x in sorted(POST_PHASES)]
        validate_phases(d,"postgame",AT,AT)
        with self.assertRaises(ValueError):validate_phases(d,"postgame",AT,"2026-11-25T02:01:00Z")

class InterviewAdmissionTests(unittest.TestCase):
    def case(self,phase="current_pregame"):
        from media_intelligence import PRE_PHASES,POST_PHASES
        d=fixture()
        for t in d["media_intelligence"]["teams"]:
            t["phase_checks"]=[{"phase":x,"status":"unavailable","checked_at_utc":AT,"source_ids":[],"detail":"content_status=no_content; no accessible statement"} for x in sorted(POST_PHASES if phase.startswith("postgame") else PRE_PHASES)]
        t=d["media_intelligence"]["teams"][0]
        row=next(x for x in t["phase_checks"] if x["phase"]==phase)
        row.update(status="found",detail="content_status=statement_read; original attributed report, paragraph 3",source_ids=["S"])
        t["items"]=[{"role":"coach","evidence_type":"direct_statement","event_time_status":"confirmed","observed_at_utc":AT,"source_ids":["S"]}]
        return d,t,row
    def test_news_not_interview(self):
        from media_intelligence import validate_interview_admission
        d,t,row=self.case()
        t["items"][0].update(role="team",evidence_type="official_action")
        with self.assertRaises(ValueError):validate_interview_admission(d,"pregame",AT)
        row.update(status="unavailable",source_ids=[],detail="content_status=video_only; page only")
        validate_interview_admission(d,"pregame",AT)
    def test_video_only_and_unconfirmed(self):
        from media_intelligence import validate_interview_admission
        d,t,row=self.case()
        row["detail"]="content_status=video_only; no transcript"
        with self.assertRaises(ValueError):validate_interview_admission(d,"pregame",AT)
        row["detail"]="content_status=statement_read; attributed paragraph"
        t["items"][0]["event_time_status"]="uncertain"
        with self.assertRaises(ValueError):validate_interview_admission(d,"pregame",AT)
    def test_attributed_statement_and_mixed_sources(self):
        from media_intelligence import validate_interview_admission
        d,t,row=self.case()
        t["items"][0]["evidence_type"]="attributed_reporting"
        validate_interview_admission(d,"pregame",AT)
        row["source_ids"].append("INJURY")
        with self.assertRaises(ValueError):validate_interview_admission(d,"pregame",AT)
    def test_current_time_and_postgame_role(self):
        from media_intelligence import validate_interview_admission
        d,t,row=self.case()
        t["items"][0]["observed_at_utc"]="2026-11-23T00:00:00Z"
        with self.assertRaises(ValueError):validate_interview_admission(d,"pregame",AT)
        d,t,row=self.case("postgame_player")
        with self.assertRaises(ValueError):validate_interview_admission(d,"postgame",AT,AT)
        t["items"][0]["role"]="player"
        validate_interview_admission(d,"postgame",AT,AT)
    def test_old_record_validator_unchanged(self):
        from media_intelligence import validate_phases,validate_interview_admission
        d,t,row=self.case()
        t["items"][0].update(role="team",evidence_type="official_action")
        row["detail"]="legacy news found"
        validate_phases(d,"pregame",AT)
        with self.assertRaises(ValueError):validate_interview_admission(d,"pregame",AT)
    def test_registry_covers_policy_teams(self):
        import json
        root=Path(__file__).resolve().parents[1]
        cfg=json.loads((root/"config/media_intelligence.json").read_text())
        index=json.loads((root/cfg["team_source_registry"]).read_text())
        policy=json.loads((root/"config/policy.json").read_text())
        self.assertEqual(set(index["teams"]),set(policy["teams"]))
        self.assertEqual(len(index["teams"]),30)
        for row in index["teams"].values():
            self.assertTrue(row["official_video_query"] and row["beat_writer_query"] and len(row["local_outlet_candidates"])>=1)
