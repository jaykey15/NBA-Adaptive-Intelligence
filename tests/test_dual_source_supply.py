import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from dual_source_supply import production_authorized,manifest_for
from research_brief import full_packet_status
class SupplyTests(unittest.TestCase):
    def test_disabled(self):
        self.assertFalse(production_authorized({"enabled":False},"2026-11-28T02:00:00Z"))
        self.assertFalse(production_authorized({"enabled":True,"providers":{"billmill":{"status":"approved"}}},"2026-11-28T02:00:00Z"))
    def test_candidate_block(self):
        self.assertEqual(full_packet_status({"candidate_validation_only":True},"2026-11-28T02:00:00Z"),"blocked_candidate_packet")
        self.assertEqual(full_packet_status({"dual_source_quality":{"blockers":["x"]}},"2026-11-28T02:00:00Z"),"blocked_dual_source_quality")
    def test_manifest_age_uses_oldest_dependency(self):
        from dual_source_supply import DEPENDENCIES
        rs={k:{"id":k,"source_url":"https://example.org/a","retrieved_at_utc":"2026-11-28T02:00:00Z","sha256":"a","rows":1,"attribution":"test"} for k in DEPENDENCIES["team_log"]}
        rs["billmill_schedule"]["retrieved_at_utc"]="2026-11-27T01:00:00Z"
        from dual_source_adapter import CORE
        d={k:[] for k in CORE};d["team_log"]=[{}]
        self.assertEqual(manifest_for(d,rs,{},"audit")["team_log"]["retrieved_at_utc"],"2026-11-27T01:00:00Z")

    def test_team_gap_does_not_block_unrelated_match(self):
        packet={"home_team":"BOS","away_team":"NYK","dual_source_quality":{"team_issues":{"BOS":["offense shot coverage"]}}}
        packet["sources"]={}
        self.assertEqual(full_packet_status(packet,"2026-11-28T02:00:00Z"),"blocked_missing_core_sources")
        packet["dual_source_quality"]["team_issues"]["BOS"].append("missing player information")
        self.assertEqual(full_packet_status(packet,"2026-11-28T02:00:00Z"),"blocked_dual_source_team_quality")
        packet["home_team"]="LAL"
        packet["sources"]={}
        self.assertEqual(full_packet_status(packet,"2026-11-28T02:00:00Z"),"blocked_missing_core_sources")

    def test_public_research_is_not_an_approval_claim(self):
        from copy import deepcopy
        from records import read,PROJECT
        cfg=read(PROJECT/"config/dual_source_supply.json")
        self.assertTrue(production_authorized(cfg,"2026-11-28T03:00:00Z"))
        for p in cfg["providers"].values():
            self.assertEqual(p["status"],"public_factual_research")
            self.assertIsNone(p["permission_reference"])
            self.assertEqual(p["upstream_scope"],"unresolved_not_claimed")
        for field in ("raw_rows_persisted","redistribution","market_linkage"):
            altered=deepcopy(cfg);altered[field]=True
            self.assertFalse(production_authorized(altered,"2026-11-28T03:00:00Z"))
        altered=deepcopy(cfg);altered["providers"]["billmill"]["public_documentation"]="https://example.org/"
        self.assertFalse(production_authorized(altered,"2026-11-28T03:00:00Z"))

    def test_publication_time_preserves_actual_instant(self):
        from dual_source_supply import publication_timestamp
        self.assertEqual(publication_timestamp(None,"Fri, 27 Nov 2026 16:45:24 GMT"),"2026-11-27T16:45:24Z")
        self.assertEqual(publication_timestamp("2026-11-27T16:45:24+00:00",None),"2026-11-27T16:45:24Z")
        self.assertIsNone(publication_timestamp(None,None))
