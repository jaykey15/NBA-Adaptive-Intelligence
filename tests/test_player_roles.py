import sys,unittest
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from player_roles import ROLES,validate_prediction,validate_review,prior_roles
def fixture():
    roles=lambda team:[{"id":team+"-"+k,"role":k,"status":"unknown","change_basis":"insufficient","source_ids":[],"media_item_ids":[],"evidence_ids":["E"],"measurements":[],"baseline_players":[],"expected_players":[]} for k in sorted(ROLES)]
    return {"home_team":"BOS","away_team":"WAS","source_references":[{"source_id":"NEWS","covers":["role_transition"]}],"evidence_trace":{"items":[{"id":"E","source_ids":["NEWS"],"media_item_ids":["M"]}]},"media_intelligence":{"teams":[{"team":"WAS","items":[{"id":"M","role":"coach","evidence_type":"direct_statement","source_ids":["NEWS"]}]}]},"role_transition":{"teams":[{"team":t,"roles":roles(t)} for t in ("BOS","WAS")]}}
class RoleTests(unittest.TestCase):
    def test_all_roles_unknown_allowed(self):
        d=fixture();validate_prediction(d)
        d["role_transition"]["teams"][0]["roles"].pop()
        with self.assertRaises(ValueError):validate_prediction(d)
    def test_intent_is_not_execution(self):
        d=fixture();x=d["role_transition"]["teams"][1]["roles"][0]
        x.update(status="expected_change",change_basis="coach_intent",source_ids=["NEWS"],media_item_ids=["M"],expected_players=["A"])
        validate_prediction(d);x["status"]="observed_change"
        with self.assertRaises(ValueError):validate_prediction(d)
    def test_wrong_team_and_quantified_intent(self):
        d=fixture();x=d["role_transition"]["teams"][0]["roles"][0]
        x.update(status="expected_change",change_basis="coach_intent",source_ids=["NEWS"],media_item_ids=["M"],expected_players=["A"])
        with self.assertRaises(ValueError):validate_prediction(d)
        d=fixture();x=d["role_transition"]["teams"][1]["roles"][0];x.update(status="expected_change",change_basis="coach_intent",source_ids=["NEWS"],media_item_ids=["M"],expected_players=["A"])
        d["evidence_trace"]["items"][0]["margin_delta"]=1
        with self.assertRaises(ValueError):validate_prediction(d)
    def test_review_all_roles_and_proxy(self):
        p=fixture();checks=[{"role_id":x["id"],"execution":"unknown","effect":"unknown","actual_players":[],"basis":"insufficient","measurements":[],"source_ids":[],"media_item_ids":[],"evidence_review_ids":["E"]} for t in p["role_transition"]["teams"] for x in t["roles"]]
        d={"source_references":[],"evidence_review":{"checks":[{"item_id":"E"}]},"role_transition_review":{"checks":checks}}
        validate_review(d,p);checks[0]["execution"]="consistent"
        with self.assertRaises(ValueError):validate_review(d,p)
    def test_prior_empty(self):
        self.assertEqual(prior_roles(SimpleNamespace(rows={"review":{}}),["WAS"],"2026-11-25T03:00:00Z"),[])
