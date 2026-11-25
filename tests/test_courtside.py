"""Synthetic-only operational fixtures; unchanged official dates and IDs never enter production."""
import copy
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from api_research import service
from courtside import discover, save
from dayfeed import daily
from slate import parse_schedule,reconcile,jobs
from providers import instant,endpoint
from livegame import observe,event_changes,forecast,batch,rows
from result_capture import official_result
from court_report import evaluate
from court_alerts import watches
from records import validator

GID="0020000001"
TIP="2024-04-01T17:00:00Z"
AT="2024-04-01T18:00:05Z"
ZONE="Asia/Shanghai"


def fixture(gid=GID,tip=TIP):
    return dict(gameId=gid,gameDateTimeUTC=tip,homeTeam={"teamTricode":"BOS"},awayTeam={"teamTricode":"WAS"},
                gameStatus=1,gameStatusText="Scheduled",arenaName="synthetic",isNeutral=False)


def schedule(gs):
    return dict(payload={"leagueSchedule":{"gameDates":[{"gameDate":"04/01/2024","games":gs},{"gameDate":"04/04/2024","games":[]}]}},
                source_url="https://example.invalid/synthetic",retrieved_at_utc="2024-03-31T10:00:00Z")


def box():
    team=lambda name,score:{"teamTricode":name,"score":score,"statistics":{"reboundsOffensive":6,"reboundsDefensive":19,
            "threePointersMade":1,"threePointersAttempted":12,"fieldGoalsAttempted":40,"freeThrowsAttempted":9,"turnovers":6},
        "players":[{"name":"Test "+name,"starter":"1","played":"1","statistics":{"points":score,"assists":4,"reboundsTotal":6,
        "minutes":"PT23M00.00S","foulsPersonal":3}}],"periods":[{"period":1,"score":25},{"period":2,"score":score-25}]}
    return {"source_url":endpoint("box",GID),"retrieved_at_utc":AT,"payload":{"game":{"gameId":GID,"gameStatus":2,
        "period":2,"gameClock":"PT00M00.00S","homeTeam":team("BOS",50),"awayTeam":team("WAS",46),"gameStatusText":"Halftime"}}}


def pbp():
    return {"source_url":endpoint("pbp",GID),"retrieved_at_utc":AT,"payload":{"game":{"gameId":GID,"actions":[
            {"actionNumber":1,"period":1,"actionType":"jumpball","timeActual":"2024-04-01T17:01:00Z"},
            {"actionNumber":71,"period":2,"scoreHome":"50","scoreAway":"46","timeActual":"2024-04-01T18:00:00Z"}]}}}


def prediction():
    return {"prediction_id":"demo","game_id":GID,"home_team":"BOS","away_team":"WAS","projected_home_score":110,
            "projected_away_score":105,"home_win_probability":.63,"player_projections":[],
            "live_contract":{"cumulative_scores":{"Q2":{"home":56,"away":50}},
            "indicators":[dict(id="H1",side="home",periods=[1,2,3],threshold=.3,metric="three_rate",direction="below",min_opportunities=10)]}}


class Operations(unittest.TestCase):
    def setUp(self):
        self.games=parse_schedule(schedule([fixture()]),"2024-04-02",ZONE)[0]
        self.game=self.games[GID]
        self.obs=observe(self.game,None,box(),pbp(),AT,300)

    def test_zone_boundary_and_duplicate(self):
        g=fixture(); early=fixture("0020000002","2024-04-01T15:59:00Z")
        games,_=parse_schedule(schedule([g,g,early]),"2024-04-02",ZONE)
        self.assertEqual(list(games),[GID])
        self.assertTrue(games[GID]["venue_time"].endswith("-04:00"))
        self.assertEqual(len(parse_schedule(schedule([g,early]),"2024-04-01",ZONE)[0]),1)

    def test_empty_or_unknown_coverage(self):
        self.assertEqual(parse_schedule(schedule([]),"2024-04-03",ZONE)[0],{})
        with self.assertRaises(ValueError):parse_schedule(schedule([]),"2024-05-03",ZONE)
        with self.assertRaises(ValueError):parse_schedule(schedule([fixture(),fixture(tip=AT)]),"2024-04-02",ZONE)

    def test_reschedule_queue_and_cancellation(self):
        new=fixture(tip="2024-04-02T17:00:00Z")
        games,all_games=parse_schedule(schedule([new]),"2024-04-02",ZONE)
        lost=reconcile(self.games,games,all_games)
        q=jobs(lost,instant(AT),[],{},set(),{},{})
        self.assertEqual(q[GID+"-initial"]["state"],"on_hold")
        lost=reconcile(self.games,{},{});self.assertEqual(lost[GID]["disposition"],"unconfirmed_listing")

    def test_phases_missed_abstained_and_review(self):
        g2=dict(self.game,game_id="0020000002")
        queue=jobs(dict(self.games,**{g2["game_id"]:g2}),instant("2024-04-01T15:00:00Z"),[],{},set(),{},{})
        self.assertEqual(len(queue),8)
        self.assertEqual(queue[GID+"-injury"]["state"],"due")
        self.assertEqual(queue[GID+"-lineup"]["state"],"scheduled")
        pred=prediction()
        q=jobs(self.games,instant(AT),[(pred,"2024-04-01T15:20:00Z")],{}, {GID},{},{})
        self.assertEqual([q[GID+"-"+k]["state"] for k in ("initial","injury","lineup","review")],["frozen","frozen","missed","due"])
        q=jobs(self.games,instant(AT),[],{},set(),{}, {GID+"-initial":{"action":"abstain","reason":"no usable data"}})
        self.assertEqual(q[GID+"-initial"]["state"],"abstained")

    def test_outage_and_recovery(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);errors=[]
            self.assertTrue(discover(root,"2024-04-02",{"timezone":ZONE},AT,[],errors)["coverage_stale"])
            result=discover(root,"2024-04-02",{"timezone":ZONE},AT,[schedule([fixture()])],errors)
            self.assertEqual(len(result["games"]),1)
            stale=discover(root,"2024-04-02",{"timezone":ZONE},AT,[],errors)
            self.assertEqual(stale["games"],result["games"])
            self.assertTrue(stale["coverage_stale"])

    def test_observation_with_missing_data_and_future(self):
        b=box();b["payload"]["game"]["homeTeam"].pop("statistics")
        o=observe(self.game,None,b,None,AT,300)
        self.assertIsNone(o["sides"]["home"]["estimated_possessions"])
        self.assertIsNone(forecast(prediction(),o,None,AT))
        with self.assertRaises(ValueError):observe(self.game,None,b,pbp(),TIP,300)

    def test_idempotence_and_correction(self):
        e=pbp();actions=e["payload"]["game"]["actions"]
        changes=event_changes(GID,actions,{},e)
        old={v["event_id"]:v["revision"] for v in changes}
        self.assertEqual(event_changes(GID,actions+[actions[-1]],old,e),[])
        fixed=dict(actions[-1],scoreHome="49")
        revised=event_changes(GID,actions+[fixed],old,e)
        self.assertEqual(len(revised),1);self.assertEqual(revised[0]["supersedes"],changes[-1]["revision"])
        self.assertEqual(len(revised[0]["same_fetch_variants"]),2)
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)
            batch(folder,changes,AT);batch(folder,changes,AT)
            self.assertEqual(len(list(rows(folder))),2)

    def test_forecast_checkpoint_and_persistence(self):
        pred=prediction()
        f=forecast(pred,self.obs,None,AT)
        self.assertEqual(f["deviations_from_pregame"][0]["home_delta"],-6)
        self.assertEqual(f["triggered_scenarios"][0]["state"],"watch")
        prev=dict(self.obs,period=1)
        self.assertEqual(forecast(pred,self.obs,prev,AT)["changed_assumptions"],["H1"])
        partial=forecast(pred,dict(self.obs,game_clock="PT06M00.00S"),None,AT)
        self.assertEqual(partial["deviations_from_pregame"],[])
        self.assertEqual(partial["checkpoint"],"Q2_first_observed")
        self.assertIsNone(forecast(pred,dict(self.obs,game_status=3),None,AT))

    def test_ot_official_final_and_incomplete_evidence(self):
        b,e=box(),pbp();game=b["payload"]["game"];game.update(period=5,gameStatus=3)
        for side,pts in (("home",105),("away",103)):
            t=game[side+"Team"];t.update(score=pts,periods=[{"period":i,"score":25 if i<=4 else pts-100} for i in range(1,6)])
            t["players"][0]["statistics"]["points"]=pts
        e["payload"]["game"]["actions"].append({"actionNumber":100,"period":5,"actionType":"game","subType":"end",
              "timeActual":"2024-04-01T20:00:00Z","scoreHome":"105","scoreAway":"103"})
        e["retrieved_at_utc"]=b["retrieved_at_utc"]="2024-04-01T20:01:00Z"
        d=official_result(self.game,b,e);validator("result").validate(d)
        self.assertEqual(d["regulation_score"],{"home":100,"away":100});self.assertEqual(d["overtime_periods"],1)
        e["payload"]["game"]["actions"].pop()
        with self.assertRaises(ValueError):official_result(self.game,b,e)

    def test_future_or_postfinal_forecast_not_scored(self):
        f=forecast(prediction(),self.obs,None,AT);indices={self.obs["observation_id"]:self.obs}
        result={"actual_tipoff_utc":TIP,"final_at_utc":"2024-04-01T20:00:00Z","final_score":{"home":109,"away":106}}
        fs=[f,dict(f,checkpoint="Q2_first_observed"),dict(f,checkpoint="bad",generated_at_utc=result["final_at_utc"])]
        out=evaluate(fs,{GID:(result,AT)},indices)
        self.assertEqual(out["cohorts"]["holdout"]["independent_games"],1)
        self.assertEqual(out["cohorts"]["holdout"]["checkpoints"],2)
        self.assertEqual(out["cohorts"]["development"]["game_ids"],[])

    def test_paid_service_requires_opt_in(self):
        with patch.dict(os.environ,{},clear=True):
            self.assertEqual(service(None,None,None,None,None),[])

    def test_score_correction_not_merged_with_previous_observation(self):
        b,e=box(),pbp()
        b["payload"]["game"]["homeTeam"]["score"]=49
        o=observe(self.game,None,b,e,AT,300)
        self.assertIn("box_pbp_disagree",o["data_quality"])
        self.assertNotEqual(self.obs["observation_id"],o["observation_id"])
        self.assertTrue(any(w["kind"]=="feed_health" for w in watches(o,None,prediction(),None)))


if __name__=="__main__":
    unittest.main()

class RollingInitialTests(unittest.TestCase):
    def test_initial_due_two_hours_before_tip(self):
        games=parse_schedule(schedule([fixture()]),"2024-04-02",ZONE)[0]
        for at,expected in (("2024-04-01T14:59:59Z","scheduled"),("2024-04-01T15:00:00Z","due"),("2024-04-01T16:59:59Z","due"),("2024-04-01T17:00:00Z","missed")):
            row=jobs(games,instant(at),[],{},set(),{}, {})[GID+"-initial"]
            self.assertEqual(row["due_utc"],"2024-04-01T15:00:00Z")
            self.assertEqual(row["state"],expected)
