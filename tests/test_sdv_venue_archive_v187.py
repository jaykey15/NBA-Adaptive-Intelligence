import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from sdv_venue_archive_v187 import parse_archive,day_of,pdf_crosscheck

class TestVenueArchive(unittest.TestCase):
    def test_identity_and_neutral(self):
        r={"gameId":"0022100001","gameDateEst":"2021-10-19T00:00:00","gameStatus":3,"isNeutral":False,
           "homeTeam":{"teamTricode":"MIL"},"awayTeam":{"teamTricode":"BKN"},"arenaName":"Fiserv Forum","arenaCity":"Milwaukee"}
        g={"id":"0022100001","day":"2021-10-19","home":"MIL","away":"BKN","source_orientation":"reciprocal"}
        data={"leagueSchedule":{"gameDates":[{"games":[r]}]}}
        v,rec=parse_archive(data,2021,[g])
        self.assertEqual(rec["matched"],1);self.assertEqual(rec["status"],"mismatch") # incomplete season
        self.assertFalse(v[g["id"]]["neutral"])
        r["isNeutral"]=None
        v,rec=parse_archive(data,2021,[g])
        self.assertEqual(rec["matched"],0)
        self.assertEqual(len(rec["invalid_rows"]),1)
    def test_date(self):
        self.assertEqual(day_of("10/19/2021 00:00:00"),"2021-10-19")
    def test_pdf(self):
        a={"reference_receipts":[{"id":"a","official_order":["BKN","MIL"],"venue_header":"Fiserv Forum, Milwaukee, WI"}],"diagnostic_reference_receipts":[]}
        v={"a":{"away":"BKN","home":"MIL","arena":"Fiserv Forum"}}
        self.assertEqual(pdf_crosscheck(a,v)["matched"],1)
        v["a"]["arena"]="Incorrect Arena"
        self.assertEqual(pdf_crosscheck(a,v)["matched"],0)
if __name__=="__main__":unittest.main()
