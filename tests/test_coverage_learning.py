import sys,tempfile,unittest,json
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from game_window_dispatch import select
from learning_feedback import build_learning,for_teams

AT="2026-11-27T23:00:00Z"
def game(gid,tip):
    return {"game_id":gid,"home_team":"NYK","away_team":"MIA","scheduled_tipoff_utc":tip,"status_code":1,"status_text":"Scheduled"}
def book(*gs):
    return {"source_url":"official","retrieved_at_utc":"2026-11-27T22:50:00Z","games":{g["game_id"]:g for g in gs}}
def ledger(pred=None,res=None,rev=None,knowledge=None):
    return SimpleNamespace(rows={"prediction":pred or {},"result":res or {},"review":rev or {},"knowledge":knowledge or {}})
def pred(gid,pid,cut="2026-11-27T22:30:00Z"):
    return {"game_id":gid,"prediction_id":pid,"home_team":"NYK","away_team":"MIA","scheduled_tipoff_utc":"2026-11-27T23:20:00Z","data_cutoff_utc":cut,"home_win_probability":0.7,"projected_margin":4,"projected_total":220,"projected_home_score":112,"projected_away_score":108,"score_intervals":{"home":None,"away":None},"player_projections":[],"research":{"variant":"production"}}
class CoverageTests(unittest.TestCase):
    def test_all_due_and_dedupe(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);b=book(game("A","2026-11-27T23:20:00Z"),game("B","2026-11-28T00:00:00Z"),game("C","2026-11-28T00:10:00Z"))
            a=select(root,ledger(),[b],AT,{"dispatched":{}},{})
            self.assertEqual([(x["game_id"],x["phase"]) for x in a["batch"]],[("A","pregame"),("B","pregame")])
            self.assertEqual(select(root,ledger(),[b],AT,a,{})["batch"],[])
    def test_trial_early_dispatch_sparse_slate(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);c=root/"config/execution_quality.json";c.parent.mkdir()
            c.write_text(json.dumps({"start_utc":"2026-11-27T16:00:00Z","target_games":30,"initial_dispatch_window_minutes":120}))
            b=book(game("A","2026-11-28T00:40:00Z"),game("B","2026-11-28T01:10:00Z"))
            out=select(root,ledger(),[b],AT,{"dispatched":{}},{})
            self.assertTrue(out["capacity"]["trial_early_dispatch"])
            self.assertEqual(out["capacity"]["initial_window_minutes"],120)
            self.assertEqual([x["game_id"] for x in out["batch"]],["A"])
    def test_pretip_and_pending(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);b=book(game("A","2026-11-27T23:20:00Z"))
            led=ledger({"p":(pred("A","p"),"2026-11-27T22:40:00Z")})
            self.assertEqual(select(root,led,[b],AT,{"dispatched":{}},{})["batch"][0]["phase"],"pretip")
            self.assertEqual(select(root,led,[b],AT,{"dispatched":{}},{"q":{"kind":"prediction","game_id":"A","state":"pending","id":"x"}})["batch"],[])
    def test_no_stale_or_late(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);b=book(game("A","2026-11-27T23:00:00Z"));c=book(game("B","2026-11-27T23:20:00Z"));c["coverage_stale"]=True
            self.assertEqual(select(root,ledger(),[b,c],AT,{"dispatched":{}},{})["batch"],[])
    def test_learning_keeps_correct_and_wrong_versions(self):
        p=pred("G","p");q=pred("G","q");q["home_win_probability"]=0.3
        r={"game_id":"G","home_team":"NYK","away_team":"MIA","actual_tipoff_utc":"2026-11-27T23:20:00Z","final_score":{"home":112,"away":108},"player_actuals":[]}
        d={"assessment":{"winner":{"verdict":"supported","finding":"direction"}},"hypothesis_checks":{},"errors":[]}
        led=ledger({"p":(p,"2026-11-27T22:40:00Z"),"q":(q,"2026-11-27T22:41:00Z")},{"G":(r,"2026-11-28T02:00:00Z")},{"p":(d,"2026-11-28T03:00:00Z"),"q":(d,"2026-11-28T03:00:00Z")})
        out=build_learning(led,"2026-11-28T04:00:00Z")
        self.assertEqual((out["reviewed_versions"],out["unique_finished_games"],out["reviewed_winner_correct"],out["reviewed_winner_incorrect"]),(2,1,1,1))
        c=for_teams(out,["NYK"]);self.assertEqual(len(c),1);self.assertEqual(len(c[0]["other_reviewed_versions"]),1)
    def test_postgame_does_not_require_current_schedule(self):
        with tempfile.TemporaryDirectory() as td:
            p=pred("G","p");r={"game_id":"G","home_team":"NYK","away_team":"MIA","actual_tipoff_utc":"2026-11-27T23:20:00Z","final_at_utc":"2026-11-28T01:00:00Z"}
            led=ledger({"p":(p,"2026-11-27T22:40:00Z")},{"G":(r,"2026-11-28T02:00:00Z")})
            a=select(Path(td),led,[],"2026-11-28T03:00:00Z",{"dispatched":{}},{})
            self.assertEqual(a["batch"][0]["review_prediction_ids"],["p"])

    def test_postgame_media_delay_and_late_receipt(self):
        from reliability import build
        from slate import jobs
        from providers import instant
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);p=pred("G","p")
            r={"game_id":"G","home_team":"NYK","away_team":"MIA","actual_tipoff_utc":"2026-11-27T23:20:00Z","final_at_utc":"2026-11-28T01:00:00Z","final_time_bounds":{"upper_utc":"2026-11-28T01:05:00Z"}}
            result={"G":(r,"2026-11-28T01:10:00Z")}
            led=ledger({"p":(p,"2026-11-27T22:40:00Z")},result)
            early="2026-11-28T03:04:59Z";due="2026-11-28T03:05:00Z"
            a=select(root,led,[],early,{"dispatched":{}},{})
            self.assertFalse(a["batch"])
            self.assertEqual(a["reconciliation"]["phases"]["G:postgame"]["status"],"waiting_media")
            self.assertEqual(build(root,led,{},early)["tasks"]["p-review"]["state"],"waiting_media")
            g=dict(game("G","2026-11-27T23:20:00Z"),status_code=3,status_text="Final")
            self.assertEqual(jobs({"G":g},instant(early),list(led.rows["prediction"].values()),{},{"G"},{},{},verified_finals={"G"},verified_results=result)["G-review"]["state"],"waiting_media")
            b=select(root,led,[],due,a,{})
            self.assertEqual(b["batch"][0]["phase"],"postgame")
            self.assertEqual(build(root,led,{},due)["tasks"]["p-review"]["state"],"due")
            late=ledger({"p":(p,"2026-11-27T22:40:00Z")},{"G":(r,"2026-11-28T04:00:00Z")})
            self.assertEqual(select(root,late,[],"2026-11-28T04:00:00Z",{"dispatched":{}},{})["batch"][0]["phase"],"postgame")

    def test_dense_seven_games_and_partial_completion_retry(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);b=book(*(game(str(i),"2026-11-28T00:40:00Z") for i in range(7)))
            a=select(root,ledger(),[b],AT,{"dispatched":{}},{})
            self.assertEqual(len(a["batch"]),7)
            self.assertTrue(a["capacity"]["dense_slate"])
            self.assertEqual(a["capacity"]["initial_window_minutes"],120)
            self.assertEqual([x["attempt"] for x in a["batch"]],[1]*7)
            self.assertFalse(select(root,ledger(),[b],"2026-11-27T23:10:00Z",a,{})["batch"])
            completed={str(i):(pred(str(i),str(i)),"2026-11-27T23:20:00Z") for i in range(5)}
            retry=select(root,ledger(completed),[b],"2026-11-27T23:30:00Z",a,{})
            self.assertEqual([(x["game_id"],x["attempt"]) for x in retry["batch"]],[("5",2),("6",2)])
            self.assertFalse(select(root,ledger(completed),[b],"2026-11-27T23:45:00Z",retry,{})["batch"])
            self.assertEqual(retry["reconciliation"]["daily"]["2026-11-28"]["frozen"],5)
            final=select(root,ledger(completed),[b],"2026-11-28T00:40:00Z",retry,{})
            # Fresh schedule required; renew the mock book for the actual start.
            b["retrieved_at_utc"]="2026-11-28T00:35:00Z"
            final=select(root,ledger(completed),[b],"2026-11-28T00:40:00Z",retry,{})
            self.assertFalse(final["batch"])
            self.assertEqual(final["reconciliation"]["daily"]["2026-11-28"]["missed"],2)

    def test_active_lease_and_pending_import_suppress_retry(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);b=book(game("A","2026-11-28T00:00:00Z"),game("B","2026-11-28T00:00:00Z"))
            a=select(root,ledger(),[b],AT,{"dispatched":{}},{})
            path=root/"jobs/claims/A-initial.json";path.parent.mkdir(parents=True)
            path.write_text(json.dumps({"task_id":"A-initial","owner":"worker","claimed_at_utc":"2026-11-27T23:05:00Z","expires_at_utc":"2026-11-27T23:55:00Z"}))
            req={"x":{"kind":"prediction","game_id":"B","state":"pending","id":"p"}}
            r=select(root,ledger(),[b],"2026-11-27T23:30:00Z",a,req)
            self.assertFalse(r["batch"])
            self.assertEqual(r["reconciliation"]["phases"]["A:pregame"]["status"],"claimed")
            self.assertEqual(r["reconciliation"]["phases"]["B:pregame"]["status"],"pending_import")

    def test_valid_no_change_receipt_and_blocked_outcome(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);b=book(game("A","2026-11-27T23:20:00Z"))
            led=ledger({"p":(pred("A","p"),"2026-11-27T22:40:00Z")})
            a=select(root,led,[b],AT,{"dispatched":{}},{})
            row=a["batch"][0]
            path=root/row["outcome_path"];path.parent.mkdir(parents=True)
            payload={"dispatch_key":row["dispatch_key"],"attempt":1,"checked_at_utc":"2026-11-27T23:03:00Z","status":"no_material_change","reason":"Checked availability","prediction_ids":["p"],"source_urls":["https://example.org/official"]}
            path.write_text(json.dumps(payload))
            r=select(root,led,[b],"2026-11-27T23:11:00Z",a,{})
            self.assertFalse(r["batch"])
            self.assertEqual(r["reconciliation"]["phases"]["A:pretip"]["status"],"checked_no_change")
            payload["prediction_ids"]=["wrong"];path.write_text(json.dumps(payload))
            r=select(root,led,[b],"2026-11-27T23:11:00Z",a,{})
            self.assertEqual(r["batch"][0]["attempt"],2)
            payload.update(status="blocked_source",reason="No authorized refresh")
            path.write_text(json.dumps(payload))
            r=select(root,led,[b],"2026-11-27T23:11:00Z",a,{})
            self.assertFalse(r["batch"])
            self.assertEqual(r["reconciliation"]["phases"]["A:pretip"]["status"],"blocked_source")

    def test_review_priority_and_retry(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);p=pred("G","p");r={"game_id":"G","home_team":"NYK","away_team":"MIA","actual_tipoff_utc":"2026-11-27T20:00:00Z","final_at_utc":"2026-11-27T21:00:00Z"}
            led=ledger({"p":(p,"2026-11-27T19:40:00Z")},{"G":(r,"2026-11-27T22:00:00Z")})
            b=book(*(game(str(i),"2026-11-28T00:40:00Z") for i in range(4)))
            a=select(root,led,[b],AT,{"dispatched":{}},{})
            self.assertEqual(len(a["batch"]),4)
            self.assertEqual(a["reconciliation"]["phases"]["G:postgame"]["status"],"deferred_for_pregame")
            v=select(root,led,[],AT,{"dispatched":{}},{})
            self.assertEqual(v["batch"][0]["phase"],"postgame")
            self.assertFalse(select(root,led,[],"2026-11-27T23:40:00Z",v,{})["batch"])
            retry=select(root,led,[],"2026-11-28T00:05:00Z",v,{})
            self.assertEqual(retry["batch"][0]["attempt"],2)

    def test_matching_import_failure_only_blocks_unrecoverable(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);b=book(game("A","2026-11-28T00:00:00Z"))
            a=select(root,ledger(),[b],AT,{"dispatched":{}},{})
            path=root/"inbox/x.json";path.parent.mkdir(parents=True)
            path.write_text(json.dumps({"data":{"prediction_created_at_utc":"2026-11-27T23:08:00Z"}}))
            req={"x.json":{"kind":"prediction","game_id":"A","state":"failed","id":"p","classification":"source_blocked","error":"Original source stale"}}
            r=select(root,ledger(),[b],"2026-11-27T23:30:00Z",a,req)
            self.assertFalse(r["batch"])
            self.assertEqual(r["reconciliation"]["phases"]["A:pregame"]["status"],"blocked_source")
            req["x.json"].update(classification="terminal",error="Inactive version")
            self.assertEqual(select(root,ledger(),[b],"2026-11-27T23:30:00Z",a,req)["batch"][0]["attempt"],2)

    def test_strict_packet_preflight_blocks_missing_stale_and_degraded(self):
        from warehouse import profile,prepare_packet,packet_file,save_once,digest
        from research_brief import make_brief,CORE_SOURCES,full_packet_status
        from records import encode
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);g=game("A","2026-11-28T00:00:00Z");b=book(g)
            def write(path,value):
                x=root/path;x.parent.mkdir(parents=True,exist_ok=True);x.write_bytes(encode(value))
            write("config/research_pipeline.json",{})
            write("config/warehouse.json",{"max_packet_age_hours":36})
            def run(prior=None,at=AT):
                return select(root,ledger(),[b],at,prior or {"dispatched":{}},{})
            self.assertEqual(run()["reconciliation"]["phases"]["A:pregame"]["reason"],"blocked_missing_packet_or_brief")
            profiles={t:profile({},[],t,"2026-11-27") for t in ("MIA","NYK")}
            def publish(sources,stamp,generated=AT,degraded=False,shot_gap=False):
                p=prepare_packet(g,profiles,{s:{"retrieved_at_utc":stamp} for s in sources},generated,{})
                if degraded:p["degraded_web_fallback"]={"excluded":True}
                if shot_gap:p["dual_source_quality"]={"team_issues":{"MIA":["offense shot coverage"]},"blockers":[]}
                item=packet_file(root,p);brief=make_brief(p,item["sha256"]);path="research_briefs/A/"+item["sha256"]+".json"
                save_once(root/path,brief)
                write("warehouse/research_index.json",{"games":{"A":{"packet":item,"path":path,"sha256":digest(encode(brief))}}})
                return p
            publish(CORE_SOURCES,"2026-11-25T01:00:00Z")
            self.assertEqual(run()["reconciliation"]["phases"]["A:pregame"]["reason"],"blocked_stale_sources")
            publish([],AT,degraded=True)
            self.assertEqual(run()["reconciliation"]["phases"]["A:pregame"]["reason"],"blocked_degraded_packet")
            publish(CORE_SOURCES[:-1],AT)
            self.assertEqual(run()["reconciliation"]["phases"]["A:pregame"]["reason"],"blocked_missing_core_sources")
            publish(CORE_SOURCES,AT,shot_gap=True)
            a=run();self.assertEqual(len(a["batch"]),1)
            row=a["batch"][0]
            write(row["outcome_path"],{"dispatch_key":row["dispatch_key"],"attempt":1,"checked_at_utc":"2026-11-27T23:05:00Z","status":"blocked_source","reason":"source temporarily unavailable"})
            self.assertEqual(run(a,"2026-11-27T23:10:00Z")["batch"],[])
            publish(CORE_SOURCES,"2026-11-27T23:08:00Z",generated="2026-11-27T23:09:00Z")
            self.assertEqual(run(a,"2026-11-27T23:10:00Z")["batch"][0]["attempt"],2)
