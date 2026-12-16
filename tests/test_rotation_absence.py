import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from hashlib import sha256
from records import encode
from rotation_absence import KEY, derive, evaluate, frozen, minutes, redistribute


class RotationTests(unittest.TestCase):
    def test_cap_and_replacement(self):
        base = dict(zip("abcdefg",(48,48,45,41,36,18,4)))
        for v in redistribute(base,"a").values():
            self.assertNotIn("a",v)
            self.assertAlmostEqual(sum(v.values()),240)
            self.assertTrue(all(base[k]-1e-7<=m<=48 for k,m in v.items()))

    def test_overtime_and_missing_log(self):
        rows = [dict(player_id=str(i),pts=20,min=53,game_date="2026-11-01") for i in range(5)]
        game = dict(minutes=53,stats={"pts":100},day="2026-11-01")
        self.assertEqual(set(minutes(rows,game).values()),{48})
        with self.assertRaises(ValueError):
            minutes(rows[:-1],game)

    def test_exactly_one_missing(self):
        base = dict(zip("abcdefg",(42,40,38,36,34,30,20)))
        entry = {"if_out":{p:redistribute(base,p) for p in "abc"}}
        self.assertIsNone(evaluate(entry,base))
        self.assertIsNone(evaluate(entry,{"a":48}))
        self.assertEqual(evaluate(entry,entry["if_out"]["a"]["headroom"])["headroom"],0)

    def test_replay(self):
        pairs,logs = [],[]
        for i in range(6):
            day = f"2026-11-0{i+1}"
            for team in ("A","B"):
                pairs.append(dict(day=day,game_id=str(i),team=team,minutes=48,stats={"pts":105}))
                for j,m in enumerate((42,40,38,36,34,30,20)):
                    player = 9 if i==5 and j==0 else j
                    logs.append(dict(team_abbreviation=team,player_id=team+str(player),game_date=day,
                                     game_id=str(i),min=m,pts=15))
        with tempfile.TemporaryDirectory() as td:
            def run():
                return derive(Path(td),None,pairs,logs,"2026-11-07")
            self.assertEqual(run()["replay"]["team_games"],2)
            self.assertEqual(run()["prospective"]["team_games"],0)
            for g in pairs[-2:]:
                g["day"]="2026-11-05"
            for r in logs[-14:]:
                r["game_date"]="2026-11-05"
            self.assertEqual(run()["replay"]["team_games"],0)

    def test_remote_receipt_precedes_tip(self):
        at = "2026-11-01T12:00:00Z"
        tip = "2026-11-01T13:00:00Z"
        q = dict(game_id="1",home_team="A",away_team="B",created_at_utc=at,data_cutoff_utc=at,
                 packet={"sha256":"p"})
        q[KEY] = {"packet_sha256":"p","teams":{"A":{}}}
        result = dict(home_team="A",away_team="B",actual_tipoff_utc=tip,final_score={"home":100,"away":90})
        ledger = SimpleNamespace(rows={"result":{"1":(result,None)}})
        games = [{"team":k,"stats":{"pts":v}} for k,v in (("A",100),("B",90))]
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            sha = sha256(encode(q)).hexdigest()
            path = root/"warehouse/quant_forecasts/1"/(sha+".json")
            path.parent.mkdir(parents=True)
            path.write_bytes(encode(q))
            rp = root/"warehouse/quant_receipts/1"/path.name
            rp.parent.mkdir(parents=True)
            def write(t):
                rp.write_bytes(encode(dict(forecast_sha256=sha,source_path=path.relative_to(root).as_posix(),
                                           remote_readback_at_utc=t)))
            write(at)
            self.assertIn("A",frozen(root,ledger,"1",games))
            write(tip)
            with self.assertRaises(ValueError):
                frozen(root,ledger,"1",games)
