import sys,json,unittest,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from v202a_screening import validate_manifest,sha
class Freeze(unittest.TestCase):
    def setUp(self):
        self.m={"fixture":{"game_id":"0022600001","home_team":"AAA","away_team":"BBB","scheduled_tipoff_utc":"2026-11-01T20:00:00Z","schedule_observed_at_utc":"2026-11-01T18:00:00Z"},"lead_minutes":30,"cutoff_utc":"2026-11-01T19:30:00Z","created_at_utc":"2026-11-01T19:31:00Z","status_semantics":"unknown_not_available","sources":[{"game_id":"0022600001","scope_id":"synthetic","kind":k,"source_url":"https://example.invalid","retrieved_at_utc":"2026-11-01T19:29:00Z","sha256":"a"*64} for k in ("schedule","injury","roster")]}
        self.r={"remote_readback_at_utc":"2026-11-01T19:32:00Z","remote_commit_sha":"b"*40}
        self.tip={"game_id":"0022600001","actual_tipoff_utc":"2026-11-01T20:04:00Z","source_url":"https://example.invalid","event_id":"synthetic"}
    def check(self):
        raw=json.dumps(self.m).encode();self.r["manifest_sha256"]=sha(raw)
        return validate_manifest(self.m,self.r,self.tip,{"synthetic"},raw)
    def test_structural_pass_not_real_eligibility(self):
        z=self.check();self.assertTrue(z["structural_pass"]);self.assertFalse(z["eligible_for_scoring"])
    def test_late_source(self):
        self.m["sources"][0]["retrieved_at_utc"]="2026-11-01T19:31:00Z"
        with self.assertRaises(Exception):self.check()
    def test_post_tip_readback(self):
        self.r["remote_readback_at_utc"]="2026-11-01T20:05:00Z"
        with self.assertRaises(Exception):self.check()
    def test_unapproved_scope(self):
        self.m["sources"][0]["scope_id"]="unapproved"
        with self.assertRaises(Exception):self.check()
    def test_missing_injury(self):
        self.m["sources"].pop(1)
        with self.assertRaises(Exception):self.check()
    def test_claimed_publication_not_proven(self):
        self.m["sources"][0]["published_at_utc"]="2026-11-01T18:30:00Z"
        with self.assertRaises(Exception):self.check()
