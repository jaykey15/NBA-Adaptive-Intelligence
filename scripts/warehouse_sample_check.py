"""One-shot bounded computation check against previously public, tested sample URLs.

Keep only counts and validation outcomes. Never publish numeric source records or a production packet.
"""
import csv,io,json,urllib.request
from datetime import datetime, timezone,timedelta
from zoneinfo import ZoneInfo
from warehouse import pair_games,profile,matchup,injury_timeline
from source_probe import SAMPLES,MAX_BYTES
from records import now,read,PROJECT
from concurrent.futures import ThreadPoolExecutor

def read_sample(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"NBA-Research-Data-Availability-Check/1.0"}),timeout=20) as r:
        raw=r.read(MAX_BYTES+1)
    if len(raw)>MAX_BYTES:raise ValueError("size cap")
    if url.endswith(".csv"):return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
    import pyarrow.parquet as pq
    return pq.read_table(io.BytesIO(raw)).to_pylist()

def main():
    mapping={"team_log":"sdv_team_log","player_log":"sdv_player_log","team_advanced":"sdv_team_advanced",
             "team_fourfactors":"sdv_team_fourfactors","player_advanced":"sdv_player_advanced","lineups":"sdv_lineups",
             "synergy_isolation_offensive":"sdv_synergy_off","synergy_isolation_defensive":"sdv_synergy_def","injury":"sdv_injury"}
    report={"scope":"Bounded technical smoke test only. No source rows, player statistics or real production packet saved.","samples":{}}
    cfg=read(PROJECT/"config/warehouse.json")
    urls={k:a["url"] for k,a in cfg["assets"].items() if k not in ("crosscheck","game_lineups","possessions","metric_curves")}
    data={}
    def probe(item):
        k,url=item
        try:
            rows=read_sample(url)
            return k,rows,{"parsed":bool(rows),"rows":len(rows),"columns":list(rows[0]) if rows else []}
        except Exception as e:return k,[],{"parsed":False,"error":str(e)[:250]}
    with ThreadPoolExecutor(max_workers=3) as pool:
        for k,rows,meta in pool.map(probe,urls.items()):
            report["samples"][k]=meta
            if rows:data[k]=rows
    try:
        cutoff=datetime.now(timezone.utc).astimezone(ZoneInfo("America/New_York")).date().isoformat()
        pairs=pair_games(data["team_log"],cutoff)
        h,a=[profile(data,pairs,t,cutoff) for t in ("BOS","WAS")]
        report["compute"]={"status":"passed","paired_games":len(pairs)//2,"teams":len({r["team"] for r in pairs}),"unresolved_venue_games":sum(r["home"] is None for r in pairs)//2,
            "profiles":[{"team":p["team"],"nonempty_windows":sum(x is not None for x in p["windows"].values()),
               "player_log_profiles":len(p["players_from_logs"]),"advanced_player_rows":len(p["player_season_advanced"]),
               "five_player_lineup_rows":p["five_player_lineup_count"],"tactic_categories":len(p["playtype_player_evidence"]),
               "official_advanced_available":p["official_season_advanced"] is not None,
               "shot_zone_status":p["shot_zone_profile"]["status"],"shot_zone_coverage":{k:{x:v[x] for x in ("attempts","expected_box_fga","coverage_ratio")} for k,v in p["shot_zone_profile"]["data"].items()},
               "pair_count":len(p["player_pair_evidence"]["pairs"]),"pair_status":p["player_pair_evidence"]["status"],
               "rest_split_count":len(p["schedule_features"]["rest_splits"]),"tactics_coverage":p["tactics_coverage"]} for p in (h,a)],
            "cross_factor_count":sum(len(v) for v in matchup(h,a).values())}
    except Exception as e:report["compute"]={"status":"failed","error":str(e)[:500]}
    # A passing smoke test must actually populate shot zones when shot rows are present.
    if report["compute"]["status"]=="passed" and data.get("shots") and any(p["shot_zone_status"]=="unavailable" for p in report["compute"]["profiles"]):
        report["compute"]["status"]="failed"
        report["compute"]["error"]="Shot schema parsed but zones unavailable"
    print(json.dumps(report,ensure_ascii=False))
    if report["compute"]["status"]!="passed":raise SystemExit(1)
if __name__=="__main__":main()
