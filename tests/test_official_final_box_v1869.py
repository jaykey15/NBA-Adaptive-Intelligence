import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from official_final_box_v1869 import parse

# Synthetic layout fixtures, not copied match records.
def fixture(ot=0,neutral=False):
    mins=240+25*ot
    a=[24,24,24,24]+[4]*ot
    h=[25,25,25,25]+[5]*ot
    # Score arithmetic intentionally consistent with period sums.
    pts=sum(a);pts2=sum(h)
    return (
       "NATIONAL BASKETBALL ASSOCIATION OFFICIAL SCORER'S REPORT\nFINAL BOX\n"
       "Wednesday, January 1, 2025 Test Arena, Test City\n"+
       ("" if neutral else "VISITOR: ")+"Dallas Mavericks (1-1)\n"
       +f"{mins}:00 40 80 8 20 {pts-88} 25 8 30 38 20 20 5 9 2 -4 {pts}\n"
       +"TM REB: 8 TOT TO: 10 (8 PTS)\n"
       +("" if neutral else "HOME: ")+"Houston Rockets (1-1)\n"
       +f"{mins}:00 40 80 10 20 {pts2-90} 25 8 30 38 20 20 5 9 2 4 {pts2}\n"
       +"TM REB: 8 TOT TO: 11 (8 PTS)\n"
       +"SCORE BY 1 2 3 4 FINAL\nPERIOD\n"
       +"Mavericks "+" ".join(map(str,a+[pts]))+"\n"
       +"ROCKETS "+" ".join(map(str,h+[pts2]))+"\n")

class TestOfficialFinalBox(unittest.TestCase):
    def test_layout_and_neutral(self):
        for ot in (0,1,2):
            for neutral in (False,True):
                r=parse(fixture(ot,neutral),"2025-01-01",{"DAL","HOU"})
                self.assertEqual(r["overtime"],ot)
                self.assertEqual(r["teams"]["DAL"]["tov"],10)
                self.assertEqual(r["team_order"],["DAL","HOU"])
    def test_bad_reference(self):
        for txt in (fixture().replace("TOT TO: 10","TO: 10"),fixture().replace("Mavericks 24","Mavericks 25"),fixture().replace("240:00","265:00")):
            with self.assertRaises(ValueError):parse(txt,"2025-01-01",{"DAL","HOU"})
if __name__=="__main__":unittest.main()
