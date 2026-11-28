"""Separate bounded public inspection from recurring-source approval.
Never imports source rows into the formal forecast ledger. No automatic approval.
"""
import argparse, hashlib, io, json, urllib.request
from pathlib import Path
from records import PROJECT,read,encode,require,utc,now
from source_inventory import get_json,release_asset
MAX_BYTES=32*1024*1024

def approved_asset(cfg,asset,at):
    a=asset.get("approval",{})
    require(a.get("status")=="approved" and a.get("scope")=="private_noncommercial_research_database" and a.get("permission_reference") and a.get("upstream_rights_review_reference"),"Specific asset authorization and upstream review required")
    require(utc(a["approved_at_utc"])<=utc(at),"Future approval")
    require(not a.get("expires_at_utc") or utc(at)<utc(a["expires_at_utc"]),"Approval expired")
    return a

def locate(cfg,asset):
    season=str(cfg["season_end_year"])
    provider=cfg["providers"][asset["provider"]]
    if asset["kind"]=="github_release":
        release=get_json("https://api.github.com/repos/"+provider["repo"]+"/releases/tags/"+asset["tag"])
        meta=release_asset(release,asset["name"].format(season=season))
        require(meta["status"]=="asset_listed","Expected release asset unavailable")
        expected="https://github.com/"+provider["repo"]+"/releases/download/"+asset["tag"]+"/"+asset["name"].format(season=season)
        require(meta["url"]==expected,"Unexpected release asset URL")
        require(meta["bytes"]<=MAX_BYTES,"Release sample exceeds bounded size")
        return meta
    url=asset["url"].format(season=season)
    require(url.startswith("https://basketball-data.billmill.org/nba/stats/"),"Unexpected source host")
    return {"url":url}

def public_audit_asset(scope, asset_id):
    """One-time public reading is not recurring database authorization."""
    require(scope.get("mode")=="bounded_public_read_audit" and scope.get("purpose")=="one_time_private_noncommercial_data_quality_only","Not a public audit scope")
    limits=scope["limits"]
    require(not any(limits.get(k,True) for k in ("raw_rows_persisted","production_imports","scheduled_runs","training","market_linkage")),"Public audit cannot persist, train, schedule or promote")
    require(0<limits["max_files"]<=22 and 0<limits["max_total_bytes"]<=32*1024*1024 and 0<limits["max_each_bytes"]<=8*1024*1024 and 0<limits["max_rows_each"]<=1000000,"Audit bounds")
    assets=scope["assets"]
    require(len(assets)<=limits["max_files"] and len({a["id"] for a in assets})==len(assets),"Audit asset count")
    a=next((x for x in assets if x["id"]==asset_id),None)
    require(a is not None and a["provider"] in ("billmill","ramiro"),"Unlisted audit asset")
    require(a["season"] in range(2022,2028),"Audit season outside scope")
    ev=scope["public_read_evidence"][a["provider"]]
    expected={"billmill":"llimllib/nba_data","ramiro":"ramirobentes/nba_data"}[a["provider"]]
    require(scope["providers"][a["provider"]]["repo"]==expected and ev["url"]=="https://github.com/"+expected+"/blob/main/README.md" and ev["blob"] and ev["basis"],"Public reading evidence missing")
    if a["provider"]=="billmill":
        require(a["kind"]=="http_head" and a["layer"] in ("team_game_logs","player_game_logs","player_season_stats","team_seasons","player_seasons","game_rotations","game_events","schedule","injury_report"),"Unknown public table")
        require(a["url"]=="https://basketball-data.billmill.org/nba/stats/"+a["layer"]+"/season={season}/data.parquet","Unexpected audit URL")
    else:
        require(a["kind"]=="github_release" and a["tag"]==a["layer"] and a["tag"] in ("pbp","possessions","lineup_stats") and a["name"]==a["tag"]+"_regular_{season}.parquet","Unexpected release scope")
    return a

def bounded_public_payload(scope,asset_id,remaining,locate_asset=locate,download=None):
    """Read in memory once; no credential, retry, registry approval or production write."""
    a=public_audit_asset(scope,asset_id)
    cap=min(remaining,scope["limits"]["max_each_bytes"])
    require(cap>0,"Audit byte budget exhausted")
    cfg=dict(scope,season_end_year=a["season"])
    meta=locate_asset(cfg,a);url=meta["url"]
    require(url.startswith("https://") and url.endswith(".parquet"),"Unexpected audit file")
    require(not meta.get("bytes") or int(meta["bytes"])<=cap,"Audit file over budget")
    if download is None:
        def download(url,cap):
            req=urllib.request.Request(url,headers={"User-Agent":"NBA-Private-OneTime-QualityAudit/1.0"})
            with urllib.request.urlopen(req,timeout=20) as r:return r.read(cap+1)
    raw=download(url,cap)
    require(0<len(raw)<=cap,"Audit byte limit exceeded")
    sha=hashlib.sha256(raw).hexdigest()
    require(not meta.get("bytes") or len(raw)==int(meta["bytes"]),"Release size changed")
    require(not meta.get("publisher_digest") or meta["publisher_digest"]=="sha256:"+sha,"Publisher digest mismatch")
    import pyarrow.parquet as pq
    pf=pq.ParquetFile(io.BytesIO(raw))
    require(0<pf.metadata.num_rows<=scope["limits"]["max_rows_each"],"Audit row cap or empty dataset")
    return pf,{"id":asset_id,"season":a["season"],"status":"read_for_one_time_quality_audit","source_url":url,"retrieved_at_utc":now(),"sha256":sha,"bytes":len(raw),"rows":pf.metadata.num_rows,"columns":pf.schema_arrow.names,"scope":"not_recurring_database_approval","attribution":scope["attribution"]}

def summarize_parquet(raw,asset):
    import pyarrow.parquet as pq
    pf=pq.ParquetFile(io.BytesIO(raw))
    columns=pf.schema_arrow.names
    required=asset.get("required_columns",[])
    missing=sorted(set(required)-set(columns))
    require(not missing,"Missing expected columns: "+", ".join(missing))
    require(pf.metadata.num_rows>0,"Empty parquet")
    out={"rows":pf.metadata.num_rows,"columns":columns,"row_groups":pf.metadata.num_row_groups,"required_columns":required,"required_columns_verified":bool(required)}
    # Inspect only well-defined date keys, never infer coverage from publication dates.
    for col in ("game_date","date","game_id","player_id","team_id","season"):
        if col not in columns:continue
        values=[str(v) for v in pf.read(columns=[col])[col].to_pylist() if v is not None]
        stats={"non_null":len(values),"distinct":len(set(values))}
        if col in ("date","game_date") and values:stats.update(min=min(values),max=max(values))
        out.setdefault("key_coverage",{})[col]=stats
    return out

def sample(cfg,asset_id,at,locate_asset=locate,download=None):
    asset=next((x for x in cfg["assets"] if x["id"]==asset_id),None)
    require(asset is not None,"Unknown candidate")
    approval=approved_asset(cfg,asset,at)
    meta=locate_asset(cfg,asset)
    require(meta["url"].endswith(".parquet"),"Only bounded parquet samples supported")
    if download is None:
        def download(url):
            req=urllib.request.Request(url,headers={"User-Agent":"NBA-Research-Approved-SchemaCheck/1.5.1"})
            with urllib.request.urlopen(req,timeout=30) as r:return r.read(MAX_BYTES+1)
    raw=download(meta["url"])
    require(len(raw)<=MAX_BYTES,"Bounded sample size exceeded")
    sha=hashlib.sha256(raw).hexdigest()
    require(not meta.get("bytes") or len(raw)==meta["bytes"],"Release size changed during retrieval")
    require(not meta.get("publisher_digest") or meta["publisher_digest"]=="sha256:"+sha,"Publisher digest mismatch")
    stats=summarize_parquet(raw,asset)
    return {"asset_id":asset_id,"status":"parsed_metadata_only","retrieved_at_utc":now(),"source":meta,"sha256":sha,"bytes":len(raw),"approval":approval,"schema":stats,"imported_rows":0,"note":"No statistical rows persisted; provider ID mapping, complete game reconciliation and production admission still separate."}

def main():
    p=argparse.ArgumentParser();p.add_argument("asset_id");p.add_argument("--output",required=True);a=p.parse_args()
    result=sample(read(PROJECT/"config/source_candidates.json"),a.asset_id,now())
    path=Path(a.output);path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(encode(result))
    print(json.dumps({"asset":a.asset_id,"rows":result["schema"]["rows"],"imported_rows":0}))
if __name__=="__main__":main()
