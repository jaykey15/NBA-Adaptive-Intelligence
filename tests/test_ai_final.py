import json
import unittest
from types import SimpleNamespace
from pathlib import Path
from ai_final import attach, card, inputs, dashboard, dispatch_links, MARK

T = "2026-12-15T12:30:00Z"
TIP = "2026-12-15T13:00:00Z"
END = "2026-12-15T17:00:00Z"
G = dict(game_id="0022600368",home_team="BOS",away_team="WAS",scheduled_tipoff_utc=TIP)
P = dict(G,prediction_id="A",home_win_probability=.6,projected_home_score=111,projected_away_score=108)
R = dict(sha256="abc")
C = dict(game_lock=G,teams=["BOS","WAS"],match_packet=R,
         research_brief=dict(full_packet_status="within_age_limit",packet=R))


def decision():
    obj = dict(initial_home_probability=.4,model_view="test",reason="<script>",counterevidence="risk",
               change_if="condition",memory_use="none",evidence_ids=["id"])
    return dict(P,research=dict(sections=dict(prediction=MARK+json.dumps(obj))),
                evidence_trace=dict(items=[{"id":"id"}]))


class FinalTests(unittest.TestCase):
    def test_cards(self):
        self.assertEqual(card(P)["status"],"unrecorded")
        x = decision()
        self.assertEqual(card(x)["status"],"linked_self_report")
        x["evidence_trace"]["items"]=[]
        self.assertEqual(card(x)["status"],"invalid")

    def test_only_matching_models(self):
        v = dict(fixture=G,packet=R,models={"x":dict(packet_sha256="abc",home_probability=.4),
            "y":dict(packet_sha256="abc",home_probability=.8),"foreign":dict(packet_sha256="d",home_probability=.9)})
        q = dict(as_of_utc=T,upcoming_previews={G["game_id"]:v})
        d = inputs(C,q,T)
        self.assertTrue(d["direction_disagreement"])
        self.assertEqual(d["home_probability_range"],[.4,.8])
        for data in (dict(C,match_packet={}),dict(C,research_brief={}),dict(C,game_lock=dict(G,home_team="GSW"))):
            self.assertNotIn("models",inputs(data,q,T))
        self.assertNotIn("models",inputs(C,dict(q,as_of_utc=END),T))

    def test_no_fallback_or_confusion(self):
        h = dict(generated_at_utc=T,pregame_contexts={G["game_id"]:dict(C)})
        ledger = SimpleNamespace(rows={"prediction":{"A":(dict(P,synthetic=True),T),
            "trial":(dict(P,research={"variant":"challenger"}),T),"late":(P,TIP)},"result":{}})
        attach(Path("."),h,{},ledger)
        self.assertEqual(h["ai_final"]["latest_by_game"],{})
        self.assertIn("等待 AI 冻结",dashboard(h)[0])
        ledger.rows["prediction"]["A"]=(decision(),T)
        attach(Path("."),h,{},ledger)
        html = dashboard(h)[0]
        self.assertIn("60.0%",html)
        self.assertIn("&lt;script&gt;",html)
        self.assertNotIn("<script>",html)

    def test_latest_and_delayed_result(self):
        h = dict(generated_at_utc=T,pregame_contexts={})
        result = dict(actual_tipoff_utc=TIP,final_score=dict(home=110,away=90))
        ledger = SimpleNamespace(rows={"prediction":{"A":(decision(),T),"B":(dict(P,prediction_id="B"),"2026-12-15T12:00:00Z")},
                                       "result":{G["game_id"]:(result,END)}})
        attach(Path("."),h,{},ledger)
        self.assertEqual(h["ai_final"]["revision_audit"]["n"],0)
        h["generated_at_utc"]=END
        attach(Path("."),h,{},ledger)
        self.assertAlmostEqual(h["ai_final"]["revision_audit"]["mean_brier_delta"],-.2)

    def test_existing_dispatch_only(self):
        out = {"batch":[]}
        dispatch_links(out)
        self.assertFalse(out["batch"])
        out["batch"].append(dict(G,phase="pregame"))
        dispatch_links(out)
        self.assertIn(G["game_id"],out["batch"][0]["ai_task"]["context"])

        task=out["batch"][0]["ai_task"]
        self.assertTrue(task["context"].endswith(".first.json"))
        out["batch"][0]["phase"]="pretip"
        dispatch_links(out)
        self.assertEqual(task["after_initial_context"],out["batch"][0]["ai_task"]["context"])

    def test_missed_transport_evidence(self):
        import tempfile
        from game_window_dispatch import select, outcome_path
        from records import encode
        gid=G["game_id"]
        key=gid+":pregame:"+TIP
        path=outcome_path(key,1,T)
        prior=dict(phase="pregame",game_id=gid,attempt=1,dispatched_at_utc=T,outcome_path=path)
        books=[dict(source_url="schedule",retrieved_at_utc=END,games={gid:dict(G,status_code=3,research_date="2026-12-15")})]
        ledger=SimpleNamespace(rows={"prediction":{},"result":{},"review":{}})
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            def run(sent):
                data=select(root,ledger,books,END,{"dispatched":sent},requests={})
                self.assertFalse(data["batch"])
                return data["reconciliation"]["phases"][gid+":pregame"]["transport_status"]
            self.assertEqual(run({}),"no_matching_dispatch")
            self.assertEqual(run({key:prior}),"no_outcome_or_freeze")
            (root/path).parent.mkdir(parents=True)
            (root/path).write_bytes(encode(dict(dispatch_key=key,attempt=1,checked_at_utc=T,
                                                status="blocked_source",reason="test")))
            self.assertEqual(run({key:prior}),"outcome_without_freeze")
