"""Production-facing dual-source connector. Operational access basis and quality admission are separate.
Public third-party factual research is not a claim of NBA permission. Candidate snapshots are never promotable.
"""
import io,json,urllib.request,hashlib
from collections import defaultdict
from datetime import datetime,timedelta
from email.utils import parsedate_to_datetime
from functools import cache
from zoneinfo import ZoneInfo
from records import read,require,now,utc
from providers import instant
from source_sample import bounded_public_payload,locate
from dual_source_adapter import CORE,convert
from archive_result_recovery import source as official_box_source
from livegame import rows,seconds

COLUMNS={"team_game_logs":["game_id","team_id","opp_team_id","game_date","home","win","min","pts","fgm","fga","fg3m","fg3a","ftm","fta","oreb","dreb","tov","poss"],
    "team_seasons":["team_id","nba_abbrev","is_nba"],"player_seasons":["player_id","name"],"player_game_logs":["game_id","team_id","player_id","game_date","min","pts","fgm","fga","fg3m","fg3a","ftm","fta","oreb","dreb","tov","reb","ast","plus_minus"],
    "player_season_stats":["season_type","player_id","team_id","gp","min","pts","fgm","fga","fg3m","fg3a","ftm","fta","oreb","dreb","tov","poss","usg_pct","ts_pct","efg_pct","ast_pct","e_tov_pct","off_rating","def_rating","net_rating","oreb_pct","dreb_pct"],
    "game_rotations":["game_id","team_id","player_id","in_time","out_time","matches_box_score"],"game_events":["game_id","team_id","action_id","is_field_goal","shot_result","shot_value","shot_distance","x","y"],
    "schedule":["game_id","game_date","home_team_id","away_team_id","neutral_site","status"],"possessions":["game_id","team_poss","pts_poss"],
    "lineup_stats":["game_id","team","opp","lineup_team","lineup_opp","secs_game_start","secs_game_end","secs_played","poss_team","poss_opp","pts_team","pts_opp"]}

DEPENDENCIES={
 "team_log":("billmill_team_game_logs","billmill_team_seasons","billmill_schedule"),
 "player_log":("billmill_player_game_logs","billmill_player_seasons","billmill_team_seasons","billmill_team_game_logs","billmill_schedule"),
 "team_advanced":("billmill_team_game_logs","billmill_team_seasons","billmill_schedule"),
 "team_fourfactors":("billmill_team_game_logs","billmill_team_seasons","billmill_schedule"),
 "player_advanced":("billmill_player_season_stats","billmill_player_game_logs","billmill_player_seasons","billmill_team_seasons","billmill_team_game_logs","billmill_schedule"),
 "lineups":("ramiro_lineup_stats","billmill_game_rotations","billmill_player_game_logs","billmill_player_seasons","billmill_team_game_logs","billmill_team_seasons","billmill_schedule","ramiro_possessions"),
 "shots":("billmill_game_events","billmill_team_game_logs","billmill_team_seasons","billmill_schedule")}

PUBLIC_RESEARCH_DOCS={
    "billmill":"https://github.com/llimllib/nba_data/blob/main/README.md",
    "ramiro":"https://github.com/ramirobentes/nba_data/blob/main/README.md"}

def production_authorized(config,at):
    """Internal operational decision, not a legal opinion or third-party license."""
    if not config.get("enabled"):return False
    for k in ("billmill","ramiro"):
        x=config.get("providers",{}).get(k,{})
        if x.get("status")=="public_factual_research":
            if not (x.get("public_documentation")==PUBLIC_RESEARCH_DOCS[k] and
                    x.get("documentation_sha") and
                    x.get("scope")=="private_noncommercial_derived_analysis" and
                    x.get("upstream_scope")=="unresolved_not_claimed" and
                    config.get("usage_mode")=="private_factual_research" and
                    config.get("raw_rows_persisted") is False and
                    config.get("redistribution") is False and
                    config.get("market_linkage") is False and
                    config.get("owner_requested_activation") is True):
                return False
            continue
        if not (x.get("status")=="approved" and x.get("permission_reference") and x.get("upstream_rights_review_reference") and x.get("scope")=="private_noncommercial_research_database" and x.get("approved_at_utc")):return False
        if utc(x["approved_at_utc"])>utc(at) or x.get("expires_at_utc") and utc(x["expires_at_utc"])<=utc(at):return False
    return True

def publication_timestamp(metadata_value,header):
    if metadata_value:
        return instant(metadata_value).isoformat().replace("+00:00","Z")
    if header:
        stamp=parsedate_to_datetime(header)
        require(stamp.tzinfo is not None,"Publication header timezone missing")
        return instant(stamp.isoformat()).isoformat().replace("+00:00","Z")
    return None

def production_payload(scope,a,remaining,config):
    require(production_authorized(config,now()),"Recurring source use is not admitted")
    cfg=dict(scope,season_end_year=a["season"])
    meta=locate(cfg,a);url=meta["url"]
    require(url.startswith("https://") and url.endswith(".parquet"),"Unexpected candidate URL")
    cap=min(remaining,8*1024*1024)
    require(cap>0 and (not meta.get("bytes") or int(meta["bytes"])<=cap),"Bounded asset size")
    req=urllib.request.Request(url,headers={"User-Agent":"NBA-Private-Factual-Research/2.0.2"})
    with urllib.request.urlopen(req,timeout=20) as response:
        raw=response.read(cap+1)
        stamp=response.headers.get("Last-Modified")
    require(0<len(raw)<=cap and (not meta.get("bytes") or len(raw)==int(meta["bytes"])),"Payload size mismatch")
    sha=hashlib.sha256(raw).hexdigest()
    require(not meta.get("publisher_digest") or meta["publisher_digest"]=="sha256:"+sha,"Publisher digest mismatch")
    published=publication_timestamp(meta.get("published_metadata_updated_at"),stamp)
    require(published is not None,"Publication age unknown")
    require(utc(published)<=utc(now()),"Source publication timestamp in future")
    # Publication age is retained, not used as a proxy for game coverage on off-days.
    # Full prior-date game coverage and actual retrieval age remain separate gates.
    import pyarrow.parquet as pq
    pf=pq.ParquetFile(io.BytesIO(raw));require(0<pf.metadata.num_rows<=1000000,"Asset rows outside bounds")
    access=config["providers"][a["provider"]]
    return pf,{"id":a["id"],"source_url":url,"retrieved_at_utc":now(),"published_at_utc":published,"sha256":sha,"bytes":len(raw),"rows":pf.metadata.num_rows,"scope":access["scope"],"rights_status":access["status"],"permission_reference":access.get("permission_reference"),"access_reference":access.get("public_documentation"),"upstream_scope":access.get("upstream_scope"),"attribution":scope["attribution"]}

def archived_final_durations(root,at):
    """Return unambiguous NBA final durations keyed by game ID and oriented final scores."""
    candidates=defaultdict(dict)
    cutoff=instant(at)
    for observation in rows(root/"live/observations"):
        if observation.get("synthetic") or observation.get("game_status")!=3:
            continue
        try:
            gid=observation["game_id"]
            period=observation["period"]
            require(type(period) is int and period>=4 and seconds(observation["game_clock"])==0,
                    "Incomplete final clock")
            require(set(observation["data_quality"])<={"unknown_or_stale_event_time"},
                    "Final observation quality conflict")
            box=official_box_source(observation,gid,"box")
            require(instant(box["retrieved_at_utc"])<=instant(observation["retrieved_at_utc"])<=cutoff,
                    "Final evidence after collection")
            scores=[]
            period_scores=[]
            for side in ("home","away"):
                side_data=observation["sides"][side]
                lines=side_data["periods"]
                require([line["period"] for line in lines]==list(range(1,period+1)), "Incomplete periods")
                points=[line["score"] for line in lines]
                final=side_data["score"]
                require(all(type(v) is int and v>=0 for v in points+[final]) and sum(points)==final,
                        "Final score does not reconcile")
                scores.append(final)
                period_scores.append(points)
            home,away=period_scores
            require(scores[0]!=scores[1] and all(sum(home[:i])==sum(away[:i]) for i in range(4,period)),
                    "Final or overtime score conflict")
            minutes=48+5*(period-4)
            candidates[(gid,*scores)].setdefault(minutes, {
                "minutes":minutes,"observation_id":observation["observation_id"],
                "source_url":box["source_url"],"retrieved_at_utc":box["retrieved_at_utc"],
            })
        except (KeyError,TypeError,ValueError):
            continue
    return {key:next(iter(options.values())) for key,options in candidates.items() if len(options)==1}


def collect(root,config,mode):
    require(mode in ("audit","production"),"Invalid execution mode")
    if mode=="production":require(production_authorized(config,now()),"Recurring source use is not admitted")
    scope=read(root/"config/public_data_audit_20261128.json")
    assets=[a for a in scope["assets"] if a["season"]==scope["season_end_year"] and a["layer"] in COLUMNS]
    require(len(assets)==10,"Candidate asset contract changed")
    raw={};receipts={};remaining=scope["limits"]["max_total_bytes"]
    for a in assets:
        pf,r=bounded_public_payload(scope,a["id"],remaining) if mode=="audit" else production_payload(scope,a,remaining,config)
        remaining-=r["bytes"];receipts[a["id"]]=r
        raw[a["id"]]=pf.read(columns=COLUMNS[a["layer"]]).to_pylist()
    at=now();cutoff=utc(at).astimezone(ZoneInfo("America/New_York")).date().isoformat()
    @cache
    def duration_index():
        return archived_final_durations(root,at)

    data,profiles,diag=convert(raw,cutoff,final_duration=lambda g,h,a:duration_index().get((g,h,a)))
    return data,profiles,diag,receipts,at,cutoff

def manifest_for(data,receipts,config,mode):
    out={}
    for k,ds in DEPENDENCIES.items():
        if not data[k]:continue
        rs=[receipts[x] for x in ds];primary=rs[0]
        out[k]={"url":primary["source_url"],"source":"ramiro" if k=="lineups" else "billmill","retrieved_at_utc":min(x["retrieved_at_utc"] for x in rs),"sha256":primary["sha256"],"rows":len(data[k]),"attribution":primary["attribution"],"rights_status":primary.get("rights_status") if mode=="production" else "candidate_validation_only","permission_reference":primary.get("permission_reference"),"access_reference":primary.get("access_reference"),"upstream_scope":primary.get("upstream_scope"),"dependencies":{x["id"]:{f:x.get(f) for f in ("source_url","retrieved_at_utc","published_at_utc","sha256","rows","rights_status","access_reference","upstream_scope")} for x in rs}}
    return out

ESPN_SCOREBOARD="https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?limit=100&dates="
ESPN_ALIASES={"WSH":"WAS","UTAH":"UTA","NY":"NYK","SA":"SAS","GS":"GSW","NO":"NOP","PHO":"PHX"}

def espn_scoreboard(day):
    """Bounded ESPN dated scoreboard fetch; used only to verify archived fixtures."""
    req=urllib.request.Request(ESPN_SCOREBOARD+day.replace("-",""),
                               headers={"User-Agent":"NBA-Private-Factual-Research/2.0.2","Accept":"application/json"})
    with urllib.request.urlopen(req,timeout=15) as response:
        raw=response.read(2_000_001)
    require(0<len(raw)<=2_000_000,"ESPN scoreboard size outside bounds")
    events=json.loads(raw).get("events")
    require(isinstance(events,list),"ESPN scoreboard events missing")
    return events

def recent_schedule_receipt(root,data,cutoff,at,espn_fetcher=None):
    """Check exact prior three US dates against existing official-sourced archived books.
    This is bounded recent coverage, not proof of independent season-wide completeness.
    Empty day only accepted if an explicit non-stale official book covers it.

    Archived books are Beijing-day snapshots: if courtside was down after a
    pre-tip snapshot, statuses stay non-final forever and this gate could
    never pass again. When espn_fetcher is supplied, stale non-final archived
    fixtures (and missing official page-day coverage for days whose fixtures
    are archived) are verified against ESPN's dated scoreboard, matched by
    away/home teams on the US date. ESPN only confirms finality of already
    archived NBA game IDs; it never invents IDs or fixtures. Fetch failures
    leave the blocker in place.
    """
    end=datetime.fromisoformat(cutoff).date()
    days=[(end-timedelta(days=n)).isoformat() for n in (3,2,1)]
    official={};covered=set();conflicts=set()
    for f in sorted((root/"schedules").glob("????-??-??.json")):
        # The archives are Beijing calendar-day books; they may span adjacent US dates.
        day=f.stem
        if day<days[0] or day>cutoff:continue
        b=read(f);ts=b.get("retrieved_at_utc")
        if b.get("coverage_stale") or not ts or utc(ts)>utc(at):continue
        refs=b.get("source_references",[])+[b.get("source_url","")]
        for d in days:
            if any(x=="https://www.nba.com/games?date="+d for x in refs):covered.add(d)
        for g in b.get("games",{}).values():
            if g.get("disposition") or not str(g.get("game_id","")).startswith("002"):continue
            tip=instant(g["scheduled_tipoff_utc"])
            date=tip.astimezone(ZoneInfo("America/New_York")).date().isoformat()
            if date not in days:continue
            id=g["game_id"];code=g.get("status_code")
            if any(x in str(g.get("status_text","")).lower() for x in ("postpon","cancel","suspend")):code=None
            v=(date,g["home_team"],g["away_team"],code)
            if id in official and official[id]!=v:conflicts.add(id)
            official[id]=v
    espn_verified=[];espn_covered=set();espn_errors=[]
    if espn_fetcher is not None:
        stale_days=sorted({v[0] for v in official.values() if v[3]!=3}|(set(days)-covered))
        for day in stale_days:
            try:
                events=espn_fetcher(day)
            except Exception as exc:
                espn_errors.append(f"{day}: {type(exc).__name__}: {exc}"[:160]);continue
            states={}
            for event in events:
                try:
                    comp=event["competitions"][0]
                    if instant(comp["date"]).astimezone(ZoneInfo("America/New_York")).date().isoformat()!=day:continue
                    sides={c["homeAway"]:c["team"]["abbreviation"] for c in comp["competitors"]}
                    pair=tuple(ESPN_ALIASES.get(sides[s],sides[s]) for s in ("away","home"))
                    stype=comp.get("status",event.get("status",{})).get("type",{})
                    # Postponed/cancelled can carry state=post; only a
                    # completed final confirms finality.
                    label=str(stype.get("name",""))+" "+str(stype.get("description",""))
                    states[pair]="post" if stype.get("state")=="post" and stype.get("completed") and not any(x in label.lower() for x in ("postpon","cancel","suspend")) else stype.get("state")
                except (KeyError,TypeError,ValueError,IndexError):
                    continue
            archived=[(gid,v) for gid,v in official.items() if v[0]==day]
            if archived and all((v[2],v[1]) in states for _,v in archived):
                espn_covered.add(day);covered.add(day)
            elif not archived and not states:
                # ESPN dated scoreboard confirms a genuine no-game day
                # (e.g. Christmas Eve ET): no archived fixtures and no
                # ESPN fixtures, so coverage is complete, not missing.
                espn_covered.add(day);covered.add(day)
            for gid,v in archived:
                if v[3]!=3 and states.get((v[2],v[1]))=="post":
                    official[gid]=(v[0],v[1],v[2],3);espn_verified.append(gid)
    log=defaultdict(set)
    for r in data["team_log"]:
        if r["game_date"] in days:log[r["game_id"]].add(r["team_abbreviation"])
    finals={g:set(v[1:3]) for g,v in official.items() if v[3]==3}
    missing=sorted(g for g,v in finals.items() if log.get(g)!=v)
    unexpected=sorted(set(log)-set(finals))
    unresolved=sorted(g for g,v in official.items() if v[3]!=3);latest=max((official[g][0] for g in finals),default=None);missing_rows=sum(len(finals[g]-log.get(g,set())) for g in missing);degraded=bool(missing) and len(finals)>len(missing) and covered==set(days) and not conflicts and not unexpected and not unresolved and all(official[g][0]==latest and log.get(g,set())<=finals[g] for g in missing)
    return {"days":days,"official_page_days":sorted(covered),"espn_fallback_covered_days":sorted(espn_covered),"espn_verified_final_games":sorted(espn_verified),"espn_fallback_errors":espn_errors,"official_final_games":len(finals),"matched":len(finals)-len(missing),"missing":missing,"degraded_latest_day_lag":degraded,"missing_team_rows":missing_rows,"latest_final_day":latest,"unexpected":unexpected,"nonfinal":unresolved,"conflicts":sorted(conflicts),"passed":degraded or (set(days)==covered and not any((missing,unexpected,unresolved,conflicts))),"scope":"existing official-page-sourced schedule archive, prior three US dates; stale archived statuses verified against ESPN dated scoreboard when supplied; date-only log cutoff"}

def team_quality(profiles,config):
    issues={}
    for name,p in profiles.items():
        gaps=[]
        if not p.get("derived_season_advanced") or not p.get("derived_season_fourfactors"):gaps.append("missing team advanced")
        if not p["players_from_logs"] or not p["player_season_advanced"]:gaps.append("missing player information")
        if p["five_player_lineup_count"]<=0:gaps.append("missing lineup information")
        for side in ("offense","defense"):
            v=p["shot_zone_profile"]["data"][side]["coverage_ratio"]
            if v is None or v<config["minimum_team_shot_coverage"]:gaps.append(side+" shot coverage")
        if gaps:issues[name]=gaps
    return issues

def assemble(root,config,mode):
    data,profiles,diag,receipts,at,cutoff=collect(root,config,mode)
    manifest=manifest_for(data,receipts,config,mode)
    recent=recent_schedule_receipt(root,data,cutoff,at,espn_fetcher=espn_scoreboard)
    issues=team_quality(profiles,config)
    blockers=[]
    if not production_authorized(config,at):blockers.append("recurring_source_scope_unconfirmed")
    if not recent["passed"]:blockers.append("official_recent_schedule_coverage_unverified")
    if not diag["candidate_core_nonempty"] or (diag["expected_games"]-diag["team_games"] not in range(0,recent.get("missing_team_rows",-1)+1) or (diag["expected_games"]!=diag["team_games"] and not recent.get("degraded_latest_day_lag"))) or len(profiles)!=30:blockers.append("core_or_league_coverage")
    # Quality failures are scoped to involved teams rather than disabling unrelated fixtures.
    if mode=="production":
        detail=(f"days={recent['days']} covered={recent['official_page_days']} "
                f"finals={recent['official_final_games']} matched={recent['matched']} "
                f"missing={recent['missing']} unexpected={recent['unexpected']} "
                f"nonfinal={recent['nonfinal']} conflicts={recent['conflicts']} "
                f"espn_errors={recent['espn_fallback_errors']} "
                f"expected_games={diag.get('expected_games')} team_games={diag.get('team_games')} "
                f"profiles={len(profiles)} core_nonempty={diag.get('candidate_core_nonempty')}")
        print("::warning::Dual supply gate: blockers="+", ".join(blockers)+" "+detail,flush=True)
        require(not blockers,"Dual supply blocked: "+", ".join(blockers)+" | "+detail)
    return data,profiles,manifest,{"conversion":diag,"recent_schedule":recent,"team_issues":issues,"blockers":blockers,"mode":mode},at,cutoff
