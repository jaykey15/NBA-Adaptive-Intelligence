import json,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
from execution_quality import STAGES
from supervision import build,git_blob,BASE,CORRECTIONS
G="0022600297";P="p";TEAMS=["WAS","ORL"];AT="2026-11-29T05:00:00Z"
def put(root,path,d):
    p=root/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d));return p
class SupervisionTests(unittest.TestCase):
    def test_independent_binding_and_missing_review(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);cfg={"reviewer_task_id":"supervisor","reviewer_conversation_id":"s","research_conversation_id":"r"}
            put(root,"config/supervision.json",cfg)
            record={"game_id":G,"prediction_id":P};p=put(root,f"predictions/{P}/data.json",record)
            led=SimpleNamespace(rows={"prediction":{P:(record,"2026-11-28T21:30:00Z")},"result":{},"review":{}})
            ex={"scheduled_slots_past_tip":1,"games":[{"game_id":G,"teams":TEAMS,"scheduled_tipoff_utc":"2026-11-28T22:00:00Z","pregame":[{"prediction_id":P}],"postgame":[]}]}
            q=build(root,led,ex,AT);self.assertEqual(q["phases"]["pregame"]["independent_audit_coverage"],0)
            d={"version":"1.0","game_id":G,"phase":"pregame","record_id":P,"teams":TEAMS,"round":1,"reviewer_task_id":"supervisor","reviewer_conversation_id":"s","snapshot_sha":"a"*40,"record_blob_sha":git_blob(p),"checked_at_utc":"2026-11-28T21:40:00Z","research_receipt_path":None,"receipt_gap":"missing receipt","assessment":{s:{"verdict":"not_examined","finding":"not inspected"} for s in STAGES["pregame"]}}
            d["assessment"]["02_team_strength"]={"verdict":"omission","finding":"no data","evidence_locator":"report section","repair":"compare actual team rates"}
            path=f"{BASE}/{G}/pregame/{P}/a.json";put(root,path,d)
            q=build(root,led,ex,AT);self.assertEqual(q["phases"]["pregame"]["timely_coverage"],1);self.assertEqual(q["phases"]["pregame"]["first_defects"],1)
            self.assertEqual(q["phases"]["pregame"]["latest_unexamined"],len(STAGES["pregame"])-1)
            d["reviewer_conversation_id"]="r";put(root,path,d)
            self.assertEqual(build(root,led,ex,AT)["phases"]["pregame"]["independent_audit_coverage"],0)
    def test_correction_requires_evidence(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);put(root,"config/supervision.json",{"reviewer_task_id":"supervisor","reviewer_conversation_id":"s","research_conversation_id":"r"})
            record={"game_id":G,"prediction_id":P};p=put(root,f"reviews/{P}/data.json",record)
            led=SimpleNamespace(rows={"prediction":{},"result":{},"review":{P:(record,"2026-11-29T03:00:00Z")}})
            ex={"scheduled_slots_past_tip":1,"games":[{"game_id":G,"teams":TEAMS,"scheduled_tipoff_utc":"2026-11-28T22:00:00Z","pregame":[],"postgame":[{"prediction_id":P}]}]}
            d={"version":"1.0","game_id":G,"phase":"postgame","record_id":P,"teams":TEAMS,"round":1,"reviewer_task_id":"supervisor","reviewer_conversation_id":"s","snapshot_sha":"a"*40,"record_blob_sha":git_blob(p),"checked_at_utc":"2026-11-29T03:10:00Z","receipt_gap":"missing","assessment":{s:{"verdict":"not_examined","finding":"not inspected"} for s in STAGES["postgame"]}}
            s="home_key_plays";d["assessment"][s]={"verdict":"omission","finding":"missing","evidence_locator":"review","repair":"locate plays"}
            first=f"{BASE}/{G}/postgame/{P}/a.json";put(root,first,d)
            cp=f"{CORRECTIONS}/{G}/postgame/{P}/c.json";d.update(round=2,prior_audit_path=first,correction_path=cp,checked_at_utc="2026-11-29T04:00:00Z")
            d["assessment"][s]={"verdict":"verified","finding":"actual event","evidence_locator":"event id"};put(root,f"{BASE}/{G}/postgame/{P}/b.json",d)
            self.assertEqual(build(root,led,ex,AT)["phases"]["postgame"]["independent_resolution_rate"],0)
            put(root,cp,{"game_id":G,"phase":"postgame","record_id":P,"audit_path":first,"submitted_at_utc":"2026-11-29T03:30:00Z","repairs":{s:{"finding":"located","evidence_locator":"event id"}}})
            self.assertEqual(build(root,led,ex,AT)["phases"]["postgame"]["independent_resolution_rate"],1)

    def test_review_quality_separates_archive_and_acceptance(self):
        from supervision import review_quality
        self.assertEqual(review_quality(G,[],[]),"not_archived")
        self.assertEqual(review_quality(G,[P],[]),"pending_audit")
        a={"game_id":G,"phase":"postgame","record_id":P,"status":"open","latest_defects":1,"latest_unexamined":0}
        self.assertEqual(review_quality(G,[P],[a]),"needs_correction")
        a.update(latest_defects=0,latest_unexamined=1)
        self.assertEqual(review_quality(G,[P],[a]),"audit_incomplete")
        a.update(status="reviewed_no_open_defect",latest_unexamined=0)
        self.assertEqual(review_quality(G,[P],[a]),"accepted")
        self.assertEqual(review_quality(G,[P,"other"],[a]),"pending_audit")
