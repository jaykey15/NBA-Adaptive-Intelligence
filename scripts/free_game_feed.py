"""Optional free BALLDONTLIE results adapter. Never accesses paid endpoints."""
import os,json,time,urllib.request,urllib.parse
from zoneinfo import ZoneInfo
from providers import instant
from records import require,now

def normalize(rows,cutoff):
    from warehouse import team
    out=[];seen=set()
    for r in rows:
        if str(r.get("status","")).lower()!="final" or str(r.get("date",""))[:10]>=cutoff or r.get("postseason"):continue
        gid="bdl-"+str(r["id"]);day=str(r["date"])[:10]
        require(gid not in seen,"Duplicate provider game");seen.add(gid)
        h,a=team(r["home_team"]["abbreviation"]),team(r["visitor_team"]["abbreviation"])
        hp,ap=r["home_team_score"],r["visitor_team_score"]
        require(isinstance(hp,int) and isinstance(ap,int) and hp>0 and ap>0 and hp!=ap and h!=a,"Invalid completed scores")
        for t,o,p,q,home in [(h,a,hp,ap,True),(a,h,ap,hp,False)]:
            out.append({"game_id":gid,"day":day,"team":t,"opponent":o,"home":home,"win":p>q,"stats":{"pts":p},"opponent_stats":{"pts":q}})
    return out
def optional_results(reg,at):
    conf=reg["free_results_provider"]
    if os.getenv("NBA_BDL_ENABLED")!="true" or not os.getenv("BALLDONTLIE_API_KEY"):
        return [],{"status":"activation_or_key_required","terms":conf["terms"],"scope":conf["scope"]}
    if conf.get("status")!="approved_after_review":
        return [],{"status":"third_party_rights_review_required","terms":conf["terms"]}
    cursor=None;rows=[]
    try:
        for page in range(20):
            query={"seasons[]":reg["season_end_year"]-1,"per_page":100}
            if cursor is not None:query["cursor"]=cursor
            url=conf["endpoint"]+"?"+urllib.parse.urlencode(query)
            req=urllib.request.Request(url,headers={"Authorization":os.environ["BALLDONTLIE_API_KEY"]})
            with urllib.request.urlopen(req,timeout=25) as r: d=json.load(r)
            rows.extend(d["data"])
            nxt=d.get("meta",{}).get("next_cursor")
            if nxt is None:break
            require(nxt!=cursor,"Repeated pagination cursor")
            cursor=nxt;time.sleep(13)
        else:raise ValueError("Pagination incomplete")
        stamp=now();cutoff=instant(at).astimezone(ZoneInfo("America/New_York")).date().isoformat()
        out=normalize(rows,cutoff)
        return out,{"status":"available","source":conf["endpoint"],"retrieved_at_utc":stamp,"games":len(out)//2,"terms":conf["terms"],"scope":"result-only; provider IDs separate"}
    except Exception as e:
        return [],{"status":"failed","error_type":type(e).__name__,"terms":conf["terms"]}
