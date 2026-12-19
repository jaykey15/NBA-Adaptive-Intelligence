import sys,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from warehouse import publish_supplemental,digest
from longitudinal import refresh_packets,write
from records import read,encode

INJURY=[{"game_id":"","team":"BOS","person_id":"espn:test-player","report_player_name":"Test Player",
         "current_status":"Out","previous_status":"","reason":"knee","return_date":"",
         "report_datetime":"2026-12-19T01:00:00Z","match_method":"espn_team_snapshot"}]
MANIFEST={"injury":{"source":"espn","retrieved_at_utc":"2026-12-19T02:00:00Z","rows":1},
          "context_feed":{"source":"espn+rotowire","retrieved_at_utc":"2026-12-19T02:00:00Z"}}

class SupplementalTests(unittest.TestCase):
    def test_publish_updates_index_without_packet(self):
        with tempfile.TemporaryDirectory() as p:
            root=Path(p)
            write(root,"warehouse/index.json",{"generated_at_utc":"2026-12-16T15:55:43Z",
                  "sources_available":["team_log"],"sources_unavailable":{"injury":"not_available_from_dual_source"},
                  "packets":{}})
            rel=publish_supplemental(root,INJURY,{"teams":{}},MANIFEST,{}, "2026-12-19T02:00:00Z")
            self.assertTrue(rel.startswith("warehouse/supplemental/"))
            record=read(root/rel)
            self.assertEqual(len(record["injury_rows"]),1)
            idx=read(root/"warehouse/index.json")
            self.assertEqual(idx["supplemental_snapshot"],rel)
            self.assertIn("injury",idx["sources_available"])
            self.assertNotIn("injury",idx["sources_unavailable"])
            # Core snapshot timestamp is preserved, not faked fresh.
            self.assertEqual(idx["generated_at_utc"],"2026-12-16T15:55:43Z")
    def test_publish_noop_when_empty(self):
        with tempfile.TemporaryDirectory() as p:
            self.assertIsNone(publish_supplemental(Path(p),[],None,{},{"injury":"x"},"2026-12-19T02:00:00Z"))
    def test_refresh_packet_carries_injury(self):
        with tempfile.TemporaryDirectory() as p:
            root=Path(p)
            write(root,"config/longitudinal.json",{})
            profile=lambda t:{"team":t,"windows":{"season":None}}
            snap={"created_at_utc":"2026-12-16T15:55:43Z","scope":"test","sources":{},
                  "missing_sources":{"injury":"not_available_from_dual_source"},
                  "date_only_log_cutoff_exclusive":"2026-12-16",
                  "profiles":{"BOS":profile("BOS"),"NYK":profile("NYK")}}
            snap_path=root/"warehouse/snapshots"/(digest(encode(snap))+".json")
            snap_path.parent.mkdir(parents=True);snap_path.write_bytes(encode(snap))
            write(root,"warehouse/index.json",{"snapshot":"warehouse/snapshots/"+snap_path.name,
                  "team_paths":{"BOS":"x","NYK":"y"},"packets":{},
                  "sources_available":[],"sources_unavailable":{"injury":"not_available_from_dual_source"}})
            publish_supplemental(root,INJURY,{"teams":{},"odds":{},"generated_at_utc":"2026-12-19T02:00:00Z"},
                                 MANIFEST,{},"2026-12-19T02:00:00Z")
            write(root,"schedules/2026-12-20.json",{"games":{"0022600999":{
                  "game_id":"0022600999","home_team":"BOS","away_team":"NYK",
                  "scheduled_tipoff_utc":"2026-12-20T00:00:00Z","status_code":1,"status_text":"Scheduled"}}})
            led=SimpleNamespace(rows={"prediction":{},"review":{},"result":{}})
            idx=refresh_packets(root,led,"2026-12-19T03:00:00Z")
            pkt=read(root/idx["packets"]["0022600999"]["path"])
            self.assertIn("BOS",pkt["injury_timeline"]["teams"])
            self.assertNotIn("injury",pkt["missing_sources"])
            self.assertIn("context",pkt)
if __name__=="__main__":unittest.main()
