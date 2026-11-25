"""Bounded public download smoke test; report metadata only, never archive source data."""
import concurrent.futures as cf
import csv, hashlib, io, json, urllib.request, urllib.error
from datetime import datetime, timezone
from pathlib import Path

BASE="https://github.com/sportsdataverse/sportsdataverse-data/releases/download/"
SAMPLES={
 "sdv_team_log":BASE+"nba_stats_team_game_logs/team_game_logs_2027.csv",
 "sdv_player_log":BASE+"nba_stats_player_game_logs/player_game_logs_2027.csv",
 "sdv_team_advanced":BASE+"nba_stats_leaguedash/team_stats_advanced_2027.parquet",
 "sdv_team_fourfactors":BASE+"nba_stats_leaguedash/team_stats_fourfactors_2027.parquet",
 "sdv_player_advanced":BASE+"nba_stats_leaguedash/player_stats_advanced_2027.parquet",
 "sdv_lineups":BASE+"nba_stats_leaguedash/lineups_advanced_2027.parquet",
 "sdv_synergy_off":BASE+"nba_stats_synergy/regular-season_isolation_offensive_totals_2027.parquet",
 "sdv_synergy_def":BASE+"nba_stats_synergy/regular-season_isolation_defensive_totals_2027.parquet",
 "sdv_injury":BASE+"nba_stats_injury_report/injury_report_2027.parquet",
 "boxscorelab_team_log":"https://boxscorelab.com/downloads/2026-27-team-game-results.csv",
 "boxscorelab_team_rating":"https://boxscorelab.com/downloads/2026-27-team-standings.csv",
 "boxscorelab_player":"https://boxscorelab.com/downloads/2026-27-player-season-totals.csv",
}
MAX_BYTES=4*1024*1024
def summarize(key,url):
    report={"name":key,"url":url,"checked_at_utc":datetime.now(timezone.utc).isoformat(),"status":"failed"}
    try:
        req=urllib.request.Request(url,headers={"User-Agent":"NBA-Research-Data-Availability-Check/1.0"})
        with urllib.request.urlopen(req,timeout=20) as r:
            report.update(http_status=r.status,content_type=r.headers.get("Content-Type"))
            data=r.read(MAX_BYTES+1)
        if len(data)>MAX_BYTES: raise ValueError("sample exceeds size cap")
        if url.endswith(".csv"):
            reader=csv.DictReader(io.StringIO(data.decode("utf-8-sig")))
            fields=reader.fieldnames or []
            rows=list(reader)
        else:
            import pyarrow.parquet as pq
            t=pq.read_table(io.BytesIO(data))
            fields=t.column_names
            rows=None
        if not fields or (rows is not None and not rows) or (rows is None and not t.num_rows):
            raise ValueError("empty dataset")
        n=len(rows) if rows is not None else t.num_rows
        # Report field names and coverage only; no player-level data or full source records.
        norm=lambda s:s.lower().replace("_","")
        selected=[c for c in fields if norm(c) in ("teamid","teamabbreviation","team","teamabbr","gametype","seasontype","gamedate","date","gameid","playerid","playtype","season")]
        coverage={}
        for c in selected:
            values=[str(v) for v in ((row.get(c) for row in rows) if rows is not None else t[c].to_pylist()) if v is not None and str(v)]
            unique=set(values)
            item={"distinct":len(unique),"nonempty":len(values)}
            if norm(c) in ("gamedate","date") and values: item.update(min=min(values),max=max(values))
            coverage[c]=item
        report.update(status="parsed",rows=n,bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),columns=fields,coverage=coverage)
    except Exception as e:
        report["error"]=str(e)[:500]
    return report

def main():
    with cf.ThreadPoolExecutor(max_workers=3) as pool:
        reports=list(pool.map(lambda kv:summarize(*kv),SAMPLES.items()))
    output={"purpose":"download and parse smoke test only; authorization and statistical validity separate","samples":reports,
            "statyx":"web CSV export advertised; interactive export and advanced API not tested",
            "courtsketch":"public pages verified; no bulk download/API established"}
    Path("source-probe.json").write_text(json.dumps(output,ensure_ascii=False,indent=2))
    print(json.dumps(output,ensure_ascii=False))
if __name__=="__main__":main()
