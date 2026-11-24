"""Cross-source matching, retry and synthetic cloud-tick tests."""
import copy
from datetime import datetime,timezone,timedelta
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from test_courtside import AT,GID,ZONE,box,fixture,observe,pbp,schedule,parse_schedule
from providers import instant
from clock_source import align
from courtside import tick
from slate import schedule_path
from dayfeed import daily
from records import PROJECT,read
from livegame import rows


class Cloud(unittest.TestCase):
    def test_time_evidence_needs_clock_teams_score_and_id(self):
        game=parse_schedule(schedule([fixture()]),"2024-04-02",ZONE)[0][GID]
        game["espn_event_id"]="99"
        o=observe(game,None,box(),None,AT,300)
        e={"retrieved_at_utc":AT,"source_url":"https://example.invalid/synthetic","payload":{
            "header":{"competitions":[{"id":"99","competitors":[{"homeAway":"home","team":{"abbreviation":"BOS"}},
                        {"homeAway":"away","team":{"abbreviation":"WSH"}}]}]},
            "plays":[{"id":"42","period":{"number":2},"clock":{"displayValue":"0:00"},"homeScore":50,"awayScore":46,"wallclock":"2024-04-01T18:00:00Z"}]}}
        self.assertTrue(align(o,e,game))
        self.assertEqual(o["lag_seconds"],5)
        for k,v in (("homeScore",49),("clock",{"displayValue":"1:10"}),("wallclock","2024-04-02T18:00:00Z")):
            bad=copy.deepcopy(e);bad["payload"]["plays"][0][k]=v
            self.assertFalse(align(o,bad,game))

    def test_reschedule_chain_as_of(self):
        t=["2024-04-01T12:00:00Z","2024-04-02T12:00:00Z","2024-04-03T12:00:00Z"]
        revs=[dict(from_utc=a,to_utc=b,retrieved_at_utc=s) for a,b,s in ((t[0],t[1],t[0]),(t[1],t[2],t[1]))]
        self.assertFalse(schedule_path(revs,t[0],t[2],AT))
        self.assertTrue(schedule_path(revs,t[0],t[2],t[1]))

    def test_daily_reconciliation_rejects_missing_games_and_date_bleed(self):
        class Feed:
            bad=False
            def get(self,url,ttl):
                first="2024-04-01" in url or "20240401" in url
                if "espn.com" in url:
                    event={"id":"1","date":"2024-04-01T17:00:00Z","competitors":[
                        {"homeAway":"home","team":{"abbreviation":"BOS"}},{"homeAway":"away","team":{"abbreviation":"WSH"}}]}
                    data={"events":[{"competitions":[event]}] if first else []}
                else:
                    data={"props":{"pageProps":{"games":[fixture()] if first and not self.bad else []}}}
                return {"source_url":url,"retrieved_at_utc":AT,"payload":data}
        feed=Feed()
        got,_=parse_schedule(daily(feed,"2024-04-02",ZONE),"2024-04-02",ZONE)
        self.assertEqual(list(got),[GID]);self.assertEqual(got[GID]["espn_event_id"],"1")
        feed.bad=True
        with self.assertRaises(ValueError): daily(feed,"2024-04-02",ZONE)

    def test_complete_tick_offline_and_second_run_idempotence(self):
        from datetime import date
        from providers import SCHEDULE,STAMP
        from zoneinfo import ZoneInfo
        at=datetime.now(timezone.utc)
        def iso(x):return x.isoformat().replace("+00:00","Z")
        gid=GID;game=fixture(tip=iso(at-timedelta(minutes=15)))
        env=schedule([game]);env.update(source_url=SCHEDULE[0],retrieved_at_utc=iso(at-timedelta(seconds=2)))
        env["payload"]["leagueSchedule"]["gameDates"]=[{"gameDate":(at.date()+timedelta(days=off)).isoformat(),
            "games":[game] if off==0 else []} for off in (-3,0,3)]
        b,e=box(),pbp()
        for x in (b,e):x["retrieved_at_utc"]=iso(at-timedelta(seconds=1))
        for i,a in enumerate(e["payload"]["game"]["actions"]):a["timeActual"]=iso(at-timedelta(seconds=3-i))
        class Offline:
            def get(self,url,ttl):
                if "staticData" in url:return env
                if "scoreboard" in url:return {"payload":{"scoreboard":{"games":[b["payload"]["game"]]}}}
                if "/boxscore/" in url:return b
                if "/playbyplay/" in url:return e
                raise AssertionError(url)
        with tempfile.TemporaryDirectory() as tmp,patch.dict("os.environ",{},clear=True):
            root=Path(tmp);cfg=read(PROJECT/"config/operations.json")
            output=tick(root,cfg,Offline())
            self.assertEqual(output["new_observations"],1)
            self.assertEqual(output["new_events"],2)
            self.assertTrue((root/"dashboard/README.md").is_file())
            self.assertEqual(tick(root,cfg,Offline())["new_events"],0)
            self.assertEqual(len(list(rows(root/"live/observations"))),1)
            day=at.astimezone(ZoneInfo(ZONE)).date().isoformat()
            self.assertEqual(sum(len(read(p)["games"]) for p in (root/"daily").glob("*.json")),1)
            self.assertTrue((root/"jobs"/(day+".json")).exists())
