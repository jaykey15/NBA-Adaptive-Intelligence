import json,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from dual_source_supply import recent_schedule_receipt

def book(root,day,refs,games):
    (root/"schedules").mkdir(exist_ok=True)
    (root/"schedules"/(day+".json")).write_text(json.dumps(
        {"research_date":day,"retrieved_at_utc":"2026-12-19T00:00:00Z",
         "source_url":refs[0],"source_references":refs,"games":games}))

def game(gid,home,away,tip,status):
    return {"game_id":gid,"home_team":home,"away_team":away,
            "scheduled_tipoff_utc":tip,"status_code":status}

def espn_event(home,away,tip,state):
    return {"competitions":[{"date":tip,"status":{"type":{"state":state}},
            "competitors":[{"homeAway":"home","team":{"abbreviation":home}},
                           {"homeAway":"away","team":{"abbreviation":away}}]}]}

class ScheduleFallbackTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        # Beijing books; US dates 16/17/18. 12-16 US game archived pre-tip
        # (status 1) because courtside was down afterwards.
        book(self.root,"2026-12-17",["https://www.nba.com/games?date=2026-12-16",
             "https://www.nba.com/games?date=2026-12-17"],
             {"0022600368":game("0022600368","BOS","NYK","2026-12-17T00:00:00Z",1),
              "0022600381":game("0022600381","LAL","GSW","2026-12-18T03:00:00Z",3)})
        book(self.root,"2026-12-18",["https://www.nba.com/games?date=2026-12-18"],
             {"0022600383":game("0022600383","MIA","CHI","2026-12-19T01:00:00Z",3)})
        self.log={"team_log":[
            {"game_id":g,"game_date":d,"team_abbreviation":t}
            for g,d,ts in [("0022600368","2026-12-16",("BOS","NYK")),
                           ("0022600381","2026-12-17",("LAL","GSW")),
                           ("0022600383","2026-12-18",("MIA","CHI"))]
            for t in ts]}

    def tearDown(self):self.tmp.cleanup()

    def test_stale_status_blocks_without_fetcher(self):
        r=recent_schedule_receipt(self.root,self.log,"2026-12-19","2026-12-19T12:00:00Z")
        self.assertFalse(r["passed"]);self.assertEqual(r["nonfinal"],["0022600368"])

    def test_espn_post_verifies_stale_archived_game(self):
        def fetch(day):
            self.assertEqual(day,"2026-12-16")
            return [espn_event("BOS","NY","2026-12-17T00:00:00Z","post")]
        r=recent_schedule_receipt(self.root,self.log,"2026-12-19","2026-12-19T12:00:00Z",espn_fetcher=fetch)
        self.assertTrue(r["passed"],r)
        self.assertEqual(r["espn_verified_final_games"],["0022600368"])
        self.assertEqual(r["espn_fallback_covered_days"],["2026-12-16"])

    def test_espn_failure_keeps_blocker(self):
        def fetch(day):raise OSError("down")
        r=recent_schedule_receipt(self.root,self.log,"2026-12-19","2026-12-19T12:00:00Z",espn_fetcher=fetch)
        self.assertFalse(r["passed"]);self.assertTrue(r["espn_fallback_errors"])

    def test_espn_nonfinal_does_not_verify(self):
        def fetch(day):return [espn_event("BOS","NYK","2026-12-17T00:00:00Z","in")]
        r=recent_schedule_receipt(self.root,self.log,"2026-12-19","2026-12-19T12:00:00Z",espn_fetcher=fetch)
        self.assertFalse(r["passed"]);self.assertEqual(r["nonfinal"],["0022600368"])

    def test_espn_confirmed_no_game_day_passes(self):
        # Window 17/18/19 US; 19th is a genuine no-game day with no
        # archived book. ESPN returning zero events confirms coverage.
        log={"team_log":[r for r in self.log["team_log"] if r["game_date"]!="2026-12-16"]}
        def fetch(day):
            self.assertEqual(day,"2026-12-19")
            return []
        r=recent_schedule_receipt(self.root,log,"2026-12-20","2026-12-20T12:00:00Z",espn_fetcher=fetch)
        self.assertTrue(r["passed"],r)
        self.assertIn("2026-12-19",r["espn_fallback_covered_days"])

    def test_no_game_day_with_espn_fixtures_still_blocks(self):
        # Archived book missing but ESPN shows a fixture: not covered.
        log={"team_log":[r for r in self.log["team_log"] if r["game_date"]!="2026-12-16"]}
        def fetch(day):return [espn_event("BOS","NYK","2026-12-20T00:00:00Z","post")]
        r=recent_schedule_receipt(self.root,log,"2026-12-20","2026-12-20T12:00:00Z",espn_fetcher=fetch)
        self.assertFalse(r["passed"])


    def test_latest_day_core_lag_degrades_not_blocks(self):
        # Christmas-break shape: window 17/18/19, 19th no-game day
        # confirmed by ESPN, coverage verified, but core team_log
        # lags one row of the latest final (18th). Degraded pass
        # with the deficit recorded, not unverified coverage.
        log={"team_log":[r for r in self.log["team_log"] if r["game_date"]!="2026-12-16" and not (r["game_id"]=="0022600383" and r["team_abbreviation"]=="CHI")]}
        r=recent_schedule_receipt(self.root,log,"2026-12-20","2026-12-20T12:00:00Z",espn_fetcher=lambda day:[])
        self.assertTrue(r["passed"],r);self.assertTrue(r["degraded_latest_day_lag"])
        self.assertEqual(r["missing"],["0022600383"]);self.assertEqual(r["missing_team_rows"],1)
        self.assertEqual(r["latest_final_day"],"2026-12-18")
    def test_older_day_missing_final_still_blocks(self):
        log={"team_log":[r for r in self.log["team_log"] if r["game_date"]!="2026-12-16" and not (r["game_id"]=="0022600381" and r["team_abbreviation"]=="GSW")]}
        r=recent_schedule_receipt(self.root,log,"2026-12-20","2026-12-20T12:00:00Z",espn_fetcher=lambda day:[])
        self.assertFalse(r["passed"],r);self.assertFalse(r["degraded_latest_day_lag"])

if __name__=="__main__":unittest.main()
