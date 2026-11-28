"""Synthetic regression tests for degraded evidence and verified review gates."""
import unittest
from datetime import datetime, timezone
from operations_health import secondary_observation, health
from slate import jobs
from livegame import forecast

GID="0022600053"
AT="2026-11-25T01:30:00Z"
TIP="2026-11-25T01:00:00Z"

def game():
    return {"game_id":GID,"home_team":"WAS","away_team":"BOS","espn_event_id":"123",
            "scheduled_tipoff_utc":TIP,"research_time":"2026-11-25T09:00:00+08:00","status_text":"Final","status_code":3}

def secondary():
    return {"source_url":"https://example.invalid/secondary","retrieved_at_utc":AT,
            "payload":{"header":{"competitions":[{"id":"123","status":{"type":{"state":"in","description":"In progress"},"displayClock":"6:30","period":2},
            "competitors":[{"homeAway":"home","team":{"abbreviation":"WSH"},"score":"40"},
                           {"homeAway":"away","team":{"abbreviation":"BOS"},"score":"44"}]}]}}}

class Operations(unittest.TestCase):
    def test_degraded_score_is_not_forecast(self):
        o=secondary_observation(game(),secondary(),AT,300)
        self.assertEqual(o["sides"]["home"]["score"],40)
        self.assertEqual(o["sources"][0]["source_url"],"https://example.invalid/secondary")
        self.assertIn("secondary_scoreboard_only",o["data_quality"])
        self.assertIsNone(forecast({},o,None,AT))
        bad=secondary()
        bad["payload"]["header"]["competitions"][0]["id"]="999"
        with self.assertRaises(ValueError): secondary_observation(game(),bad,AT,300)

    def test_review_waits_for_verified_result(self):
        pred={"game_id":GID,"prediction_id":"p1"}
        args=({GID:game()},datetime.fromisoformat(AT.replace("Z","+00:00")),[(pred,"2026-11-24T17:00:00Z")],{}, {GID},{},{})
        self.assertEqual(jobs(*args,verified_finals=set())[GID+"-review"]["state"],"awaiting_verified_result")
        self.assertEqual(jobs(*args,verified_finals={GID})[GID+"-review"]["state"],"due")

    def test_health_uses_source_age_not_just_retrieval(self):
        g=dict(game(),status_code=2)
        o={"game_status":2,"retrieved_at_utc":AT,"source_event_time_utc":"2026-11-25T01:20:00Z","data_quality":[]}
        h=health({"checked_at_utc":AT,"api_outcomes":[]},{},[g],{GID:o},[],{"stale_seconds":300})
        self.assertEqual(h["active_observation_health"][GID]["status"],"stale")
        self.assertTrue(h["needs_attention"])

    def test_bounded_refresh_and_no_repeat_for_final_or_missing(self):
        from unittest.mock import Mock,patch
        from courtside import retry_live_pair
        g=game();feed=Mock();box={"source_url":"https://example.invalid/box","payload":{"game":{}}};pbp={"source_url":"https://example.invalid/pbp","payload":{"game":{}}}
        stale={"game_status":2,"data_quality":["box_pbp_disagree"],"source_event_time_utc":AT}
        fresh={"game_status":2,"data_quality":[],"source_event_time_utc":AT}
        feed.get.side_effect=[box,pbp]
        with patch("courtside.observe",return_value=fresh):
            self.assertIs(retry_live_pair(feed,g,None,box,pbp,stale,[],300)[2],fresh)
        self.assertEqual(feed.get.call_count,2)
        self.assertEqual([c.args[1] for c in feed.get.call_args_list],[0,0])
        feed.reset_mock();feed.get.side_effect=[box,pbp]
        with patch("courtside.observe",return_value=stale):
            self.assertIs(retry_live_pair(feed,g,None,box,pbp,stale,[],300)[2],stale)
        self.assertEqual(feed.get.call_count,2)
        feed.reset_mock()
        retry_live_pair(feed,g,None,box,pbp,dict(stale,game_status=3),[],300)
        retry_live_pair(feed,g,None,None,pbp,stale,[],300)
        feed.get.assert_not_called()

    def test_health_distinguishes_missing_and_disabled_api(self):
        g=dict(game(),status_code=2)
        h=health({"checked_at_utc":AT,"api_outcomes":[]},{},[g],{},[],{"stale_seconds":300})
        self.assertEqual(h["active_observation_health"][GID]["status"],"missing")
        self.assertEqual(h["research_executor"],"external_ai_required")
        self.assertTrue(h["needs_attention"])
