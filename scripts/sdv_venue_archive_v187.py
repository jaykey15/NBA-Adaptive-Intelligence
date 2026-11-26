"""One-time pinned season-archive venue reconciliation, no refresh or raw persistence."""
import hashlib,json,re,urllib.request,unicodedata
from datetime import datetime,date
from records import PROJECT,read,require,now
from historical_training import team

def day_of(value):
    s=str(value)[:10]
    return datetime.strptime(s,"%m/%d/%Y").date().isoformat() if "/" in s else date.fromisoformat(s).isoformat()

def norm(s):
    return re.sub(r"[^a-z0-9]","",unicodedata.normalize("NFKD",str(s)).encode("ascii","ignore").decode().lower())

def game_rows(data):
    if "leagueSchedule" in data:
        return [g for d in data["leagueSchedule"]["gameDates"] for g in d["games"]]
    if "gameDates" in data:
        return [g for d in data["gameDates"] for g in d["games"]]
    for s in data.get("resultSets",[]):
        if s.get("name")=="SeasonGames":
            return [dict(zip(s["headers"],x)) for x in s["rowSet"]]
    raise ValueError("Unrecognized archived NBA schedule shape")

def parse_archive(data,y,games):
    idx={};errors=[];excluded=0
    for row in game_rows(data):
        gid=str(row["gameId"]).zfill(10)
        if not gid.startswith("002"+str(y)[-2:]):
            excluded+=1;continue
        try:
            require(gid not in idx,"duplicate official schedule ID")
            require(row.get("gameStatus") in (3,"3"),"nonfinal regular game")
            flag=row.get("isNeutral")
            require(type(flag) is bool or type(flag) is int and flag in (0,1),"missing or invalid official neutral flag")
            h=team(row["homeTeam"]["teamTricode"] if isinstance(row.get("homeTeam"),dict) else row["homeTeam_teamTricode"])
            a=team(row["awayTeam"]["teamTricode"] if isinstance(row.get("awayTeam"),dict) else row["awayTeam_teamTricode"])
            day=day_of(row["gameDateEst"])
            arena=str(row.get("arenaName") or "").strip()
            city=str(row.get("arenaCity") or "").strip()
            require(arena and city,"missing venue name or city")
            require(h!=a,"same team")
            idx[gid]=dict(home=h,away=a,day=day,neutral=bool(flag),arena=arena,city=city)
        except (ValueError,KeyError,TypeError) as e:
            errors.append({"id":gid,"reason":str(e)[:120]})
    expected={g["id"]:g for g in games}
    missing=sorted(expected.keys()-idx.keys());extra=sorted(idx.keys()-expected.keys())
    matches=0;conflicts=[]
    for gid in sorted(expected.keys()&idx.keys()):
        g=expected[gid];v=idx[gid];diff=[]
        if v["day"]!=g["day"]:diff.append("date")
        if {v["home"],v["away"]}!={g["home"],g["away"]}:diff.append("teams")
        if g["source_orientation"]=="reciprocal" and (v["home"],v["away"])!=(g["home"],g["away"]):diff.append("designation")
        if g["source_orientation"]=="unresolved" and not v["neutral"]:diff.append("unresolved_orientation_non_neutral")
        if diff:conflicts.append({"id":gid,"fields":diff})
        else:matches+=1
    rec={"season":y,"matched":matches,"regular_rows":len(idx),"excluded_non_regular_rows":excluded,
         "missing_ids":missing,"extra_ids":extra,"invalid_rows":errors,"identity_conflicts":conflicts,
         "neutral_ids":sorted(k for k,v in idx.items() if v["neutral"])}
    rec["status"]="matched" if matches==len(expected)==1230 and not missing and not extra and not errors and not conflicts else "mismatch"
    return idx,rec

def scope(root=PROJECT):
    c=read(root/"config/sdv_venue_scope_v187.json")
    require(c["decision"]=="approved_one_time_closed_season_fixture_identity_reconciliation","Archive scope missing")
    require(all(c["limits"][k] is False for k in ("production_active","market_linkage","recurring_refresh","wagering_use")),"Isolation required")
    require([x["season"] for x in c["assets"]]==list(range(2021,2026)),"Exact seasons required")
    require(sum(x["bytes"] for x in c["assets"])<=c["limits"]["max_total_bytes"],"Byte cap exceeded")
    require(all(a["url"]==f'https://raw.githubusercontent.com/{c["source_repository"]}/{c["commit"]}/nba_stats/json/scheduleleaguev2/{a["season"]+1}.json' for a in c["assets"]),"Archive URL scope mismatch")
    return c

def acquire(y,games,root=PROJECT):
    c=scope(root);a=next(a for a in c["assets"] if a["season"]==y)
    rec={"season":y,"url":a["url"],"status":"unavailable","matched":0}
    try:
        req=urllib.request.Request(a["url"],headers={"User-Agent":"Private-Static-Basketball-Research/1.8.7","Accept":"application/json"})
        with urllib.request.urlopen(req,timeout=30) as resp:raw=resp.read(a["bytes"]+1)
        require(len(raw)==a["bytes"],"Archive byte length changed")
        blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
        require(blob==a["git_blob_sha1"],"Pinned Git blob hash mismatch")
        rec.update(git_blob_sha1=blob,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),retrieved_at_utc=now())
        idx,quality=parse_archive(json.loads(raw),y,games);rec.update(quality)
        return idx,rec
    except Exception as e:
        rec.update(error=type(e).__name__,detail=str(e)[:200],http_status=getattr(e,"code",None))
        return {},rec

def pdf_crosscheck(audit,venues):
    results=[]
    for r in audit["reference_receipts"]+audit["diagnostic_reference_receipts"]:
        v=venues.get(r["id"]);diff=[]
        if v is None:diff.append("missing_identity")
        else:
            if r["official_order"]!=[v["away"],v["home"]]:diff.append("designated_teams")
            header=norm(r.get("venue_header",""))
            if not norm(v["arena"]) in header:
                diff.append("arena_name")
        results.append(dict(id=r["id"],status="matched" if not diff else "mismatch",fields=diff,
                            **({"archive_arena":v["arena"],"official_pdf_venue":r.get("venue_header")} if v and diff else {})))
    return {"n":len(results),"matched":sum(r["status"]=="matched" for r in results),
            "mismatches":[r for r in results if r["status"]!="matched"]}
