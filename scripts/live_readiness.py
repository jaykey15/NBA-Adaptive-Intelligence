"""Read-time live evidence gate; no network, model fitting, new schedule or ledger writes."""
import argparse,json
from pathlib import Path
from providers import instant,STAMP
from livegame import rows
from records import PROJECT,read

def readiness(obs,asof,max_age=300):
    o=obs or {}
    answer={"as_of_utc":asof,"observation_id":o.get("observation_id"),"retrieved_at_utc":o.get("retrieved_at_utc"),
            "source_event_time_utc":o.get("source_event_time_utc"),"retrieval_age_seconds":None,"event_age_seconds":None,
            "max_age_seconds":max_age,"status":"missing","usable_for_current_live_analysis":False}
    if not o:return answer
    try:
        at=instant(asof);r=instant(o["retrieved_at_utc"])
        a=(at-r).total_seconds();answer["retrieval_age_seconds"]=a
        source=o.get("source_event_time_utc")
        e=(at-instant(source)).total_seconds() if source else None
        answer["event_age_seconds"]=e
        if a<0 or (e is not None and e<a):status="invalid_chronology"
        elif o.get("synthetic"):status="synthetic"
        elif o.get("game_status")!=2:status="not_live"
        elif a>max_age or (e is not None and e>max_age):status="stale"
        elif o.get("data_quality") or e is None:status="degraded"
        else:status="fresh"
        answer.update(status=status,usable_for_current_live_analysis=status=="fresh")
    except (ValueError,TypeError,KeyError,OverflowError):
        answer["status"]="invalid_chronology"
    return answer

def current_checkpoint(obs,forecast,gate):
    # A previous checkpoint remains valid history, never a current win probability.
    return bool(forecast and obs and gate["usable_for_current_live_analysis"] and
                forecast.get("current_observation_id")==obs.get("observation_id") and
                forecast.get("game_id")==obs.get("game_id"))

def current_report(root=PROJECT,asof=None):
    asof=asof or STAMP();cfg=read(root/"config/operations.json")
    latest={}
    for o in rows(root/"live/observations"):
        if o.get("synthetic"):continue
        gid=o["game_id"];t=instant(o["retrieved_at_utc"])
        if t>instant(asof):continue
        if gid not in latest or t>instant(latest[gid]["retrieved_at_utc"]):latest[gid]=o
    forecasts={}
    for f in rows(root/"live/forecasts"):
        if instant(f["generated_at_utc"])<=instant(asof):
            gid=f["game_id"]
            if gid not in forecasts or instant(f["generated_at_utc"])>instant(forecasts[gid]["generated_at_utc"]):forecasts[gid]=f
    out={}
    for gid,o in latest.items():
        if o.get("game_status")!=2:continue
        gate=readiness(o,asof,cfg["stale_seconds"]);f=forecasts.get(gid)
        out[gid]={"gate":gate,"last_observed_score":{s:o["sides"][s]["score"] for s in ("home","away")},
                  "last_observed_period":o["period"],"last_observed_clock":o["game_clock"],
                  "checkpoint_is_current":current_checkpoint(o,f,gate),
                  "latest_checkpoint":f,
                  "required_action":"independently verify current score/clock and sources before current analysis" if not gate["usable_for_current_live_analysis"] else "verify live scoreboard before presenting current judgment"}
    return {"as_of_utc":asof,"games":out,"note":"Historical snapshots are not live scores. No probabilities inferred, no formal score changes."}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--as-of");a=p.parse_args()
    print(json.dumps(current_report(asof=a.as_of),ensure_ascii=False,indent=2,allow_nan=False))
