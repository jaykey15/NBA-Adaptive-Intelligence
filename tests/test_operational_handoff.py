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

    def test_predictive_progress_deduplicates_and_separates_cutoffs(self):
        from operational_handoff import predictive_progress
        def case(stamp,code):
            return {"game_id":"g","freeze_utc":stamp,"status":"reviewed",
                    "error_codes":[code,code],"knowledge_entry_ids":["k"]}
        learning={"cases":{"old":case("2026-11-25T00:00:00Z","E01"),
                           "new":case("2026-11-25T00:30:00Z","E02")}}
        def version(pid,error):
            return {"prediction_id":pid,"eligible":True,
                    "scorecard":{"correct":1,"brier":0.1,"margin_error":error,"total_error":-8}}
        audits={"g":{"versions":[version("old",30),version("new",-6)]}}
        def item(stage):
            return {"game_id":"g","stage":stage,"status":"numeric_review_ready",
                "review":{"game_id":"g","stage":stage,"actual_tip_verified":True,
                    "formal_scoring":False,"independent_trial":False,
                    "actual_tipoff_utc":"2026-11-25T01:00:00Z",
                    "team_only_errors":{k:{"absolute":10} for k in ("margin","total")},
                    "player_adjusted_errors":{k:{"absolute":7} for k in ("margin","total")}}}
        books={"2026-11-25":{"source_url":"https://example.invalid","retrieved_at_utc":AT,
                            "games":{"g":G,"h":dict(G,game_id="h",status_code=1,status_text="Scheduled")}},
               "2026-11-26":{"coverage_stale":True,"games":{}}}
        # Duplicate T30 rows are ambiguous, not two independent samples.
        out=predictive_progress(learning,audits,{"items":[item("early"),item("T30"),item("T30")]},books,AT)
        self.assertEqual(out["formal"]["games"],1)
        self.assertEqual(out["formal"]["margin_mae"],{"n":1,"value":6})
        self.assertEqual(out["formal"]["error_games"],{"E02":1})
        self.assertEqual(out["coverage"]["observed_started_games"],1)
        self.assertEqual(out["coverage"]["scheduled_past_unverified_games"],1)
        self.assertEqual(out["coverage"]["stale_or_unavailable_dates"],["2026-11-26"])
        self.assertEqual(out["personnel_shadow_by_stage"]["early"]["paired_games"],1)
        self.assertAlmostEqual(out["personnel_shadow_by_stage"]["early"]["metrics"]["margin"]["relative_improvement"],0.3)
        self.assertEqual(out["personnel_shadow_by_stage"]["T30"]["paired_games"],0)
        self.assertIsNone(out["personnel_shadow_by_stage"]["T120"]["metrics"]["total"]["relative_improvement"])
        self.assertEqual(out["ai_increment"]["status"],"not_established")

    def test_predictive_progress_empty_is_unknown_not_zero_loss(self):
        from operational_handoff import predictive_progress
        out=predictive_progress({"cases":{}},{},{"items":[]},{},AT)
        self.assertEqual(out["formal"]["games"],0)
        self.assertIsNone(out["formal"]["margin_mae"]["value"])
        self.assertIsNone(out["coverage"]["confirmed_coverage_lower_bound"])
        self.assertIsNone(out["personnel_shadow_by_stage"]["T30"]["metrics"]["margin"]["paired_delta"]["value"])
