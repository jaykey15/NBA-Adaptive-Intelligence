import json,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from dual_source_adapter import exact_lineup,aggregate_lineup,CORE,stable_rotation_group,clock_lineup_mapping,convert
from dual_source_supply import archived_final_durations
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


class FinalDurationTests(unittest.TestCase):
    game_id = "0022600001"
    game_date = "2026-12-23"
    cutoff_day = "2026-12-27"
    collected_at = "2026-12-27T15:00:00Z"

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        folder = self.root / "live/observations"
        folder.mkdir(parents=True)
        self.archive = folder / "final.jsonl"
        self.raw = dict.fromkeys((
            "billmill_player_seasons", "billmill_player_game_logs", "billmill_game_rotations",
            "billmill_game_events", "billmill_player_season_stats", "ramiro_lineup_stats",
            "ramiro_possessions",
        ), ())
        self.raw["billmill_team_seasons"] = [
            {"team_id": str(i), "nba_abbrev": f"T{i}", "is_nba": True} for i in range(1, 31)
        ]
        self.raw["billmill_schedule"] = [{
            "game_id": self.game_id, "game_date": self.game_date, "status": "Final",
            "home_team_id": "1", "away_team_id": "2", "neutral_site": False,
        }]
        self.raw["billmill_team_game_logs"] = [
            self.team_row("1", "2", 105, 47.9, True),
            self.team_row("2", "1", 100, None, False),
        ]

    def team_row(self, team_id, opponent, points, minutes, home):
        return {
            "game_id": self.game_id, "game_date": self.game_date, "team_id": team_id,
            "opp_team_id": opponent, "home": home, "win": home, "min": minutes,
            "pts": points, "fgm": 40, "fga": 80, "fg3m": 10, "fg3a": 30,
            "ftm": points - 90, "fta": 20, "oreb": 10, "dreb": 30, "tov": 12, "poss": 90,
        }

    def official_box(self, home=(25, 25, 25, 30), away=(25, 25, 25, 25), **changes):
        time = "2026-12-24T07:52:00Z"
        return {
            "game_id": self.game_id, "game_status": 3, "period": len(home),
            "game_clock": "PT00M00.00S", "observation_id": "box-final",
            "data_quality": ["unknown_or_stale_event_time"], "retrieved_at_utc": time,
            "sources": [{
                "source_url": f"https://www.nba.com/game/t2-vs-t1-{self.game_id}/box-score",
                "retrieved_at_utc": time,
            }],
            "sides": {
                side: {"score": sum(points), "periods": [
                    {"period": i, "score": score} for i, score in enumerate(points, start=1)
                ]}
                for side, points in (("home", home), ("away", away))
            },
        } | changes

    def convert_with_archive(self, *observations):
        self.archive.write_text("".join(json.dumps(obs) + "\n" for obs in observations))
        index = archived_final_durations(self.root, self.collected_at)
        return convert(self.raw, self.cutoff_day, final_duration=lambda g, h, a: index.get((g, h, a)))

    def test_verified_final_restores_both_rows_and_records_source(self):
        data, _, receipt = self.convert_with_archive(self.official_box())
        self.assertEqual(receipt["team_games"], 1)
        self.assertEqual([row["min"] for row in data["team_log"]], [48, 48])
        repair = receipt["game_minute_repairs"][self.game_id]
        self.assertEqual(repair["observation_id"], "box-final")
        self.assertEqual(repair["team_ids"], ["1", "2"])
        self.assertEqual(self.raw["billmill_team_game_logs"][0]["min"], 47.9)

    def test_verified_overtime_repairs_only_invalid_side(self):
        self.raw["billmill_team_game_logs"][0]["min"] = 265
        box = self.official_box((25, 25, 25, 20, 10), (25, 25, 25, 20, 5))
        data, _, receipt = self.convert_with_archive(box)
        self.assertEqual([row["min"] for row in data["team_log"]], [265, 53])
        self.assertEqual(receipt["game_minute_repairs"][self.game_id]["team_ids"], ["2"])
        self.assertAlmostEqual(data["team_advanced"][0]["pace"], 48 * 90 / 53)

    def test_unverified_or_conflicting_evidence_does_not_admit_game(self):
        regulation = self.official_box()
        overtime = self.official_box((25, 25, 25, 20, 10), (25, 25, 25, 20, 5))
        for case in (
            (),
            (self.official_box(game_status=2),),
            (self.official_box(retrieved_at_utc="2026-12-28T00:00:00Z"),),
            (self.official_box(sources=[]),),
            (self.official_box(home=(25, 25, 25, 32)),),
            (regulation, overtime),
        ):
            with self.subTest(case=case):
                data, _, receipt = self.convert_with_archive(*case)
                self.assertFalse(data["team_log"])
                self.assertEqual(receipt["excluded"]["team_log"][self.game_id], "Invalid game minutes")

    def test_valid_source_minutes_contradicting_official_clock_still_block(self):
        self.raw["billmill_team_game_logs"][0]["min"] = 53
        data, _, receipt = self.convert_with_archive(self.official_box())
        self.assertFalse(data["team_log"])
        self.assertEqual(receipt["excluded"]["team_log"][self.game_id],
                         "Team minutes conflict with archived final")

    def test_minutes_repair_does_not_mask_invalid_scoring(self):
        self.raw["billmill_team_game_logs"][0]["ftm"] = 14
        data, _, receipt = self.convert_with_archive(self.official_box())
        self.assertFalse(data["team_log"])
        self.assertEqual(receipt["excluded"]["team_log"][self.game_id], "Points do not reconcile")
        self.assertNotIn("game_minute_repairs", receipt)
