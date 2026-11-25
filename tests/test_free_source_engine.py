import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from free_source_engine import normalize,summaries,reconcile,run
class FreeSourceEngineTests(unittest.TestCase):
    def test_nba_pair_and_namespace(self):
        spec={"kind":"team","mapping":{"game":"g","team":"t","date":"d","points":"p"}}
        rows=[{"g":"22600052","t":"1","d":"2026-11-24","p":110},{"g":"22600052","t":"2","d":"2026-11-24","p":100}]
        g,b=normalize(rows,spec,"NBA","2026-11-25");s,b=summaries("team",g,b)
        self.assertEqual(s["0022600052"]["scores"],{"1":110,"2":100})
        self.assertEqual(b,{})
        a={"asset_id":"a","namespace":"NBA","kind":"team","games":s}
        other={"asset_id":"b","namespace":"ESPN","kind":"team","games":s}
        self.assertEqual(len(reconcile([a,other])),2)
    def test_duplicate_quarantined(self):
        spec={"kind":"team","mapping":{"game":"g","team":"t","date":"d","points":"p"}}
        row={"g":"1","t":"2","d":"2026-11-24","p":100}
        g,b=normalize([row,row],spec,"NBA","2026-11-25")
        self.assertFalse(g);self.assertTrue(b)
    def test_conflicting_mirrors(self):
        a={"asset_id":"a","namespace":"NBA","kind":"team","games":{"1":{"date":"2026-11-24","scores":{"1":100,"2":90}}}}
        b={"asset_id":"b","namespace":"NBA","kind":"team","games":{"1":{"date":"2026-11-24","scores":{"1":101,"2":90}}}}
        self.assertEqual(reconcile([a,b])["NBA:1"]["status"],"quarantined")
    def test_no_payload_without_approval(self):
        cfg={"version":"1.6","providers":{"sdv":{"namespace":"NBA"}},"assets":{"x":{"kind":"team"}}}
        reg={"assets":[{"id":"x","provider":"sdv"}]}
        def forbidden(*a):self.fail("unapproved payload fetched")
        report=run(reg,cfg,{},{},"2026-11-25T06:00:00Z",forbidden)
        self.assertEqual(report["summary"]["permission_pending"],1)
        self.assertEqual(report["summary"]["production_imports"],0)
    def test_current_day_excluded(self):
        spec={"kind":"team","mapping":{"game":"g","team":"t","date":"d","points":"p"}}
        g,b=normalize([{"g":"1","t":"2","d":"2026-11-25","p":100}],spec,"NBA","2026-11-25")
        self.assertFalse(g);self.assertFalse(b)
    def test_player_minutes_and_score(self):
        a={"asset_id":"a","namespace":"NBA","kind":"team","games":{"1":{"date":"2026-11-24","scores":{"1":100,"2":90}}}}
        b={"asset_id":"b","namespace":"NBA","kind":"player","games":{"1":{"teams":{"1":{"points":100,"seconds":14400},"2":{"points":90,"seconds":14400}}}}}
        self.assertEqual(reconcile([a,b])["NBA:1"]["player_box_reconciled"],["b"])
        b["games"]["1"]["teams"]["1"]["seconds"]=100
        self.assertEqual(reconcile([a,b])["NBA:1"]["status"],"quarantined")
if __name__=="__main__":unittest.main()
