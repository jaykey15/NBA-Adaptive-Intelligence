"""Fixed historical injury report quality audit; no training or persistent player rows."""
import io,json,hashlib,re,urllib.request,unicodedata
from collections import defaultdict,Counter
from datetime import datetime,date,timedelta,timezone
from zoneinfo import ZoneInfo
from concurrent.futures import ThreadPoolExecutor
from records import require,read
from historical_training import team
from sdv_venue_archive_v187 import scope,game_rows,day_of
from historical_quality import canonical_digest
from player_quality_v190 import load_asset
from official_final_box_v1869 import fitz_layout
ET=ZoneInfo("America/New_York")
STATUS={"Available","Probable","Questionable","Doubtful","Out"}
def norm(s):return "".join(c for c in unicodedata.normalize("NFKD",str(s)).lower() if c.isascii() and c.isalnum())
def namekey(s):
    p=str(s).split(",",1)
    return norm(p[1]+p[0]) if len(p)==2 else norm(s)
def eastern(s):
    v=s if isinstance(s,datetime) else datetime.fromisoformat(str(s))
    require(v.tzinfo is None,"Report timestamp not naive Eastern")
    a=v.replace(tzinfo=ET,fold=0);b=v.replace(tzinfo=ET,fold=1)
    require(a.utcoffset()==b.utcoffset(),"Ambiguous or nonexistent Eastern wall time")
    return a.astimezone(timezone.utc)
def get(url,n,sha=None,blob=None):
    req=urllib.request.Request(url,headers={"User-Agent":"Private-Static-Basketball-Research/1.9.2.1"})
    with urllib.request.urlopen(req,timeout=30) as resp:raw=resp.read(n+1)
    require(len(raw)<=n,"Byte cap")
    if sha:require(len(raw)==n and hashlib.sha256(raw).hexdigest()==sha,"Asset hash/size changed")
    if blob:require(len(raw)==n and hashlib.sha1(b"blob "+str(n).encode()+b"\0"+raw).hexdigest()==blob,"Schedule blob changed")
    return raw
def schedule(root,games):
    idx={g["id"]:g for g in games};out={};counts=Counter();schemas={}
    for a in scope(root)["assets"]:
        raw=get(a["url"],a["bytes"],blob=a["git_blob_sha1"]);rr=game_rows(json.loads(raw))
        schemas[str(a["season"])]=sorted(rr[0].keys())
        for x in rr:
            gid=str(x["gameId"]).zfill(10)
            if gid not in idx:continue
            require(gid not in out,"Schedule duplicate")
            g=idx[gid];h=x["homeTeam"];v=x["awayTeam"]
            require(team(h["teamTricode"])==g["home"] and team(v["teamTricode"])==g["away"] and day_of(x["gameDateEst"])==g["day"],"Fixture identity mismatch")
            z={"day":g["day"],"season":g["season"],"home":g["home"],"away":g["away"],"team_ids":{int(h["teamId"]):g["home"],int(v["teamId"]):g["away"]},"tip":None}
            try:
                t=datetime.fromisoformat(str(x["gameDateTimeUTC"]).replace("Z","+00:00"))
                require(t.tzinfo is not None and t.utcoffset()==timedelta(0),"UTC timestamp missing offset")
                local=t.astimezone(ET)
                require(local.date().isoformat()==g["day"] and (local.hour or local.minute),"Invalid tip day or midnight")
                # Cross-check Eastern wall-clock representation when supplied.
                wall=datetime.fromisoformat(str(x["gameDateTimeEst"]).replace("Z","+00:00"))
                require(wall.replace(tzinfo=None)==local.replace(tzinfo=None),"UTC/Eastern clock disagreement")
                z["tip"]=t;counts["valid_scheduled_tip"]+=1
            except Exception as e:counts["tip_unresolved:"+str(e)[:100]]+=1
            out[gid]=z
    require(len(out)==6150,"Schedule coverage")
    return out,dict(counts),schemas
def player_index(root,idx):
    import copy
    cfg=copy.deepcopy(read(root/"config/player_scope_v190.json"));cfg["columns"]["player_game_logs"]+=["player_name"]
    names=defaultdict(set);first={};globalnames=defaultdict(set)
    for a in cfg["assets"]:
        if a["kind"]!="player_game_logs":continue
        rows,_=load_asset(a,cfg)
        for x in rows:
            gid=str(x["game_id"]).zfill(10)
            if gid not in idx:continue
            g=idx[gid];t=team(x["team_abbreviation"]);p=int(x["player_id"]);n=norm(x["player_name"]);k=(a["season"],t,p)
            require(t in (g["home"],g["away"]) and n,"Player identity source invalid")
            names[k].add(n);globalnames[a["season"],p].add(n)
            first[k]=min(first.get(k,g["day"]),g["day"])
    return names,first,globalnames
def snapshot(versions,tip,minutes,max_age=24):
    if tip is None:return None,"tip_unknown"
    cutoff=tip-timedelta(minutes=minutes)
    candidates=[d for d in versions if d<=cutoff]
    if not candidates:return None,"no_earlier_report"
    latest=max(candidates)
    if cutoff-latest>timedelta(hours=max_age):return None,"stale_report"
    return latest,"selected"
def pdf_url(t):
    z=t.astimezone(ET);datepart=z.strftime("%Y-%m-%d")
    if z.date()>=date(2025,12,22):stamp=z.strftime("%I_%M%p")
    else:stamp=z.strftime("%I%p")
    return f"https://ak-static.cms.nba.com/referee/injury/Injury-Report_{datepart}_{stamp}.pdf"
def extract_rows(lines,matchup,day,teamnames):
    # Coordinate/layout row text. Preserve current matchup and team across wrapped rows/pages.
    out=Counter();game=None;current=None;dt=None;printed_times=set()
    for line in lines:
        if re.search(r"Game Date\s+Game Time",line,re.I):continue
        d=re.search(r"\b(\d{2}/\d{2}/\d{4})\b",line)
        if d:dt=datetime.strptime(d[1],"%m/%d/%Y").date().isoformat()
        m=re.search(r"\b([A-Z]{2,3}@[A-Z]{2,3})\b",line)
        if m:game=m[1];current=None
        if game!=matchup or dt!=day:continue
        tm=re.search(r"\b(\d{1,2}:\d{2})\s*\(ET\)",line)
        if tm:printed_times.add(tm[1])
        for name,t in teamnames.items():
            if name in line:current=t;line=line.split(name,1)[1];break
        if not current:continue
        if "NOT YET SUBMITTED" in line.upper():out[current,"","NOT YET SUBMITTED"]+=1;continue
        m=re.search(r"\b(Available|Probable|Questionable|Doubtful|Out)\b",line)
        if m:
            player=line[:m.start()].strip()
            if "," in player:out[current,namekey(player),m[1]]+=1
    return out
def sample_one(z,idx,versions):
    gid,t=z["id"],z["time"];g=idx[gid];url=pdf_url(t);out={"id":gid,"cutoff_minutes":z["cutoff"],"report_utc":t.isoformat(),"source_url":url,"status":"unavailable"}
    try:
        import fitz
        from pypdf import PdfReader
        raw=get(url,5000000);out["pdf_sha256"]=hashlib.sha256(raw).hexdigest()
        a=PdfReader(io.BytesIO(raw));aa=[p.extract_text(extraction_mode="layout") or "" for p in a.pages]
        with fitz.open(stream=raw,filetype="pdf") as doc:bb=[fitz_layout(p) for p in doc]
        expected=t.astimezone(ET).replace(tzinfo=None)
        def head(pages):
            m=re.search(r"Injury Report:\s*(\d{2}/\d{2}/\d{2})\s+(\d{1,2}:\d{2}\s*[AP]M)",pages[0],re.I)
            require(m is not None,"PDF timestamp missing")
            return datetime.strptime(m[1]+" "+m[2].upper(),"%m/%d/%y %I:%M %p")
        require(head(aa)==head(bb)==expected,"PDF header timestamp differs")
        rawrows=versions[gid][t];names={x["team_name"]:x["team"] for x in rawrows}
        matchup=g["away"]+"@"+g["home"]
        x=extract_rows("\n".join(aa).splitlines(),matchup,g["day"],names)
        y=extract_rows("\n".join(bb).splitlines(),matchup,g["day"],names)
        ref=Counter((q["team"],q["name"],q["status"]) for q in rawrows)
        out.update(archive_rows=sum(ref.values()),pypdf_rows=sum(x.values()),fitz_rows=sum(y.values()),dual_matched_rows=sum((x&y&ref).values()),
                   status="match" if x==y==ref and ref else "mismatch")
    except Exception as e:out["detail"]=str(e)[:200]
    return out
def study(games,root,parent):
    import pyarrow.parquet as pq
    cfg=read(root/"config/player_availability_scope_v1921.json")
    require(cfg["decision"]=="bounded_fixed_closed_season_availability_quality_only" and all(cfg["limits"][k] is False for k in ("production_active","recurring_refresh","market_linkage","wagering_use")),"Isolation")
    require(len(cfg["assets"])==5 and sum(x["bytes"] for x in cfg["assets"])<=cfg["limits"]["max_injury_bytes"],"Scope")
    prior=read(root/"reports/quantitative/player_dependency_v1911.json")
    require(prior["status"]=="historical_player_dependency_complete" and prior["admission"]["canonical_corrected_games_sha256"]==canonical_digest(games),"Parent data changed")
    idx,sc,schemas=schedule(root,games);names,first,globalnames=player_index(root,idx)
    versions=defaultdict(lambda:defaultdict(list));partitions=[];seen=set();conflict=set()
    for a in cfg["assets"]:
        y=a["season"];require(a["url"]==f"https://github.com/sportsdataverse/sportsdataverse-data/releases/download/nba_stats_injury_report/injury_report_{y+1}.parquet","URL scope")
        raw=get(a["url"],a["bytes"],sha=a["sha256"]);pf=pq.ParquetFile(io.BytesIO(raw))
        require(0<pf.metadata.num_rows<=cfg["limits"]["max_rows_per_season"],"Row cap")
        c=Counter();methods=Counter()
        for batch in pf.iter_batches(columns=cfg["columns"],batch_size=20000):
            for row in batch.to_pylist():
                c["source_rows"]+=1
                gid=str(row["game_id"] or "").zfill(10)
                if gid not in idx:
                    c["unlinked_game_id" if not row["game_id"] else "outside_regular_cohort"]+=1;continue
                g=idx[gid]
                try:
                    require(int(row["season"])==y+1 and g["season"]==y,"Season")
                    require(str(row["game_date"])[:10]==g["day"],"Game date")
                    require(team(row["away_team_abbr"])==g["away"] and team(row["home_team_abbr"])==g["home"],"Matchup")
                    t=g["team_ids"][int(row["team_id"])]
                    ts=eastern(row["report_datetime"])
                    # Reports may include games already started; retain counts only, no pregame row.
                    if g["tip"] is not None and ts>=g["tip"]:c["post_or_at_tip_rows"]+=1;continue
                    n=namekey(row["report_player_name"] or "");status=row["current_status"];pid=row["person_id"]
                    if not n and str(row["reason"]).strip().upper()=="NOT YET SUBMITTED":
                        status="NOT YET SUBMITTED";link="not_submitted"
                    else:
                        require(n and status in STATUS,"Invalid name/status")
                        if pid is None:link="id_missing"
                        else:
                            pid=int(pid);k=(y,t,pid)
                            if n in names.get(k,set()):
                                link="prior_same_team_name" if first[k]<g["day"] else "same_team_retrospective_only"
                            elif n in globalnames.get((y,pid),set()):link="league_name_not_same_team"
                            else:link="name_unconfirmed"
                        methods[str(row["match_method"])]+=1
                    # Key on report/team/name, not ID; preserve conflicts separately.
                    k=(gid,ts,t,n)
                    q={"team":t,"team_name":str(row["team"]),"name":n,"status":status,"link":link,"pid":pid}
                    if k in seen:
                        c["duplicate_keys"]+=1;conflict.add((gid,ts));continue
                    seen.add(k);versions[gid][ts].append(q);c["retained_rows"]+=1;c[link]+=1
                except Exception as e:c["invalid:"+str(e)[:100]]+=1
        partitions.append({"season":y,"sha256":a["sha256"],"bytes":a["bytes"],"counts":dict(c),"match_methods":dict(methods)})
    coverage={};selected={};stats={}
    for m in cfg["cutoffs_minutes"]:
        by=defaultdict(Counter);status_counts=defaultdict(Counter);age=defaultdict(list);chosen={}
        for gid,g in idx.items():
            c=by[g["season"]];c["games"]+=1
            t,why=snapshot(versions.get(gid,{}),g["tip"],m,cfg["max_snapshot_age_hours"]);c[why]+=1
            if t is None:continue
            chosen[gid]=t;age[g["season"]].append((g["tip"]-timedelta(minutes=m)-t).total_seconds()/60)
            if (gid,t) in conflict:c["snapshot_duplicate_conflict"]+=1;continue
            rs=versions[gid][t];group=defaultdict(list)
            for q in rs:group[q["team"]].append(q)
            good=0;linked=0
            for side in ("home","away"):
                q=group[g[side]]
                if not q:c["team_missing"]+=1;continue
                if any(x["status"]=="NOT YET SUBMITTED" for x in q):c["team_not_submitted"]+=1;continue
                good+=1;c["team_has_listings"]+=1
                if all(x["link"]=="prior_same_team_name" for x in q):linked+=1
                for x in q:status_counts[g["season"]][x["status"]]+=1;c["snapshot_"+x["link"]]+=1
            c["both_teams_have_listings"]+=int(good==2);c["both_teams_all_prior_linked"]+=int(linked==2)
        coverage[str(m)]={str(y):{"counts":dict(c),"statuses":dict(status_counts[y]),"median_snapshot_age_minutes":sorted(age[y])[len(age[y])//2] if age[y] else None} for y,c in by.items()}
        selected[m]=chosen
    plan=read(root/"reports/quantitative/sdv_advanced_sample_v1868.json")["sample"];picked=[]
    for y in range(2021,2026):
        gs=[x["id"] for x in plan if idx[x["id"]]["season"]==y][:2];require(len(gs)==2,"Fixed sample")
        for gid in gs:
            for m in cfg["cutoffs_minutes"]:
                picked.append({"id":gid,"cutoff":m,"time":selected[m].get(gid)})
    require(len(picked)<=cfg["sample"]["max_pdfs"],"PDF request cap")
    def run(z):
        return sample_one(z,idx,versions) if z["time"] is not None else {"id":z["id"],"cutoff_minutes":z["cutoff"],"status":"no_eligible_snapshot"}
    with ThreadPoolExecutor(max_workers=2) as pool:refs=list(pool.map(run,picked))
    # Aggregate evidence only; row-level status/reason and identities not persisted.
    return {"status":"historical_availability_quality_audit_complete","admission_status":"not_admitted_pending_actual_tip_and_identity_review","parent_sha256":canonical_digest(prior),"scope_sha256":canonical_digest(cfg),"raw_rows_persisted":0,"schedule_counts":sc,"schedule_schema_keys":schemas,"partitions":partitions,"coverage":coverage,"sample_receipts":refs,"sample_counts":dict(Counter(x["status"] for x in refs)),"training":{"status":"blocked"},"notes":cfg["notes"]}
