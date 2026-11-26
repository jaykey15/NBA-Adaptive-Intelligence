"""One-time metadata check on the already scoped pinned score-only files.
Never read advanced values or Parquet statistics; no new assets, model or recurring task.
"""
import io,json
from records import PROJECT,read,require,now
from no_key_historical import fetch,digest
from quantitative import save

REQUIRED=("min","fgm","fga","fg3m","fg3a","ftm","fta","oreb","dreb","tov","pts")
def inspect(root=PROJECT,download=fetch):
    import pyarrow as pa
    import pyarrow.parquet as pq
    cfg=read(root/"config/no_key_historical.json")
    require(cfg["source_review"]["decision"]=="bounded_static_research_only" and len(cfg["team_assets"])==5,"Pinned score scope required")
    outpath=root/"reports/quantitative/sdv_schema_v1866.json"
    if outpath.exists():return read(outpath)
    prior=read(root/"reports/historical/no_key_static.json")
    rows=[]
    for a in cfg["team_assets"]:
        raw=download(a["url"],a["bytes"])
        require(len(raw)==a["bytes"] and digest(raw)==a["sha256"],"Pinned digest mismatch")
        pf=pq.ParquetFile(io.BytesIO(raw))
        names=pf.schema_arrow.names
        types={k:str(pf.schema_arrow.field(k).type) for k in REQUIRED if k in names}
        check=all(k in names and pa.types.is_integer(pf.schema_arrow.field(k).type) for k in REQUIRED)
        score=prior["season_coverage"][str(a["season"])]
        require(score["sha256"]==a["sha256"] and score["raw_team_rows"]==pf.metadata.num_rows,"Prior score audit and metadata inconsistent")
        rows.append({"season_start":a["season"],"sha256":a["sha256"],"metadata_rows_including_playoffs":pf.metadata.num_rows,"prior_valid_regular_games":score["games"],"prior_score_complete":score["complete"],"prior_unresolved_venue_games":score["venue_unresolved_games"],"types":types,"all_required_integer_columns":check})
    out={"version":"1.8.6.6","checked_at_utc":now(),"status":"schema_compatible" if all(x["all_required_integer_columns"] for x in rows) and len({json.dumps(x["types"],sort_keys=True) for x in rows})==1 else "schema_drift_detected","seasons":rows,"prior_score_games":sum(x["prior_valid_regular_games"] for x in rows),"advanced_values_read":0,"advanced_training_games":0,"advanced_approved_assets":0,"notes":["Only schema and row counts from exact already scoped files; no advanced column read, no row-group min/max inspection. Prior score coverage reused from matching hashes.","Schema match is not statistical meaning or value validation. No new scope approval or recurring downloads."]}
    save(outpath,out);return out
if __name__=="__main__":print(json.dumps(inspect()))
