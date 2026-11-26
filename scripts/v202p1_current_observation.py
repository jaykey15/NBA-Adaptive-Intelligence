"""Two earlier current-season games: actual observation receipts, no fit."""
import json,re,hashlib
from records import PROJECT,read,require,now,utc
from player_availability_v1921_retry2 import get
from v202p1_role_feasibility import compare
import v202p1_role_feasibility as role
REPORT=PROJECT/"reports/quantitative/v202p1_current_observation.json"

def normalized_seconds(value):
    m=re.fullmatch(r"(\d+):60",str(value))
    return (int(m[1])+1)*60 if m else ORIGINAL(value)
ORIGINAL=role.secs
def run():
    c=read(PROJECT/"config/v202p1_current_observation.json")
    require(len(c["games"])==2 and not(c["training"] or c["production"]),"scope")
    require(utc(now())<utc(c["target_cutoff_utc"]),"target cutoff passed; no backfill")
    items=[]
    role.secs=normalized_seconds
    try:
        for g in c["games"]:
            item={"game_id":g["id"],"day":g["day"],"official":g["official"],"sources":[]}
            try:
                payloads=[]
                for endpoint,key in (("boxscoreplayertrackv3","boxScorePlayerTrack"),("boxscoretraditionalv3","boxScoreTraditional")):
                    url=f"https://raw.githubusercontent.com/{c['repo']}/{c['commit']}/nba_stats/json/{endpoint}/2027/{g['id']}.json"
                    raw=get(url,c["max_file_bytes"]);at=now()
                    require(utc(at)<utc(c["target_cutoff_utc"]),"late observation")
                    x=json.loads(raw)[key];require(x["gameId"]==g["id"],"fixture identity")
                    item["sources"].append({"url":url,"retrieved_at_utc":at,"sha256":hashlib.sha256(raw).hexdigest(),"git_blob":hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),"bytes":len(raw)})
                    payloads.append(x)
                teams=compare(g,*payloads)
                item["team_aggregates"]=teams
                item["status"]="compared"
                item["quality_pass"]=all(t["identity_exact"] and t["fields_valid"] and t["max_abs_minutes_seconds"]==0 and all(v==0 for v in t["team_sum_residual"].values()) for t in teams)
            except Exception as e:item.update(status="blocked",reason=str(e)[:240],quality_pass=False)
            items.append(item)
    finally:role.secs=ORIGINAL
    return {"version":c["version"],"status":"bounded_observation_complete","checked_at_utc":now(),"target":c["target"],"cutoff_utc":c["target_cutoff_utc"],"items":items,"games_passing":sum(x["quality_pass"] for x in items),"historical_publication_proven":False,"remote_readback_verified":False,"newest_games_missing_at_metadata_check":c["missing_at_metadata_check"],"independent_increment_proven":False,"training":False,"production":False,"raw_rows_persisted":0}
if __name__=="__main__":
    require(not REPORT.exists(),"immutable receipt")
    try:r=run()
    except Exception as e:r={"status":"blocked","reason":str(e)[:300],"checked_at_utc":now(),"training":False}
    REPORT.write_text(json.dumps(r,indent=2,sort_keys=True)+"\n")
