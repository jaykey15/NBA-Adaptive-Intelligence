"""Deterministic, inspectable match evidence selection. Not a fitted feature-importance model."""
from datetime import timedelta
from pathlib import Path
import math
from records import read,encode,require,utc,PROJECT,now
from warehouse import digest,save_once,ROOT_URL

VERSION="1.4.0"
CORE_SOURCES=("team_log","player_log","team_advanced","team_fourfactors","player_advanced","lineups","shots")
SHOT_GAPS=frozenset(("offense shot coverage","defense shot coverage"))
LIMITED_SHOT_LABEL="limited_shot_coverage"
def matchup_quality_issues(packet):
    issues=packet.get("dual_source_quality",{}).get("team_issues",{})
    return {t:issues[t] for t in (packet.get("home_team"),packet.get("away_team")) if t in issues}
def limited_shot_coverage(packet):
    issues=matchup_quality_issues(packet)
    return bool(issues) and all(isinstance(v,list) and bool(v) and all(x in SHOT_GAPS for x in v) for v in issues.values())
def audit_anchors(packet,brief):
    # Preserve immutable bytes and quarantine the two-team zone comparison.
    return dict(brief["required_anchors"],shot_zones={}) if limited_shot_coverage(packet) else brief["required_anchors"]
def full_packet_status(packet,at,max_age=36):
    if packet.get("candidate_validation_only") or packet.get("coverage_status")=="candidate_validation_only_not_production":return "blocked_candidate_packet"
    quality=packet.get("dual_source_quality",{})
    if quality.get("blockers"):return "blocked_dual_source_quality"
    if matchup_quality_issues(packet) and not limited_shot_coverage(packet):return "blocked_dual_source_team_quality"
    if packet.get("degraded_web_fallback") or packet.get("coverage_status")=="degraded_no_approved_external_data":return "blocked_degraded_packet"
    if not set(CORE_SOURCES)<=packet["sources"].keys():return "blocked_missing_core_sources"
    return freshness(packet,at,max_age)["status"]
MODULES=("strength","recent_form","venue_rest","four_factors","players","lineups_pairs","playtypes","shot_zones","injury_history")
def ptr(doc,path):
    for key in path.split("/")[1:]:
        key=key.replace("~1","/").replace("~0","~")
        doc=doc[int(key)] if isinstance(doc,list) else doc[key]
    return doc
def esc(k):return str(k).replace("~","~0").replace("/","~1")
def scalar(v):return isinstance(v,(str,int,float,bool)) and (not isinstance(v,float) or math.isfinite(v)) and v!=""
def anchors(packet):
    out={k:{} for k in MODULES}
    def add(module,path):
        try:v=ptr(packet,path)
        except (KeyError,IndexError,TypeError,ValueError):return
        if scalar(v):out[module][path]=v
    for side,venue in (("home","home"),("away","away")):
        p=packet[side];b="/"+side
        season_key="derived_season_advanced" if p.get("derived_season_advanced") else "official_season_advanced"
        for k in ("off_rating","def_rating","net_rating","pace","gp"):add("strength",b+"/"+season_key+"/"+k)
        for w in ("last15","last10","last5"):
            for k in ("games","net_rating_est"):add("recent_form",b+"/windows/"+w+"/"+k)
        for k in ("games","wins","net_rating_est"):add("venue_rest",b+"/windows/"+venue+"/"+k)
        for k in ("current_streak","last_game_date"):add("venue_rest",b+"/schedule_features/"+k)
        for k in ("date_gap_to_fixture","b2b_date_proxy"):add("venue_rest","/fixture_context/"+esc(p["team"])+"/log_based/"+k)
        for k in ("efg_pct","orb_pct","opp_efg_pct","opp_orb_pct","tov_per_est_possession","opp_tov_per_est_possession","fta_rate","opp_fta_rate"):
            add("four_factors",b+"/windows/season/"+k)
        players=p.get("players_from_logs",[])
        if players:
            for k in ("player_name","last5/min","last5/pts","last5/games"):add("players",b+"/players_from_logs/0/"+k)
            pid=str(players[0]["player_id"])
            for i,r in enumerate(p.get("player_season_advanced",[])):
                if str(r.get("player_id"))==pid:
                    for k in ("usg_pct","ts_pct"):add("players",b+"/player_season_advanced/"+str(i)+"/"+k)
                    break
        for k in ("group_name","poss","net_rating"):add("lineups_pairs",b+"/top_five_player_lineups_by_reported_poss/0/"+k)
        for i,r in enumerate(p.get("player_pair_evidence",{}).get("pairs",[])):
            if r.get("raw_interaction_contrast") is not None:
                base=b+"/player_pair_evidence/pairs/"+str(i)
                for k in ("player_ids/0","player_ids/1","raw_interaction_contrast","cells/both/poss","cells/a_only/poss","cells/b_only/poss","cells/neither/poss"):add("lineups_pairs",base+"/"+k)
                break
        for direction in ("offensive","defensive"):
            choices=[]
            for k,v in p.get("playtype_player_evidence",{}).items():
                if k.endswith("_"+direction) and v.get("player_rows"):
                    r=v["player_rows"][0]
                    if isinstance(r.get("poss"),(int,float)) and r.get("ppp") is not None:choices.append((r["poss"],k))
            if choices:
                k=max(choices)[1];base=b+"/playtype_player_evidence/"+esc(k)+"/player_rows/0"
                for field in ("player_name","poss","ppp"):add("playtypes",base+"/"+field)
        for direction in ("offense","defense"):
            base=b+"/shot_zone_profile/data/"+direction
            add("shot_zones",base+"/coverage_ratio")
            zones=p.get("shot_zone_profile",{}).get("data",{}).get(direction,{}).get("zones",{})
            if zones:
                z=max(zones,key=lambda k:(zones[k]["fga"],k))
                for field in ("fga","fg_pct","frequency"):add("shot_zones",base+"/zones/"+esc(z)+"/"+field)
        injuries=packet.get("injury_timeline",{}).get("teams",{}).get(p["team"],[])
        if injuries:
            base="/injury_timeline/teams/"+esc(p["team"])+"/0/latest"
            for k in ("player_name","status","report_datetime"):add("injury_history",base+"/"+k)
    return out

def differences(packet):
    h,a=packet["home"],packet["away"]; windows=[]
    for w in ("season","last15","last10","last5"):
        x,y=h["windows"].get(w),a["windows"].get(w)
        if x and y:
            windows.append({"window":w,"home_games":x["games"],"away_games":y["games"],"home_net":x["net_rating_est"],"away_net":y["net_rating_est"],"home_minus_away":x["net_rating_est"]-y["net_rating_est"] if None not in (x["net_rating_est"],y["net_rating_est"]) else None})
    factors={}
    for k,rs in packet.get("four_factor_matchup",{}).items():
        f=[dict(r,gap_percentage_points=100*(r["attack_value"]-r["defense_value"])) for r in rs if r["attack_value"] is not None and r["defense_value"] is not None]
        factors[k]=sorted(f,key=lambda r:-abs(r["gap_percentage_points"]))
    shots={}
    for attacking,defending in ((h,a),(a,h)):
        x=attacking.get("shot_zone_profile",{}).get("data",{}).get("offense",{}).get("zones",{})
        y=defending.get("shot_zone_profile",{}).get("data",{}).get("defense",{}).get("zones",{})
        shots[attacking["team"]]=[{"zone":k,"attack_fga":x[k]["fga"],"attack_frequency":x[k]["frequency"],"attack_fg_pct":x[k]["fg_pct"],"defense_allowed_fga":y[k]["fga"],"defense_allowed_fg_pct":y[k]["fg_pct"]} for k in sorted(x.keys()&y.keys(),key=lambda k:(x[k]["fga"],k),reverse=True)[:5]]
    return {"net_rating_windows":windows,"four_factor_gaps":factors,"shot_zone_matchups":shots,
            "note":"Descriptive gaps, not effect sizes or prediction weights. Rank only within comparable metric family; no cross-family importance score. Player play types are not team PPP."}

def make_brief(packet,sha):
    return {"version":VERSION,"game_id":packet["game_id"],"packet_sha256":sha,"home_team":packet["home_team"],"away_team":packet["away_team"],
      "packet_generated_at_utc":packet["generated_at_utc"],"coverage_status":packet["coverage_status"],
      "source_retrieval_utc":{k:v["retrieved_at_utc"] for k,v in packet["sources"].items()},
      "last_game_dates":{s:(packet[s]["windows"].get("season") or {}).get("last_date") for s in ("home","away")},
      "required_anchors":anchors(packet),"key_differences":differences(packet),
      "media_search_plan":["Both teams: latest pregame coach availability and team announcements","Previous game postgame coach/player interviews, practice and shootaround","Independent beat reporting; distinguish direct quote vs reporter account; use original date/time and speaker","Check again near tip; archive postgame evidence and test actual execution"],
      "note":"Read the full packet as well as these anchors. The anchors prove numerical correspondence, not complete semantic reasoning."}

def brief_matches(actual,expected):
    """Legacy briefs may differ solely in the ordering of equal-FGA shot zones.
    Preserve their immutable bytes; reject changed values, missing rows, and
    ordering that changes the primary (descending FGA) ranking.
    """
    if actual==expected:return True
    from copy import deepcopy
    try:
        def canonical(brief):
            b=deepcopy(brief)
            for rows in b["key_differences"]["shot_zone_matchups"].values():
                if any(a["attack_fga"]<z["attack_fga"] for a,z in zip(rows,rows[1:])):
                    return None
                rows.sort(key=lambda r:(r["attack_fga"],r["zone"]),reverse=True)
            return b
        a=canonical(actual)
        return a is not None and a==canonical(expected)
    except (KeyError,TypeError,AttributeError,ValueError):
        return False

def freshness(packet,at,max_age=36):
    times=[utc(packet["generated_at_utc"])]+[utc(s["retrieved_at_utc"]) for s in packet["sources"].values()]
    oldest=min(times)
    age=(utc(at)-oldest).total_seconds()/3600
    return {"oldest_input_utc":oldest.isoformat().replace("+00:00","Z"),"age_hours":round(age,3),
      "status":"future_or_invalid" if age<0 or max(times)>utc(at) else "blocked_stale_sources" if age>max_age else "within_age_limit",
      "note":"Age measures actual source retrieval, not latest game coverage. Repacking cannot reset it."}

def build_index(root=PROJECT,at=None):
    at=at or now();f=root/"warehouse/index.json"
    if not f.exists():return {}
    idx=read(f);out={}
    for gid,item in sorted(idx.get("packets",{}).items()):
        p=root/item["path"];packet=read(p)
        require(p.stem==digest(p.read_bytes()) and item["sha256"]==p.stem,"Packet integrity failed")
        if utc(packet["scheduled_tipoff_utc"])<=utc(at):continue
        brief=make_brief(packet,p.stem)
        path=root/"research_briefs"/gid/(p.stem+".json")
        if path.exists():
            existing=read(path)
            require(brief_matches(existing,brief),"Immutable warehouse conflict: "+str(path))
            brief=existing
        else:
            save_once(path,brief)
        out[gid]={"path":path.relative_to(root).as_posix(),"sha256":digest(path.read_bytes()),"packet":item,"freshness":freshness(packet,at),
                  "module_count":len(MODULES),"populated_modules":sum(bool(v) for v in audit_anchors(packet,brief).values()),
                   "research_quality":LIMITED_SHOT_LABEL if limited_shot_coverage(packet) else "standard",
                   "matchup_quality_issues":matchup_quality_issues(packet),
                  "full_packet_status":full_packet_status(packet,at)}
    result={"version":VERSION,"generated_at_utc":at,"warehouse_index_generated_at_utc":idx["generated_at_utc"],"games":out,
            "refresh_policy":"If stale and rights remain pending, report source-refresh blocker; do not retry indefinitely or change timestamps."}
    (root/"warehouse/research_index.json").write_bytes(encode(result))
    return result

def validate(d,packet,brief):
    a=d["data_utilization"]
    require(a["packet_sha256"]==brief["packet_sha256"],"Audit packet mismatch")
    require(len(a["modules"])==len(MODULES) and {x["module"] for x in a["modules"]}==set(MODULES),"Audit every data module exactly once")
    for row in a["modules"]:
        expected=audit_anchors(packet,brief)[row["module"]]
        if row["module"]=="shot_zones" and limited_shot_coverage(packet):
            require(LIMITED_SHOT_LABEL in row.get("limitations",""),"Limited shot coverage must be disclosed and quarantined")
        require(set(row["values"])==set(expected),"Audit missing or extra anchors: "+row["module"])
        for path,v in row["values"].items():
            original=ptr(packet,path)
            equal=type(v)==type(original) and v==original
            if isinstance(v,(float,int)) and not isinstance(v,bool) and isinstance(original,(float,int)) and not isinstance(original,bool):
                equal=math.isclose(v,original,rel_tol=1e-8,abs_tol=1e-8)
            require(equal,"Audit value mismatch: "+path)
        require(row["status"]==("used" if expected else "unavailable"),"Audit cannot skip available evidence")
    require(a["source_freshness"]==freshness(packet,d["data_cutoff_utc"])["status"],"Wrong source freshness label")
    refs={r["source_id"]:r for r in d["source_references"]}
    injury=a["current_injury_check"]
    require(set(injury["source_ids"])<=refs.keys(),"Unknown current injury sources")
    if injury["status"]=="verified":
        require(any(refs[i]["grade"]=="official" and "injury_status" in refs[i]["covers"] and utc(d["data_cutoff_utc"])-utc(refs[i]["retrieved_at_utc"])<=timedelta(hours=6) for i in injury["source_ids"]),"Verified injury needs current official evidence")
    require("media_intelligence" in d,"Media audit required")

def gate(root,d):
    if not (root/"config/research_pipeline.json").exists():return
    require("data_utilization" in d,"New forecast requires data utilization audit")
    refs={r["source_id"]:r for r in d["source_references"]}
    require("PACKET" in refs and "BRIEF" in refs,"Packet and research brief must be cited")
    p=root/refs["PACKET"]["url"].removeprefix(ROOT_URL)
    require(p.stem==digest(p.read_bytes()),"Packet integrity mismatch")
    expected=root/"research_briefs"/d["game_id"]/(p.stem+".json")
    require(refs["BRIEF"]["url"]==ROOT_URL+expected.relative_to(root).as_posix() and "data_utilization" in refs["BRIEF"]["covers"],"Brief source mismatch")
    brief=read(expected);packet=read(p)
    require(brief_matches(brief,make_brief(packet,p.stem)),"Brief differs from packet")
    require(utc(packet["generated_at_utc"])<=utc(refs["BRIEF"]["retrieved_at_utc"])<=utc(d["data_cutoff_utc"]),"Brief evidence time invalid")
    require(full_packet_status(packet,d["data_cutoff_utc"])=="within_age_limit","Full statistical packet required; stale, incomplete or degraded research not authorized")
    validate(d,packet,brief)
    require(d["data_utilization"]["source_freshness"]=="within_age_limit","Original inputs stale: obtain legitimate new source data")
if __name__=="__main__":
    print(encode(build_index()).decode(),end="")
