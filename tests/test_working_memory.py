import sys,unittest
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from working_memory import current_knowledge,result_recent,bounded_case_index
AT="2026-11-26T12:00:00Z"
RECENT="2026-11-25T00:00:00Z"
OLD="2026-09-01T00:00:00Z"
def entry(id,gid,status="observation",kind="teams",topic="x",recorded=RECENT,until="2026-12-25T00:00:00Z"):
    return {"entry_id":id,"game_id":gid,"status":status,"subject_type":kind,"subject":"NYK","team":"NYK","topic":topic,"recorded_at_utc":recorded,"valid_until_utc":until}
class MemoryTests(unittest.TestCase):
    def test_old_game_and_expired_and_superseded_not_retrieved(self):
        rows={"result":{"recent":({"final_at_utc":RECENT},RECENT),"old":({"final_at_utc":OLD},RECENT)},"knowledge":{}}
        for d,ts in [(entry("old","old",topic="old"),RECENT),(entry("expired","recent",topic="expired",until=AT),RECENT),(entry("a","recent"),RECENT),(entry("retired","recent",status="retired"),"2026-11-26T01:00:00Z"),(entry("fresh","recent",topic="fresh"),RECENT),(entry("tactic","old",status="validated",kind="tactics",topic="general"),RECENT)]:
            rows["knowledge"][d["entry_id"]]=(d,ts)
        l=SimpleNamespace(rows=rows)
        self.assertEqual([d["entry_id"] for d in current_knowledge(l,["NYK"],[],[],AT,5)],["tactic","fresh"])
        self.assertFalse(result_recent(l,"old",AT,30))
    def test_global_index_bounded_and_full_counts_unchanged(self):
        rows={str(i):{"game_id":str(i),"prediction_id":str(i),"teams":["NYK"],"review_path":"x","correct":1,"margin_error":0,"total_error":0,"status":"reviewed","final_at_utc":RECENT,"result_receipt_utc":RECENT,"review_receipt_utc":RECENT} for i in range(20)}
        out=bounded_case_index({"cases":rows,"reviewed_versions":20},AT)
        self.assertEqual(len(out["recent_case_index"]),10)
        self.assertEqual(out["reviewed_versions"],20)
        self.assertEqual(out["archive_case_count"],20)
