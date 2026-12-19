import sys,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from context_feed import injury_impact,packet_context,status_factor
from warehouse import publish_supplemental,safe_publish_supplemental,digest
from longitudinal import refresh_packets,write
from records import read,encode

W={"star player":{"player_name":"Star Player","mpg":34,"ppg":28,"impact_points":4.0}}
INJURY=[{"game_id":"","team":"BOS","person_id":"espn:x","report_player_name":"Test Player",
         "current_status":"Out","previous_status":"","reason":"knee","return_date":"",
         "report_datetime":"2026-12-19T01:00:00Z","match_method":"espn_team_snapshot"}]
MANIFEST={"injury":{"source":"espn","retrieved_at_utc":"2026-12-19T02:00:00Z","rows":1},
          "context_feed":{"source":"espn+rotowire","retrieved_at_utc":"2026-12-19T02:00:00Z"}}

class StatusFactorTests(unittest.TestCase):
    def test_explicit_table(self):
        self.assertEqual(status_factor("Available"),0.0)
        self.assertEqual(status_factor("Probable"),0.15)
        self.assertEqual(status_factor("Questionable"),0.5)
        self.assertEqual(status_factor("Day-To-Day"),0.5)
        self.assertEqual(status_factor("Out"),1.0)
        self.assertIsNone(status_factor("Whatever"))
    def test_available_and_unknown_not_charged_and_dedupe(self):
        rows=[{"team":"LAL","report_player_name":"Star Player","current_status":"Available"},
              {"team":"LAL","report_player_name":"Star Player","current_status":"Available"},
              {"team":"LAL","report_player_name":"Star Player","current_status":"Out"},
              {"team":"LAL","report_player_name":"Star Player","current_status":"Out"}]
        out=injury_impact(rows,W)["LAL"]
        self.assertEqual(len(out["players"]),1)
        self.assertEqual(out["expected_absence_cost_points"],4.0)
        rows=[{"team":"LAL","report_player_name":"Star Player","current_status":"Whatever"}]
        out=injury_impact(rows,W)["LAL"]
        self.assertEqual(out["expected_absence_cost_points"],0)
        self.assertEqual(out["unknown_status_players"],["Star Player"])

class PacketContextTests(unittest.TestCase):
    GAME={"home_team":"DEN","away_team":"LAL","scheduled_tipoff_utc":"2026-12-20T02:00:00Z"}
    def test_malformed_tipoff_degrades(self):
        ctx={"teams":{},"odds":{},"_events":[{"home_team":"LAL","away_team":"MIN","tipoff_utc":"bad"}]}
        self.assertIsNotNone(packet_context(ctx,dict(self.GAME,scheduled_tipoff_utc="not-a-date")))
        self.assertIsNone(packet_context(ctx,{"home_team":"DEN"}))
    def test_odds_tipoff_mismatch_dropped(self):
        ctx={"teams":{},"odds":{"LAL@DEN":{"tipoff_utc":"2026-12-25T02:00:00Z","spread_home":-3}}}
        out=packet_context(ctx,self.GAME)
        self.assertIsNone(out["market_odds"])
        self.assertEqual(out["market_odds_note"],"odds_tipoff_mismatch_dropped")
        ctx["odds"]["LAL@DEN"]["tipoff_utc"]="2026-12-20T02:00:00Z"
        self.assertIsNotNone(packet_context(ctx,self.GAME)["market_odds"])

class PublishTests(unittest.TestCase):
    def _root(self,p):
        root=Path(p)
        write(root,"warehouse/index.json",{"generated_at_utc":"2026-12-16T15:55:43Z",
              "sources_available":["team_log"],"sources_unavailable":{"injury":"x","context_market_odds":"y"},
              "packets":{}})
        return root
    def test_empty_context_does_not_overwrite_good(self):
        with tempfile.TemporaryDirectory() as p:
            root=self._root(p)
            good={"teams":{"BOS":{}},"odds":{},"generated_at_utc":"2026-12-19T02:00:00Z"}
            rel1=publish_supplemental(root,INJURY,good,MANIFEST,{},"2026-12-19T02:00:00Z")
            rel2=publish_supplemental(root,INJURY,{"teams":{},"odds":{}},MANIFEST,{},"2026-12-19T03:00:00Z")
            rec=read(root/rel2)
            self.assertEqual(rec["context"]["teams"],{"BOS":{}})
            self.assertEqual(rec["context_carried_forward_from"],rel1)
            idx=read(root/"warehouse/index.json")
            self.assertFalse(set(idx["sources_available"])&set(idx["sources_unavailable"]))
            self.assertNotIn("context_market_odds",idx["sources_unavailable"])
    def test_safe_publish_never_raises(self):
        # index.json is a directory -> publish fails inside, safe wrapper absorbs
        with tempfile.TemporaryDirectory() as p:
            root=Path(p);(root/"warehouse/index.json").mkdir(parents=True)
            self.assertIsNone(safe_publish_supplemental(root,INJURY,{"teams":{"BOS":{}}},MANIFEST,{},"2026-12-19T02:00:00Z"))

class RepackTests(unittest.TestCase):
    def _setup(self,root):
        write(root,"config/longitudinal.json",{})
        profile=lambda t:{"team":t,"windows":{"season":None}}
        snap={"created_at_utc":"2026-12-16T15:55:43Z","scope":"test","sources":{},
              "missing_sources":{"injury":"x"},"date_only_log_cutoff_exclusive":"2026-12-16",
              "profiles":{"BOS":profile("BOS"),"NYK":profile("NYK")}}
        snap_path=root/"warehouse/snapshots"/(digest(encode(snap))+".json")
        snap_path.parent.mkdir(parents=True);snap_path.write_bytes(encode(snap))
        write(root,"warehouse/index.json",{"snapshot":"warehouse/snapshots/"+snap_path.name,
              "team_paths":{"BOS":"x","NYK":"y"},"packets":{},
              "sources_available":[],"sources_unavailable":{"injury":"x"}})
        write(root,"schedules/2026-12-20.json",{"games":{"0022600999":{
              "game_id":"0022600999","home_team":"BOS","away_team":"NYK",
              "scheduled_tipoff_utc":"2026-12-20T00:00:00Z","status_code":1,"status_text":"Scheduled"}}})
        return SimpleNamespace(rows={"prediction":{},"review":{},"result":{}})
    def test_repack_on_new_supplemental_and_stale_not_attached(self):
        with tempfile.TemporaryDirectory() as p:
            root=Path(p);led=self._setup(root)
            ctx={"teams":{},"odds":{},"generated_at_utc":"2026-12-19T02:00:00Z"}
            publish_supplemental(root,INJURY,ctx,MANIFEST,{},"2026-12-19T02:00:00Z")
            idx=refresh_packets(root,led,"2026-12-19T03:00:00Z")
            first=idx["packets"]["0022600999"]["path"]
            inj2=[dict(INJURY[0],report_player_name="Other Player")]
            publish_supplemental(root,inj2,ctx,MANIFEST,{},"2026-12-19T04:00:00Z")
            idx=refresh_packets(root,led,"2026-12-19T05:00:00Z")
            self.assertNotEqual(idx["packets"]["0022600999"]["path"],first)
            pkt=read(root/idx["packets"]["0022600999"]["path"])
            names=[e["latest"]["player_name"] for e in pkt["injury_timeline"]["teams"]["BOS"]]
            self.assertIn("Other Player",names)
            # Same supplemental again: no repack churn
            idx2=refresh_packets(root,led,"2026-12-19T06:00:00Z")
            self.assertEqual(idx2["packets"]["0022600999"]["path"],idx["packets"]["0022600999"]["path"])
    def test_stale_supplemental_not_attached_to_new_packet(self):
        with tempfile.TemporaryDirectory() as p:
            root=Path(p);led=self._setup(root)
            ctx={"teams":{},"odds":{},"generated_at_utc":"2026-12-17T02:00:00Z"}
            publish_supplemental(root,INJURY,ctx,MANIFEST,{},"2026-12-17T02:00:00Z")
            idx=refresh_packets(root,led,"2026-12-19T03:00:00Z")
            pkt=read(root/idx["packets"]["0022600999"]["path"])
            self.assertEqual(pkt["injury_timeline"]["teams"],{})
            self.assertEqual(idx.get("supplemental_freshness_status"),"stale_or_unverifiable_not_attached")
if __name__=="__main__":unittest.main()
