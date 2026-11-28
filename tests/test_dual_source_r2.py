import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from dual_source_r2 import box_compare,close
class Tests(unittest.TestCase):
    def test_box_diff(self):
        b=dict(pts=100,fgm=40,fga=90,fg3m=10,fg3a=30,ftm=10,fta=15,orb=10,drb=30,tov=12,min=240)
        ref={"teams":{"BOS":b,"NYK":b}}
        rows=[dict(b,team_id=t,game_date="2026-01-01",oreb=b["orb"],dreb=b["drb"],min=48) for t in ("1","2")]
        a=box_compare(rows,{"1":"BOS","2":"NYK"},ref,{"day":"2026-01-01"})
        self.assertEqual(a["fields_compared"],22);self.assertEqual(a["status"],"match")
        rows[0]["oreb"]+=1
        a=box_compare(rows,{"1":"BOS","2":"NYK"},ref,{"day":"2026-01-01"})
        self.assertEqual(a["mismatches"],[{"field":"BOS.oreb","candidate_minus_official":1}])
    def test_no_missing_equals_zero(self):
        self.assertFalse(close(None,0,.1))
