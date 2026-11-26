"""Isolated closed-season score-only study. No raw database, no API key, no production promotion.
Metadata mode never fetches statistical payloads. Pinned research files may be read only in
the narrow static scope in config; all other historical/recurring data gates remain unchanged.
"""
import argparse,io,json,math,hashlib,urllib.request
from collections import Counter,defaultdict
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from records import PROJECT,read,encode,require,now
from historical_training import game,audit,feature_rows,compare_models,team,season_label
from quantitative import save

COLS=["game_id","game_date","team_abbreviation","matchup","wl","pts","season_type"]
def digest(raw):return hashlib.sha256(raw).hexdigest()
def exact_int(x):
    if type(x) is int:return x
    if type(x) is float and math.isfinite(x) and x.is_integer():return int(x)
    if isinstance(x,str) and x.isdigit():return int(x)
    raise ValueError("Invalid integer score or identifier")

def fetch(url,cap):
    require(url.startswith("https://github.com/sportsdataverse/sportsdataverse-data/releases/download/nba_stats_team_game_logs/"),"Unexpected payload URL")
    req=urllib.request.Request(url,headers={"User-Agent":"Static-Private-NBA-Research/1.7.2"})
    with urllib.request.urlopen(req,timeout=30) as r:
        raw=r.read(cap+1)
    require(len(raw)<=cap,"Bounded payload exceeded")
    return raw

def parse_rows(rows,y,cfg):
    grouped=defaultdict(list);excluded=Counter();seen=set()
    for x in rows:
        ident=str(exact_int(x["game_id"])).zfill(10)
        require(len(ident)==10,"Invalid game identity")
        label=str(x["season_type"]).strip().lower().replace("_"," ").replace("-"," ")
        if not ident.startswith("002"):
            excluded["non_regular_id"]+=1;continue
        # NBA game ID 002 is the regular-season namespace. Preserve source label distribution separately.
        require(ident[3:5]==str(y)[-2:],"Wrong NBA season ID")
        require(label not in ("playoffs","playoff","preseason","pre season","all star","play in","playin"),"Regular ID conflicts with source label")
        t=team(x["team_abbreviation"]);m=str(x["matchup"])
        split=m.split(" vs. ") if " vs. " in m else m.split(" @ ")
        require(len(split)==2 and team(split[0])==t,"Unknown matchup label")
        opp=team(split[1]);home=" vs. " in m
        k=(ident,t);require(k not in seen,"Duplicate team row");seen.add(k)
        grouped[ident].append({"team":t,"opponent":opp,"home":home,"day":str(x["game_date"])[:10],"points":exact_int(x["pts"]),"wl":x["wl"]})
    out=[]
    for gid,p in sorted(grouped.items()):
        require(len(p)==2,"Missing or extra team row in game pair")
        venue_known=sum(x["home"] for x in p)==1
        # Unresolved source orientation: canonical slots are NOT actual home/away.
        h,a=sorted(p,key=(lambda x:not x["home"]) if venue_known else (lambda x:x["team"]))
        require(h["team"]==a["opponent"] and a["team"]==h["opponent"] and h["day"]==a["day"],"Reciprocal matchup conflict")
        require({h["wl"],a["wl"]}=={"W","L"} and (h["points"]>a["points"])==(h["wl"]=="W"),"Winner/score conflict")
        row=game("nba:"+gid,y,h["day"],h["team"],a["team"],h["points"],a["points"])
        if not venue_known:
            row["venue_known"]=False
            row["venue_status"]="conflicting_source_labels_canonical_slots_only"
        out.append(row)
    return out,dict(excluded)

def load_asset(asset,limits,cfg,download=fetch):
    import pyarrow.parquet as pq
    raw=download(asset["url"],min(limits["max_asset_bytes"],asset["bytes"]))
    require(len(raw)==asset["bytes"] and digest(raw)==asset["sha256"],"Pinned source digest/size mismatch")
    pf=pq.ParquetFile(io.BytesIO(raw))
    require(0<pf.metadata.num_rows<=limits["max_rows_per_asset"],"Row count outside bounds")
    require(set(COLS)<=set(pf.schema_arrow.names),"Source schema changed")
    rows=pf.read(columns=COLS).to_pylist()
    types=Counter(str(x["season_type"]) for x in rows)
    games,excluded=parse_rows(rows,asset["season"],cfg)
    result=audit(games,asset["season"],cfg)
    unknown=sum(not x.get("venue_known",True) for x in games)
    result.update(raw_team_rows=pf.metadata.num_rows,source_season_type_counts=dict(types),excluded=excluded,source=asset["url"],sha256=asset["sha256"],bytes=asset["bytes"],
                  venue_unresolved_games=unknown,venue_resolved_games=len(games)-unknown)
    require(unknown<=limits["max_unresolved_venue_games_per_season"],"Too many unresolved venue labels")
    return games,result

def study(root=PROJECT,download=fetch):
    cfg=read(root/"config/no_key_historical.json");proto=read(root/cfg["protocol"])
    require(cfg["mode"]=="isolated_static_private_noncommercial_research" and cfg["source_review"]["decision"]=="bounded_static_research_only","Scope gate")
    require(cfg["seasons"]==proto["seasons"]==[a["season"] for a in cfg["team_assets"]],"Season configuration mismatch")
    require(sum(a["bytes"] for a in cfg["team_assets"])<=cfg["limits"]["max_total_bytes"],"Total cap")
    protocol_id=digest(encode({"config":cfg,"protocol":proto,"code":digest((root/"scripts/no_key_historical.py").read_bytes()),"feature_code":digest((root/"scripts/historical_training.py").read_bytes())}))
    path=root/"reports/historical/no_key_static.json"
    if path.exists():
        old=read(path)
        if old.get("protocol_sha256")==protocol_id and old.get("status")=="retrospective_research_complete":
            print("Reusing exact completed static experiment; no payload redownload.");return old
    out={"version":cfg["version"],"experiment_id":cfg["experiment_id"],"protocol_sha256":protocol_id,"created_at_utc":now(),
         "source_review":cfg["source_review"],"status":"incomplete","season_coverage":{},"target_games":len(cfg["seasons"])*proto["expected_games"],
         "training":{"status":"blocked","active":False,"n":0},"raw_rows_persisted":0,"production_imports":0}
    all_games=[]
    for asset in cfg["team_assets"]:
        try:
            games,a=load_asset(asset,cfg["limits"],proto,download)
            out["season_coverage"][str(asset["season"])]=a
            if a["complete"]:all_games.extend(games)
        except Exception as e:out["season_coverage"][str(asset["season"]) ]={"complete":False,"reason":str(e)[:180],"source":asset["url"]}
    out["verified_static_games"]=len(all_games)
    if len(all_games)==out["target_games"] and all(v["complete"] for v in out["season_coverage"].values()):
        require(len({g["source_id"] for g in all_games})==len(all_games),"Duplicate cross-season game ID")
        rows=feature_rows(all_games,proto);metrics=compare_models(rows,proto)
        unknown=sum(not g.get("venue_known",True) for g in all_games)
        out["training"]=dict(metrics,n=len(rows),sample_by_season=dict(Counter(str(r["season"]) for r in rows)),
                             excluded_unresolved_venue=unknown,excluded_warmup=len(all_games)-unknown-len(rows))
        if metrics["status"]=="historical_exploratory_complete":out["status"]="retrospective_research_complete"
    out["limitations"]=["Retrospective date-only replay: prior calendar-day results approximate availability; no reconstructed timestamped injury news.","No independent source reconciliation yet; designated home is not verified physical venue for neutral games. Conflicting source labels have no home target or Elo update; only team-relative past score history is retained in memory.","Fixed coefficients are exploratory and never connected to official score or live prediction pipeline.","No raw data, player payloads, or recurring comprehensive source sync."]
    save(path,out)
    print(json.dumps({"status":out["status"],"games":out["verified_static_games"],"coverage":{k:{"games":v.get("games"),"reason":v.get("reason")} for k,v in out["season_coverage"].items()},"training":out["training"]},ensure_ascii=False))
    return out

def head(item):
    try:
        req=urllib.request.Request(item["url"],method="HEAD",headers={"User-Agent":"NBA-Public-File-Metadata/1.7.2"})
        with urllib.request.urlopen(req,timeout=20) as res:
            return dict(item,http_status=res.status,content_length=res.headers.get("Content-Length"),etag=res.headers.get("ETag"),status="metadata_accessible")
    except Exception as e:return dict(item,status="metadata_unavailable",error_type=type(e).__name__,http_status=getattr(e,"code",None))

def metadata(root=PROJECT):
    c=read(root/"config/no_key_historical.json");o=c["other_sources"];items=[]
    for y in o["boxscorelab"]["seasons"]:items.append({"source":"boxscorelab","season":y,"url":o["boxscorelab"]["template"].format(season=season_label(y))})
    for y in c["seasons"]:
        for t in o["billmill"]["tables"]:items.append({"source":"billmill","season":y,"table":t,"url":o["billmill"]["template"].format(table=t,end_year=y+1)})
        items.append({"source":"huggingface","season":y,"url":o["huggingface"]["template"].format(season=season_label(y))})
    with ThreadPoolExecutor(max_workers=3) as pool:reports=list(pool.map(head,items))
    releases=[]
    for repo,tag,source in [("sportsdataverse/sportsdataverse-data","nba_stats_team_game_logs","sdv_team"),("sportsdataverse/sportsdataverse-data","nba_stats_player_game_logs","sdv_player"),("WalrusQuant/sportsleader-data","nba_games","sportsleader")]:
        try:
            req=urllib.request.Request("https://api.github.com/repos/"+repo+"/releases/tags/"+tag,headers={"User-Agent":"NBA-Public-File-Metadata/1.7.2"})
            with urllib.request.urlopen(req,timeout=20) as res:raw=res.read(4000001)
            require(len(raw)<=4000000,"Metadata cap")
            data=json.loads(raw);by={a["name"]:a for a in data["assets"]}
            for y in c["seasons"]:
                name=("team_game_logs_" if source=="sdv_team" else "player_game_logs_" if source=="sdv_player" else "")+str(y+1)+".parquet"
                a=by.get(name)
                z={"source":source,"season":y,"asset":name,"status":"asset_listed" if a else "asset_missing"}
                if a:z.update(url=a["browser_download_url"],bytes=a["size"],digest=a.get("digest"))
                if source=="sdv_team" and a:
                    expected=next(x for x in c["team_assets"] if x["season"]==y)
                    z["pinned_digest_matches"]=a.get("digest")=="sha256:"+expected["sha256"] and a["size"]==expected["bytes"]
                releases.append(z)
        except Exception as e:releases.append({"source":source,"status":"metadata_unavailable","error_type":type(e).__name__})
    result={"checked_at_utc":now(),"mode":"metadata_only_no_registration","http_checks":reports,"release_assets":releases,"payload_downloads":0,
            "notes":["HEAD and listed assets do not establish data permission, schema accuracy or independent game coverage.","All source rights flags remain unchanged; only the separate pinned static study is scoped."]}
    save(root/"reports/historical/no_key_inventory.json",result)
    print(json.dumps({"http_accessible":sum(x["status"]=="metadata_accessible" for x in reports),"http_total":len(reports),"release_listed":sum(x["status"]=="asset_listed" for x in releases),"release_total":len(releases)}))
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--metadata-only",action="store_true");a=p.parse_args()
    if a.metadata_only:metadata()
    else:study()
