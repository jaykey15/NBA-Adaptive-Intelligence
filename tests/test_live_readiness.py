import unittest
from live_readiness import readiness,current_checkpoint
class ReadTimeFreshness(unittest.TestCase):
    def setUp(self):
        self.o={"game_id":"g","observation_id":"o","game_status":2,"data_quality":[],
                "retrieved_at_utc":"2026-11-28T04:11:00Z","source_event_time_utc":"2026-11-28T04:10:00Z"}
        self.f={"game_id":"g","current_observation_id":"o"}
    def test_read_time_and_event_age(self):
        g=readiness(self.o,"2026-11-28T04:12:00Z")
        self.assertEqual(g["event_age_seconds"],120)
        self.assertTrue(current_checkpoint(self.o,self.f,g))
        g=readiness(self.o,"2026-11-28T04:15:01Z")
        self.assertEqual(g["status"],"stale")
        self.assertFalse(current_checkpoint(self.o,self.f,g))
    def test_retrieved_fresh_but_event_stale(self):
        self.o["source_event_time_utc"]="2026-11-28T03:55:00Z"
        self.assertEqual(readiness(self.o,"2026-11-28T04:11:01Z")["status"],"stale")
    def test_mismatch_missing_future_and_final(self):
        at="2026-11-28T04:12:00Z";g=readiness(self.o,at)
        self.assertFalse(current_checkpoint(self.o,dict(self.f,current_observation_id="old"),g))
        self.assertEqual(readiness(dict(self.o,data_quality=["box_pbp_disagree"]),at)["status"],"degraded")
        self.assertEqual(readiness(dict(self.o,source_event_time_utc=None),at)["status"],"degraded")
        self.assertEqual(readiness(self.o,"2026-11-28T04:09:00Z")["status"],"invalid_chronology")
        self.assertEqual(readiness(dict(self.o,game_status=3),at)["status"],"not_live")
