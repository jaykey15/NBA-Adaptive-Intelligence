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
    names=defaultdict(set);first={};globalnames=defaultdict(set);name_first={};by_name=defaultdict(set)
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
            nk=(y0:=a["season"],t,p,n);name_first[nk]=min(name_first.get(nk,g["day"]),g["day"]);by_name[y0,t,n].add(p)
    return names,first,globalnames,name_first,by_name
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
def compact(s):
    return re.sub(r"\s+","",unicodedata.normalize("NFKC",str(s)))

def extract_rows(lines,matchup,day,teamnames):
    # Both engines emit independent row streams. Remove intra-glyph and
    # layout whitespace before structural recognition; never use archive
    # player names or statuses to locate a match.
    out=Counter();game=None;current=None;dt=None
    names=sorted([(compact(n),t) for n,t in teamnames.items()],key=lambda z:-len(z[0]))
    for line in lines:
        z=compact(line)
        if not z or "InjuryReport" in z or "GameDateGameTime" in z or re.fullmatch(r"Page\d+of\d+",z,re.I):continue
        d=re.search(r"(\d{1,2}/\d{1,2}/\d{4})(?!\d)",z)
        # With a compacted adjacent clock (e.g. 202207:00), year is
        # exactly four digits and can precede a digit. Recover date.
        if not d:d=re.search(r"^(\d{1,2}/\d{1,2}/\d{4})",z)
        if d:
            try:dt=datetime.strptime(d[1],"%m/%d/%Y").date().isoformat()
            except ValueError:continue
        m=re.search(r"([A-Z]{2,3}@[A-Z]{2,3})",z)
        if m:
            game=m[1];current=None
            # Some PDF extracts retain preceding clock punctuation and
            # trailing team text; only use text after the game token.
            z=z[m.end():]
        if game!=matchup or dt!=day:continue
        for n,t in names:
            if n in z:
                current=t;z=z.split(n,1)[1];break
        if current is None:continue
        if "NOTYETSUBMITTED" in z.upper():
            out[current,"","NOT YET SUBMITTED"]+=1;continue
        # One player row: surname, given name and printed status.
        # Exclude reason-only lines, digits/date, and arbitrary preceding text.
        m=re.search(r"(Available|Probable|Questionable|Doubtful|Out)",z)
        if m:
            player=z[:m.start()]
            if player.count(",")==1 and re.fullmatch(r"[^\W\d_][^\d:;@/]*,[^\W\d_][^\d:;@/]*",player,re.UNICODE):
                out[current,namekey(player),m[1]]+=1
    return out

def sample_one(z,idx,versions):
    gid,t=z["id"],z["time"];g=idx[gid];url=pdf_url(t);out={"id":gid,"cutoff_minutes":z["cutoff"],"report_utc":t.isoformat(),"source_url":url,"status":"unavailable"}
    try:
        import fitz
        from pypdf import PdfReader
        raw=get(url,5000000);out["pdf_sha256"]=hashlib.sha256(raw).hexdigest()
        require(out["pdf_sha256"]==z["expected_sha256"],"Original sample PDF hash changed")
        a=PdfReader(io.BytesIO(raw));aa=[p.extract_text(extraction_mode="layout") or "" for p in a.pages]
        with fitz.open(stream=raw,filetype="pdf") as doc:bb=[fitz_layout(p) for p in doc]
        expected=t.astimezone(ET).replace(tzinfo=None)
        # Header text can have inter-glyph spaces, layout line breaks, or spaced colon.
        # Independently use plain extraction for the header; keep separate layout engines for rows.
        def head(txt):
            z=re.sub(r"\s+","",unicodedata.normalize("NFKC",txt))
            m=re.search(r"InjuryReport:?\s*(\d{1,2}/\d{1,2}/(?:\d{4}|\d{2}))(\d{1,2}:\d{2})([AP]M)",z,re.I)
            require(m is not None,"PDF timestamp missing")
            fmt="%m/%d/%Y" if len(m[1].split("/")[-1])==4 else "%m/%d/%y"
            return datetime.strptime(m[1]+" "+m[2]+" "+m[3].upper(),fmt+" %I:%M %p")
        with fitz.open(stream=raw,filetype="pdf") as doc:plain_b=doc[0].get_text()
        plain_a=a.pages[0].extract_text() or ""
        # Report header evidence with no raw report text.
        out["pypdf_header_verified"]=False;out["fitz_header_verified"]=False
        out["pypdf_header_verified"]=head(plain_a)==expected
        out["fitz_header_verified"]=head(plain_b)==expected
        require(out["pypdf_header_verified"] and out["fitz_header_verified"],"PDF header timestamp differs")
        rawrows=versions[gid][t];names={x["team_name"]:x["team"] for x in rawrows}
        matchup=g["away"]+"@"+g["home"]
        x=extract_rows("\n".join(aa).splitlines(),matchup,g["day"],names)
        y=extract_rows("\n".join(bb).splitlines(),matchup,g["day"],names)
        ref=Counter((q["team"],q["name"],q["status"]) for q in rawrows)
        out.update(archive_rows=sum(ref.values()),pypdf_rows=sum(x.values()),fitz_rows=sum(y.values()),pypdf_matched_rows=sum((x&ref).values()),fitz_matched_rows=sum((y&ref).values()),dual_matched_rows=sum((x&y&ref).values()),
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
    prev=read(root/"reports/quantitative/player_availability_v1921.json")["player_audit"]
    require(prev["status"]=="historical_availability_quality_audit_complete" and prev["scope_sha256"]==canonical_digest(cfg),"Prior sample/scope changed")
    idx,sc,schemas=schedule(root,games);names,first,globalnames,name_first,by_name=player_index(root,idx)
    versions=defaultdict(lambda:defaultdict(list));league_versions=defaultdict(set);partitions=[];seen=set();conflict=set()
    for a in cfg["assets"]:
        y=a["season"];require(a["url"]==f"https://github.com/sportsdataverse/sportsdataverse-data/releases/download/nba_stats_injury_report/injury_report_{y+1}.parquet","URL scope")
        raw=get(a["url"],a["bytes"],sha=a["sha256"]);pf=pq.ParquetFile(io.BytesIO(raw))
        require(0<pf.metadata.num_rows<=cfg["limits"]["max_rows_per_season"],"Row cap")
        c=Counter();methods=Counter()
        for batch in pf.iter_batches(columns=cfg["columns"],batch_size=20000):
            for row in batch.to_pylist():
                c["source_rows"]+=1
                try:league_versions[y].add(eastern(row["report_datetime"]))
                except Exception:c["league_version_invalid_timestamp"]+=1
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
                            candidates={p for p in by_name[y,t,n] if name_first[y,t,p,n]<g["day"]}
                            if n in names.get(k,set()):
                                link="prior_same_team_name" if candidates=={pid} else ("prior_name_ambiguous_or_conflicting" if candidates else "same_team_retrospective_only")
                            elif n in globalnames.get((y,pid),set()):link="league_name_not_same_team"
                            else:link="name_unconfirmed"
                        # Additional strict prospective linkage audit, using report name only and earlier team-game histories.
                        candidate_ids={p for p in by_name[y,t,n] if name_first[y,t,p,n]<g["day"]}
                        c["name_only_unique_prior_id" if len(candidate_ids)==1 else ("name_only_ambiguous_prior_id" if candidate_ids else "name_only_no_prior_id")]+=1
                        if len(candidate_ids)==1 and pid is not None and pid not in candidate_ids:c["name_only_source_id_conflict"]+=1
                        methods[str(row["match_method"])]+=1
                    # Key on report/team/name, not ID; preserve conflicts separately.
                    k=(gid,ts,t,n)
                    q={"team":t,"team_name":str(row["team"]),"name":n,"status":status,"link":link,"pid":pid,"prior_candidate_count":len(candidate_ids) if n else None,"prior_candidate_agrees":len(candidate_ids)==1 and pid in candidate_ids if n else None}
                    if k in seen:
                        c["duplicate_keys"]+=1;conflict.add((gid,ts));continue
                    seen.add(k);versions[gid][ts].append(q);c["retained_rows"]+=1;c[link]+=1
                except Exception as e:c["invalid:"+str(e)[:100]]+=1
        partitions.append({"season":y,"sha256":a["sha256"],"bytes":a["bytes"],"counts":dict(c),"match_methods":dict(methods)})
    coverage={};selected={};stats={};league_comparison={}
    from bisect import bisect_right
    clocks={y:sorted(ts) for y,ts in league_versions.items()}
    for m in cfg["cutoffs_minutes"]:
        by=defaultdict(Counter);status_counts=defaultdict(Counter);age=defaultdict(list);chosen={};league=defaultdict(Counter)
        for gid,g in idx.items():
            c=by[g["season"]];c["games"]+=1
            t,why=snapshot(versions.get(gid,{}),g["tip"],m,cfg["max_snapshot_age_hours"]);c[why]+=1
            # Separate latest league-version coverage from legacy per-game selection.
            # Never use an older game report when the game is absent in the latest
            # global version. Missing may reflect omission or parser coverage,
            # so it is unknown, not healthy.
            l=league[g["season"]];l["games"]+=1
            if g["tip"] is not None:
                cutoff=g["tip"]-timedelta(minutes=m);cs=clocks[g["season"]];i=bisect_right(cs,cutoff)-1
                if i<0:l["no_earlier_league_version"]+=1
                elif cutoff-cs[i]>timedelta(hours=cfg["max_snapshot_age_hours"]):l["stale_league_version"]+=1
                elif cs[i] not in versions.get(gid,{}):
                    l["game_missing_latest_league_version"]+=1
                    if t is not None:l["legacy_carried_older_game_version"]+=1
                else:
                    l["game_in_latest_league_version"]+=1
                    require(t==cs[i],"Global versus game snapshot inconsistency")
            else:l["tip_unknown"]+=1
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
        league_comparison[str(m)]={str(y):dict(c) for y,c in league.items()}
    plan=read(root/"reports/quantitative/sdv_advanced_sample_v1868.json")["sample"];picked=[]
    for y in range(2021,2026):
        gs=[x["id"] for x in plan if idx[x["id"]]["season"]==y][:2];require(len(gs)==2,"Fixed sample")
        for gid in gs:
            for m in cfg["cutoffs_minutes"]:
                t=selected[m].get(gid);old=next(x for x in prev["sample_receipts"] if x["id"]==gid and x["cutoff_minutes"]==m)
                require(t is not None and t.isoformat()==old["report_utc"] and pdf_url(t)==old["source_url"],"Frozen sample changed")
                picked.append({"id":gid,"cutoff":m,"time":t,"expected_sha256":old["pdf_sha256"]})
    require(len(picked)<=cfg["sample"]["max_pdfs"],"PDF request cap")
    def run(z):
        return sample_one(z,idx,versions) if z["time"] is not None else {"id":z["id"],"cutoff_minutes":z["cutoff"],"status":"no_eligible_snapshot"}
    with ThreadPoolExecutor(max_workers=2) as pool:refs=list(pool.map(run,picked))
    # Aggregate evidence only; row-level status/reason and identities not persisted.
    return {"status":"historical_availability_quality_audit_complete","admission_status":"not_admitted_pending_actual_tip_and_identity_review","parent_sha256":canonical_digest(prior),"scope_sha256":canonical_digest(cfg),"raw_rows_persisted":0,"schedule_counts":sc,"schedule_schema_keys":schemas,"partitions":partitions,"coverage":coverage,"league_version_comparison":league_comparison,"sample_receipts":refs,"sample_counts":dict(Counter(x["status"] for x in refs)),"training":{"status":"blocked"},"prior_audit_sha256":canonical_digest(prev),"notes":cfg["notes"]+["Retry uses name-specific first-seen chronology, not future aliases; original sample bytes pinned. Independent compact-layout extraction and league-wide version clock comparison. Actual publication/tip still not authenticated."]}
