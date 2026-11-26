import sys,unittest,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from historical_training import game,audit,bdl_fetch,feature_rows,reconcile,approved,boxscore_parse,ege_team_map,ege_resolve
from records import read,PROJECT
CFG=read(PROJECT/"config/historical_training.json")
class HistoryTests(unittest.TestCase):
    def g(self,id,d,h="DEN",a="DAL",hp=110,ap=100):return game(id,2021,d,h,a,hp,ap)
    def test_exact_ege_identity(self):
        ids,n=ege_team_map([{"team_id":"source-1","abbreviation":None,"bbref_slug":"BRK","nba_stats_team_id":"1610612751"},{"team_id":"source-2","abbreviation":"DEN","nba_stats_team_id":"1610612742"}])
        self.assertEqual(ids,{"source-1":"BKN"});self.assertEqual(n,1)
        self.assertEqual(ege_resolve("t_nba_1610612743",ids),"DEN")
        with self.assertRaises(ValueError):ege_resolve("unknown",ids)
    def test_duplicate_and_incomplete(self):
        g=self.g("x","2021-10-21")
        v=audit([g,g],2021,CFG)
        self.assertFalse(v["complete"]);self.assertIn("duplicate_id_or_fixture",v["errors"])
        self.assertFalse(audit([g],2021,CFG)["complete"])
    def test_same_day_no_leak(self):
        rows=[self.g(str(i),"2021-10-"+str(10+i)) for i in range(6)]
        other=self.g("other","2021-10-15","DEN","LAL",200,90)
        a=feature_rows(rows,CFG);b=feature_rows(rows+[other],CFG)
        self.assertEqual(a[-1]["x"],next(x["x"] for x in b if x["game_id"]=="5"))
    def test_score_reconcile(self):
        a=self.g("a","2021-10-21");b=self.g("b","2021-10-21",hp=111)
        self.assertEqual(reconcile([a],[b])["score_conflicts"],1)
    def test_no_approval(self):
        self.assertFalse(approved(CFG["sources"]["bdl"],"2026-11-25T00:00:00Z","historical_final_score_facts_private_model_training"))
    def test_bdl_cursor_and_cup(self):
        s=CFG["sources"]["bdl"]
        base={"id":1,"date":"2023-11-20","season":2023,"status":"Final","status_state":"final","postseason":False,"home_team":{"abbreviation":"DEN"},"visitor_team":{"abbreviation":"DAL"},"home_team_score":110,"visitor_team_score":100}
        def fetch(url,cap,headers):
            self.assertEqual(headers["Authorization"],"test")
            return json.dumps({"data":[base,dict(base,id=2,ist_stage="Championship")],"meta":{}}).encode()
        games,m=bdl_fetch(2023,s,"test",fetch,lambda _:None)
        self.assertEqual(len(games),1);self.assertEqual(m["pages"],2)
    def test_boxscore_pair_and_math(self):
        fields=CFG["sources"]["boxscorelab"]["fields"]
        h=["2022-23","DEN","2022-10-20","DAL","true","100","90","35","80","10","30","20","24","10","30","12"]
        a=["2022-23","DAL","2022-10-20","DEN","false","90","100","30","80","10","30","20","24","10","30","12"]
        raw=(",".join(fields)+"\n"+",".join(h)+"\n"+",".join(a)+"\n").encode()
        g,s=boxscore_parse(raw,2022,CFG);self.assertEqual(len(g),1)
        self.assertEqual(g[0]["home_score"],100)
        with self.assertRaises(ValueError):boxscore_parse((",".join(fields)+"\n"+",".join(h)+"\n").encode(),2022,CFG)
if __name__=="__main__":unittest.main()
