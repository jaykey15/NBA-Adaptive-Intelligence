import sys, unittest, tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from quantitative import (
    past_results,
    game_mart,
    elo,
    fit_ridge,
    train_report,
    predict_ridge,
    efficiency,
    efficiency_hca,
    season_elo_baseline,
    build,
)
from evaluation import baselines as eval_baselines
from warehouse import ROOT_URL, pair_games, profile, season_elo, prepare_packet, packet_file
from records import PROJECT, encode, read
from hashlib import sha256
from types import SimpleNamespace
CFG={"elo":{"initial":1500,"k":20,"home_advantage":60,"min_team_games":1},"efficiency":{"margin_sd":13,"home_court_points":2.2,"hca_margin_sd":13.5,"hca_probability_shrinkage":0.9,"min_team_games":5,"max_source_age_hours":36},"training":{"minimum_train_games":60,"minimum_validation_games":20,"minimum_test_games":20,"ridge_lambda":10}}
class QuantTests(unittest.TestCase):
    def record(self):
        return {"game_id":"0020000001","synthetic":False,"actual_tipoff_utc":"2026-11-24T00:00:00Z","final_at_utc":"2026-11-24T03:00:00Z","home_team":"DEN","away_team":"DAL","final_score":{"home":100,"away":90},"overtime_periods":0,"team_stats":{"home":{},"away":{}},"player_actuals":[],"period_scores":[]}
    def log_pair(self,gid,day,home,away,h_pts=108,a_pts=100,neutral=False):
        def side(t,opp,pts,win,is_home):
            ftm=pts-90
            return dict(game_id=gid,game_date=day,team_abbreviation=t,team_id=t,
                        matchup=t+(" @ " if neutral else " vs. " if is_home else " @ ")+opp,
                        wl="W" if win else "L",min=48,pts=pts,fgm=40,fga=82,fg3m=10,fg3a=30,
                        ftm=ftm,fta=max(22,ftm+4),oreb=10,dreb=32,tov=12)
        return [side(home,away,h_pts,h_pts>a_pts,True),side(away,home,a_pts,a_pts>h_pts,False)]
    def test_availability_not_game_date(self):
        r=self.record();l=SimpleNamespace(rows={"result":{r["game_id"]:(r,"2026-11-25T00:00:00Z")}})
        self.assertEqual(past_results(l,"2026-11-24T05:00:00Z"),[])
        self.assertEqual(game_mart(l,"2026-11-25T01:00:00Z")["counts"]["team_games"],2)
        self.assertEqual(past_results(l,"2026-11-25T01:00:00Z",r["game_id"]),[])
    def test_elo_no_invented_history(self):
        self.assertIsNone(elo([], "DEN","DAL",CFG))
        e=elo([(self.record(),"2026-11-25T00:00:00Z")],"DEN","DAL",CFG)
        self.assertGreater(e["home_probability"],.5)
        self.assertIsNone(elo([(self.record(),"2026-11-25T00:00:00Z")],"DEN","BOS",CFG))
    def test_small_sample_block(self):
        self.assertEqual(train_report([],CFG)["status"],"insufficient")
    def test_ridge_intercept(self):
        rs=[{"x":[0,0,0],"margin":10},{"x":[0,0,0],"margin":6}]
        self.assertAlmostEqual(predict_ridge(fit_ridge(rs,"margin",10),[0,0,0]),8)
    def test_packet_point_in_time_and_hca_shadow(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);g={"game_id":"0020000001","home_team":"DEN","away_team":"DAL","scheduled_tipoff_utc":"2026-11-26T03:00:00Z"}
            def prof(o,de):return {"windows":{"season":{"games":10,"off_rating_est":o,"def_rating_est":de,"pace_est":100,"last_date":"2026-11-23"}}}
            data=dict(g,generated_at_utc="2026-11-25T01:00:00Z",sources={"x":{"retrieved_at_utc":"2026-11-25T00:00:00Z"}},home=prof(115,110),away=prof(110,115))
            p=root/"p.json";p.write_bytes(encode(data));ref={"path":"p.json","sha256":sha256(p.read_bytes()).hexdigest()}
            v,status=efficiency(root,ref,g,"2026-11-25T02:00:00Z",CFG)
            self.assertAlmostEqual(v["margin"],5);self.assertAlmostEqual(v["total"],225)
            vh=efficiency_hca(v,g,CFG)
            self.assertAlmostEqual(vh["margin"],7.2);self.assertAlmostEqual(vh["neutral_margin"],5.0)
            self.assertAlmostEqual(vh["total"],225.0)
            vn=efficiency_hca(v,dict(g,neutral_site=True),CFG)
            self.assertAlmostEqual(vn["margin"],5.0);self.assertAlmostEqual(vn["home_court_points"],0.0)
            self.assertEqual(efficiency(root,ref,g,"2026-11-24T02:00:00Z",CFG)[1],"packet_after_cutoff")
            self.assertEqual(efficiency(root,ref,g,"2026-11-26T20:00:00Z",CFG)[1],"source_stale_or_future")
    def test_warehouse_season_elo_same_day_batch_and_neutral_zero_sum(self):
        rows=[]
        rows+=self.log_pair("0022600300","2026-11-20","DEN","DAL",110,102,neutral=False)
        rows+=self.log_pair("0022600010","2026-11-20","BOS","WAS",105,99,neutral=True)
        pairs=pair_games(rows,"2026-11-21")
        e1=season_elo(pairs,CFG["elo"])
        e2=season_elo(list(reversed(pairs)),CFG["elo"])
        self.assertEqual(e1,e2)
        self.assertAlmostEqual(e1["BOS"]["rating"],1510.0)
        self.assertAlmostEqual(e1["WAS"]["rating"],1490.0)
        self.assertLess(e1["DEN"]["rating"],1510.0)
        self.assertGreater(e1["DEN"]["rating"],1500.0)
        self.assertAlmostEqual(sum(x["rating"] for x in e1.values())/4.0,1500.0)
    def test_season_elo_baseline_evaluation_sync_and_360m_prospective_archive(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            prod_cfg=read(PROJECT/"config/quantitative.json")
            self.assertEqual(prod_cfg["elo"]["min_team_games"],5)
            self.assertEqual(prod_cfg["prospective"]["window_minutes"],360)
            (root/"config").mkdir(parents=True);(root/"schedules").mkdir()
            (root/"config/quantitative.json").write_bytes(encode(prod_cfg))
            rows=[]
            for idx,day in enumerate(("2026-11-18","2026-11-19","2026-11-20","2026-11-21","2026-11-22"),start=1):
                rows+=self.log_pair(f"002000000{idx}",day,"DEN","DAL",112,102)
                rows+=self.log_pair(f"002000001{idx}",day,"BOS","WAS",109,101)
            cutoff_day="2026-11-24"
            pairs=pair_games(rows,cutoff_day)
            profiles={t:profile({"team_log":rows},pairs,t,cutoff_day) for t in ("DEN","DAL","BOS","WAS")}
            manifest={"team_log":{"retrieved_at_utc":"2026-11-24T11:55:00Z"}}
            snap={"version":"1.3.0","created_at_utc":"2026-11-24T12:00:00Z","date_only_log_cutoff_exclusive":cutoff_day,"sources":manifest,"profiles":profiles}
            snap_raw=encode(snap);snap_sha=sha256(snap_raw).hexdigest()
            snap_file=root/"warehouse/snapshots"/(snap_sha+".json")
            snap_file.parent.mkdir(parents=True);snap_file.write_bytes(snap_raw)
            # Tipoff is 5 hours after `at` (02:00Z -> 07:00Z), inside the 360m morning batch window!
            g={"game_id":"0022600999","home_team":"DEN","away_team":"DAL","scheduled_tipoff_utc":"2026-11-25T07:00:00Z","status_code":1,"status_text":"Scheduled"}
            pkt=prepare_packet(g,profiles,manifest,"2026-11-24T12:00:00Z",{},cutoff_day=cutoff_day)
            pkt["warehouse_snapshot_sha256"]=snap_sha
            pref=packet_file(root,pkt)
            (root/"warehouse/index.json").write_bytes(encode({"generated_at_utc":"2026-11-24T12:00:00Z","paired_games":10,"snapshot":snap_file.relative_to(root).as_posix(),"packets":{g["game_id"]:pref}}))
            dup=dict(self.record(),game_id="0020000005",home_team="DEN",away_team="DAL",actual_tipoff_utc="2026-11-22T02:00:00Z",final_at_utc="2026-11-22T04:30:00Z")
            post=dict(self.record(),game_id="0020000090",home_team="DEN",away_team="BOS",actual_tipoff_utc="2026-11-24T18:00:00Z",final_at_utc="2026-11-24T20:30:00Z",final_score={"home":114,"away":106})
            ledger=SimpleNamespace(root=root,synthetic=False,rows={"result":{"0020000005":(dup,"2026-11-22T05:00:00Z"),"0020000090":(post,"2026-11-24T20:35:00Z")},"prediction":{},"review":{}})
            at="2026-11-25T02:00:00Z"
            past=past_results(ledger,at,g["game_id"])
            self.assertIsNone(elo(past,"DEN","DAL",prod_cfg))
            el,status=season_elo_baseline(root,pref,g,past,at,prod_cfg)
            self.assertEqual(status,"available_season_elo")
            self.assertEqual(el["home_games"],6)
            self.assertEqual(el["away_games"],5)
            self.assertEqual(el["post_cutoff_result_ids"],["0020000090"])
            books={"2026-11-25":{"source_url":"https://www.nba.com/schedule","retrieved_at_utc":"2026-11-25T01:50:00Z","games":{g["game_id"]:g}}}
            rep=build(root,ledger,books,at,archive=True)
            self.assertEqual(rep["upcoming_previews"][g["game_id"]]["elo_status"],"available_season_elo")
            self.assertIsNotNone(rep["upcoming_previews"][g["game_id"]]["models"]["efficiency_hca"])
            archived=list((root/"warehouse/quant_forecasts"/g["game_id"]).glob("*.json"))
            self.assertEqual(len(archived),1)
            self.assertIn("efficiency_hca",read(archived[0])["models"])
            # Verify evaluation.baselines uses the exact same full-season Elo + packet efficiency fallback
            pred_doc={
                "game_id":g["game_id"],"synthetic":False,"home_team":"DEN","away_team":"DAL",
                "scheduled_tipoff_utc":g["scheduled_tipoff_utc"],"data_cutoff_utc":at,
                "source_references":[{"source_id":"PACKET","url":ROOT_URL+pref["path"]}],
                "team_form":{"home":{"season":None},"away":{"season":None}},
                "research":{},
            }
            eb=eval_baselines(ledger,pred_doc)
            self.assertAlmostEqual(eb["elo"],el["home_probability"])
            self.assertAlmostEqual(eb["efficiency"],rep["upcoming_previews"][g["game_id"]]["models"]["efficiency"]["home_probability"])
    def test_limited_shot_coverage_does_not_block_efficiency_or_season_elo(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            prod_cfg=read(PROJECT/"config/quantitative.json")
            rows=[]
            for idx,day in enumerate(("2026-11-18","2026-11-19","2026-11-20","2026-11-21","2026-11-22"),start=1):
                rows+=self.log_pair(f"002000000{idx}",day,"MEM","MIL",115,103)
            pairs=pair_games(rows,"2026-11-24")
            profiles={t:profile({"team_log":rows},pairs,t,"2026-11-24") for t in ("MEM","MIL")}
            g={"game_id":"0022600341","home_team":"MEM","away_team":"MIL","scheduled_tipoff_utc":"2026-11-25T03:00:00Z"}
            pkt=prepare_packet(g,profiles,{"team_log":{"retrieved_at_utc":"2026-11-24T11:55:00Z"}},"2026-11-24T12:00:00Z",{},cutoff_day="2026-11-24")
            pkt["dual_source_quality"]={"team_issues":{"MIL":["offense shot coverage","defense shot coverage"]},"blockers":[]}
            pref=packet_file(root,pkt)
            eff,eff_status=efficiency(root,pref,g,"2026-11-25T02:00:00Z",prod_cfg)
            self.assertEqual(eff_status,"available_unvalidated")
            self.assertIsNotNone(eff)
            el,el_status=season_elo_baseline(root,pref,g,[],"2026-11-25T02:00:00Z",prod_cfg)
            self.assertEqual(el_status,"available_season_elo")
            self.assertEqual(el["home_games"],5)
            pkt_bad=dict(pkt,dual_source_quality={"team_issues":{"MIL":["missing lineup information"]},"blockers":[]})
            pref_bad=packet_file(root,pkt_bad)
            self.assertEqual(efficiency(root,pref_bad,g,"2026-11-25T02:00:00Z",prod_cfg)[1],"dual_source_quality_blocked")
            self.assertEqual(season_elo_baseline(root,pref_bad,g,[],"2026-11-25T02:00:00Z",prod_cfg)[1],"dual_source_quality_blocked")
if __name__=="__main__":unittest.main()
