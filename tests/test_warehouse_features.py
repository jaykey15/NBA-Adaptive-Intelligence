import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from warehouse_features import schedule_features,pair_evidence,shot_zones,tactics_coverage
from free_game_feed import normalize
class FeatureTests(unittest.TestCase):
    def test_streak_rest_and_cutoff(self):
        rows=[dict(team="BOS",game_id=str(i),day=f"2026-11-{d:02}",home=home,win=win,stats={"pts":100 if win else 90},opponent_stats={"pts":95}) for i,(d,home,win) in enumerate([(20,True,True),(21,False,True),(23,False,False),(24,True,False)])]
        x=schedule_features(rows,"BOS","2026-11-24")
        self.assertEqual(x["current_streak"],-1);self.assertTrue(x["b2b_date_proxy"])
        self.assertEqual(x["rest_splits"]["b2b_HA"]["games"],1)
        self.assertEqual(x["venue_splits"]["home"]["games"],1)
    def test_pair_four_cells(self):
        rows=[{"team_id":1,"group_quantity":5,"group_id":ids,"poss":100,"net_rating":net} for ids,net in [("1-2-3-4-5",12),("1-3-4-5-6",4),("2-3-4-5-6",3),("3-4-5-6-7",1)]]
        p=next(x for x in pair_evidence(rows,1)["pairs"] if x["player_ids"]==["1","2"])
        self.assertEqual(p["raw_interaction_contrast"],6)
        self.assertIsNone(next(x for x in pair_evidence(rows[:1],1)["pairs"] if x["player_ids"]==["1","2"])["raw_interaction_contrast"])
    def test_shots_and_tactics(self):
        r=[dict(game_id="1",game_event_id=i,team_id=t,shot_zone_basic="Restricted Area",shot_made_flag=m) for i,t,m in [(1,1,1),(2,1,0),(3,2,1)]]
        x=shot_zones(r,1,["0000000001"],{"0000000001":"2"})
        self.assertEqual(x["data"]["offense"]["zones"]["Restricted Area"]["fg_pct"],.5)
        self.assertEqual(x["data"]["defense"]["attempts"],1)
        self.assertEqual(tactics_coverage({})["transition"]["defensive"],"not_published_for_defense")
    def test_real_shot_schema(self):
        r=[dict(game_id="1",period=1,clock="PT5M0S",person_id=1,team_id=1,shot_result="Made",shot_value=3,shot_distance=22,x_legacy=225,y_legacy=20),
           dict(game_id="1",period=1,clock="PT4M0S",person_id=2,team_id=1,shot_result="Missed",shot_value=2,shot_distance=2,x_legacy=0,y_legacy=20)]
        x=shot_zones(r,1,["0000000001"],expected={"offense":2})
        self.assertEqual(x["data"]["offense"]["coverage_ratio"],1)
        self.assertEqual(x["data"]["offense"]["zones"]["corner_three_proxy"]["fgm"],1)
        self.assertEqual(x["data"]["offense"]["zones"]["two_0_to_lt4ft"]["fgm"],0)
    def test_free_feed_final_and_future(self):
        g=dict(id=1,date="2026-11-23",status="Final",home_team={"abbreviation":"BOS"},visitor_team={"abbreviation":"WAS"},home_team_score=105,visitor_team_score=99)
        self.assertEqual(len(normalize([g],"2026-11-24")),2)
        self.assertEqual(normalize([g],"2026-11-23"),[])
        self.assertEqual(normalize([dict(g,status="In Progress")],"2026-11-24"),[])
