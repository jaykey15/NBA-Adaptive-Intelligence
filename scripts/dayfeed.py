"""Reconcile NBA dated game cards with ESPN's dated fixture list, then filter by absolute tip."""
from datetime import date,datetime,timedelta,time
from zoneinfo import ZoneInfo
import re
from providers import instant

ALIASES={"WSH":"WAS","UTAH":"UTA","NY":"NYK","SA":"SAS","GS":"GSW","NO":"NOP","PHO":"PHX"}
ET=ZoneInfo("America/New_York")
ESPN="https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?limit=100&dates="


def walk(value):
    if isinstance(value,dict):
        yield value
        for v in value.values(): yield from walk(v)
    elif isinstance(value,list):
        for v in value: yield from walk(v)


def team(obj):
    if not isinstance(obj,dict): return None
    return obj.get("teamTricode") or obj.get("tricode") or obj.get("abbreviation")


def daily(feed,target,zone):
    local=date.fromisoformat(target)
    begin=datetime.combine(local,time.min,ZoneInfo(zone))
    usa=begin.astimezone(ET).date()
    end=(begin+timedelta(days=1,microseconds=-1)).astimezone(ET).date()
    games, refs, times=[],[],[]
    while usa<=end:
        day=usa.isoformat()
        nba=feed.get("https://www.nba.com/games?date="+day,900)
        espn=feed.get(ESPN+day.replace("-",""),900)
        refs.extend([nba["source_url"],espn["source_url"]])
        times.extend([nba["retrieved_at_utc"],espn["retrieved_at_utc"]])
        matches={}
        for node in walk(nba["payload"]):
            gid=str(node.get("gameId",""))
            if not re.fullmatch(r"\d{10}",gid): continue
            h,a=team(node.get("homeTeam")),team(node.get("awayTeam"))
            if not (h and a):
                match=re.search(r"(?i)([a-z]{3})-vs-([a-z]{3})-"+gid,str(node.get("gameSlug") or node.get("gameUrl") or node.get("url") or ""))
                if match: a,h=map(str.upper,match.groups())
            if h and a: matches.setdefault((a,h),{})[gid]=node
        events=espn["payload"]["events"]
        if not isinstance(events,list): raise ValueError("Missing ESPN coverage")
        used=set()
        for event in events:
            comp=event["competitions"][0]
            sides={c["homeAway"]:c["team"]["abbreviation"] for c in comp["competitors"]}
            a,h=[ALIASES.get(sides[side],sides[side]) for side in ("away","home")]
            etip=instant(comp["date"])
            if etip.astimezone(ET).date()!=usa: continue
            values=matches.get((a,h),{})
            if len(values)!=1:
                raise ValueError(f"{day} {a}@{h}: NBA ID candidates {list(values)}; NBA page fields {list(nba['payload'].get('props',{}).get('pageProps',{}))}")
            gid,node=next(iter(values.items()))
            otip=node.get("gameDateTimeUTC") or node.get("gameTimeUTC") or node.get("gameEt")
            if otip and otip[4:5]=="-" and "T" in otip and otip[:4]!="1900" and otip.endswith(("Z","+00:00")):
                if abs((instant(otip)-etip).total_seconds())>60:
                    raise ValueError(f"{gid} conflicting tipoff times")
            arena=comp.get("venue",{})
            status=comp.get("status",event.get("status",{})).get("type",{})
            games.append({"gameId":gid,"espn_event_id":str(comp["id"]),"gameDateTimeUTC":comp["date"],"homeTeam":{"teamTricode":h},"awayTeam":{"teamTricode":a},
                          "gameStatus":(3 if status.get("state")=="post" and status.get("completed") and not any(x in (str(status.get("name",""))+" "+str(status.get("description",""))).lower() for x in ("postpon","cancel","suspend")) else {"pre":1,"in":2}.get(status.get("state"))),
                          "gameStatusText":status.get("description"),"arenaName":node.get("arenaName") or arena.get("fullName"),
                          "isNeutral":comp.get("neutralSite"),"gameLabel":node.get("gameLabel") or node.get("gameLabelText") or node.get("gameSubtype") or next((n["headline"] for n in comp.get("notes",[]) if n.get("headline")),None)})
            used.add((a,h))
        extras=set(matches)-used
        # Some NBA pages embed other dates' ancillary cards. Reject unresolved entries in the dated game list.
        if extras:
            raise ValueError(f"{day} unmatched NBA teams {sorted(extras)}")
        if not events and not matches:
            fields=nba["payload"].get("props",{}).get("pageProps",{})
            recognized=any(k in fields for k in ("gameCardFeed","games","scoreboard","gameCards"))
            selected=nba["payload"].get("query",{}).get("date")==day
            if not (nba.get("explicit_empty_message") or (recognized and selected) or
                    any(node.get(k)==[] for node in walk(fields) for k in ("games","cards","modules","gameCards"))):
                raise ValueError(f"{day} NBA empty slate not confirmed: {list(fields)}")
        usa+=timedelta(days=1)
    return {"source_url":refs[0],"source_references":refs,"retrieved_at_utc":max(times,key=instant),
            "payload":{"gameDates":[{"gameDate":target,"games":games}]}}
