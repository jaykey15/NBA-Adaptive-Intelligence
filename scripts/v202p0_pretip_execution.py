"""Same registered source capture; use the roster parser already verified in the P0 probe.
Normalize UTC offsets with instant(), and verify the ESPN fixture ID.
"""
import argparse,json,re,time
from datetime import timedelta
from records import PROJECT,read,require,now,utc
from v201_injury_and_metadata import blob_sha,header
from v202b1_capture_pilot import fetch,pdf_candidates,ET
from dayfeed import daily
from player_availability_table_v1921 import table_rows
from player_availability_v1921_retry2 import namekey
from v202p0_capture_cutoff import roster
from providers import instant
def capture(c,lead=None):
    f=c["fixture"];started=utc(now());cutoff=None
    if lead is not None:
        z=next(x for x in c["cutoffs"] if x["lead"]==lead);cutoff=utc(z["cutoff_utc"])
        require(utc(z["earliest_capture_utc"])<=started<cutoff,"capture window missed; no backfill")
        require(cutoff==utc(f["scheduled_tipoff_utc"])-timedelta(minutes=lead),"cutoff identity")
    out={"version":c["version"],"fixture":f,"lead_minutes":lead,"cutoff_utc":cutoff.isoformat().replace("+00:00","Z") if cutoff else None,"started_at_utc":now(),"sources":{},"errors":{},"rosters":{},"injury":None,"actual_tip_verified":False,"eligible_for_scoring":False,"forecast_created":False,"publication_time_verified":False,"raw_rows_persisted":0,"production_active":False}
    cap=c["source_limits"]["max_page_bytes"]
    class Feed:
        def __init__(self):self.receipts=[]
        def get(self,url,ttl=0):
            require(url in c["schedule"].values(),"schedule URL scope")
            raw,rec=fetch(url,cap,{"www.nba.com","nba.com","site.api.espn.com"});self.receipts.append(rec)
            if url==c["schedule"]["NBA"]:
                m=re.search(rb'<script[^>]+id="__NEXT_DATA__"[^>]*>(.*?)</script>',raw,re.S)
                require(m is not None,"no structured dated NBA page");raw=m[1]
            return {**rec,"payload":json.loads(raw)}
    try:
        feed=Feed();d=daily(feed,f["game_day_et"],"America/New_York")
        match=[g for g in d["payload"]["gameDates"][0]["games"] if g["gameId"]==f["game_id"]]
        require(len(match)==1,"fixture missing")
        g=match[0]
        require(g["homeTeam"]["teamTricode"]==f["home_team"] and g["awayTeam"]["teamTricode"]==f["away_team"] and g["gameStatus"]==1,"fixture not same pregame")
        require(instant(g["gameDateTimeUTC"])==utc(f["scheduled_tipoff_utc"]) and str(g["espn_event_id"])==f["espn_event_id"],"schedule changed: cancel registered cutoff")
        out["sources"]["schedule"]=feed.receipts
    except Exception as e:out["errors"]["schedule"]=str(e)[:200]
    if not out["sources"].get("schedule"):
        out.update(status="fixture_unverified_no_capture",created_at_utc=now(),all_required_sources_present=False,registered_cutoff_capture_complete=False)
        return out
    for t,url in c["roster_pages"].items():
        try:
            raw,rec=fetch(url,cap,{"www.nba.com","nba.com"})
            out["sources"]["roster_"+t]=rec
            out["rosters"][t]=roster(raw)
        except Exception as e:out["errors"]["roster_"+t]=str(e)[:200]
    try:
        raw,rec=fetch(c["injury_index"],cap,{"www.nba.com","nba.com"})
        out["sources"]["injury_index"]=rec
        urls=pdf_candidates(raw,utc(rec["retrieved_at_utc"]),set(c["injury_hosts"]))
        require(urls,"no linked current report")
        # Original trajectory encoding uses the latest AND previous league report.
        # Only explicitly linked versions observed before this same cutoff.
        roster_keys={}
        for t,rr in out["rosters"].items():
            for q in rr:roster_keys.setdefault((t,namekey(q["name"])),set()).add(q["person_id"])
        versions=[]
        for i,url in enumerate(urls[:c["source_limits"]["max_pdfs_per_capture"]]):
            if cutoff is not None:require(utc(now())<cutoff,"cutoff elapsed during trajectory capture")
            raw,rec=fetch(url,c["source_limits"]["max_pdf_bytes"],set(c["injury_hosts"]))
            at=utc(rec["retrieved_at_utc"]);printed=header(raw).replace(tzinfo=ET)
            require(printed<=at and (cutoff is None or at<=cutoff),"late or invalid report")
            rec["printed_report_time_et"]=printed.isoformat()
            out["sources"]["injury_pdf" if i==0 else "injury_pdf_previous"]=rec
            if cutoff is not None and cutoff-printed>timedelta(hours=24):continue
            if versions:require(printed<instant(versions[-1]["printed_report_time_et"]),"report versions not distinct and descending")
            rows,unknown,clocks,headers=table_rows(raw,f["away_team"]+"@"+f["home_team"],f["game_day_et"],f["team_names"])
            statuses=[];unlinked=0
            for (t,n,st),v in sorted(rows.items()):
                ids=roster_keys.get((t,n),set());pid=next(iter(ids)) if len(ids)==1 else None
                if n and pid is None:unlinked+=1
                statuses.append({"team":t,"player_key":n or None,"status":st,"count":v,"person_id":pid})
            q={"printed_report_time_et":printed.isoformat(),"retrieved_at_utc":rec["retrieved_at_utc"],"statuses":statuses,"unknown_cells":unknown,"printed_clocks":clocks,"both_teams_present":{t for t,n,st in rows}=={f["home_team"],f["away_team"]},"not_submitted":any(st=="NOT YET SUBMITTED" for t,n,st in rows),"unlisted_is_unknown":True,"unlinked_names":unlinked}
            versions.append(q)
        require(versions,"no valid recent linked report")
        out["injury"]=versions[0]
        out["trajectory_versions"]=versions
        out["trajectory_capture_complete"]=len(versions)==2 and all(not q["unknown_cells"] and not q["unlinked_names"] and not q["not_submitted"] and q["both_teams_present"] for q in versions)
        out["trajectory_missing_reason"]=None if out["trajectory_capture_complete"] else "Two distinct observed and sufficiently parsed league report versions not established; missing previous is not proof of no previous report"
    except Exception as e:out["errors"]["injury"]=str(e)[:200]
    # Exact same-team name match to official roster IDs only; no fuzzy identity merge.
    ids={}
    for t,players in out["rosters"].items():
        for p in players:ids.setdefault((t,namekey(p["name"])),set()).add(p["person_id"])
    if out["injury"]:
        unresolved=0
        for row in out["injury"]["statuses"]:
            if row["status"]=="NOT YET SUBMITTED":continue
            z=ids.get((row["team"],row["player_key"]),set())
            row["person_id"]=next(iter(z)) if len(z)==1 else None
            unresolved+=int(len(z)!=1)
        out["injury"]["unresolved_identity_rows"]=unresolved
    finished=utc(now());out["source_capture_finished_utc"]=finished.isoformat().replace("+00:00","Z")
    out["roster_is_team_membership_not_active_lineup"]=True
    out["confirmed_starting_lineup"]=None
    out["all_required_sources_present"]=bool(out["sources"].get("schedule")) and len(out["rosters"])==2 and bool(out["injury"] and out["injury"]["both_teams_present"] and not out["injury"]["not_submitted"] and not out["injury"]["unknown_cells"] and not out["injury"]["unresolved_identity_rows"])
    out["acquisition_by_cutoff"]=cutoff is not None and finished<=cutoff
    if cutoff and finished<=cutoff:
        time.sleep(max(0,(cutoff-utc(now())).total_seconds()))
    out["created_at_utc"]=now()
    out["status"]="source_capture_only" if lead is not None else "roster_source_probe"
    out["registered_cutoff_capture_complete"]=bool(out["acquisition_by_cutoff"] and out["all_required_sources_present"] and out.get("trajectory_capture_complete"))
    out["observed_pre_cutoff_not_publication_proof"]=True
    return out
def main():
    a=argparse.ArgumentParser();a.add_argument("--lead",type=int,choices=[120,30]);args=a.parse_args()
    c=read(PROJECT/"config/v202p0_pretip_execution.json")
    require(all(blob_sha(PROJECT/p)==v for p,v in c["pins"].items()),"scope changed")
    require(not any(c[k] for k in ("production_active","training_active","market_linkage","raw_rows_persisted")),"research isolation")
    path=PROJECT/"reports/quantitative"/("v202p0_roster_probe.json" if args.lead is None else f"v202p0_T{args.lead}.json")
    if path.exists():return
    try:r=capture(c,args.lead)
    except Exception as e:r={"status":"blocked","reason":str(e)[:200],"fixture":c["fixture"],"lead_minutes":args.lead,"created_at_utc":now(),"eligible_for_scoring":False,"forecast_created":False}
    path.write_text(json.dumps(r,ensure_ascii=False,indent=2,sort_keys=True)+"\n")
if __name__=="__main__":main()
