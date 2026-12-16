import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import packet_recovery as recovery
import rolling_comparison as comparison

AT = "2026-12-16T03:02:50Z"
TIP = "2026-12-16T04:00:00Z"
OLD = "2026-12-15T01:00:00Z"


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.books = {"day":{"retrieved_at_utc": AT, "source_url":"fixture",
                             "games":{"g":{"scheduled_tipoff_utc":TIP,"status_code":1}}}}
        self.attempt = {"attempted_at_utc":OLD, "sources":{
            k:{"outcome":"downloaded"} for k in recovery.CORE_SOURCES}}
        self.files = {"warehouse.json":{"max_packet_age_hours":36}, "index.json":{},
                      "source_attempt.json":self.attempt, "dual_source_supply.json":{"enabled":True}}

    def test_scope(self):
        def active():
            return list(recovery.due(self.books,AT,set()))
        self.assertEqual(len(active()),1)
        self.assertFalse(list(recovery.due(self.books,AT,{"g"})))
        for tip in (AT, "2026-12-16T03:16:00Z", "2026-12-16T07:00:00Z"):
            self.books["day"]["games"]["g"]["scheduled_tipoff_utc"] = tip
            self.assertFalse(active())
        self.books["day"]["games"]["g"]["scheduled_tipoff_utc"] = TIP
        self.books["day"]["coverage_stale"] = True
        self.assertFalse(active())

    def run_case(self, statuses, calls):
        with patch.object(Path,"is_file",return_value=True), patch.object(recovery,"read",side_effect=lambda path:self.files[path.name]), \
             patch.object(recovery,"packet_status",side_effect=statuses), \
             patch.object(recovery,"build") as download:
            download.side_effect = lambda *a, **kw:self.attempt.update(attempted_at_utc=AT)
            result = recovery.recover(Path("."),self.books,set(),AT)
            self.assertEqual(download.call_count,calls)
            return result["status"]

    def test_stale_refresh_and_cooldown(self):
        self.assertEqual(self.run_case(["blocked_stale_sources","within_age_limit"],1),"refreshed")
        self.assertEqual(self.run_case(["blocked_stale_sources"],0),"cooldown")

    def test_no_false_success(self):
        self.assertEqual(self.run_case(["within_age_limit"],0),"no_stale_packet")
        self.assertEqual(self.run_case(["blocked_stale_sources"]*2,1),"blocked")
        self.attempt["attempted_at_utc"] = OLD
        self.attempt["sources"].pop("lineups")
        self.assertEqual(self.run_case(["blocked_stale_sources","within_age_limit"],1),"blocked")

    def test_no_repair_of_invalid_identity(self):
        self.assertEqual(self.run_case(["identity_mismatch"],0),"no_stale_packet")


class ComparisonTests(unittest.TestCase):
    def test_first_freeze_and_timing(self):
        prediction = dict(game_id="g",projected_margin=0,home_win_probability=.8,system_version="test")
        result = dict(actual_tipoff_utc=TIP,final_score={"home":105,"away":99})
        ledger = SimpleNamespace(rows={"prediction":{"later":(dict(prediction,home_win_probability=.1),AT),
            "early":(prediction,OLD),"late":(prediction,TIP)}, "result":{"g":(result,"2026-12-16T07:00:00Z")}})
        with patch.object(comparison,"compare_existing_baselines",return_value={}):
            def report(at):
                return comparison.build(Path("."),ledger,at)["first_freeze_by_version"]
            self.assertFalse(report(AT))
            row = report("2026-12-16T08:00:00Z")["test"]
            self.assertEqual(row["n"],1)
            self.assertAlmostEqual(row["ai_brier"],.04)
            self.assertAlmostEqual(row["delta_ai_minus_reference"],-.21)
            ledger.rows["prediction"]={"late":(prediction,TIP)}
            self.assertFalse(report("2026-12-16T08:00:00Z"))
