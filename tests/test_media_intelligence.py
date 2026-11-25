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
