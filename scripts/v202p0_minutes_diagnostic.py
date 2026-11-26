"""Targeted current-season failure isolation. No closed-season replay or model fitting."""
import io,json,re
from collections import defaultdict,Counter
from records import PROJECT,read,require,now,utc
from v201_injury_and_metadata import blob_sha
from player_availability_v1921_retry2 import get
from sdv_advanced_audit_v1868 import parse_rows
from sdv_venue_archive_v187 import game_rows,day_of
from historical_training import team
from player_admission_v1901 import seconds
from providers import instant

REPORT=PROJECT/"reports/quantitative/v202p0_minutes_diagnostic.json"
def isolate(rows):
    groups=defaultdict(list)
    for row in rows:
        gid=str(row["game_id"]).zfill(10)
        if gid.startswith("002"):groups[gid].append(row)
    good={};bad={}
    for gid,group in sorted(groups.items()):
        try:
            games,conflicts=parse_rows(group,2026)
            require(len(games)==1 and not conflicts,"fixture orientation unresolved")
            good[gid]=games[0]
        except Exception as e:
            bad[gid]={"reason":str(e)[:160],"team_rows":[{"team":str(x["team_abbreviation"]),"min":x["min"],"date":str(x["game_date"])[:10],"points":x["pts"]} for x in group]}
    return good,bad

def run():
    import pyarrow.parquet as pq
    c=read(PROJECT/"config/v202p0_inference_scope.json")
    require(all(blob_sha(PROJECT/p)==h for p,h in c["pins"].items()),"scope pin changed")
    f=read(PROJECT/"config/v20_research_foundation.json")
    require(all(blob_sha(PROJECT/p)==h for p,h in f["baseline"]["git_blob_pins"].items()),"baseline changed")
    require(not any(c[k] for k in ("production_active","training_active","market_linkage","raw_rows_persisted")),"isolation")
    a={x["kind"]:x for x in c["assets"]};receipts={}
    def load(kind,columns):
        p=a[kind];raw=get(p["url"],p["bytes"],sha=p["sha256"])
        q=pq.ParquetFile(io.BytesIO(raw))
        require(0<q.metadata.num_rows<50000 and set(columns)<=set(q.schema_arrow.names),"schema")
        receipts[kind]={"sha256":p["sha256"],"rows":q.metadata.num_rows,"retrieved_at_utc":now()}
        return q.read(columns=columns).to_pylist()
    rows=load("team",read(PROJECT/"config/sdv_advanced_scope_v1868.json")["allowed_columns"])
    good,bad=isolate(rows)
    sc=c["schedule"]
    raw=get(sc["url"],sc["bytes"],blob=sc["blob"])
    schedule={str(x["gameId"]).zfill(10):x for x in game_rows(json.loads(raw)) if str(x["gameId"]).zfill(10).startswith("00226")}
    receipts["schedule"]={"blob":sc["blob"],"retrieved_at_utc":now()}
    final={k for k,x in schedule.items() if x["gameStatus"] in (3,"3") and day_of(x["gameDateEst"])<c["target_day_et"] and instant(x["gameDateTimeUTC"])<utc(c["snapshot_asof_utc"])}
    # Only compare player rows of failing games. No raw player records persisted.
    if bad:
        p=load("player_boxscores",["game_id","team_tricode","minutes","person_id","points"])
        pgroup=defaultdict(list)
        for x in p:
            gid=str(x["game_id"]).zfill(10)
            if gid in bad:pgroup[gid,team(x["team_tricode"])].append(x)
        for gid,item in bad.items():
            s=schedule.get(gid)
            item["schedule"]=(dict(status=s.get("gameStatus"),status_text=s.get("gameStatusText"),home=s["homeTeam"].get("teamTricode"),away=s["awayTeam"].get("teamTricode"),home_score=s["homeTeam"].get("score"),away_score=s["awayTeam"].get("score")) if s else None)
            teams={}
            for (g,t),rr in pgroup.items():
                if g!=gid:continue
                sec=[];errors=0
                for x in rr:
                    try:sec.append(seconds(x["minutes"]) or 0)
                    except Exception:errors+=1
                teams[t]={"rows":len(rr),"unique_players":len({x["person_id"] for x in rr}),"sum_seconds":sum(sec),"invalid_minutes":errors,"sum_points":sum(int(x["points"] or 0) for x in rr)}
            item["player_box_aggregate"]=teams
            item["adjudication"]="unresolved; same-upstream aggregates are diagnostic only; require independently verified final duration before any correction"
    return {"version":"2.0.2-P0-minutes-targeted","status":"targeted_diagnosis_complete","checked_at_utc":now(),"receipts":receipts,"strict_parser_pass_games":len(good),"strict_parser_fail_games":len(bad),"failures":bad,"failure_categories":dict(Counter(x["reason"] for x in bad.values())),"missing_final_ids":sorted(final-set(good)-set(bad)),"extra_ids":sorted((set(good)|set(bad))-final),"target_prior_strict_pass_counts":{t:sum(gid in final and t in (g["home"],g["away"]) for gid,g in good.items()) for t in c["target_teams"]},"thresholds_relaxed":False,"current_inference_ready":False,"forecast_created":False,"training_active":False,"production_active":False,"raw_rows_persisted":0}
if __name__=="__main__":
    require(not REPORT.exists(),"immutable diagnostic")
    try:r=run()
    except Exception as e:r={"status":"blocked","reason":str(e)[:300],"checked_at_utc":now(),"current_inference_ready":False,"training_active":False,"production_active":False}
    REPORT.write_text(json.dumps(r,indent=2,sort_keys=True)+"\n")
