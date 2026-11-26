"""V2.0.1 one-time quality audit; only aggregate receipts, no model training."""
import hashlib, io, json, re, urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from records import PROJECT, read, require, now
from historical_training import team
from sdv_venue_archive_v187 import scope, game_rows, day_of
from player_availability_v1921_retry2 import get, eastern, pdf_url, ET, STATUS, namekey
from player_availability_table_v1921 import table_rows

def blob_sha(p):
    raw=p.read_bytes()
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()

def api(url):
    req=urllib.request.Request(url,headers={"User-Agent":"Private-static-research-v201","Accept":"application/vnd.github+json"})
    with urllib.request.urlopen(req,timeout=20) as resp:
        raw=resp.read(5_000_001)
    require(len(raw)<=5_000_000,"metadata cap")
    return json.loads(raw)

def inventory(cfg):
    result={}
    base="https://api.github.com/repos/sportsdataverse/sportsdataverse-data/releases"
    for tag in cfg["metadata_inventory"]["tags"]:
        try:
            rel=api(base+"/tags/"+tag)
            require(rel["tag_name"]==tag,"tag mismatch")
            assets=[]
            for page in range(1,5):
                rr=api(base+"/"+str(rel["id"])+"/assets?per_page=100&page="+str(page))
                require(isinstance(rr,list),"unexpected metadata")
                assets.extend(rr)
                if len(rr)<100:break
            else:raise ValueError("metadata pagination cap")
            selected=[]
            for a in assets:
                m=re.search(r"(20\d\d)\.parquet$",a["name"])
                if not m or int(m[1]) not in cfg["metadata_inventory"]["season_end"]:continue
                selected.append({k:a.get(k) for k in ("id","name","size","digest","updated_at","browser_download_url")})
            result[tag]={"status":"metadata_only","assets":selected,"release_id":rel["id"],"total_assets":len(assets)}
        except Exception as e:result[tag]={"status":"unavailable","reason":str(e)[:180]}
    return result

def fixtures(sample):
    expected={s["id"]:s for s in sample}
    out={}
    for a in scope(PROJECT)["assets"]:
        raw=get(a["url"],a["bytes"],blob=a["git_blob_sha1"])
        for r in game_rows(json.loads(raw)):
            gid=str(r["gameId"]).zfill(10)
            if gid not in expected:continue
            require(gid not in out,"duplicate fixture")
            h,v=r["homeTeam"],r["awayTeam"]
            g=expected[gid]
            day=day_of(r["gameDateEst"])
            tip=datetime.fromisoformat(str(r["gameDateTimeUTC"]).replace("Z","+00:00"))
            require((team(h["teamTricode"]),team(v["teamTricode"]),day)==(g["home"],g["away"],g["day"]),"fixture identity conflict")
            require(tip.utcoffset()==timedelta(0) and tip.astimezone(ET).date().isoformat()==day,"invalid tip")
            wall=datetime.fromisoformat(str(r["gameDateTimeEst"]).replace("Z","+00:00"))
            require(wall.replace(tzinfo=None)==tip.astimezone(ET).replace(tzinfo=None),"tip clock mismatch")
            teams={int(z["teamId"]):team(z["teamTricode"]) for z in (h,v)}
            # Independent schedule team names, not candidate player/status rows.
            names={}
            for z in (h,v):
                full=(str(z.get("teamCity") or "")+" "+str(z.get("teamName") or "")).strip()
                require(full and full not in names,"schedule team name missing")
                names[full]=team(z["teamTricode"])
            out[gid]={**g,"tip":tip,"teams":teams,"names":names,"season":a["season"]}
    require(set(out)==set(expected),"sample fixture coverage")
    return out

def header(raw):
    from pypdf import PdfReader
    txt=PdfReader(io.BytesIO(raw)).pages[0].extract_text() or ""
    m=re.search(r"InjuryReport:?(\d{1,2}/\d{1,2}/(?:\d{4}|\d{2}))(\d{1,2}:\d{2})([AP]M)",re.sub(r"\s+","",txt),re.I)
    require(m is not None,"printed PDF header absent")
    fmt="%m/%d/%Y" if len(m[1].split("/")[-1])==4 else "%m/%d/%y"
    return datetime.strptime(m[1]+" "+m[2]+" "+m[3].upper(),fmt+" %I:%M %p")

def injury(cfg, lim):
    import pyarrow.parquet as pq
    from bisect import bisect_right
    plan=cfg["reference_cohort"]["sample"]
    idx=fixtures(plan)
    prior=read(PROJECT/"config/player_availability_scope_v1921.json")
    require(blob_sha(PROJECT/"config/player_availability_scope_v1921.json")==lim["prior_asset_scope_blob"],"prior scope pin changed")
    require(prior["assets"]==cfg["metadata_inventory"]["prior_injury_assets"],"asset pin mismatch")
    require(sum(a["bytes"] for a in prior["assets"])<=lim["limits"]["max_injury_bytes"],"injury byte cap")
    league=defaultdict(set); rows=defaultdict(Counter); duplicate=set(); invalid=set(); partitions=[]
    for a in prior["assets"]:
        y=a["season"];raw=get(a["url"],a["bytes"],sha=a["sha256"])
        p=pq.ParquetFile(io.BytesIO(raw));require(0<p.metadata.num_rows<=lim["limits"]["max_rows_per_season"],"row cap")
        counts=Counter(); keys=set()
        for batch in p.iter_batches(columns=prior["columns"],batch_size=20000):
            for r in batch.to_pylist():
                try:t=eastern(r["report_datetime"]);league[y].add(t)
                except Exception:counts["invalid_global_clock"]+=1;continue
                gid=str(r["game_id"] or "").zfill(10)
                if gid not in idx:continue
                g=idx[gid]; k=(gid,t)
                try:
                    require(int(r["season"])==y+1==g["season"]+1,"season")
                    require(str(r["game_date"])[:10]==g["day"] and team(r["home_team_abbr"])==g["home"] and team(r["away_team_abbr"])==g["away"],"identity")
                    if t>=g["tip"]:counts["at_or_after_scheduled_tip"]+=1;continue
                    tm=g["teams"][int(r["team_id"])]
                    n=namekey(r["report_player_name"] or "");st=r["current_status"]
                    if not n and str(r["reason"]).strip().upper()=="NOT YET SUBMITTED":st="NOT YET SUBMITTED"
                    else:
                        require(n and st in STATUS,"invalid player/status")
                        if r["person_id"] is None:counts["missing_person_id"]+=1
                    key=(gid,t,tm,n)
                    if key in keys:duplicate.add(k);counts["duplicate_keys"]+=1
                    keys.add(key);rows[k][tm,n,st]+=1;counts["sample_rows"]+=1
                except Exception as e:invalid.add(k);counts["invalid_sample_row"]+=1
        partitions.append({"season":y,"sha256":a["sha256"],"source_rows":p.metadata.num_rows,"counts":dict(counts)})
    jobs=defaultdict(list);out=[]
    for gid,g in idx.items():
        clock=sorted(league[g["season"]])
        for m in lim["limits"]["cutoffs"]:
            cutoff=g["tip"]-timedelta(minutes=m)
            j=bisect_right(clock,cutoff)-1
            z={"id":gid,"cutoff_minutes":m,"scheduled_tip_utc":g["tip"].isoformat(),"cutoff_utc":cutoff.isoformat(),"status":"unresolved"}
            if j<0:z["reason"]="no earlier league report";out.append(z);continue
            t=clock[j];z["report_utc"]=t.isoformat();z["age_minutes"]=(cutoff-t).total_seconds()/60
            k=(gid,t)
            if cutoff-t>timedelta(hours=24):z["reason"]="stale global report";out.append(z);continue
            if k in duplicate or k in invalid:z["reason"]="duplicate or invalid sample row";out.append(z);continue
            if not rows[k]:z["reason"]="game missing in latest global version";out.append(z);continue
            z["source_url"]=pdf_url(t);jobs[z["source_url"]].append((z,g,t,rows[k]))
    require(len(jobs)<=lim["limits"]["max_unique_pdfs"],"PDF cap")
    def verify(job):
        url,items=job; rr=[]
        try:
            raw=get(url,lim["limits"]["max_pdf_bytes"]);digest=hashlib.sha256(raw).hexdigest();printed=header(raw)
        except Exception as e:
            return [{**z,"reason":str(e)[:160]} for z,_,_,_ in items]
        for z,g,t,ref in items:
            z={**z,"pdf_sha256":digest,"archive_rows":sum(ref.values())}
            try:
                require(printed==t.astimezone(ET).replace(tzinfo=None),"printed report time differs")
                observed,errors,clocks,headers=table_rows(raw,g["away"]+"@"+g["home"],g["day"],g["names"])
                wall=g["tip"].astimezone(ET).strftime("%I:%M")+"(ET)"
                z.update(table_rows=sum(observed.values()),matched_rows=sum((observed&ref).values()),table_errors=errors,header_pages=headers,printed_clock_matches=clocks in ([wall],[wall.lstrip("0")]))
                z["both_teams_submitted"]=all(any(t0==tm and st!="NOT YET SUBMITTED" for (t0,n,st) in observed) and not any(t0==tm and st=="NOT YET SUBMITTED" for (t0,n,st) in observed) for tm in (g["home"],g["away"]))
                z["status"]="match" if observed==ref and not errors and z["printed_clock_matches"] else "mismatch"
            except Exception as e:z["reason"]=str(e)[:160]
            rr.append(z)
        return rr
    with ThreadPoolExecutor(max_workers=lim["limits"]["max_workers"]) as pool:
        for rr in pool.map(verify,sorted(jobs.items())):out.extend(rr)
    require(len(out)==120 and len({(z["id"],z["cutoff_minutes"]) for z in out})==120,"fixed cutoffs incomplete")
    status=Counter(z["status"] for z in out)
    full=sum(all(any(z["id"]==gid and z["cutoff_minutes"]==m and z["status"]=="match" and z.get("both_teams_submitted") for z in out) for m in (120,30)) for gid in idx)
    return {"status":"audit_executed","fixed_games":60,"fixed_cutoffs":120,"outcomes":dict(status),"both_cutoffs_matched_and_both_teams_submitted":full,"unique_pdfs_requested":len(jobs),"partitions":partitions,"sample_receipts":sorted(out,key=lambda z:(z["id"],-z["cutoff_minutes"])),"actual_publication_time_verified":False,"actual_tip_verified":False,"player_id_independent_verification_complete":False,"true_prospective_admission":False}

def run():
    cfg=read(PROJECT/"config/v201_data_admission.json")
    lim=read(PROJECT/"config/v201_injury_audit_scope.json")
    require(lim["decision"]=="owner-requested_one_time_60_game_quality_audit_only","scope")
    require(not any(lim["limits"][k] for k in ("training","production_active","recurring_refresh","market_linkage","wagering_use","raw_rows_persisted")) and not lim["new_pbp_possession_lineup_payload_authorized"],"isolation")
    require(all(blob_sha(PROJECT/p["path"])==p["expected"] for p in cfg["baseline_pins"]),"baseline changed")
    src=cfg["reference_cohort"];require(blob_sha(PROJECT/src["path"])==src["git_blob_sha1"] and read(PROJECT/src["path"])["sample"]==src["sample"],"sample changed")
    require(len(src["sample"])==len({s["id"] for s in src["sample"]})==60,"sample count")
    report={"version":"2.0.1","checked_at_utc":now(),"status":"partial_admission_audit_no_training","sample_games":60,"baseline_pins_verified":len(cfg["baseline_pins"]),"release_metadata":inventory(cfg),"prior_injury_evidence":cfg["prior_injury"],"new_pbp_possession_lineup_payload_accessed":False,"pbp_games_verified":0,"possession_games_verified":0,"lineup_games_verified":0,"complexity_gate_passed":False,"admission_passed":False,"production_active":False,"raw_rows_persisted":0}
    try:report["injury"]=injury(cfg,lim)
    except Exception as e:report["injury"]={"status":"blocked","reason":str(e)[:200],"new_verified_cutoffs":0}
    report["completed_at_utc"]=now()
    return report

if __name__=="__main__":
    p=PROJECT/"reports/quantitative/v201_injury_and_metadata.json"
    require(not p.exists(),"immutable audit receipt exists")
    p.write_text(json.dumps(run(),ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
