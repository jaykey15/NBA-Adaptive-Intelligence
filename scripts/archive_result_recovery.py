"""Recover official score/results from immutable, previously collected NBA evidence.
No external requests; no reconstructed event time, no new collection permissions.
An observed Final gives an end-time upper bound, not an exact buzzer timestamp.
"""
import argparse,re
from collections import defaultdict
from pathlib import Path
from records import Ledger,PROJECT,require,leaves,encode,now
from providers import instant
from livegame import rows,seconds,ratio

def official(url,gid,kind):
    return isinstance(url,str) and bool(re.fullmatch(r"https://(?:www\.nba\.com/game/[^/]+-"+gid+r"/"+("box-score" if kind=="box" else "play-by-play")+r"|cdn\.nba\.com/static/json/liveData/"+("boxscore/boxscore_" if kind=="box" else "playbyplay/playbyplay_")+gid+r"\.json)",url))

def source(o,gid,kind):
    found=[s for s in o["sources"] if official(s.get("source_url"),gid,kind)]
    require(len(found)==1,"Missing unique official "+kind+" source")
    return found[0]

def clock_minutes(v):
    m=re.fullmatch(r"(\d+):(\d{2})",v or "")
    if m:
        require(int(m[2])<60,"Invalid minutes seconds")
        return 60*int(m[1])+int(m[2])
    return seconds(v)

def recover(gid,home,away,observations,events,observation_id=None):
    obs=sorted([o for o in observations if o.get("game_id")==gid and not o.get("synthetic")],key=lambda o:instant(o["retrieved_at_utc"]))
    finals=[o for o in obs if o.get("game_status")==3 and (not observation_id or o["observation_id"]==observation_id)]
    require(finals,"No archived official Final")
    o=finals[0];require(set(o["data_quality"])<={"unknown_or_stale_event_time"},"Final observation quality conflict")
    box,pbp=source(o,gid,"box"),source(o,gid,"pbp")
    upper=box["retrieved_at_utc"];cut=instant(pbp["retrieved_at_utc"])
    require(instant(upper)<=instant(o["retrieved_at_utc"]) and cut<=instant(o["retrieved_at_utc"]),"Future final source")
    ev=[e for e in events if e.get("game_id")==gid and e.get("action") and not e.get("synthetic") and official(e.get("source_url"),gid,"pbp") and instant(e["retrieved_at_utc"])<=cut]
    def action(e):return e["action"]
    jumps=[e for e in ev if action(e).get("period")==1 and str(action(e).get("actionType","")).lower()=="jumpball" and seconds(action(e).get("clock"))==720 and action(e).get("timeActual")]
    times={action(e)["timeActual"] for e in jumps}
    require(len(times)==1,"Missing or conflicting exact archived opening jump")
    j=min(jumps,key=lambda e:instant(e["retrieved_at_utc"]));start=action(j)["timeActual"]
    require(instant(start)<=instant(j["retrieved_at_utc"])<instant(upper),"Opening time unavailable before final")
    live=[e for e in ev if action(e).get("timeActual") and instant(start)<instant(action(e)["timeActual"])<=instant(e["retrieved_at_utc"])<instant(upper) and action(e).get("period",0)>=1 and not (str(action(e).get("actionType","")).lower()=="game" and action(e).get("subType")=="end")]
    require(live,"No timestamped in-game event")
    low=max(live,key=lambda e:instant(action(e)["timeActual"]));lower=action(low)["timeActual"]
    n=o["period"];require(isinstance(n,int) and n>=4 and seconds(o.get("game_clock"))==0,"Not a completed period")
    final={k:o["sides"][k]["score"] for k in ("home","away")}
    require(all(type(v) is int and v>=0 for v in final.values()) and final["home"]!=final["away"],"Invalid final score")
    periods=[]
    for k in ("home","away"):
        p=o["sides"][k]["periods"];require([x["period"] for x in p]==list(range(1,n+1)),"Missing period")
        require(sum(x["score"] for x in p)==final[k],"Box period total mismatch")
    for i in range(n):
        periods.append({k:o["sides"][k]["periods"][i]["score"] for k in ("home","away")})
    # Match each official end-of-period cumulative score, never rely on max score.
    terminal=None
    for i in range(1,n+1):
        candidates=[e for e in ev if action(e).get("period")==i and str(action(e).get("actionType","")).lower()=="period" and action(e).get("subType")=="end" and seconds(action(e).get("clock"))==0]
        require(candidates,"Missing official period-end event")
        end=max(candidates,key=lambda e:instant(e["retrieved_at_utc"]))
        require(all(str(sum(p[k] for p in periods[:i]))==str(action(end).get("score"+k.title())) for k in ("home","away")),"Official box/PBP period score conflict")
        if i==n:terminal=end
    require(terminal and instant(terminal["retrieved_at_utc"])>=instant(upper),"Terminal evidence predates Final box")
    names=defaultdict(set);name_refs={}
    for old in obs:
        if instant(old["retrieved_at_utc"])>instant(o["retrieved_at_utc"]):continue
        try:s=source(old,gid,"box")
        except ValueError:continue
        for k in ("home","away"):
            for p in old["sides"][k].get("players") or []:
                if p.get("id") is not None and p.get("name"):
                    names[(k,str(p["id"]))].add(p["name"])
                    name_refs[(s["source_url"],s["retrieved_at_utc"])]=old["observation_id"]
    actuals=[];stats={};totreb=sum(o["sides"][k]["shooting_statistics"]["reboundsTotal"] for k in ("home","away"))
    for k,t in (("home",home),("away",away)):
        side=o["sides"][k];seen=set();pts=0;secs=0
        for p in side.get("players") or []:
            s=p["statistics"];pid=str(p["id"])
            require(pid not in seen,"Duplicate player");seen.add(pid)
            m=clock_minutes(s.get("minutes"))
            if m is None:
                require(s.get("points")==0 and not s.get("minutes"),"Unknown played minutes");continue
            require(0<=m<=2880+300*(n-4),"Invalid playing time")
            require(all(type(s.get(z)) is int and s[z]>=0 for z in ("points","reboundsTotal","assists")),"Missing player counts")
            ns=names[(k,pid)];require(len(ns)==1,"Unresolved player name for "+pid)
            pts+=s["points"];secs+=m
            actuals.append({"team":t,"player":next(iter(ns)),"points":s["points"],"rebounds":s["reboundsTotal"],"assists":s["assists"],"minutes":round(m/60,3)})
        require(pts==final[k] and abs(secs-(14400+1500*(n-4)))<=10,"Player points/minutes fail reconciliation")
        s=side["shooting_statistics"]
        require(s["points"]==final[k] and 2*s["fieldGoalsMade"]+s["threePointersMade"]+s["freeThrowsMade"]==final[k],"Team shot count conflict")
        stats[k]={"off_rating":None,"def_rating":None,"net_rating":None,"pace":None,"rebound_rate":ratio(s["reboundsTotal"],totreb),"turnover_rate":None,"three_pct":ratio(s["threePointersMade"],s["threePointersAttempted"]),"paint_points":s.get("pointsInThePaint"),"free_throw_rate":ratio(s["freeThrowsAttempted"],s["fieldGoalsAttempted"])}
    def ref(sid,url,at,title,covers):
        return {"source_id":sid,"url":url,"title":title,"published_at_utc":None,"retrieved_at_utc":at,"applies_to":gid,"grade":"official","covers":covers}
    refs=[ref("archive_final_box",box["source_url"],upper,"NBA Final box archived observation "+o["observation_id"]+"; final_at_utc is verified upper bound, not buzzer time",["final_score","regulation_score","period_scores","overtime_periods","player_actuals","team_stats","final_at_utc","final_time_bounds"]),
          ref("archive_final_pbp",pbp["source_url"],pbp["retrieved_at_utc"],"NBA period-end cumulative score; terminal revision "+terminal["revision"],["final_score","period_scores","final_time_bounds"]),
          ref("archive_opening",j["source_url"],j["retrieved_at_utc"],"NBA exact opening jump archived revision "+j["revision"],["actual_tipoff_utc","final_time_bounds"]),
          ref("archive_lower",low["source_url"],low["retrieved_at_utc"],"Last timestamped archived in-game action revision "+low["revision"],["final_time_bounds"])]
    for i,((url,at),oid) in enumerate(sorted(name_refs.items())):
        refs.append(ref("archive_player_identity_"+str(i),url,at,"NBA player identity by stable person ID in archived observation "+oid,["player_actuals"]))
    d={"game_id":gid,"synthetic":False,"home_team":home,"away_team":away,"actual_tipoff_utc":start,"final_at_utc":upper,
       "final_time_bounds":{"lower_utc":lower,"upper_utc":upper,"observation_id":o["observation_id"],"tipoff_event_revision":j["revision"],"lower_event_revision":low["revision"],"terminal_event_revision":terminal["revision"]},
       "final_score":final,"period_scores":periods,"overtime_periods":n-4,"regulation_score":{k:sum(p[k] for p in periods[:4]) for k in ("home","away")},
       "player_actuals":actuals,"final_lineups":{"home":None,"away":None},"team_stats":stats,"final_injuries":None,"turning_points":None,"source_references":refs}
    d["missing_data"]={p:"Not established by archived official evidence; no inferred value." for p,v in leaves(d) if v is None}
    return d

def archive_result(root,gid,home,away,observation_id=None):
    return recover(gid,home,away,rows(root/"live/observations"),rows(root/"live/events"),observation_id)

def main():
    p=argparse.ArgumentParser();p.add_argument("--apply",action="store_true");a=p.parse_args()
    ledger=Ledger().load();out=[]
    games={d["game_id"]:(d["home_team"],d["away_team"]) for d,_ in ledger.rows["prediction"].values()}
    from shadow_feedback import shadow_targets
    for gid,teams in shadow_targets(PROJECT,now()).items():
        games.setdefault(gid,teams)
    from unscored_live import targets as unscored_targets
    for gid,teams in unscored_targets(PROJECT,now()).items():
        games.setdefault(gid,teams)
    for gid,(h,v) in sorted(games.items()):
        if gid in ledger.rows["result"]:continue
        try:
            d=archive_result(PROJECT,gid,h,v)
            ledger.validate("result",d,now())
            if a.apply:ledger.put("result",d)
            out.append({"game_id":gid,"status":"admitted" if a.apply else "verified_candidate","score":d["final_score"],"player_rows":len(d["player_actuals"]),"bounds":d["final_time_bounds"]})
        except (ValueError,KeyError,TypeError) as e:out.append({"game_id":gid,"status":"blocked","reason":str(e)[:300]})
    if a.apply:
        from reindex_courtside import rebuild
        rebuild()
    print(encode(out).decode())
if __name__=="__main__":main()
