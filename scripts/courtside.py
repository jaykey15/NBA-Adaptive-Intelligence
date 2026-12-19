"""Private cloud tick. Discovery also accepts timestamped copies of official feeds."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from pathlib import Path
import json
import os
import tempfile
from zoneinfo import ZoneInfo

from providers import BOARD, SCHEDULE, STAMP, Feed, endpoint, instant
from slate import jobs, parse_schedule, reconcile
from livegame import ident,batch, event_changes, forecast, observe, rows
from records import Ledger, PROJECT, encode, read


def save(path, data):
    path.parent.mkdir(parents=True,exist_ok=True)
    raw=encode(data)
    if not path.exists() or raw!=path.read_bytes():
        with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as out:
            out.write(raw)
        Path(out.name).replace(path)


def existing(path, fallback):
    return read(path) if path.exists() else fallback


def fetch_optional(feed,url,ttl,errors):
    try:
        return feed.get(url,ttl)
    except (ValueError,OSError,KeyError,TypeError) as exc:
        errors.append(f"{url}: {exc}")
        return None


def game_feed(feed,kind,g,errors,ttl=15):
    url=endpoint(kind,g["game_id"])
    first=fetch_optional(feed,url,ttl,errors)
    if first:
        return first
    from dayfeed import walk
    suffix="box-score" if kind=="box" else "play-by-play"
    slug=f"{g['away_team'].lower()}-vs-{g['home_team'].lower()}-{g['game_id']}"
    page=fetch_optional(feed,"https://www.nba.com/game/"+slug+"/"+suffix,ttl,errors)
    if page:
        for node in walk(page["payload"]):
            if str(node.get("gameId"))!=g["game_id"]:
                continue
            if (kind=="box" and all(k in node for k in ("homeTeam","awayTeam","gameStatus","period"))
                    and "players" in node["homeTeam"]) or (kind=="pbp" and isinstance(node.get("actions"),list)):
                return dict(page,payload={"game":node})
        errors.append(f"{slug}: official page lacks {kind} detail")
    return None


def retry_live_pair(feed,g,board,box,pbp,current,issues,max_age):
    """One bounded refresh of a real live box/PBP disagreement, never retry a final or missing feed."""
    if (not box or not pbp or current.get("game_status")!=2 or
        not set(current.get("data_quality",[])) <= {"box_pbp_disagree","unknown_or_stale_event_time"} or
        not current.get("data_quality")):
        return box,pbp,current
    # Refresh only the already successful public endpoints; do not repeat denied CDN requests.
    # The normal adapter retains exact retrieval timestamps; zero TTL bypasses local cache.
    from dayfeed import walk
    def refresh(kind,old):
        fresh=fetch_optional(feed,old["source_url"],0,issues)
        if not fresh:return None
        payload=fresh["payload"]
        if isinstance(payload.get("game"),dict):return fresh
        for node in walk(payload):
            if str(node.get("gameId"))!=g["game_id"]:continue
            if (kind=="box" and all(k in node for k in ("homeTeam","awayTeam","gameStatus","period"))
                and "players" in node["homeTeam"]) or (kind=="pbp" and isinstance(node.get("actions"),list)):
                return dict(fresh,payload={"game":node})
        return None
    try:
        b=refresh("box",box);p=refresh("pbp",pbp)
        if b and p:
            candidate=observe(g,board,b,p,STAMP(),max_age)
            if (not candidate["data_quality"] and candidate["game_status"]==2 and
                candidate["source_event_time_utc"] and
                (not current.get("source_event_time_utc") or
                 instant(candidate["source_event_time_utc"])>=instant(current["source_event_time_utc"]))):
                issues.append(g["game_id"]+" live pair refreshed once; consistent")
                return b,p,candidate
    except (ValueError,TypeError,KeyError,AttributeError,IndexError,OSError) as exc:
        issues.append(g["game_id"]+" bounded live refresh: "+str(exc))
    issues.append(g["game_id"]+" live pair still degraded; no further refresh this tick")
    return box,pbp,current


def final_data(feed,g,box,pbp,issues):
    from result_capture import official_result
    try:
        return official_result(g,box,pbp)
    except ValueError as exc:
        if "jumpball and game end" not in str(exc) or not g.get("espn_event_id"): raise
        url="https://site.api.espn.com/apis/site/v2/sports/basketball/nba/summary?event="+g["espn_event_id"]
        secondary=fetch_optional(feed,url,15,issues)
        from final_clock import game_clock_evidence
        clock=game_clock_evidence(g,box,pbp,secondary)
        if not clock: raise
        return official_result(g,box,pbp,clock)


def discover(root, day, cfg, stamp, feeds, errors):
    dest=root/"schedules"/(day+".json")
    old=existing(dest,{"games":{}})
    for envelope in feeds:
        if envelope is None: continue
        try:
            if instant(envelope["retrieved_at_utc"])>instant(STAMP()):
                raise ValueError("Future schedule retrieval")
            games,all_games=parse_schedule(envelope,day,cfg["timezone"])
            reconciled=reconcile(old["games"],games,all_games)
            if (reconciled==old["games"] and old.get("source_url")==envelope["source_url"]
                    and old.get("retrieved_at_utc") and instant(envelope["retrieved_at_utc"])<=instant(old["retrieved_at_utc"])):
                return old
            book={"research_date":day,"timezone":cfg["timezone"],"games":reconciled,
                  "source_url":envelope["source_url"],"source_references":envelope.get("source_references",[envelope["source_url"]]),"retrieved_at_utc":envelope["retrieved_at_utc"]}
            for gid,g in reconciled.items():
                prior=old["games"].get(gid)
                if prior and prior["scheduled_tipoff_utc"]!=g["scheduled_tipoff_utc"]:
                    revision={"game_id":gid,"from_utc":prior["scheduled_tipoff_utc"],"to_utc":g["scheduled_tipoff_utc"],
                              "source_url":book["source_url"],"retrieved_at_utc":book["retrieved_at_utc"]}
                    save(root/"schedules/revisions"/gid/(ident(revision)+".json"),revision)
            save(dest,book)
            return book
        except (ValueError,KeyError,TypeError) as exc:
            errors.append(f"{day} {envelope.get('source_url')}: {exc}")
    errors.append(day+" no current schedule; retaining previous coverage")
    return dict(old,coverage_stale=True)


def decisions(root):
    result={}
    for f in (root/"jobs/decisions").glob("*.json"):
        d=read(f)
        if (f.stem!=f"{d['game_id']}-{d['phase']}" or d["phase"] not in ("initial","injury","lineup") or
            d["action"]!="abstain" or not d["reason"].strip() or not d["gaps"]):
            raise ValueError("Invalid abstention "+f.name)
        result[f.stem]=d
    return result


def tick(root, cfg, feed, schedule_copy=None, probe=False):
    stamp=STAMP()
    at=instant(stamp)
    zone=ZoneInfo(cfg["timezone"])
    today=at.astimezone(zone).date()
    errors=[]
    if schedule_copy:
        envelopes=[read(schedule_copy)]
        if envelopes[0]["source_url"] not in SCHEDULE or envelopes[0].get("synthetic"):
            raise ValueError("Expected dated official schedule envelope")
    else:
        envelopes=[]
    def candidates(day):
        yield from envelopes
        if not schedule_copy:
            for url in SCHEDULE[len(envelopes):]:
                e=fetch_optional(feed,url,1800,errors)
                envelopes.append(e)
                yield e
            from dayfeed import daily
            try:
                yield daily(feed,day,cfg["timezone"])
            except (KeyError,ValueError,TypeError,OSError) as exc:
                errors.append(f"{day} NBA/ESPN reconciliation: {exc}")
    books={}
    # Yesterday is retained for final/corrections across midnight. The two
    # older days are refreshed too: after a courtside outage their books
    # would otherwise keep pre-tip statuses forever, which blocks the
    # warehouse recent-schedule coverage gate. Jobs are still only
    # generated for yesterday/today/tomorrow below.
    for offset in (-3,-2,-1,0,1):
        day=(today+timedelta(days=offset)).isoformat()
        books[day]=discover(root,day,cfg,stamp if schedule_copy else STAMP(),candidates(day),errors)
    ledger=Ledger(root)
    ledger.load()
    preds=list(ledger.rows["prediction"].values())
    all_games={gid:g for b in books.values() for gid,g in b["games"].items() if not g.get("disposition")}
    known=list(rows(root/"live/observations"))
    ev=list(rows(root/"live/events"))
    fcs=list(rows(root/"live/forecasts"))
    latest={o["game_id"]:o for o in known}
    from operational_handoff import capture_due
    from shadow_feedback import shadow_targets
    # A frozen shadow needs a verified result even without a formal AI prediction.
    from unscored_live import targets as unscored_targets
    predicted_ids={d["game_id"] for d,_ in preds}|set(shadow_targets(root,at.isoformat()))|set(unscored_targets(root,at.isoformat()))
    # A reported final is not a verified result. Retain missing-result games for bounded retries.
    for file in sorted((root/"schedules").glob("????-??-??.json")):
        if not (today-timedelta(days=3)).isoformat() <= file.stem <= today.isoformat():
            continue
        for gid,g in read(file)["games"].items():
            if gid in predicted_ids and gid not in ledger.rows["result"] and not g.get("disposition"):
                all_games.setdefault(gid,g)
    active=[g for gid,g in all_games.items() if capture_due(g,at,latest.get(gid),gid in predicted_ids,
                     gid in ledger.rows["result"],cfg)]
    boardfeed=fetch_optional(feed,BOARD,15,errors) if active else None
    board={str(g["gameId"]):g for g in ((boardfeed or {}).get("payload",{}).get("scoreboard",{}).get("games") or [])}
    prev_events={e["event_id"]:e["revision"] for e in ev if "event_id" in e}
    def capture(g):
        local=[]
        gid=g["game_id"]
        box=game_feed(feed,"box",g,local)
        pbp=game_feed(feed,"pbp",g,local)
        try:
            if not box and gid not in board and g.get("espn_event_id"):
                from operations_health import secondary_observation
                url="https://site.api.espn.com/apis/site/v2/sports/basketball/nba/summary?event="+g["espn_event_id"]
                summary=fetch_optional(feed,url,15,local)
                if summary:
                    partial=secondary_observation(g,summary,STAMP(),cfg["stale_seconds"])
                    return partial,[],local,None
            current=observe(g,board.get(gid),box,pbp,STAMP(),cfg["stale_seconds"])
            if current["game_status"]==2 and "unknown_or_stale_event_time" in current["data_quality"] and g.get("espn_event_id"):
                url="https://site.api.espn.com/apis/site/v2/sports/basketball/nba/summary?event="+g["espn_event_id"]
                summary=fetch_optional(feed,url,15,local)
                if summary:
                    from clock_source import align
                    current=observe(g,board.get(gid),box,pbp,STAMP(),cfg["stale_seconds"])
                    if align(current,summary,g):
                        if current["lag_seconds"]<=cfg["stale_seconds"]:
                            current["data_quality"].remove("unknown_or_stale_event_time")
                        current["observation_id"]=ident([current["observation_id"],current["clock_evidence"],current["data_quality"]])
            # Recover a transient mismatch without a new workflow, AI call, or wait loop.
            box,pbp,current=retry_live_pair(feed,g,board.get(gid),box,pbp,current,local,cfg["stale_seconds"])
            actions=pbp["payload"]["game"]["actions"] if pbp else None
            events=event_changes(gid,actions,prev_events,pbp)
            proposal=None
            if current["game_status"]==3 and box and pbp and gid in predicted_ids:
                try:
                    proposal=final_data(feed,g,box,pbp,local)
                except (ValueError,TypeError,KeyError) as exc:
                    local.append(f"{gid} pending final verification: {exc}")
            return current,events,local,proposal
        except (ValueError,KeyError,TypeError,IndexError) as exc:
            return None,[],local+[f"{gid}: {exc}"],None
    newobs,newevents,newfc,newdynamic=[],[],[],[]
    seen_checkpoints={(f["pregame_prediction_id"],f.get("checkpoint",f["period"])) for f in fcs}
    with ThreadPoolExecutor(max_workers=cfg["max_workers"]) as pool:
        for obs,events,issues,result in pool.map(capture,active):
            if result:
                gid=result["game_id"]
                if gid not in ledger.rows["result"]:
                    try:
                        ledger.put("result",result)
                        from analytics import refresh
                        refresh(ledger)
                    except (ValueError,KeyError,OSError) as exc:
                        errors.append(f"{gid} final admission: {exc}")
                elif result["final_score"]!=ledger.rows["result"][gid][0]["final_score"]:
                    errors.append(f"{gid} official final correction: review required; original result retained")
            errors.extend(issues)
            newevents.extend(events)
            if not obs: continue
            gid=obs["game_id"]
            prior=latest.get(gid,{})
            content_id=obs["observation_id"]
            if prior.get("content_digest",prior.get("observation_id"))==content_id: continue
            obs["content_digest"]=content_id
            obs["observation_id"]=ident([content_id,prior.get("observation_id"),obs["retrieved_at_utc"]])
            if prior.get("game_status")==3 and obs["game_status"]!=3:
                errors.append(gid+" regressing status after final"); continue
            obs["previous_observation_id"]=prior.get("observation_id")
            newobs.append(obs)
            latest[gid]=obs
            eligible=[(d,t) for d,t in preds if d["game_id"]==gid and
                      instant(t)<min(instant(all_games[gid]["scheduled_tipoff_utc"]),instant(obs["retrieved_at_utc"])) and
                      d.get("research",{}).get("variant")!="challenger"]
            d=f=None
            if eligible:
                d,_=max(eligible,key=lambda pair:instant(pair[1]))
                prev=next((x for x in reversed(known) if x["game_id"]==gid and x["game_status"]==2 and
                           x["period"]<obs["period"] and not x["data_quality"]),None) if obs["period"] else None
                f=forecast(d,obs,prev,STAMP())
                if f and (d["prediction_id"],f["checkpoint"]) not in seen_checkpoints:
                    newfc.append(f)
                    shadow_cfg=root/"config/totals_live_v185.json"
                    if shadow_cfg.exists():
                        from live_dynamic import build as dynamic_build
                        shadow=dynamic_build(d,obs,STAMP(),read(shadow_cfg)["live"])
                        if shadow:newdynamic.append(shadow)
            from court_alerts import watches
            newevents.extend(watches(obs,prior,d,f))
    if probe:
        completed=[g for g in all_games.values() if g["status_code"]==3]
        if completed:
            from replay_nba import replay
            try:
                replay(feed,max(completed,key=lambda g:g["scheduled_tipoff_utc"]),root)
            except (ValueError,TypeError,KeyError,OSError) as exc:
                errors.append(f"Historical replay: {exc}")
    stop=STAMP()
    for name,items in (("observations",newobs),("events",newevents),("forecasts",newfc),("dynamic_v185",newdynamic)):
        batch(root/"live"/name,items,stop)
    finals=set(ledger.rows["result"])|{gid for gid,o in latest.items() if o["game_status"]==3}
    notices=decisions(root)
    job_floor=(today-timedelta(days=1)).isoformat()
    for day,b in books.items():
        if day<job_floor or "source_url" not in b: continue
        path=root/"jobs"/(day+".json")
        queue=jobs(b["games"],at,preds,ledger.rows["review"],finals,existing(path,{}),notices,verified_finals=set(ledger.rows["result"]),verified_results=ledger.rows["result"])
        save(path,queue)
    from api_research import service
    outcomes=service(root,ledger,books,cfg,feed) if cfg.get("enable_paid_api",False) else []
    if outcomes:
        ledger.load()
        for day,b in books.items():
            if day<job_floor or "source_url" not in b: continue
            path=root/"jobs"/(day+".json")
            save(path,jobs(b["games"],instant(STAMP()),list(ledger.rows["prediction"].values()),ledger.rows["review"],
                           finals,existing(path,{}),decisions(root),verified_finals=set(ledger.rows["result"]),verified_results=ledger.rows["result"]))
    recovery = {"status":"off"}
    if os.getenv("NBA_PACKET_RECOVERY") == "1" and not schedule_copy:
        from packet_recovery import recover
        excluded = finals | {p["game_id"] for p,_ in preds if not p.get("synthetic")
                             and p.get("research",{}).get("variant","production")=="production"}
        recovery = recover(root,books,excluded,STAMP())
        if recovery["status"] in ("blocked","cooldown","disabled","unavailable"):
            errors.append("Stale pregame sources: "+recovery["status"])
            print("::warning::Stale pregame sources. See packet_recovery in latest.json")
    from court_report import publish
    publish(root,books,ledger,latest,fcs+newfc)
    run={"api_outcomes":outcomes,"checked_at_utc":STAMP(),"run_id":os.getenv("GITHUB_RUN_ID"),"games_by_date":{k:len(v["games"]) if "source_url" in v else None for k,v in books.items() if k>=job_floor},
         "archive_games_by_date":{k:len(v["games"]) if "source_url" in v else None for k,v in books.items() if k<job_floor},
         "stale_dates":[k for k,v in books.items() if v.get("coverage_stale") and k>=job_floor],
         "stale_archive_dates":[k for k,v in books.items() if v.get("coverage_stale") and k<job_floor],"active_games":len(active),"new_observations":len(newobs),"new_events":len(newevents),
         "new_forecasts":len(newfc),"issues":errors,"schedule_urls_attempted":[e["source_url"] for e in envelopes if e]}
    from operations_health import health
    queues=[existing(root/"jobs"/(day+".json"),{}) for day in books if day>=job_floor]
    run["packet_recovery"]=recovery
    run["trigger"]=os.getenv("GITHUB_EVENT_NAME","local")
    run["health"]=health(run,books,active,latest,queues,cfg,api_configured=bool(cfg.get("enable_paid_api",False) and os.getenv("NBA_RESEARCH_MODEL") and os.getenv("OPENAI_API_KEY")))
    save(root/"reports/automation/latest.json",run)
    print(json.dumps(run,ensure_ascii=False))
    return run


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--schedule-copy",type=Path)
    p.add_argument("--probe",action="store_true")
    p.add_argument("--burst-minutes",type=int,choices=range(0,16),default=0)
    p.add_argument("--worker",action="store_true")
    args=p.parse_args()
    cfg=read(PROJECT/"config/operations.json")
    feed=Feed(Path(tempfile.gettempdir())/"nba-adaptive-feed",cfg["timeout_seconds"],cfg["request_spacing_seconds"])
    import time
    until=time.monotonic()+args.burst_minutes*60
    while True:
        run=tick(PROJECT,cfg,feed,args.schedule_copy,args.probe)
        if not args.worker and (time.monotonic()>=until or not run["active_games"]): break
        delay=max(15,cfg["poll_seconds"]) if run["active_games"] else 300
        time.sleep(delay if args.worker else min(delay,max(0,until-time.monotonic())))
    if run["stale_dates"] or any(v is None for v in run["games_by_date"].values()): raise SystemExit(2)


if __name__=="__main__":
    main()
