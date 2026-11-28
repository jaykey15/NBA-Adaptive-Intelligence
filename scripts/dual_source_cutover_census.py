"""One-time cutover census; no production input, no recurring sync."""
import json
from collections import Counter,defaultdict
from datetime import datetime,timezone
from zoneinfo import ZoneInfo
from records import PROJECT,read,now,require
from source_sample import bounded_public_payload

def census(logs,schedule,cutoff):
    def key(row):return str(row["game_id"]).zfill(10)
    eligible=[r for r in schedule if key(r).startswith("002") and str(r["game_date"])[:10]<cutoff]
    # Bill Mill publishes text statuses, not NBA CDN numeric status codes.
    final=[r for r in eligible if str(r["status"]).strip().lower()=="final"]
    groups=defaultdict(list)
    for r in logs:
        if key(r).startswith("002") and str(r["game_date"])[:10]<cutoff:groups[key(r)].append(r)
    issues=[];good=set()
    for r in final:
        g=key(r);rows=groups.get(g,[])
        teams={str(x["team_id"]) for x in rows}
        expected={str(r["home_team_id"]),str(r["away_team_id"])}
        if len(rows)==2 and len(teams)==2 and teams==expected and all(str(x["game_date"])[:10]==str(r["game_date"])[:10] for x in rows):good.add(g)
        else:issues.append({"id":g,"date":str(r["game_date"])[:10],"rows":len(rows),"reason":"missing" if not rows else "invalid_team_pair"})
    ids={key(r) for r in final}
    return {"cutoff_date_exclusive":cutoff,"provider_prior_final_games":len(ids),"matched_complete_games":len(good),"issues":issues,"unexpected_log_games":sorted(set(groups)-ids),"status_counts":dict(Counter(str(r["status"]) for r in eligible)),"latest_final_date":max((str(r["game_date"])[:10] for r in final),default=None),"latest_complete_date":max((str(r["game_date"])[:10] for r in final if key(r) in good),default=None),"provider_census_pass":bool(ids) and len(ids)==len(final)==len(good) and not set(groups)-ids,"independent_official_schedule_verified":False}

def run():
    cfg=read(PROJECT/"config/dual_source_cutover_census.json")
    remaining=cfg["limits"]["max_total_bytes"];receipts=[];data={}
    for a in cfg["assets"]:
        pf,r=bounded_public_payload(cfg,a["id"],remaining);remaining-=r["bytes"];receipts.append(r)
        cols=["game_id","game_date","team_id"] if a["layer"]=="team_game_logs" else ["game_id","game_date","status","home_team_id","away_team_id"]
        data[a["layer"]]=pf.read(columns=cols).to_pylist()
    cutoff=datetime.now(ZoneInfo("America/New_York")).date().isoformat()
    result=census(data["team_game_logs"],data["schedule"],cutoff)
    return {"checked_at_utc":now(),"files":receipts,"census":result,"production_imports":0,"cutover_authorized":False,"note":"provider-only census; full quality and ongoing scope still require separate evidence"}
if __name__=="__main__":print("CUTOVER_CENSUS "+json.dumps(run(),separators=(",",":")))
