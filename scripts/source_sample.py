"""Explicitly approved, bounded, metadata-only payload/schema validation.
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
