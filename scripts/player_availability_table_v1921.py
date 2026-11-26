"""Independent column/row table verification on the original fixed 20 cutoffs."""
import io,re,hashlib,unicodedata
from collections import Counter,defaultdict
from datetime import datetime,timedelta
from bisect import bisect_right
from concurrent.futures import ThreadPoolExecutor
from records import require,read
from quantitative import save
from historical_quality import canonical_digest
from historical_training import team
from player_availability_v1921_retry2 import get,eastern,namekey,compact,ET,STATUS
from sdv_venue_archive_v187 import scope,game_rows,day_of
from pathlib import Path

LABELS=("GameDate","GameTime","Matchup","Team","PlayerName","CurrentStatus","Reason")
HEADER="".join(LABELS)

def glyph_rows(chars,tolerance=2.0):
    rows=[]
    for c in sorted(chars,key=lambda a:((a["top"]+a["bottom"])/2,a["x0"])):
        y=(c["top"]+c["bottom"])/2
        if not rows or abs(y-rows[-1][0])>tolerance:rows.append((y,[c]))
        else:rows[-1][1].append(c)
    return [(y,sorted(cs,key=lambda c:c["x0"])) for y,cs in rows]

def glyph_text(cs):return compact("".join(c["text"] for c in cs))
def header_columns(cs):
    # Map each normalized header character to its own geometric origin.
    chars=[(z,c["x0"]) for c in cs for z in compact(c["text"])]
    text="".join(z for z,_ in chars)
    if text!=HEADER:return None
    starts=[];i=0
    for lab in LABELS:
        starts.append(chars[i][1]);i+=len(lab)
    require(all(a<b for a,b in zip(starts,starts[1:])),"Table header positions not ordered")
    # Text in these tables is left aligned; tolerance only for glyph side bearings.
    return starts

def cells(cs,starts):
    bins=[[] for _ in starts]
    for c in cs:
        i=bisect_right([x-3 for x in starts],c["x0"])-1
        if 0<=i<len(bins):bins[i].append(c)
    return [glyph_text(x) for x in bins]

def table_rows(raw,matchup,day,teamnames):
    import pdfplumber
    out=Counter();state={"date":None,"matchup":None,"team":None,"time":None}
    names={compact(n):t for n,t in teamnames.items()};starts=None;header_count=0;clock=set();unknown=Counter()
    with pdfplumber.open(io.BytesIO(raw)) as doc:
        for page in doc.pages:
            lines=glyph_rows(page.dedupe_chars(tolerance=0.5).chars)
            page_headers=[(y,header_columns(cs)) for y,cs in lines if glyph_text(cs)==HEADER]
            if page_headers:
                require(len(page_headers)==1,"Multiple table headers")
                hy,starts=page_headers[0];header_count+=1
            else:hy=0
            require(starts is not None,"No table column anchors")
            for y,cs in lines:
                z=glyph_text(cs)
                if y<=hy or not z or "InjuryReport" in z or re.fullmatch(r"Page\d+of\d+",z,re.I) or z==HEADER:continue
                d,tm,m,t,p,s,reason=cells(cs,starts)
                if d:
                    if re.fullmatch(r"\d{1,2}/\d{1,2}/\d{4}",d):
                        state.update(date=datetime.strptime(d,"%m/%d/%Y").date().isoformat(),matchup=None,team=None,time=None)
                    else:
                        if state["matchup"]==matchup:unknown["unparsed_date_cell"]+=1
                        continue
                if tm:
                    if re.fullmatch(r"\d{1,2}:\d{2}\(ET\)",tm):state["time"]=tm
                    elif state["matchup"]==matchup:unknown["unparsed_time_cell"]+=1
                if m:
                    if re.fullmatch(r"[A-Z]{2,3}@[A-Z]{2,3}",m):
                        state["matchup"]=m;state["team"]=None
                    else:
                        state["matchup"]=None;state["team"]=None
                if t:
                    state["team"]=names.get(t)
                if state["date"]!=day or state["matchup"]!=matchup:continue
                if state["time"]:clock.add(state["time"])
                # Do not read medical reason text, except the explicit submission sentinel.
                if "NOTYETSUBMITTED" in (p+s+reason).upper():
                    if state["team"]:out[state["team"],"","NOT YET SUBMITTED"]+=1
                    else:unknown["submission_without_team"]+=1
                    continue
                if not p and not s:continue
                if s in STATUS and p.count(",")==1 and state["team"]:
                    out[state["team"],namekey(p),s]+=1
                else:unknown["unparsed_player_or_status_cell"]+=1
    require(header_count>0,"Missing header")
    return out,dict(unknown),sorted(clock),header_count

def study(root):
    import pyarrow.parquet as pq
    prev=read(root/"reports/quantitative/player_availability_v1921_retry2.json")
    audit=prev["player_audit"];cfg=read(root/"config/player_availability_scope_v1921.json")
    require(prev["status"]=="historical_availability_quality_audit_complete" and audit["scope_sha256"]==canonical_digest(cfg),"Parent scope")
    require(all(cfg["limits"][k] is False for k in ("production_active","recurring_refresh","market_linkage","wagering_use")),"Research isolation")
    require(len(cfg["assets"])==5 and sum(x["bytes"] for x in cfg["assets"])<=cfg["limits"]["max_injury_bytes"],"Fixed file cap")
    refs=audit["sample_receipts"];require(len(refs)==20 and len({r["pdf_sha256"] for r in refs})==19,"Frozen sample")
    keys={(r["id"],r["report_utc"]) for r in refs};gids={r["id"] for r in refs}
    require(len(keys)==19 and len(gids)==10,"Frozen cutoff count")
    fixtures={}
    for a in scope(root)["assets"]:
        raw=get(a["url"],a["bytes"],blob=a["git_blob_sha1"])
        import json
        for x in game_rows(json.loads(raw)):
            gid=str(x["gameId"]).zfill(10)
            if gid not in gids:continue
            require(gid not in fixtures,"Duplicate fixture")
            h,v=x["homeTeam"],x["awayTeam"]
            tip=datetime.fromisoformat(str(x["gameDateTimeUTC"]).replace("Z","+00:00"))
            fixtures[gid]={"day":day_of(x["gameDateEst"]),"home":team(h["teamTricode"]),"away":team(v["teamTricode"]),"tip":tip,
                           "teams":{int(h["teamId"]):team(h["teamTricode"]),int(v["teamId"]):team(v["teamTricode"])},"season":a["season"]}
    require(set(fixtures)==gids,"Fixture coverage")
    samples=defaultdict(Counter);names=defaultdict(dict)
    for a in cfg["assets"]:
        y=a["season"];require(a["url"]==f"https://github.com/sportsdataverse/sportsdataverse-data/releases/download/nba_stats_injury_report/injury_report_{y+1}.parquet","Source URL")
        raw=get(a["url"],a["bytes"],sha=a["sha256"]);f=pq.ParquetFile(io.BytesIO(raw))
        require(f.metadata.num_rows<=cfg["limits"]["max_rows_per_season"],"Row cap")
        cols=["game_id","report_datetime","game_date","away_team_abbr","home_team_abbr","team","team_id","report_player_name","current_status","reason"]
        for batch in f.iter_batches(columns=cols,batch_size=20000):
            for row in batch.to_pylist():
                gid=str(row["game_id"] or "").zfill(10)
                if gid not in fixtures:continue
                try:ts=eastern(row["report_datetime"]).isoformat()
                except ValueError:continue
                k=(gid,ts)
                if k not in keys:continue
                g=fixtures[gid];require(y==g["season"] and str(row["game_date"])[:10]==g["day"],"Sample date/season mismatch")
                require(team(row["away_team_abbr"])==g["away"] and team(row["home_team_abbr"])==g["home"],"Sample fixture mismatch")
                t=g["teams"][int(row["team_id"])];n=namekey(row["report_player_name"] or "");s=row["current_status"]
                if not n and str(row["reason"]).strip().upper()=="NOT YET SUBMITTED":s="NOT YET SUBMITTED"
                else:require(n and s in STATUS,"Sample state invalid")
                samples[k][t,n,s]+=1;names[k][str(row["team"])]=t
    require(set(samples)==keys,"Sample rows missing")
    def check(r):
        gid=r["id"];ts=r["report_utc"];k=(gid,ts);g=fixtures[gid];ref=samples[k]
        expected=sum(ref.values());out={"id":gid,"cutoff_minutes":r["cutoff_minutes"],"source_url":r["source_url"],"report_utc":ts,"pdf_sha256":r["pdf_sha256"],"archive_rows":expected,"status":"unresolved"}
        try:
            require(expected==r["archive_rows"],"Archive sample count changed")
            require(r["pypdf_header_verified"] and r["fitz_header_verified"],"Prior clock not verified")
            # Prior exact multiset success is required, not merely equal counts.
            engines=[p for p in ("pypdf","fitz") if r[p+"_rows"]==r[p+"_matched_rows"]==expected]
            require(engines,"No previously matching extractor")
            url=r["source_url"];require(url.startswith("https://ak-static.cms.nba.com/referee/injury/Injury-Report_") and url.endswith(".pdf"),"PDF scope")
            raw=get(url,5000000);require(hashlib.sha256(raw).hexdigest()==r["pdf_sha256"],"PDF hash changed")
            rows,errors,clocks,headers=table_rows(raw,g["away"]+"@"+g["home"],g["day"],names[k])
            report=datetime.fromisoformat(ts);cutoff=g["tip"]-timedelta(minutes=r["cutoff_minutes"])
            wall=g["tip"].astimezone(ET).strftime("%I:%M")+"(ET)"
            # PDF game-time column is 12-hour without AM/PM: only corroborates wall-clock, not actual tip.
            clock_ok=clocks==[wall] or clocks==[wall.lstrip("0")]
            out.update(prior_exact_engines=engines,table_rows=sum(rows.values()),matched_rows=sum((rows&ref).values()),table_parse_errors=errors,
                header_pages=headers,printed_game_clock_matches_schedule=clock_ok,scheduled_tip_utc=g["tip"].isoformat(),printed_report_to_cutoff_minutes=(cutoff-report).total_seconds()/60)
            if rows==ref and not errors and clock_ok and report<=cutoff:out["status"]="match"
        except Exception as e:out["detail"]=str(e)[:250]
        return out
    with ThreadPoolExecutor(max_workers=2) as pool:out=list(pool.map(check,refs))
    ok=all(x["status"]=="match" for x in out)
    return {"status":"fixed_sample_table_audit_complete","parent_sha256":canonical_digest(prev),"scope_sha256":canonical_digest(cfg),"sample_counts":dict(Counter(x["status"] for x in out)),
            "sample_receipts":out,"all_sample_table_fields_passed":ok,"archive_rows":sum(x["archive_rows"] for x in out),"matched_rows":sum(x.get("matched_rows",0) for x in out),
            "admission_status":"table_sample_passed_scheduled_cutoff_research_only" if ok else "table_sample_not_passed",
            "time_boundary":{"scheduled_tip":"historical archived schedule UTC; not actual tip and not authenticated contemporaneous schedule version","report_time":"official printed time, not verified publication or retrieval time","public_release_time":None,"actual_tip_time":None,"true_pregame_admission":False,"training":"not_run; original scope quality-only; any subsequent retrospective probability study must explicitly use printed-time scheduled-cutoff estimand, unknown handling and timing sensitivity; prospective admission requires timestamped acquisition and actual-tip verification"},
            "raw_rows_persisted":0,"production_active":False,"training":{"status":"not_run"}}
def run():
    root=Path(__file__).resolve().parents[1]
    try:r=study(root)
    except Exception as e:r={"status":"fixed_sample_table_audit_failed","detail":str(e)[:400],"error":type(e).__name__,"training":{"status":"blocked"}}
    save(root/"reports/quantitative/player_availability_v1921_table.json",r)
    import json
    print(json.dumps(r))
if __name__=="__main__":run()
