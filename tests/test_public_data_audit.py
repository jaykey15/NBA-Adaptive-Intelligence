import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from public_data_audit import normalize_team,derived_team_rows,normalize_shot,check_rotations,fixed_reference
from records import PROJECT,read
from warehouse_features import shot_zones

class DualSourceProbeTests(unittest.TestCase):
    def test_fixed_reference(self):
        r=fixed_reference(PROJECT,read(PROJECT/"config/public_data_audit_20261128.json"))
        self.assertEqual(r["fixed_games"],60)
        self.assertEqual(r["extra_overtime"],10)
        self.assertEqual(r["new_candidate_games_compared"],0)
    def test_billmill_team_mapping_and_cutoff(self):
        labels={"1":"NYK","2":"BOS"}
        a=dict(game_id="0022600001",team_id="1",opp_team_id="2",game_date="2026-11-26",home=True,win=True,min=48,pts=110,fgm=40,fga=90,fg3m=10,fg3a=30,ftm=20,fta=25,oreb=10,dreb=30,tov=12)
        b=dict(a,team_id="2",opp_team_id="1",home=False,win=False,pts=100,fgm=35)
        out=derived_team_rows([a,b],labels,"2026-11-27")
        self.assertAlmostEqual(out["NYK"]["efg_pct"],45/90)
        self.assertEqual(out["NYK"]["games"],1)
        self.assertEqual(derived_team_rows([a,b],labels,"2026-11-26"),{})
        self.assertRaises(ValueError,normalize_team,dict(a,home=None),labels)
        self.assertRaises(ValueError,derived_team_rows,[a,a,b],labels,"2026-11-27")
    def test_shot_mapping_and_denominator(self):
        g="0022600001"
        s=dict(game_id=g,team_id="1",action_id=7,is_field_goal=True,shot_result="Made",shot_value=3,shot_distance=23,x=225,y=25)
        t=normalize_shot(s)
        self.assertEqual(t["x_legacy"],225)
        q=shot_zones([t],"1",[g],{g:"2"},{"offense":1})
        self.assertEqual(q["data"]["offense"]["attempts"],1)
        self.assertEqual(q["data"]["offense"]["coverage_ratio"],1)
        self.assertEqual(q["data"]["offense"]["zones"]["corner_three_proxy"]["fgm"],1)
        self.assertRaises(ValueError,normalize_shot,dict(s,is_field_goal=False))
    def test_rotation_quarantines_missing_player(self):
        rows=[dict(game_id="0022600001",team_id=str(t),player_id=str(t*10+p),in_time=0,out_time=2880,matches_box_score=True) for t in (1,2) for p in range(5)]
        good,bad=check_rotations(rows)
        self.assertEqual(good["0022600001"]["game_seconds"],2880)
        self.assertFalse(bad)
        good,bad=check_rotations(rows[:-1])
        self.assertFalse(good)
        self.assertIn("0022600001",bad)

    def test_public_audit_does_not_grant_recurring_access(self):
        from source_sample import public_audit_asset, approved_asset
        from copy import deepcopy
        cfg=read(PROJECT/"config/public_data_audit_20261128.json")
        a=public_audit_asset(cfg,"billmill_team_game_logs")
        with self.assertRaises(ValueError):approved_asset(cfg,a,"2026-11-28T02:00:00Z")
        with self.assertRaises(ValueError):public_audit_asset(cfg,"unlisted")
        altered=deepcopy(cfg);altered["limits"]["scheduled_runs"]=1
        with self.assertRaises(ValueError):public_audit_asset(altered,a["id"])
        altered=deepcopy(cfg);altered["assets"][0]["url"]="https://example.org/data.parquet"
        with self.assertRaises(ValueError):public_audit_asset(altered,a["id"])
