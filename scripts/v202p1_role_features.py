"""Research-only point-in-time role decomposition. No source download or fit."""
from datetime import datetime
from math import isfinite
from statistics import fmean

FIELDS=("touches","passes","secondaryAssists","freeThrowAssists")
def instant(s):
    t=datetime.fromisoformat(s.replace("Z","+00:00"))
    if t.utcoffset() is None:raise ValueError("timezone required")
    return t

def eligible_history(records,cutoff,team):
    """Only observed completed prior games; reject unknown timestamps, duplicate ids and wrong teams."""
    c=instant(cutoff);out=[];seen=set()
    for r in records:
        if r.get("team")!=team:continue
        if not all(r.get(k) for k in ("game_id","final_at_utc","observed_at_utc")):continue
        f,o=instant(r["final_at_utc"]),instant(r["observed_at_utc"])
        if not f<=o<c:continue
        if r["game_id"] in seen:raise ValueError("duplicate game")
        seen.add(r["game_id"]);out.append(r)
    return sorted(out,key=lambda r:(instant(r["final_at_utc"]),r["game_id"]))

def role_summary(players,field):
    if field not in FIELDS:raise ValueError("unsupported field")
    ids=set();total=0;minutes=0
    for p in players:
        if p["person_id"] in ids:raise ValueError("duplicate player")
        ids.add(p["person_id"])
        m=p["minutes"];x=p[field]
        if not isfinite(m) or m<0 or type(x) is not int or x<0 or (m==0 and x):raise ValueError("invalid input")
        total+=x;minutes+=m
    if minutes<=0:return None
    return {"count":total,"minutes":minutes,"per36":36*total/minutes}

def split_change(before,after):
    """Symmetric exact decomposition: change in count = minutes + rate; not causal."""
    if before is None or after is None:return None
    m0,m1=before["minutes"],after["minutes"]
    r0,r1=before["per36"]/36,after["per36"]/36
    exposure=(m1-m0)*(r0+r1)/2
    intensity=(r1-r0)*(m0+m1)/2
    return {"count_change":after["count"]-before["count"],"minute_component":exposure,"intensity_component":intensity}
