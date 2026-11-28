"""Synthetic warehouse tests; never publish fixture data."""
import sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from warehouse import pair_games,windows,profile,prepare_packet,packet_file,validate_packet_reference,approved,injury_timeline
from records import encode

def row(t,opp,pts,win,home):
    return dict(game_id="0020000001",game_date="2026-11-23",team_abbreviation=t,team_id=t,
        matchup=t+(" vs. " if home else " @ ")+opp,wl=win,min=48,pts=pts,fgm=40,fga=80,
        fg3m=10,fg3a=30,ftm=pts-90,fta=20,oreb=10,dreb=30,tov=12)

class WarehouseTests(unittest.TestCase):
    def setUp(self):
        self.rows=[row("BOS","WAS",105,"W",True),row("WAS","BOS",100,"L",False)]
    def test_pair_windows_and_cutoff(self):
        p=pair_games(self.rows,"2026-11-24")
        self.assertEqual(len(p),2)
        self.assertEqual(windows(p,"BOS")["season"]["points_pg"],105)
        self.assertAlmostEqual(windows(p,"BOS")["last5"]["efg_pct"],45/80)
        self.assertEqual(pair_games(self.rows,"2026-11-23"),[])
        with self.assertRaises(ValueError):pair_games(self.rows[:1],"2026-11-24")
        with self.assertRaises(ValueError):pair_games(self.rows+self.rows,"2026-11-24")
    def test_permission_requires_explicit_scope(self):
        a={"source":"s"}
        self.assertFalse(approved({"sources":{"s":{"status":"permission_pending"}}},a))
        self.assertFalse(approved({"sources":{"s":{"status":"approved"}}},a))
        self.assertTrue(approved({"sources":{"s":{"status":"approved","scope":"private_noncommercial_research_database","permission_reference":"test"}}},a))
    def test_initial_snapshot_does_not_enable_recurring_download(self):
        from warehouse import snapshot_allowed
        reg={"sources":{"sportsdataverse":{"status":"permission_pending"}},"initial_snapshot":{"status":"publisher_license_bounded_snapshot"}}
        a={"source":"sportsdataverse"}
        self.assertFalse(snapshot_allowed(reg,a))
        reg["_initial_snapshot"]=True
        self.assertTrue(snapshot_allowed(reg,a))
        self.assertFalse(approved(reg,a))
    def test_packet_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/"warehouse").mkdir();(root/"warehouse/index.json").write_text("{}")
            (root/"config").mkdir();(root/"config/warehouse.json").write_text('{"max_packet_age_hours":36}')
            at="2026-11-25T01:00:00Z";tip="2026-11-26T01:00:00Z"
            g=dict(game_id="0020000001",home_team="BOS",away_team="WAS",scheduled_tipoff_utc=tip)
            profiles={t:profile({},[],t,"2026-11-24") for t in ("BOS","WAS")}
            pkt=prepare_packet(g,profiles,{},at,{"team_log":"permission_pending"})
            self.assertIsNone(pkt["home"]["windows"]["season"])
            r=packet_file(root,pkt)
            p=dict(g,data_cutoff_utc="2026-11-25T02:00:00Z",source_references=[],research={"sections":{"team_strength":r["sha256"]+" degraded_no_approved_external_data"}})
            with self.assertRaises(ValueError):validate_packet_reference(root,p,at)
            p["source_references"]=[{"source_id":"PACKET","url":"https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/main/"+r["path"],"retrieved_at_utc":at,"covers":["research"]}]
            validate_packet_reference(root,p,at)
            p["data_cutoff_utc"]="2026-11-24T01:00:00Z"
            with self.assertRaises(ValueError):validate_packet_reference(root,p,at)
            with self.assertRaises(ValueError):prepare_packet(g,profiles,{},tip,{})

    def test_injury_timeline_excludes_future_and_other_games(self):
        g=dict(game_id="0020000001",home_team="BOS",away_team="WAS")
        r=dict(game_id=g["game_id"],team="BOS",person_id="123",report_player_name="Fixture",current_status="Questionable",
               report_datetime="2026-11-25T01:00:00Z")
        future=dict(r,report_datetime="2026-11-25T03:00:00Z",current_status="Available")
        other=dict(r,game_id="0020000002")
        res=injury_timeline([r,future,other],g,"2026-11-25T02:00:00Z")
        self.assertEqual(res["teams"]["BOS"][0]["latest"]["status"],"Questionable")
        self.assertEqual(len(res["teams"]["BOS"][0]["recent_reports"]),1)

    def test_conflicted_venue_retains_counts_not_split(self):
        other=dict(self.rows[1],matchup="WAS vs. BOS")
        p=pair_games([self.rows[0],other],"2026-11-24")
        w=windows(p,"BOS")
        self.assertEqual(w["season"]["games"],1)
        self.assertEqual(w["season"]["unresolved_venue_games"],1)
        self.assertIsNone(w["home"])
        self.assertIsNone(w["away"])

    def test_recent_windows_use_dates_not_game_ids_or_input_order(self):
        from warehouse_features import schedule_features
        rows=[]
        # A newer cup game can have a lower game ID than older games.
        for day,gid in ((23,90),(24,91),(25,92),(26,93),(27,94),(28,10)):
            for r in self.rows:
                rows.append(dict(r,game_date=f"2026-11-{day}",game_id=f"002000{gid:04d}"))
        pairs=pair_games(rows,"2026-11-29")
        shuffled=sorted(pairs,key=lambda r:r["game_id"])
        for team in ("BOS","WAS"):
            actual=windows(shuffled,team)
            self.assertEqual(actual,windows(pairs,team))
            self.assertEqual(actual["season"]["last_date"],"2026-11-28")
            self.assertEqual(actual["last5"]["game_ids"],["0020000091","0020000092","0020000093","0020000094","0020000010"])
            context=schedule_features(shuffled,team)
            self.assertEqual(actual["last5"]["wins"],context["recent5"]["wins"])
            self.assertEqual(actual["last10"]["wins"],context["recent10"]["wins"])
            self.assertEqual(actual["season"]["last_date"],context["last_game_date"])
