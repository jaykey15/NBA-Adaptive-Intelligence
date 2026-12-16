import tempfile
import unittest
from pathlib import Path

from records import encode
from warehouse import digest, packet_file
from research_brief import CORE_SOURCES
from opponent_strength import derive, predict, preview, NAME


def games(n):
    rows = []
    for i in range(n):
        home,away = ("A","B") if i%2 == 0 else ("B","A")
        for team,opp in ((home,away),(away,home)):
            rows.append(dict(game_id=str(i),day=f"2026-11-{1+i:02}",team=team,
                             opponent=opp,home=team==home,stats={"pts":110 if team=="A" else 100}))
    return rows


class StrengthTests(unittest.TestCase):
    def test_ridge_solution_and_symmetry(self):
        obj = derive(games(10),"2026-11-12")
        model = obj["fit"]
        p = predict(model,"A","B")
        self.assertAlmostEqual(p["margin"],20/3)
        self.assertAlmostEqual(p["total"],210)
        self.assertAlmostEqual(p["home_probability"]+predict(model,"B","A")["home_probability"],1)
        self.assertEqual(obj["replay"]["n"],5)
        self.assertIsNone(predict(model,"A","C"))
        self.assertEqual(predict(dict(model,home_edge=4),"B","A",True)["home_court_points"],0)

    def test_batch_before_day_and_minimum(self):
        rows = games(6)
        rows[-1]["day"] = rows[-2]["day"] = "2026-11-05"
        self.assertEqual(derive(rows,"2026-11-07")["replay"]["n"],0)
        rows = games(7)
        rows[-1]["day"] = rows[-2]["day"] = "2026-11-06"
        p = predict(derive(rows[:10],"2026-11-06")["fit"],"B","A")
        q = predict(derive(rows[:10],"2026-11-06")["fit"],"A","B")
        result = derive(rows,"2026-11-07")["replay"]
        self.assertEqual(result["n"],2)
        self.assertAlmostEqual(result["metrics"]["brier"]["ridge"],
            (p["home_probability"]**2+(1-q["home_probability"])**2)/2)

    def test_cutoff_and_duplicates(self):
        for rows in (games(7),games(2)+games(1),games(2)[:-1]):
            with self.assertRaises(ValueError):
                derive(rows,"2026-11-07")
        rows = games(6)
        rows[-1]["home"] = rows[-2]["home"] = None
        self.assertEqual(derive(rows,"2026-11-07")["unresolved_venue"],1)

    def test_packet_and_snapshot_binding(self):
        at = "2026-11-12T18:00:00Z"
        g = dict(home_team="A",away_team="B",game_id="123",scheduled_tipoff_utc="2026-11-12T21:00:00Z")
        cfg = {"efficiency":{"max_source_age_hours":36}}
        sources = {k:{"retrieved_at_utc":at} for k in CORE_SOURCES}
        meta = dict(sources=sources,date_only_log_cutoff_exclusive="2026-11-12")
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            def run(obj,stamp=at):
                raw = encode(dict(meta,created_at_utc=stamp,**obj))
                path = root/"warehouse/snapshots"/(digest(raw)+".json")
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_bytes(raw)
                ref = packet_file(root,dict(g,**meta,coverage_status="partial",generated_at_utc=at,warehouse_snapshot_sha256=digest(raw)))
                return preview(root,ref,g,at,cfg,{})
            obj = {NAME:derive(games(10),"2026-11-12")}
            self.assertEqual(run({})[1],"awaiting_snapshot")
            self.assertEqual(run(obj)[0]["train_games"],10)
            with self.assertRaises(ValueError):
                run(obj,"2026-11-12T18:01:00Z")
            sources.pop("shots")
            self.assertEqual(run(obj)[1],"blocked_missing_core_sources")
