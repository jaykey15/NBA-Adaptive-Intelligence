"""One-shot static SDV research audit. Raw rows and official PDFs stay in memory/temp.
No model fit before independently accepted full quality, fixed samples and venue evidence.
"""
import hashlib, io, json, re, subprocess, tempfile, urllib.request
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
from records import PROJECT, read, require, now, encode
from quantitative import save
from historical_quality import BOX_SCOPE, full_quality, sample_plan, canonical_digest
from pace_efficiency import target
from no_key_historical import fetch, exact_int
from historical_training import team

FIELDS = {"pts":"pts","fga":"fga","fgm":"fgm","fg3a":"fg3a","fg3m":"fg3m",
          "fta":"fta","ftm":"ftm","orb":"oreb","drb":"dreb","tov":"tov"}
REPORT = "reports/quantitative/sdv_advanced_audit_v1868_diagnostics.json"
PLAN = "reports/quantitative/sdv_advanced_sample_v1868.json"

def parse_rows(rows, y):
    grouped=defaultdict(list); seen=set()
    for x in rows:
        gid=str(exact_int(x["game_id"])).zfill(10)
        if not gid.startswith("002"): continue
        require(len(gid)==10 and gid[3:5]==str(y)[-2:],"Wrong regular season identity")
        require(str(x["season_type"]).strip().lower().replace("_"," ").replace("-"," ")=="regular season","Season type mismatch")
        t=team(x["team_abbreviation"]);m=str(x["matchup"])
        split=m.split(" vs. ") if " vs. " in m else m.split(" @ ")
        require(len(split)==2 and team(split[0])==t,"Invalid matchup")
        require((gid,t) not in seen,"Duplicate team row"); seen.add((gid,t))
        require(all(type(x[k]) is int and x[k]>=0 for k in list(FIELDS.values())+["min"]),"Noninteger or missing count")
        grouped[gid].append({"team":t,"opp":team(split[1]),"home":" vs. " in m,
                             "day":str(x["game_date"])[:10],"wl":x["wl"],"min":x["min"],
                             "box":{k:x[v] for k,v in FIELDS.items()}})
    games=[]; conflicts=[]
    for gid,p in sorted(grouped.items()):
        require(len(p)==2,"Pair row count mismatch")
        orient=sum(x["home"] for x in p)==1
        h,a=sorted(p,key=(lambda x:not x["home"]) if orient else (lambda x:x["team"]))
        require(h["team"]==a["opp"] and a["team"]==h["opp"] and h["day"]==a["day"],"Reciprocal identity mismatch")
        require({h["wl"],a["wl"]}=={"W","L"} and (h["box"]["pts"]>a["box"]["pts"])==(h["wl"]=="W"),"Winner mismatch")
        require(h["min"]==a["min"] and h["min"]>=240 and (h["min"]-240)%25==0,"Inconsistent team minutes")
        g={"season":y,"id":gid,"day":h["day"],"home":h["team"],"away":a["team"],
           "duration_minutes":h["min"]//5,"home_box":h["box"],"away_box":a["box"],
           "source_orientation": "reciprocal" if orient else "unresolved",
           "stat_scope":dict(BOX_SCOPE)}
        # Scope labels are candidate mapping for arithmetic checks only, not established until official comparison.
        if not orient: conflicts.append({"id":gid,"day":g["day"],"teams":sorted([g["home"],g["away"]])})
        games.append(g)
    return games,conflicts

def get_pdf(url,cap=4000000):
    req=urllib.request.Request(url,headers={"User-Agent":"Static-Private-Basketball-Research/1.8.6.8"})
    with urllib.request.urlopen(req,timeout=12) as r:
        raw=r.read(cap+1)
    require(len(raw)<=cap and raw.startswith(b"%PDF"),"Not bounded PDF")
    return raw

def extract_totals(txt):
    # Only first FINAL BOX page. No player rows retained; no guessed totals.
    require("FINAL BOX" in txt and "OFFICIAL SCORER" in txt,"Not official FINAL BOX")
    totals=[]
    for side,section in (("away",re.split(r"\bVISITOR\s*:",txt,flags=re.I)[1].split("HOME:")[0]),
                         ("home",re.split(r"\bHOME\s*:",txt,flags=re.I)[1])):
        lines=section.splitlines()
        lines=[x for x in lines if re.match(r"^\s*(?:\d{3}):00(?:\s+)",x)]
        require(len(lines)==1,"Ambiguous team total line")
        z=lines[0].split()
        require(len(z)==17 and all(re.fullmatch(r"-?\d+",q) for q in z[1:]),"Unexpected totals format")
        n=list(map(int,z[1:]));mins=int(z[0].split(":")[0])
        to=re.findall(r"\bTOT\s+TO\s*:\s*(\d+)",section)
        require(len(to)==1,"Missing/ambiguous total turnovers")
        b=dict(zip(("fgm","fga","fg3m","fg3a","ftm","fta","orb","drb"),n[:8]))
        b.update(tov=int(to[0]),pts=n[-1])
        totals.append((side,mins,b))
    period=re.search(r"SCORE BY PERIOD\s+(.+?)\bFINAL\b",txt,re.I)
    require(period is not None,"Missing period count")
    cols=period.group(1).split()
    require(cols[:4]==["1","2","3","4"] and len(cols)<=10,"Period columns ambiguous")
    ot=len(cols)-4
    require(all(m==240+25*ot for _,m,_ in totals),"Minutes differ from official period count")
    return totals,ot

def compare_pdf(g):
    # Standard official PDF path uses away/home abbreviations. Unresolved slots try both orderings.
    d=g["day"].replace("-","")
    pair=[(g["away"],g["home"])] if g["source_orientation"]=="reciprocal" else [(g["away"],g["home"]),(g["home"],g["away"])]
    receipt={"id":g["id"],"status":"reference_unavailable","attempts":[]}
    for away,home in pair:
        for suffix in ("","_book"):
            url=f"https://statsdmz.nba.com/pdfs/{d}/{d}_{away}{home}{suffix}.pdf"
            try:
                raw=get_pdf(url)
                from pypdf import PdfReader
                txt=PdfReader(io.BytesIO(raw)).pages[0].extract_text(extraction_mode="layout")
                # Date and exact identity page must later be independently checked; only technical reconciliation here.
                require(date.fromisoformat(g["day"]).strftime("%B") in txt and str(date.fromisoformat(g["day"]).year) in txt,"PDF date header not established")
                vals,ot=extract_totals(txt)
                diff=[]
                for side,m,b in vals:
                    code=away if side=="away" else home
                    source_side="away" if code==g["away"] else "home"
                    for k,v in b.items():
                        if v!=g[source_side+"_box"][k]:diff.append(code+"."+k)
                    if m!=g["duration_minutes"]*5:diff.append(code+".min")
                if ot*5+48!=g["duration_minutes"]:diff.append("overtime")
                receipt.update(status="technical_match_pending_identity_venue_review" if not diff else "mismatch",
                               source_url=url,pdf_sha256=hashlib.sha256(raw).hexdigest(),retrieved_at_utc=now(),
                               fields_checked=22, mismatched_fields=diff)
                return receipt
            except Exception as exc:
                receipt["attempts"].append({"url":url,"error":type(exc).__name__,"detail":str(exc)[:120]})
    return receipt

def run(root=PROJECT):
    import pyarrow.parquet as pq
    from concurrent.futures import ThreadPoolExecutor
    cfg=read(root/"config/sdv_advanced_scope_v1868.json")
    old=read(root/"config/no_key_historical.json")
    c=read(root/"config/historical_quality_v1862.json")
    require(cfg["decision"]=="approved_bounded_raw_asset_research" and cfg["input_assets"]==old["team_assets"],"Exact scope not approved")
    require(cfg["limits"]["production_active"] is False and cfg["limits"]["market_linkage"] is False and cfg["limits"]["recurring_refresh"] is False,"Isolation gate")
    out={"version":"1.8.6.8","checked_at_utc":now(),"scope_id":cfg["scope_id"],"status":"acquisition_incomplete",
         "production_active":False,"raw_rows_persisted":0,"advanced_training_games":0,
         "advanced_formal_sample_matches":0,"asset_receipts":[],"attribution":cfg["attribution"],
         "notes":["Statistical scope mapping remains provisional until official verification.",
                  "Automated PDF technical comparisons do not by themselves establish venue/identity/reference admission."]}
    games=[];conflicts=[]
    for asset in cfg["input_assets"]:
        rec={"season":asset["season"],"url":asset["url"]}
        try:
            raw=fetch(asset["url"],asset["bytes"])
            require(len(raw)==asset["bytes"] and hashlib.sha256(raw).hexdigest()==asset["sha256"],"Pinned size/hash mismatch")
            pf=pq.ParquetFile(io.BytesIO(raw))
            require(0<pf.metadata.num_rows<=3000,"Row cap")
            rows=pf.read(columns=cfg["allowed_columns"]).to_pylist()
            g,k=parse_rows(rows,asset["season"])
            games.extend(g);conflicts.extend(k)
            rec.update(status="parsed",sha256=asset["sha256"],paired_games=len(g),unresolved_orientation=len(k))
        except Exception as e:rec.update(status="failed",error=type(e).__name__,detail=str(e)[:180])
        out["asset_receipts"].append(rec)
    out["parsed_games"]=len(games);out["orientation_conflicts"]=conflicts
    out["arithmetic_quality"]=full_quality(games,c["advanced"])
    out["training_gate"]="blocked_until_full_admission"
    # Freeze random sample from the entire parsed population, not just passing rows.
    if len(games)!=6150 or any(a["status"]!="parsed" for a in out["asset_receipts"]):
        out["status"]="full_quality_failed_or_incomplete"
        save(root/REPORT,out);print(json.dumps(out));return
    anomalies=[]
    for g in games:
        try: target(g)
        except (ValueError, TypeError, KeyError, OverflowError) as e:
            anomalies.append({"id":g["id"],"day":g["day"],"home":g["home"],"away":g["away"],"reason":str(e)})
    out["diagnostic_anomalies"]=anomalies
    plan=sample_plan(games,c["advanced"],c["seed"])
    idx={g["id"]:g for g in games}
    frozen={"scope_id":cfg["scope_id"],"seed":c["seed"],"canonical_candidate_sha256":canonical_digest(games),
            "sample":[dict(x,day=idx[x["id"]]["day"],home=idx[x["id"]]["home"],away=idx[x["id"]]["away"],
                           orientation=idx[x["id"]]["source_orientation"]) for x in plan],
            "note":"Fixed seed before reference access; no source stat rows persisted."}
    p=root/PLAN
    if p.exists():require(read(p)==frozen,"Frozen sample plan changed")
    else:save(p,frozen)
    # Publish the fixed IDs before accessing any official reference. No rows are stored.
    subprocess.run(["git","add",PLAN],cwd=root,check=True)
    if subprocess.run(["git","diff","--cached","--quiet"],cwd=root).returncode==1:
        subprocess.run(["git","-c","user.name=NBA quality research","-c","user.email=github-actions[bot]@users.noreply.github.com","commit","-m","Freeze 60-game SDV audit sample before reference access"],cwd=root,check=True)
        subprocess.run(["git","push","origin","HEAD:refs/heads/main"],cwd=root,check=True)
    out["sample_sha256"]=canonical_digest(frozen)
    # Reference reads occur only after freezing sample; no replacement of missing references.
    with ThreadPoolExecutor(max_workers=3) as pool:receipts=list(pool.map(compare_pdf,[idx[x["id"]] for x in plan]))
    out["reference_receipts"]=receipts
    sampled={x["id"] for x in plan}
    extras=sorted(({x["id"] for x in anomalies}|{x["id"] for x in conflicts})-sampled)
    with ThreadPoolExecutor(max_workers=3) as pool: out["diagnostic_reference_receipts"]=list(pool.map(compare_pdf,[idx[x] for x in extras]))
    out["diagnostic_references_not_in_random_sample"]=len(extras)
    out["reference_counts"]=dict(Counter(x["status"] for x in receipts))
    out["status"]="technical_audit_complete_pending_independent_reference_and_venue_review"
    save(root/REPORT,out);print(json.dumps(out))

if __name__=="__main__":run()
