import sys,unittest
from pathlib import Path
from datetime import datetime,timezone,timedelta
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from player_availability_v1921 import eastern,snapshot,pdf_url,namekey,extract_rows
class TestAvailability(unittest.TestCase):
    def test_cutoff(self):
        tip=eastern("2022-11-06T15:30:00")
        times=[eastern("2022-11-06T13:30:00"),eastern("2022-11-06T14:30:00"),eastern("2022-11-06T18:30:00")]
        self.assertEqual(snapshot(times,tip,120),(times[0],"selected"))
        self.assertEqual(snapshot(times,tip,30),(times[1],"selected"))
        self.assertEqual(snapshot([times[-1]],tip,30),(None,"no_earlier_report"))
        self.assertEqual(snapshot([tip-timedelta(days=2)],tip,30),(None,"stale_report"))
        self.assertEqual(tip.hour,20)
        self.assertEqual(eastern("2023-07-01T15:30:00").hour,19)
        with self.assertRaises(ValueError):eastern("2022-11-06T01:30:00")
    def test_formats(self):
        self.assertTrue(pdf_url(eastern("2022-11-06T13:30:00")).endswith("_01PM.pdf"))
        self.assertTrue(pdf_url(eastern("2026-01-15T12:00:00")).endswith("_12_00PM.pdf"))
        self.assertEqual(namekey("García, José"),namekey("Jose Garcia"))
        r=extract_rows(["11/06/2022 03:30 (ET) CLE@LAL Cleveland Cavaliers Garland, Darius Questionable x","Mitchell, Donovan Questionable x","Los Angeles Lakers NOT YET SUBMITTED"],"CLE@LAL","2022-11-06",{"Cleveland Cavaliers":"CLE","Los Angeles Lakers":"LAL"})
        self.assertEqual(r["CLE","dariusgarland","Questionable"],1)
        self.assertEqual(r["LAL","","NOT YET SUBMITTED"],1)
if __name__=="__main__":unittest.main()
