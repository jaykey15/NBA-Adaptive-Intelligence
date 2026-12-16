import unittest
from unittest.mock import patch
from form_signal import MODELS, derive, forecast, profile, preview


def rows(n=12):
    out = []
    for i in range(n):
        a = dict(pts=100 if i<5 else 112,fg3m=10 if i<5 else 14,fg3a=30)
        b = dict(pts=101,fg3m=10,fg3a=30)
        for team,other,s,t in (("A","B",a,b),("B","A",b,a)):
            out.append(dict(team=team,opponent=other,stats=s,opponent_stats=t,
                            day=f"2026-11-{i+1:02}",game_id=str(i),home=team=="A"))
    return out


class FormTests(unittest.TestCase):
    def test_hot_shooting_and_defensive_symmetry(self):
        data = rows(10)
        self.assertIsNone(profile(data[:18:2]))
        p = forecast(profile(data[::2]),profile(data[1::2]))
        self.assertEqual([p[m]["home_score"] for m in MODELS],[106,107.5,106])
        self.assertEqual([p[m]["away_score"] for m in MODELS],[101]*3)

    def test_same_date_not_used(self):
        data = rows()
        for r in data[-2:]:
            r["day"] = "2026-11-11"
        score = derive(data,"2026-11-12")["replay"]
        self.assertEqual(score["n"],2)
        self.assertEqual(score["metrics"]["margin_mae"][MODELS[0]],6)
        self.assertEqual(score["metrics"]["margin_mae"]["reset_minus_recent"]["value"],1.5)
        self.assertIsNone(score["metrics"]["brier"]["recent_minus_season"]["ci95"])

    def test_ineligible(self):
        for data in (rows(13),rows()+rows(1),rows()[:-1]):
            with self.assertRaises(ValueError):
                derive(data,"2026-11-13")
        data = rows()
        data[0]["stats"]["fg3m"] = 40
        with self.assertRaises(ValueError):
            derive(data,"2026-11-13")

    def test_forecasts_share_receipt(self):
        fixture = dict(home_team="A",away_team="B")
        obj = derive(rows(),"2026-11-13")
        with patch("opponent_strength.verified_snapshot",return_value=(obj,"snapshot","ok")):
            p,status = preview(None,{"sha256":"packet"},fixture,None,None,None)
        self.assertEqual(status,"available_unvalidated")
        self.assertEqual(set(p),set(MODELS))
        for v in p.values():
            self.assertEqual(v["packet_sha256"],"packet")
            self.assertEqual(v["snapshot_sha256"],"snapshot")
