import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from dual_source_adapter import exact_lineup,aggregate_lineup,CORE,stable_rotation_group,clock_lineup_mapping
class AdapterTests(unittest.TestCase):
    def test_exact_only(self):
        self.assertEqual(exact_lineup("A|B|C|D|E",set("12345"),dict(zip("12345","ABCDE"))),tuple("12345"))
        with self.assertRaises(ValueError):exact_lineup("A|B|C|D|X",set("12345"),dict(zip("12345","ABCDE")))
    def test_separate_denominators(self):
        r=aggregate_lineup({("1",tuple("12345")):[dict(game_id="0022600001",poss_team=10,poss_opp=8,pts_team=12,pts_opp=8,secs_played=300)]})[0]
        self.assertEqual(r["off_rating"],120);self.assertEqual(r["def_rating"],100);self.assertEqual(r["net_rating"],20)
    def test_seven_keys(self):self.assertEqual(len(CORE),7)

    def test_clock_groups_do_not_guess_individual_names(self):
        r=[dict(team_id="1",player_id=str(i),in_time=0,out_time=48) for i in range(1,6)]
        self.assertEqual(stable_rotation_group(r,"1",1,40),tuple("12345"))
        with self.assertRaises(ValueError):stable_rotation_group(r,"1",10,10)
        r[0]["out_time"]=20
        with self.assertRaises(ValueError):stable_rotation_group(r,"1",1,40)
    def test_group_identity_conflict(self):
        r=[dict(team_id=t,player_id=str(i),in_time=0,out_time=48) for t,ids in (("1",range(1,6)),("2",range(6,11))) for i in ids]
        st=dict(team="BOS",opp="NYK",lineup_team="a|b|c|d|e",lineup_opp="f|g|h|i|j",secs_game_start=0,secs_game_end=48)
        lookup={"BOS":"1","NYK":"2"};rosters={"1":set("12345"),"2":set(map(str,range(6,11)))}
        m=clock_lineup_mapping([st],r,lookup,rosters,{})
        self.assertEqual(m[("1",tuple("abcde"))],tuple("12345"))
        with self.assertRaises(ValueError):clock_lineup_mapping([st,dict(st,lineup_team="a|b|c|d|x")],r,lookup,rosters,{})

    def test_embedded_roster_ids(self):
        self.assertEqual(exact_lineup("1 Alpha|2 Beta|3 Gamma|4 Delta|5 Epsilon",set("12345"),{}),tuple("12345"))
        with self.assertRaises(ValueError):exact_lineup("1 Alpha|2 Beta|3 Gamma|4 Delta|9 Epsilon",set("12345"),{})
