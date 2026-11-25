import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from historical_quality import full_quality,sample_plan,reconcile,advanced_accept,canonical_digest,BOX_SCOPE
C={"expected_seasons":[2025],"games_per_season":1,"teams_per_season":30,"games_per_team":82,"random_per_season":1,"extra_overtime":0,"required_fields":["pts","fga","fgm","fg3a","fg3m","fta","ftm","orb","drb","tov"]}
def fixture(i=1,day="2025-10-21",duration=48):
    h={"pts":110,"fga":85,"fgm":40,"fg3a":30,"fg3m":10,"fta":23,"ftm":20,"orb":10,"drb":32,"tov":13}
    return {"season":2025,"id":f"00225{i:05d}","day":day,"home":"ATL","away":"BOS","duration_minutes":duration,"venue_type":"home_court","stat_scope":dict(BOX_SCOPE),"home_box":h,"away_box":dict(h,pts=106,fgm=38)}
class QualityTests(unittest.TestCase):
    def test_full_incomplete(self):
        q=full_quality([fixture()],C);self.assertEqual(q["valid_games"],1);self.assertFalse(q["passed"])
    def test_duplicate_and_arithmetic(self):
        g=fixture();b=fixture(2,"2025-10-22");b["home_box"]["pts"]=999
        q=full_quality([g,g,b],C);self.assertEqual(q["valid_games"],1);self.assertEqual(sum(q["errors"].values()),2)
    def test_stratification_and_order(self):
        gs=[fixture(1),fixture(2,"2025-10-22",53),fixture(3,"2025-10-23",53)]
        c=dict(C,extra_overtime=1)
        a=sample_plan(gs,c,1862);self.assertEqual(a,sample_plan(list(reversed(gs)),c,1862));self.assertEqual(len({x["id"] for x in a}),2)
        self.assertEqual(a[-1]["stratum"],"extra_overtime")
    def test_reference_missing_and_mismatch(self):
        g=fixture();p=[{"id":g["id"],"stratum":"2025"}]
        ref=dict(g,source_url="https://statsdmz.nba.com/pdfs/20251021/20251021_BOSATL.pdf",identity_url="https://www.nba.com/game/"+g["id"]+"/box-score",reference_kind="official_final_box_pdf",pdf_sha256="a"*64,evidence_location="FINAL BOX; TOT TO; minutes",team_minutes={"home":240,"away":240},overtime_periods=0,retrieved_at_utc="2025-10-23T00:00:00Z",verification_status="verified_official_final_box_pdf")
        self.assertTrue(reconcile([g],p,[ref],C)["passed"])
        self.assertFalse(reconcile([g],p,[],C)["passed"])
        r=dict(ref,home_box=dict(g["home_box"],fga=86));self.assertFalse(reconcile([g],p,[r],C)["passed"])
        for bad in (
            dict(ref,reference_kind="ordinary_boxscore"),
            dict(ref,source_url="https://statsdmz.nba.com/pdfs/20251022/20251022_BOSATL.pdf"),
            dict(ref,identity_url="https://www.nba.com.evil.invalid/game/"+g["id"]),
            dict(ref,team_minutes={"home":265,"away":240}),
            dict(ref,pdf_sha256="unknown"),
            dict(ref,venue_type="neutral"),
        ):
            self.assertFalse(reconcile([g],p,[bad],C)["passed"])
    def test_scope_mismatch(self):
        g=fixture();g["stat_scope"]["tov"]="player_box_sum"
        self.assertEqual(full_quality([g],C)["valid_games"],0)
        g=fixture();del g["stat_scope"]
        self.assertEqual(full_quality([g],C)["valid_games"],0)
    def test_license_gate(self):
        with self.assertRaises(ValueError):advanced_accept([fixture()],[],C,1862,{},canonical_digest([fixture()]),canonical_digest([]))
if __name__=="__main__":unittest.main()
