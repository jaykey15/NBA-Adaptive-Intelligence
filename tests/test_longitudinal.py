import sys,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from longitudinal import catalog,source_attempt,refresh_packets,write
from records import read
class LongitudinalTests(unittest.TestCase):
    def test_empty_catalog(self):
        with tempfile.TemporaryDirectory() as p:
            root=Path(p);write(root,"config/longitudinal.json",{})
            led=SimpleNamespace(rows={"prediction":{},"review":{},"result":{}})
            report=catalog(root,led,{},"2026-11-25T03:00:00Z")
            self.assertEqual(report["metrics"]["verified_results"],0)
            self.assertEqual(report["snapshot"]["freshness_status"],"unavailable")
    def test_observed_final_not_verified(self):
        from livegame import batch
        with tempfile.TemporaryDirectory() as p:
            root=Path(p);write(root,"config/longitudinal.json",{})
            o={"game_id":"g","observation_id":"o","retrieved_at_utc":"2026-11-25T02:00:00Z","period":4,"game_status":3,"data_quality":[],"sides":{"home":{"score":100},"away":{"score":90}}}
            batch(root/"live/observations",[o],o["retrieved_at_utc"])
            led=SimpleNamespace(rows={"prediction":{},"review":{},"result":{}})
            report=catalog(root,led,{},"2026-11-25T03:00:00Z")
            self.assertEqual(report["games"]["g"]["status"],"unverified_final_observed")
            self.assertEqual(report["metrics"]["verified_results"],0)
            self.assertEqual(report["metrics"]["unverified_final_observations"],1)
    def test_permission_attempt_not_fresh(self):
        with tempfile.TemporaryDirectory() as p:
            root=Path(p);write(root,"config/longitudinal.json",{})
            reg={"sources":{"x":{"status":"permission_pending"}},"assets":{"a":{"source":"x"}}}
            source_attempt(root,reg,{},{"a":"permission_pending"},"2026-11-25T03:00:00Z","retained")
            d=read(root/"reports/warehouse/source_attempt.json")
            self.assertIsNone(d["sources"]["a"]["retrieved_at_utc"])
            self.assertEqual(d["sources"]["a"]["outcome"],"permission_pending")

    def test_stale_snapshot_excluded_only_for_imminent_fresh_fixture(self):
        from warehouse import digest,profile,packet_file,prepare_packet,save_once
        from records import encode
        from research_brief import make_brief,freshness,validate,MODULES
        from datetime import timedelta
        from providers import instant
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);at="2026-11-28T01:30:00Z"
            write(root,"config/longitudinal.json",{})
            write(root,"config/warehouse.json",{"max_packet_age_hours":36,"assets":{"team_log":{}}})
            profiles={t:profile({},[],t,"2026-11-25") for t in ("NYK","MIA")}
            profiles["NYK"]["official_season_advanced"]={"net_rating":123.0}
            manifest={"team_log":{"retrieved_at_utc":"2026-11-25T02:00:00Z"}}
            snap={"sources":manifest,"profiles":profiles,"missing_sources":{},"date_only_log_cutoff_exclusive":"2026-11-25","created_at_utc":"2026-11-25T02:01:00Z","scope":"bounded"}
            sha=digest(encode(snap));path="warehouse/snapshots/"+sha+".json";save_once(root/path,snap)
            g={"game_id":"G","home_team":"NYK","away_team":"MIA","scheduled_tipoff_utc":"2026-11-28T02:30:00Z","status_code":1,"status_text":"Scheduled"}
            old=packet_file(root,prepare_packet(g,profiles,manifest,"2026-11-25T02:02:00Z",{}))
            write(root,"warehouse/index.json",{"snapshot":path,"team_paths":{"NYK":"preserved"},"packets":{"G":old}})
            b={"source_url":"https://www.nba.com/schedule","retrieved_at_utc":"2026-11-28T01:29:00Z","games":{"G":g}}
            write(root,"schedules/2026-11-28.json",b)
            led=SimpleNamespace(rows={"prediction":{},"review":{},"result":{},"knowledge":{}})
            result=refresh_packets(root,led,at);item=result["packets"]["G"];pkt=read(root/item["path"])
            self.assertEqual(result["snapshot"],path)
            self.assertEqual(read(root/old["path"])["home"]["official_season_advanced"]["net_rating"],123.0)
            self.assertEqual(pkt["coverage_status"],"degraded_no_approved_external_data")
            self.assertEqual(pkt["sources"],{})
            self.assertTrue(pkt.get("degraded_web_fallback"))
            self.assertEqual(pkt["degraded_web_fallback"]["oldest_excluded_source_utc"],"2026-11-25T02:00:00Z")
            brief=make_brief(pkt,item["sha256"])
            self.assertNotIn("/home/official_season_advanced/net_rating",brief["required_anchors"]["strength"])
            self.assertEqual(freshness(pkt,at)["status"],"within_age_limit")
            self.assertEqual(refresh_packets(root,led,"2026-11-28T01:31:00Z")["packets"]["G"],item)
            d={"game_id":"G","home_team":"NYK","away_team":"MIA","data_cutoff_utc":at,"data_utilization":{"packet_sha256":item["sha256"],"modules":[{"module":m,"status":"used" if v else "unavailable","values":v} for m,v in brief["required_anchors"].items()],"source_freshness":"within_age_limit","current_injury_check":{"status":"unavailable","source_ids":[]}},"source_references":[],"media_intelligence":{}}
            with self.assertRaisesRegex(ValueError,"current official injury"):validate(d,pkt,brief)
            def ref(id,covers):
                return {"source_id":id,"grade":"official","applies_to":"G","retrieved_at_utc":at,"covers":covers}
            d["source_references"]=[ref("injury",["injury_status"]),ref("game",["game_identity"]),ref("home",["team_strength_home"])]
            d["data_utilization"]["current_injury_check"]={"status":"verified","source_ids":["injury"]}
            d.update(injury_status=[],home_win_probability=0.55,projected_home_score=110,projected_away_score=108,research={"sections":{"team_strength":"degraded_web_fallback"}})
            with self.assertRaisesRegex(ValueError,"away team strength"):validate(d,pkt,brief)
            d["source_references"].append(ref("away",["team_strength_away"]))
            validate(d,pkt,brief)
