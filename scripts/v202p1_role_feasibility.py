"""Bounded ten-game tracking feasibility. No fitting, no raw persistence."""
import json,re,hashlib
from collections import Counter
from records import PROJECT,read,require,now
from v201_injury_and_metadata import blob_sha
from player_availability_v1921_retry2 import get

FIELDS=("touches","passes","secondaryAssists","freeThrowAssists")
def secs(x):
    m=re.fullmatch(r"(\d+):([0-5]\d)(?:\.(\d+))?",str(x))
    return int(m[1])*60+int(m[2])+float("0."+(m[3] or "0")) if m else None
def active(rows):
    return [p for p in rows if (secs(p.get("statistics",{}).get("minutes")) or 0)>0]
def compare(g,track,box):
    out=[]
    for side in ("home","away"):
        a,b=track[side+"Team"],box[side+"Team"]
        require(a["teamTricode"]==b["teamTricode"]==g[side],"team identity")
        r,t=active(a["players"]),active(b["players"])
        p={x["personId"]:x for x in r};q={x["personId"]:x for x in t}
        require(r and t and len(p)==len(r) and len(q)==len(t),"empty or duplicate active rows")
        ok=all(type(x["statistics"].get(k)) is int and x["statistics"][k]>=0 for x in r for k in FIELDS)
        residual={k:sum(x["statistics"][k] for x in r)-a["statistics"][k] if ok and type(a["statistics"].get(k)) is int else None for k in FIELDS}
        dif=[abs(secs(p[k]["statistics"]["minutes"])-secs(q[k]["statistics"]["minutes"])) for k in p.keys()&q.keys()]
        # Exploratory concentration only, not ball-handler labels.
        share={}
        for k in ("touches","passes"):
            if ok and a["statistics"].get(k,0)>0:share[k]=max(x["statistics"][k] for x in r)/a["statistics"][k]
        out.append(dict(team=g[side],tracking_players=len(r),traditional_players=len(t),identity_exact=p.keys()==q.keys(),max_abs_minutes_seconds=max(dif,default=None),fields_valid=ok,team_sum_residual=residual,concentration=share,available_fields=sorted(r[0]["statistics"])))
    return out
def run():
    c=read(PROJECT/"config/v202p1_role_scope.json")
    require(all(blob_sha(PROJECT/p)==h for p,h in c["pins"].items()),"pin changed")
    require(not any(c[k] for k in ("training","production","recurring","raw_rows_persisted")),"isolation")
    require(len(c["games"])==10 and len(c["endpoints"])==2,"scope")
    items=[];total_bytes=0
    for g in c["games"]:
        o={"id":g["id"],"season_end":g["season_end"],"sources":[],"teams":[]}
        try:
            data=[]
            for k,root in zip(c["endpoints"],("boxScorePlayerTrack","boxScoreTraditional")):
                path=f"nba_stats/json/{k}/{g['season_end']}/{g['id']}.json"
                url=f"https://raw.githubusercontent.com/{c['source']['repo']}/{c['source']['commit']}/{path}"
                raw=get(url,c["limits"]["bytes_each"]);total_bytes+=len(raw)
                require(total_bytes<=c["limits"]["total_bytes"],"total cap")
                j=json.loads(raw)[root];require(j["gameId"]==g["id"],"game identity")
                data.append(j);o["sources"].append({"path":path,"sha256":hashlib.sha256(raw).hexdigest(),"bytes":len(raw)})
            o["teams"]=compare(g,*data);o["status"]="compared"
        except Exception as e:o["status"]="unavailable";o["reason"]=str(e)[:220]
        items.append(o)
    ts=[t for x in items for t in x["teams"]]
    return dict(version="2.0.2-P1",status="bounded_role_source_feasibility_complete",checked_at_utc=now(),fixed_games=10,compared_games=sum(x["status"]=="compared" for x in items),team_games=len(ts),exact_identity=sum(t["identity_exact"] for t in ts),valid_fields=sum(t["fields_valid"] for t in ts),team_sum_exact={k:sum(t["team_sum_residual"][k]==0 for t in ts) for k in FIELDS},tracking_players=sum(t["tracking_players"] for t in ts),max_minutes_error_seconds=max((t["max_abs_minutes_seconds"] for t in ts if t["max_abs_minutes_seconds"] is not None),default=None),items=items,source_bytes=total_bytes,prior_connector_attempt="reports/quantitative/v202p1_role_feasibility.json: runtime failure, no comparisons",independent_observation=False,point_in_time_admitted=False,training=False,production=False,raw_rows_persisted=0)
if __name__=="__main__":
    p=PROJECT/"reports/quantitative/v202p1_role_feasibility_retry1.json";require(not p.exists(),"immutable")
    try:r=run()
    except Exception as e:r={"status":"blocked","reason":str(e)[:250],"training":False}
    p.write_text(json.dumps(r,ensure_ascii=False,indent=2,sort_keys=True)+"\n")
