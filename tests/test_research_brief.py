import unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from research_brief import anchors,freshness,make_brief,validate,MODULES
AT="2026-11-25T03:00:00Z"
def fixture():
    side=lambda t:{"team":t,"windows":{"season":{"games":4,"net_rating_est":2,"last_date":"2026-11-23"}},"official_season_advanced":{"off_rating":110,"def_rating":108,"net_rating":2,"pace":99,"gp":4}}
    return {"game_id":"g","home_team":"BOS","away_team":"WAS","home":side("BOS"),"away":side("WAS"),"generated_at_utc":AT,"coverage_status":"partial","sources":{"x":{"retrieved_at_utc":AT}}}
class BriefTest(unittest.TestCase):
    def test_real_anchors_and_mismatch(self):
        p=fixture();b=make_brief(p,"x")
        a={"packet_sha256":"x","modules":[{"module":k,"values":v.copy(),"status":"used" if v else "unavailable"} for k,v in b["required_anchors"].items()],"source_freshness":"within_age_limit","current_injury_check":{"status":"unavailable","source_ids":[]}}
        d={"data_utilization":a,"data_cutoff_utc":AT,"source_references":[],"media_intelligence":{}}
        validate(d,p,b)
        a["modules"][0]["values"]["/home/official_season_advanced/off_rating"]=999
        with self.assertRaises(ValueError):validate(d,p,b)
    def test_missing_anchor_rejected(self):
        p=fixture();b=make_brief(p,"x");a={"packet_sha256":"x","modules":[{"module":k,"values":{},"status":"unavailable"} for k in MODULES]}
        with self.assertRaises(ValueError):validate({"data_utilization":a},p,b)
    def test_freshness_old_source_not_new_packet(self):
        p=fixture();p["sources"]["x"]["retrieved_at_utc"]="2026-11-23T01:00:00Z"
        self.assertEqual(freshness(p,AT)["status"],"blocked_stale_sources")
    def test_gaps_and_unknown(self):
        p=fixture();b=make_brief(p,"x")
        self.assertEqual(b["key_differences"]["net_rating_windows"][0]["home_minus_away"],0)
        self.assertEqual(b["required_anchors"]["injury_history"],{})
