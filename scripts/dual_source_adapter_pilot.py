"""Once-only candidate packet compatibility test; no production file/ledger mutation."""
from collections import Counter
from datetime import datetime
from zoneinfo import ZoneInfo
import json
from records import PROJECT,read,now,require,encode
from source_sample import bounded_public_payload
from dual_source_adapter import convert,CORE
from warehouse import prepare_packet,digest
from providers import instant

def run():
    cfg=read(PROJECT/"config/public_data_audit_20261128.json")
    assets=[a for a in cfg["assets"] if a["season"]==2027 and a["layer"] not in ("injury_report","pbp")]
    # Need real player lookup, both advanced tables, and source stint values.
    raw={};receipts={};remaining=cfg["limits"]["max_total_bytes"]
    cols={"team_game_logs":["game_id","team_id","opp_team_id","game_date","home","win","min","pts","fgm","fga","fg3m","fg3a","ftm","fta","oreb","dreb","tov","poss"],
    "team_seasons":["team_id","nba_abbrev","is_nba"],"player_seasons":["player_id","name"],"player_game_logs":["game_id","team_id","player_id","game_date","min","pts","fgm","fga","fg3m","fg3a","ftm","fta","oreb","dreb","tov","reb","ast","plus_minus"],
    "player_season_stats":["season_type","player_id","team_id","gp","min","pts","fgm","fga","fg3m","fg3a","ftm","fta","oreb","dreb","tov","poss","usg_pct","ts_pct","efg_pct","ast_pct","e_tov_pct","off_rating","def_rating","net_rating","oreb_pct","dreb_pct"],
    "game_rotations":["game_id","team_id","player_id","in_time","out_time","matches_box_score"],"game_events":["game_id","team_id","action_id","is_field_goal","shot_result","shot_value","shot_distance","x","y"],
    "schedule":["game_id","game_date","home_team_id","away_team_id","neutral_site","status"],"possessions":["game_id","team_poss","pts_poss"],
    "lineup_stats":["game_id","team","opp","lineup_team","lineup_opp","secs_game_start","secs_game_end","secs_played","poss_team","poss_opp","pts_team","pts_opp"]}
    for a in assets:
        pf,r=bounded_public_payload(cfg,a["id"],remaining);remaining-=r["bytes"];receipts[a["id"]]=r
        raw[a["id"]]=pf.read(columns=cols[a["layer"]]).to_pylist()
    at=now();cutoff=datetime.now(ZoneInfo("America/New_York")).date().isoformat()
    data,profiles,diag=convert(raw,cutoff)
    # Existing packet constructor, actual future fixture only, in memory and explicitly NOT eligible.
    fixtures=[]
    for path in sorted((PROJECT/"schedules").glob("????-??-??.json")):
        b=read(path)
        if b.get("coverage_stale"):continue
        for g in b["games"].values():
            if g.get("disposition") or g.get("status_code") in (2,3):continue
            if g["home_team"] not in profiles or g["away_team"] not in profiles:continue
            if instant(at)<instant(g["scheduled_tipoff_utc"]):fixtures.append(g)
    result={"checked_at_utc":at,"files_read":len(receipts),"bytes_read":cfg["limits"]["max_total_bytes"]-remaining,"conversion":diag,"source_receipts":{k:{f:v[f] for f in ("source_url","retrieved_at_utc","sha256","rows")} for k,v in receipts.items()},"production_imports":0,"production_enabled":False,"packet_preview":None}
    if fixtures:
        g=min(fixtures,key=lambda x:x["scheduled_tipoff_utc"])
        mapping={"team_log":"billmill_team_game_logs","player_log":"billmill_player_game_logs","team_advanced":"billmill_team_game_logs","team_fourfactors":"billmill_team_game_logs","player_advanced":"billmill_player_season_stats","lineups":"ramiro_lineup_stats","shots":"billmill_game_events"}
        sources={k:dict(receipts[v],source="candidate_audit_only",url=receipts[v]["source_url"],rights_status="not_admitted_for_recurring_use") for k,v in mapping.items() if data[k]}
        missing={k:"candidate_conversion_empty" for k in CORE if k not in sources}
        pkt=prepare_packet(g,profiles,sources,at,missing,cutoff_day=cutoff)
        pkt["coverage_status"]="candidate_validation_only_not_production";pkt["candidate_validation_only"]=True
        result["packet_preview"]={"game_id":g["game_id"],"teams":[g["away_team"],g["home_team"]],"tip":g["scheduled_tipoff_utc"],"core_keys":sorted(sources),"sha256":digest(encode(pkt)),"in_memory_only":True,"home_lineup_count":pkt["home"]["five_player_lineup_count"],"away_lineup_count":pkt["away"]["five_player_lineup_count"],"home_shot_coverage":pkt["home"]["shot_zone_profile"]["data"]["offense"]["coverage_ratio"],"away_shot_coverage":pkt["away"]["shot_zone_profile"]["data"]["offense"]["coverage_ratio"],"eligible":False}
    return result
if __name__=="__main__":
    r=run();print("DUAL_ADAPTER_RESULT "+json.dumps(r,separators=(",",":"),allow_nan=False))
