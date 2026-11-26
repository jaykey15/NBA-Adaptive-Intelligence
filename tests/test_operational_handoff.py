"""Regression coverage for no-cost recovery and time-safe handoffs."""
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from providers import instant
from operational_handoff import capture_due,prior_results,build_handoff

AT="2026-11-25T03:00:00Z"
G={"game_id":"0022600053","home_team":"WAS","away_team":"BOS","scheduled_tipoff_utc":"2026-11-25T01:00:00Z","status_text":"Final","status_code":3}

class HandoffTests(unittest.TestCase):
    def test_unverified_final_retries_but_verified_final_does_not(self):
        last={"game_status":3,"retrieved_at_utc":"2026-11-25T02:59:00Z"}
        cfg={"correction_hours":18,"unverified_result_retry_hours":72}
        self.assertTrue(capture_due(G,instant(AT),last,True,False,cfg))
        self.assertFalse(capture_due(G,instant(AT),last,True,True,cfg))
        self.assertFalse(capture_due(G,instant("2026-11-29T03:00:00Z"),last,True,False,cfg))
        self.assertFalse(capture_due(dict(G,status_text="Canceled"),instant(AT),last,True,False,cfg))

    def test_prior_results_excludes_future_receipts_and_unrelated_teams(self):
        row=dict(G,final_at_utc="2026-11-25T02:00:00Z",final_score={"home":99,"away":100},
                 period_scores=[],team_stats={},source_references=[{"url":"https://example.invalid/test"}])
        other=dict(row,home_team="DEN",away_team="DAL")
        l=SimpleNamespace(rows={"result":{"a":(row,"2026-11-25T02:10:00Z"),
            "b":(row,"2026-11-25T04:00:00Z"),"c":(other,"2026-11-25T02:10:00Z")}})
        self.assertEqual([x["game_id"] for x in prior_results(l,["BOS"],AT)],["a"])
        self.assertEqual(prior_results(l,["BOS"],"2026-11-25T02:05:00Z"),[])

    def test_empty_slate_is_not_missing_coverage(self):
        with tempfile.TemporaryDirectory() as tmp:
            l=SimpleNamespace(rows={"prediction":{},"result":{},"review":{},"knowledge":{}})
            report=build_handoff(Path(tmp),{"2026-11-25":{"games":{},"source_url":"https://example.invalid"}},l,{},[],AT)
            self.assertEqual(report["daily_coverage"]["2026-11-25"]["schedule_count"],0)
            self.assertEqual(report["postgame_numeric_audits"],{})
