import sys,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from game_window_dispatch import select
from learning_feedback import build_learning,for_teams

AT="2026-11-27T23:00:00Z"
def game(gid,tip):
    return {"game_id":gid,"home_team":"NYK","away_team":"MIA","scheduled_tipoff_utc":tip,"status_code":1,"status_text":"Scheduled"}
def book(*gs):
    return {"source_url":"official","retrieved_at_utc":"2026-11-27T22:50:00Z","games":{g["game_id"]:g for g in gs}}
def ledger(pred=None,res=None,rev=None,knowledge=None):
    return SimpleNamespace(rows={"prediction":pred or {},"result":res or {},"review":rev or {},"knowledge":knowledge or {}})
def pred(gid,pid,cut="2026-11-27T22:30:00Z"):
    return {"game_id":gid,"prediction_id":pid,"home_team":"NYK","away_team":"MIA","scheduled_tipoff_utc":"2026-11-27T23:20:00Z","data_cutoff_utc":cut,"home_win_probability":0.7,"projected_margin":4,"projected_total":220,"projected_home_score":112,"projected_away_score":108,"score_intervals":{"home":None,"away":None},"player_projections":[],"research":{"variant":"production"}}
class CoverageTests(unittest.TestCase):
    def test_all_due_and_dedupe(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);b=book(game("A","2026-11-27T23:20:00Z"),game("B","2026-11-28T00:00:00Z"),game("C","2026-11-28T00:10:00Z"))
            a=select(root,ledger(),[b],AT,{"dispatched":{}},{})
            self.assertEqual([(x["game_id"],x["phase"]) for x in a["batch"]],[("A","pregame"),("B","pregame")])
            self.assertEqual(select(root,ledger(),[b],AT,a,{})["batch"],[])
    def test_pretip_and_pending(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);b=book(game("A","2026-11-27T23:20:00Z"))
            led=ledger({"p":(pred("A","p"),"2026-11-27T22:40:00Z")})
            self.assertEqual(select(root,led,[b],AT,{"dispatched":{}},{})["batch"][0]["phase"],"pretip")
            self.assertEqual(select(root,led,[b],AT,{"dispatched":{}},{"q":{"kind":"prediction","game_id":"A","state":"pending","id":"x"}})["batch"],[])
    def test_no_stale_or_late(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);b=book(game("A","2026-11-27T23:00:00Z"));c=book(game("B","2026-11-27T23:20:00Z"));c["coverage_stale"]=True
            self.assertEqual(select(root,ledger(),[b,c],AT,{"dispatched":{}},{})["batch"],[])
    def test_learning_keeps_correct_and_wrong_versions(self):
        p=pred("G","p");q=pred("G","q");q["home_win_probability"]=0.3
        r={"game_id":"G","home_team":"NYK","away_team":"MIA","actual_tipoff_utc":"2026-11-27T23:20:00Z","final_score":{"home":112,"away":108},"player_actuals":[]}
        d={"assessment":{"winner":{"verdict":"supported","finding":"direction"}},"hypothesis_checks":{},"errors":[]}
        led=ledger({"p":(p,"2026-11-27T22:40:00Z"),"q":(q,"2026-11-27T22:41:00Z")},{"G":(r,"2026-11-28T02:00:00Z")},{"p":(d,"2026-11-28T03:00:00Z"),"q":(d,"2026-11-28T03:00:00Z")})
        out=build_learning(led,"2026-11-28T04:00:00Z")
        self.assertEqual((out["reviewed_versions"],out["unique_finished_games"],out["reviewed_winner_correct"],out["reviewed_winner_incorrect"]),(2,1,1,1))
        c=for_teams(out,["NYK"]);self.assertEqual(len(c),1);self.assertEqual(len(c[0]["other_reviewed_versions"]),1)
    def test_postgame_does_not_require_current_schedule(self):
        with tempfile.TemporaryDirectory() as td:
            p=pred("G","p");r={"game_id":"G","home_team":"NYK","away_team":"MIA","actual_tipoff_utc":"2026-11-27T23:20:00Z"}
            led=ledger({"p":(p,"2026-11-27T22:40:00Z")},{"G":(r,"2026-11-28T02:00:00Z")})
            a=select(Path(td),led,[],"2026-11-28T03:00:00Z",{"dispatched":{}},{})
            self.assertEqual(a["batch"][0]["review_prediction_ids"],["p"])
