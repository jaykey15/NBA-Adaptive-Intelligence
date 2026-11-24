"""Validate the live archive independently of the pregame scorecard."""
from records import Ledger,PROJECT,read,require
from providers import instant
from livegame import rows,ident


def check(root=PROJECT):
    ledger=Ledger(root).load()
    observations,latest,versions,alerts,checkpoints={},{},{},set(),set()
    for o in rows(root/"live/observations"):
        gid,oid=o["game_id"],o["observation_id"]
        t=instant(o["retrieved_at_utc"])
        require(not o.get("synthetic") and oid not in observations and
                o.get("previous_observation_id")==latest.get(gid),"Broken live observation chain")
        require(o["sources"] and all(instant(s["retrieved_at_utc"])<=t for s in o["sources"]),"Future observation input")
        require(not o["source_event_time_utc"] or instant(o["source_event_time_utc"])<=t,"Future event time")
        latest[gid]=oid; observations[oid]=o
    for e in rows(root/"live/events"):
        require(not e.get("synthetic"),"Synthetic event in production")
        if "event_id" in e:
            require(e["event_id"].startswith(e["game_id"]+":") and e["supersedes"]==versions.get(e["event_id"]),"Broken action revision chain")
            require(e["revision"]==ident(e.get("same_fetch_variants") or [e["action"]]),"Changed action")
            versions[e["event_id"]]=e["revision"]
        else:
            require(e["alert_id"] not in alerts and observations[e["observation_id"]]["game_id"]==e["game_id"],"Unlinked alert")
            alerts.add(e["alert_id"])
    for f in rows(root/"live/forecasts"):
        o=observations[f["current_observation_id"]]
        p,receipt=ledger.rows["prediction"][f["pregame_prediction_id"]]
        key=(f["pregame_prediction_id"],f.get("checkpoint",f["period"]))
        require(not f.get("synthetic") and key not in checkpoints and p["game_id"]==o["game_id"]==f["game_id"] and
                instant(receipt)<instant(p["scheduled_tipoff_utc"]) and o["game_status"]==2 and not o["data_quality"] and
                instant(receipt)<=instant(o["retrieved_at_utc"])<=instant(f["data_cutoff_utc"])<=instant(f["generated_at_utc"]),
                "Ineligible or duplicate live forecast")
        require(0<=f["current_home_probability"]<=1 and 0<=f["score_time_baseline"]<=1,"Invalid live probability")
        checkpoints.add(key)
    from courtside import decisions
    decisions(root)
    print(f"Live archive verified: {len(observations)} observations, {len(versions)} action IDs, {len(checkpoints)} forecasts")


if __name__=="__main__":
    check()
