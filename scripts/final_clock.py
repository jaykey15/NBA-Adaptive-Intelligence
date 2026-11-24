"""Use an explicitly credited secondary wall clock when the NBA action log omits UTC."""
from providers import instant
from dayfeed import ALIASES


def game_clock_evidence(g,box,pbp,summary):
    from livegame import seconds
    b=box["payload"]["game"]
    gid=g["game_id"]
    if not summary or b["gameId"]!=gid or pbp["payload"]["game"]["gameId"]!=gid or b["gameStatus"]!=3:
        return None
    comp=summary["payload"]["header"]["competitions"][0]
    esp={s["homeAway"]:ALIASES.get(s["team"]["abbreviation"],s["team"]["abbreviation"]) for s in comp["competitors"]}
    if str(comp["id"])!=g.get("espn_event_id") or any(esp.get(k)!=g[k+"_team"] for k in ("home","away")):return None
    plays=summary["payload"].get("plays") or []
    actions=pbp["payload"]["game"]["actions"]
    def match(a,opening):
        label=(str(a.get("actionType",""))+" "+str(a.get("subType",""))+" "+str(a.get("description",""))).lower()
        if opening:
            return a.get("period")==1 and ("jump ball" in label or "jumpball" in label)
        return a.get("period")==b["period"] and ("end" in label or "final" in label) and seconds(a.get("clock"))==0
    first=next((v for v in actions if match(v,True)),None)
    last=next((v for v in reversed(actions) if match(v,False)),None)
    if not first or not last:return None
    def counterpart(a,opening):
        for v in plays if opening else reversed(plays):
            label=(str(v.get("text",""))+" "+str((v.get("type") or {}).get("text",""))).lower()
            if not v.get("wallclock") or (v.get("period") or {}).get("number")!=a["period"]:continue
            k=(v.get("clock") or {}).get("displayValue","").split(":")
            if len(k)!=2:continue
            clock=int(k[0])*60+float(k[1])
            nba=seconds(a.get("clock"))
            if nba is None or abs(nba-clock)>1:continue
            if opening and ("jump" in label or "gains possession" in label):return v
            if not opening and ("end" in label or "final" in label) and all(v.get(k+"Score")==b[k+"Team"]["score"] for k in ("home","away")):return v
        return None
    a,z=counterpart(first,True),counterpart(last,False)
    if not a or not z or not instant(a["wallclock"])<instant(z["wallclock"])<=instant(summary["retrieved_at_utc"]):return None
    return {"start":a["wallclock"],"end":z["wallclock"],"source_url":summary["source_url"],
            "retrieved_at_utc":summary["retrieved_at_utc"],"ids":[a.get("id"),z.get("id")]}
