"""Version 1.3: permission-gated datasets, validated statistics, immutable pregame packets.

No source is enabled merely because it is public. No paid API or access bypass.
"""
import argparse,csv,hashlib,io,json,math,os,re,urllib.request
from collections import defaultdict
from datetime import datetime,timedelta,timezone
from pathlib import Path
from statistics import fmean
from records import PROJECT, read, encode, now, require, Ledger
from providers import instant

ROOT_URL="https://github.com/jaykey15/NBA-Adaptive-Intelligence/blob/main/"
TEAM_MAP={"BKN":"BKN","BRK":"BKN","WSH":"WAS","PHO":"PHX","GS":"GSW","NO":"NOP","NY":"NYK","SA":"SAS"}
ELO_DEFAULTS={"initial":1500.0,"k":20.0,"home_advantage":60.0}
def team(x): return TEAM_MAP.get(str(x),str(x))
def number(x):
    try:
        y=float(x)
        return y if math.isfinite(y) else None
    except (ValueError,TypeError):return None
def divide(a,b):
    return a/b if a is not None and b is not None and b>0 else None
def digest(data):return hashlib.sha256(data).hexdigest()
def save_once(path,data):
    raw=encode(data)
    if path.exists():
        require(path.read_bytes()==raw,"Immutable warehouse conflict: "+str(path))
    else:
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(raw)
def approved(reg,asset):
    p=reg["sources"][asset["source"]]
    return p.get("status")=="approved" and bool(p.get("permission_reference")) and p.get("scope")=="private_noncommercial_research_database"
def snapshot_allowed(reg,asset):
    return bool(reg.get("_initial_snapshot")) and reg.get("initial_snapshot",{}).get("status")=="publisher_license_bounded_snapshot" and asset["source"] in ("sportsdataverse","boxscorelab")
def load_asset(asset,reg):
    bounded=snapshot_allowed(reg,asset)
    require(approved(reg,asset) or bounded,"Source permission pending")
    req=urllib.request.Request(asset["url"],headers={"User-Agent":"NBA-Research-Warehouse/1.3"})
    with urllib.request.urlopen(req,timeout=25) as r:
        data=r.read(8*1024*1024+1)
    require(len(data)<=8*1024*1024,"Asset exceeds bounded size")
    if asset["url"].endswith(".csv"):
        rows=list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))
    else:
        import pyarrow.parquet as pq
        rows=pq.read_table(io.BytesIO(data)).to_pylist()
    require(bool(rows),"Empty asset")
    return rows,{"url":asset["url"],"source":asset["source"],"retrieved_at_utc":now(),"sha256":digest(data),"rows":len(rows),
                 "attribution":reg["attribution"],"permission_reference":(reg["initial_snapshot"]["publisher_license" if asset["source"]=="sportsdataverse" else "crosscheck_license"] if bounded else reg["sources"][asset["source"]]["permission_reference"]),
                 "rights_status":"publisher_cc_by_4_snapshot_only_upstream_scope_unresolved" if bounded else "approved",
                 "license":"CC BY 4.0" if bounded else None}
def counts(row,keys):
    vals={k:number(row.get(k)) for k in keys}
    require(all(v is not None and v>=0 for v in vals.values()),"Missing/invalid count")
    return vals
FIELDS=("pts","fgm","fga","fg3m","fg3a","ftm","fta","oreb","dreb","tov")
def team_game_minutes(value):
    minutes=number(value)
    # NBA team logs use game minutes or aggregate player minutes.
    if minutes is not None and minutes>=240:
        minutes/=5
    if minutes is not None and minutes>=48 and (minutes-48)%5==0:
        return minutes
    return None

def pair_games(rows,cutoff_day):
    groups=defaultdict(list)
    seen=set()
    for r in rows:
        day=str(r["game_date"])[:10]
        datetime.fromisoformat(day)
        if day>=cutoff_day: continue # date-only source: exclude entire current US game date
        key=(str(r["game_id"]),team(r["team_abbreviation"]))
        require(key not in seen,"Duplicate team game")
        seen.add(key);groups[key[0]].append(r)
    out=[]
    for gid,pair in groups.items():
        require(len(pair)==2,"Unpaired game "+gid)
        a,b=pair
        require(team(a["team_abbreviation"])!=team(b["team_abbreviation"]) and a["game_date"]==b["game_date"],"Mismatched game pair")
        require({str(a["wl"]),str(b["wl"])}=={"W","L"},"Invalid win/loss pair")
        for x,y in [(a,b),(b,a)]:
            c=counts(x,FIELDS);opp=counts(y,FIELDS)
            require(c["fgm"]<=c["fga"] and c["fg3m"]<=c["fg3a"] and c["fg3m"]<=c["fgm"] and c["fg3a"]<=c["fga"] and c["ftm"]<=c["fta"],"Shot counts invalid")
            require(c["pts"]==2*c["fgm"]+c["fg3m"]+c["ftm"],"Points do not reconcile")
            require((c["pts"]>opp["pts"])==(x["wl"]=="W") and c["pts"]!=opp["pts"],"Win/loss conflict")
            matchup=str(x["matchup"]);home=" vs. " in matchup
            require(home or " @ " in matchup,"Unknown home/away")
            m=team_game_minutes(x.get("min"))
            require(m is not None,"Invalid game minutes")
            out.append(dict(game_id=gid,day=str(x["game_date"])[:10],team=team(x["team_abbreviation"]),opponent=team(y["team_abbreviation"]),
                            home=home,win=x["wl"]=="W",minutes=m,stats=c,opponent_stats=opp))
        if out[-1]["home"]==out[-2]["home"]:
            # Do not invent designated venue for conflicting source labels. Retain validated counts only.
            for r in out[-2:]:
                r["home"]=None
                r["venue_status"]="conflicting_home_away_source_labels"
        else:
            for r in out[-2:]:r["venue_status"]="consistent_source_labels"
    return sorted(out,key=lambda r:(r["day"],r["game_id"],r["team"]))
def aggregate(rows):
    if not rows:return None
    a={k:sum(r["stats"][k] for r in rows) for k in FIELDS}
    b={k:sum(r["opponent_stats"][k] for r in rows) for k in FIELDS}
    poss=lambda x:x["fga"]+.44*x["fta"]-x["oreb"]+x["tov"]
    p=(poss(a)+poss(b))/2; n=len(rows);minutes=sum(r["minutes"] for r in rows)
    return {"games":n,"game_ids":[r["game_id"] for r in rows],"last_date":rows[-1]["day"],"wins":sum(r["win"] for r in rows),
      "points_pg":a["pts"]/n,"opponent_points_pg":b["pts"]/n,
      "off_rating_est":divide(100*a["pts"],p),"def_rating_est":divide(100*b["pts"],p),
      "net_rating_est":divide(100*(a["pts"]-b["pts"]),p),"pace_est":divide(48*p,minutes),
      "efg_pct":divide(a["fgm"]+.5*a["fg3m"],a["fga"]),"ts_pct":divide(a["pts"],2*(a["fga"]+.44*a["fta"])),
      "three_attempt_rate":divide(a["fg3a"],a["fga"]),"orb_pct":divide(a["oreb"],a["oreb"]+b["dreb"]),
      "drb_pct":divide(a["dreb"],a["dreb"]+b["oreb"]),"tov_per_est_possession":divide(a["tov"],p),
      "fta_rate":divide(a["fta"],a["fga"]),"opp_efg_pct":divide(b["fgm"]+.5*b["fg3m"],b["fga"]),
      "opp_orb_pct":divide(b["oreb"],b["oreb"]+a["dreb"]),"opp_tov_per_est_possession":divide(b["tov"],p),
      "opp_fta_rate":divide(b["fta"],b["fga"]),"estimated_possessions":p,"unresolved_venue_games":sum(r["home"] is None for r in rows),
      "definition":"aggregated counts; possessions=(both sides FGA+0.44 FTA-OREB+TOV)/2; per48 incl OT; percentages 0-1; not official possession counts"}
def windows(rows,t):
    # Cup and regular-season game IDs are not chronological. Sort the combined feed before slicing.
    r=sorted((x for x in rows if x["team"]==t),key=lambda x:(x["day"],x["game_id"]))
    return {k:aggregate(v) for k,v in {"season":r,"last15":r[-15:],"last10":r[-10:],"last5":r[-5:],"home":[x for x in r if x["home"] is True],"away":[x for x in r if x["home"] is False]}.items()}
def elo_parameters(cfg=None):
    if cfg is None and (PROJECT/"config/quantitative.json").is_file():
        cfg=read(PROJECT/"config/quantitative.json").get("elo")
    src=cfg or ELO_DEFAULTS
    return {k:float(src.get(k,ELO_DEFAULTS[k])) for k in ("initial","k","home_advantage")}
def season_elo(pairs,cfg=None):
    """Derived in-memory chronological season Elo from paired pre-cutoff team logs; zero raw rows persisted.
    Same-date games are batched so unordered game IDs on the same US date cannot perturb ratings.
    Neutral or unresolved-venue pairs apply zero home-court bonus so league mean rating stays invariant.
    """
    if not pairs:return {}
    params=elo_parameters(cfg)
    init,k,h_adv=params["initial"],params["k"],params["home_advantage"]
    by_game=defaultdict(list)
    for r in pairs:by_game[(r["day"],str(r["game_id"]))].append(r)
    by_day=defaultdict(list)
    for (day,gid),g_rows in sorted(by_game.items()):
        require(len(g_rows)==2,"Unpaired game in season_elo: "+gid)
        a,b=sorted(g_rows,key=lambda x:x["team"])
        require(a["team"]!=b["team"] and a.get("opponent") in (None,b["team"]) and b.get("opponent") in (None,a["team"]),"Mismatched season_elo pair: "+gid)
        require(bool(a["win"])!=bool(b["win"]),"Invalid win/loss pair in season_elo: "+gid)
        by_day[day].append((gid,a,b))
    ratings=defaultdict(lambda:init)
    games=defaultdict(int)
    wins=defaultdict(int)
    last_date={}
    for day in sorted(by_day):
        deltas=defaultdict(float)
        for gid,a,b in by_day[day]:
            if {a.get("home"),b.get("home")}=={True,False}:
                h_row,a_row=(a,b) if a.get("home") is True else (b,a)
                t1,t2,y1,adv=h_row["team"],a_row["team"],int(bool(h_row["win"])),h_adv
            else:
                t1,t2,y1,adv=a["team"],b["team"],int(bool(a["win"])),0.0
            expected=1.0/(1.0+10.0**((ratings[t2]-ratings[t1]-adv)/400.0))
            d=k*(y1-expected)
            deltas[t1]+=d;deltas[t2]-=d
            games[t1]+=1;games[t2]+=1
            wins[t1]+=y1;wins[t2]+=1-y1
            last_date[t1]=day;last_date[t2]=day
        for t,d in deltas.items():
            ratings[t]+=d
    return {t:{"rating":ratings[t],"games":games[t],"wins":wins[t],"last_date":last_date[t],
               "initial":init,"k":k,"home_advantage":h_adv,
               "definition":"derived in-memory chronological current-season Elo from paired pre-cutoff games; same-day batched; neutral/unresolved venue adv=0"}
            for t in sorted(games)}
def fields(r,names):
    return {k:(number(r[k]) if isinstance(r[k],(int,float)) else r[k]) for k in names if k in r and r[k] is not None}
def advanced(rows,tid,names):
    matches=[r for r in rows if str(r.get("team_id"))==tid]
    require(len(matches)<=1,"Ambiguous team advanced row")
    return fields(matches[0],names) if matches else None
def profile(data,pairs,t,cutoff_day):
    log=[r for r in data.get("team_log",[]) if team(r.get("team_abbreviation"))==t]
    ids={str(r["team_id"]) for r in log};require(len(ids)<=1,"Team identity drift")
    tid=next(iter(ids),"")
    players=defaultdict(list)
    for r in data.get("player_log",[]):
        if team(r.get("team_abbreviation"))==t and str(r["game_date"])[:10]<cutoff_day:
            players[str(r["player_id"])].append(r)
    player_rows=[]
    for pid,rows in players.items():
        rs=sorted(rows,key=lambda x:(str(x["game_date"]),str(x["game_id"])))
        require(len({str(x["game_id"]) for x in rs})==len(rs),"Duplicate player log")
        def stats(seq):
            return {"games":len(seq),**{k:fmean(v) if (v:=[number(x.get(k)) for x in seq]) and all(y is not None for y in v) else None for k in ("min","pts","reb","ast","tov","fga","fg3a")}}
        player_rows.append({"player_id":pid,"player_name":str(rs[-1]["player_name"]),"last_game":str(rs[-1]["game_date"])[:10],"season":stats(rs),"last10":stats(rs[-10:]),"last5":stats(rs[-5:])})
    player_rows.sort(key=lambda x:(-(x["season"]["min"] or 0),x["player_id"]))
    player_adv=[fields(r,("player_id","player_name","team_id","gp","min","poss","usg_pct","ts_pct","efg_pct","ast_pct","e_tov_pct","off_rating","def_rating","net_rating","oreb_pct","dreb_pct")) for r in data.get("player_advanced",[]) if team(r.get("team_abbreviation"))==t]
    lineups=[fields(r,("group_id","group_name","group_quantity","group_set","gp","min","sum_time_played","poss","off_rating","def_rating","net_rating","oreb_pct","dreb_pct","efg_pct","tm_tov_pct")) for r in data.get("lineups",[]) if team(r.get("team_abbreviation"))==t and number(r.get("group_quantity"))==5]
    lineups.sort(key=lambda r:-(number(r.get("poss")) or 0))
    tactics={}
    for key,rows in data.items():
        if not key.startswith("synergy_"):continue
        rr=[fields(r,("player_id","player_name","play_type","type_grouping","poss","poss_pct","ppp","percentile","gp","pts","efg_pct","tov_poss_pct","ft_poss_pct")) for r in rows if team(r.get("team_abbreviation"))==t]
        rr.sort(key=lambda r:-(number(r.get("poss")) or 0))
        tactics[key]={"player_rows":rr[:12],"covered_player_rows":len(rr),"scope":"qualifying players only; no team PPP or frequency inferred from incomplete player coverage"}
    from warehouse_features import schedule_features,pair_evidence,shot_zones,tactics_coverage
    eligible=[r for r in pairs if r["team"]==t]
    ids_by_team={team(r["team_abbreviation"]):str(r["team_id"]) for r in data.get("team_log",[])}
    return {"team":t,"windows":windows(pairs,t),
      "derived_season_elo":season_elo(pairs).get(t),
      "schedule_features":schedule_features(pairs,t),
      "player_pair_evidence":pair_evidence(data.get("lineups",[]),tid),
      "shot_zone_profile":shot_zones(data.get("shots",[]),tid,[str(r["game_id"]).zfill(10) for r in eligible],{str(r["game_id"]).zfill(10):ids_by_team.get(r["opponent"]) for r in eligible},{"offense":sum(r["stats"]["fga"] for r in eligible),"defense":sum(r["opponent_stats"]["fga"] for r in eligible)}),
      "tactics_coverage":tactics_coverage(tactics),
      "official_season_advanced":advanced(data.get("team_advanced",[]),tid,("gp","off_rating","def_rating","net_rating","pace","oreb_pct","dreb_pct","tm_tov_pct","efg_pct","ts_pct","poss","ast_pct")),
      "official_season_fourfactors":advanced(data.get("team_fourfactors",[]),tid,("gp","efg_pct","fta_rate","tm_tov_pct","oreb_pct","opp_efg_pct","opp_fta_rate","opp_tov_pct","opp_oreb_pct")),
      "players_from_logs":player_rows,"player_season_advanced":player_adv,
      "top_five_player_lineups_by_reported_poss":lineups[:20],"five_player_lineup_count":len(lineups),"playtype_player_evidence":tactics,
      "limitations":["Player log participation does not prove current roster or injury availability.","Lineup samples are observational and may be truncated by provider.","Season aggregate snapshots cannot reconstruct past as-of values."]}
def matchup(h,a):
    pairs=[("efg_pct","opp_efg_pct"),("orb_pct","opp_orb_pct"),("tov_per_est_possession","opp_tov_per_est_possession"),("fta_rate","opp_fta_rate")]
    out={}
    for attack,defense in [(h,a),(a,h)]:
        aa=attack["windows"]["season"] or {};dd=defense["windows"]["season"] or {}
        out[attack["team"]+"_offense"]=[{"attack_metric":x,"attack_value":aa.get(x),"defense_metric":y,"defense_value":dd.get(y),"interpretation":"compare denominators and league context; not additive predicted points"} for x,y in pairs]
    return out
def injury_timeline(rows,g,at):
    """Preserve only timestamped reports for this fixture; missing report is not availability."""
    groups=defaultdict(list);invalid=0
    for r in rows:
        # Empty game_id marks a current team-level snapshot (e.g. ESPN);
        # it matches by team below and is labeled via match_method.
        if r.get("game_id") and str(r.get("game_id")).zfill(10)!=g["game_id"]:continue
        t=team(r.get("team"))
        if t not in (g["home_team"],g["away_team"]):
            # Some source tables carry team names instead of abbreviations; match against fixture team IDs elsewhere.
            invalid+=1;continue
        try:
            stamp=instant(str(r["report_datetime"]).replace(" ","T"))
            if stamp>instant(at):continue
        except (ValueError,TypeError,KeyError):
            invalid+=1;continue
        pid=str(r.get("person_id") or "")
        if not pid:
            invalid+=1;continue
        groups[(t,pid)].append({"player_id":pid,"player_name":str(r.get("report_player_name") or ""),
             "report_datetime":stamp.isoformat().replace("+00:00","Z"),"status":str(r.get("current_status") or ""),
             "previous_status":str(r.get("previous_status") or ""),"reason":str(r.get("reason") or ""),
             "match_method":str(r.get("match_method") or "")})
    result={}
    for (t,pid),seq in sorted(groups.items()):
        seq=sorted({json.dumps(r,sort_keys=True):r for r in seq}.values(),key=lambda r:r["report_datetime"])
        result.setdefault(t,[]).append({"player_id":pid,"latest":seq[-1],"recent_reports":seq[-12:]})
    return {"teams":result,"unmatched_or_invalid_rows":invalid,"scope":"Historical source snapshot only; verify latest official report and complete roster separately."}

def _matchup_features(h,a):
    try:
        from matchup_features import matchup_features
        return matchup_features(h,a)
    except Exception:
        return None

def prepare_packet(g,profiles,manifest,at,missing,ledger=None,cutoff_day=None,injuries=None):
    require(instant(at)<instant(g["scheduled_tipoff_utc"]),"Cannot prepare pregame packet after tipoff")
    h,a=profiles[g["home_team"]],profiles[g["away_team"]]
    prior=[]
    if ledger is not None:
        from operational_handoff import prior_results
        prior=prior_results(ledger,[h["team"],a["team"]],at)
    return {"version":"1.3.0","game_id":g["game_id"],"home_team":h["team"],"away_team":a["team"],
      "scheduled_tipoff_utc":g["scheduled_tipoff_utc"],"generated_at_utc":at,"date_only_log_cutoff_exclusive":cutoff_day,"sources":manifest,
      "coverage_status":"partial" if manifest else "degraded_no_approved_external_data",
      "missing_sources":missing,"home":h,"away":a,"four_factor_matchup":matchup(h,a),"matchup_features":_matchup_features(h,a),"recent_verified_results":prior,
      "injury_timeline":injury_timeline(injuries or [],g,at),
      "matchup_requirements":{"venue":"Use designated home/away splits; exclude ambiguous venues.","rest":"Compare schedule dates and actual tip/end UTC; account for games not yet completed.","streak":"Assess opposition, margins, shooting and roster; no automatic reversal.","pairs":"Use four-cell contrast only as observational evidence; no automatic point bonus."},
      "injury_requirement":"Read current official injury report, verify full roster and starters; historical snapshots are not clearance to play.",
      "analysis_contract":["Compare season and recent windows with samples and definitions.","Use player and lineup roles to evaluate replacement minutes.","Use play-type player evidence for specific testable hypotheses; do not invent team PPP.","Distinguish observed, inferred and unknown. Recheck current injury and roster.","No market/trading integration."]}
def packet_file(root,packet):
    key=digest(encode(packet))
    path=root/"match_packets"/packet["game_id"]/(key+".json")
    save_once(path,packet)
    return {"path":path.relative_to(root).as_posix(),"sha256":key,"generated_at_utc":packet["generated_at_utc"],"status":packet["coverage_status"]}
def fetch_supplemental(data,manifest,missing):
    """Fetch injury + context supplements; each fails independently into missing.

    These are not part of the seven core layers, so a blocked core refresh
    must not discard them: callers publish them via publish_supplemental
    even when no new match packet is built.
    """
    if "injury" not in data:
        try:
            from injury_feed import fetch as fetch_injuries
            rows,meta=fetch_injuries()
            data["injury"]=rows;manifest["injury"]=meta;missing.pop("injury",None)
        except Exception as exc:
            missing["injury"]="espn_injury_snapshot_failed: "+str(exc)[:160]
    context=None
    try:
        from context_feed import fetch_context
        previous_history=None
        try:
            idx=read(PROJECT/"warehouse/index.json")
            prev=read(PROJECT/idx["supplemental_snapshot"])
            previous_history={k:(v or {}).get("history") for k,v in
                ((prev.get("context") or {}).get("market_compare") or {}).items()}
        except Exception:
            previous_history=None
        context,context_meta,context_missing=fetch_context(
            data.get("injury",[]),previous_market_history=previous_history)
        manifest["context_feed"]=context_meta
        for k,v in context_missing.items():missing.setdefault("context_"+k,v)
    except Exception as exc:
        missing["context_feed"]="context_feed_failed: "+str(exc)[:160]
    return context
def _context_is_empty(context):
    return not context or not (context.get("teams") or context.get("odds"))


def publish_supplemental(root,injury_rows,context,manifest,missing,at):
    """Persist injury/context as an immutable snapshot independent of packets.

    Previously supplements only rode on newly built match packets, so when
    the core refresh was blocked or no future fixture existed they were
    fetched and silently dropped, leaving index injury missing forever.

    Audit P1: an empty context must not overwrite a good snapshot or move
    the index pointer to it; sources_available/unavailable stay disjoint
    and recovered missing keys are cleared.
    """
    index_file=root/"warehouse/index.json"
    idx=read(index_file) if index_file.exists() else {}
    if not injury_rows and _context_is_empty(context):
        # Failure tombstone in the history index: backtests must be able
        # to tell "fetch failed" from "no injuries that day".
        if index_file.exists():
            history=list(idx.get("supplemental_history") or [])
            history.append({"path":None,"generated_at_utc":at,
                            "status":"fetch_failed_no_snapshot",
                            "missing_sources":{k:v for k,v in missing.items()
                                               if k=="injury" or k.startswith("context")}})
            idx["supplemental_history"]=history[-500:]
            index_file.write_bytes(encode(idx))
        return None
    carried=None
    if _context_is_empty(context) and idx.get("supplemental_snapshot"):
        prev_path=root/idx["supplemental_snapshot"]
        if prev_path.exists() and prev_path.stem==digest(prev_path.read_bytes()):
            prev=read(prev_path)
            if not _context_is_empty(prev.get("context")):
                context=prev["context"];carried=idx["supplemental_snapshot"]
    record={"version":"1.3.0","generated_at_utc":at,
            "context_generated_at_utc":(context or {}).get("generated_at_utc"),
            "injury_rows":injury_rows or [],"context":context,
            "context_carried_forward_from":carried,
            "sources":{k:manifest[k] for k in ("injury","context_feed") if k in manifest},
            "missing_sources":{k:v for k,v in missing.items() if k=="injury" or k.startswith("context")},
            "scope":"Current supplemental snapshot only; unlisted player is not proof of availability."}
    key=digest(encode(record))
    path=root/"warehouse/supplemental"/(key+".json")
    save_once(path,record)
    rel=path.relative_to(root).as_posix()
    if index_file.exists():
        idx["supplemental_snapshot"]=rel
        idx["supplemental_generated_at_utc"]=at
        unavailable=dict(idx.get("sources_unavailable",{}))
        if injury_rows:unavailable.pop("injury",None)
        elif "injury" in missing:unavailable["injury"]=missing["injury"]
        if not _context_is_empty(context) and not carried:
            for k in [k for k in unavailable if k.startswith("context")]:
                if k not in missing:unavailable.pop(k,None)
        for k,v in missing.items():
            if k.startswith("context"):unavailable[k]=v
        available=[k for k in idx.get("sources_available",[]) if k not in unavailable]
        for k in ("injury","context_feed"):
            if k in manifest and k not in available and k not in unavailable:available.append(k)
        if injury_rows and "injury" not in available:available.append("injury")
        if not _context_is_empty(context) and "context_feed" not in available and "context_feed" not in unavailable:
            available.append("context_feed")
        idx["sources_available"]=available
        idx["sources_unavailable"]=unavailable
        # Append-only archive index for future injury backtests: as-of
        # selection by generated_at_utc without scanning hash files.
        # context_generated_at_utc preserves the ORIGINAL context time
        # when carried forward, so stale context cannot pass as fresh.
        history=list(idx.get("supplemental_history") or [])
        if not history or history[-1].get("path")!=rel:
            history.append({"path":rel,"generated_at_utc":at,"sha256":key,
                            "status":"published",
                            "injury_rows":len(injury_rows or []),
                            "context_generated_at_utc":record["context_generated_at_utc"],
                            "context_carried_forward_from":carried})
            idx["supplemental_history"]=history[-500:]
        index_file.write_bytes(encode(idx))
    return rel


def safe_publish_supplemental(root,injury_rows,context,manifest,missing,at):
    """Supplemental publishing must never block or mask the core build."""
    try:
        return publish_supplemental(root,injury_rows,context,manifest,missing,at)
    except Exception as exc:
        print("::warning::Supplemental snapshot publish failed (non-blocking): "+str(exc)[:180])
        return None


def validate_packet_reference(root,p,stamp):
    """Mandatory for new production forecasts after warehouse bootstrap; old records remain immutable."""
    if not (root/"warehouse/index.json").exists():return
    refs=[s for s in p["source_references"] if s["source_id"]=="PACKET"]
    require(len(refs)==1,"New pregame forecast must cite PACKET")
    ref=refs[0];prefix=ROOT_URL+"match_packets/"+p["game_id"]+"/"
    require(ref["url"].startswith(prefix),"Packet source must match game")
    name=ref["url"][len(prefix):]
    require(bool(re.fullmatch(r"[0-9a-f]{64}\.json",name)),"Packet must use immutable hash path")
    file=root/"match_packets"/p["game_id"]/name
    d=read(file)
    require(digest(file.read_bytes())==name[:-5],"Packet checksum mismatch")
    require((d["game_id"],d["home_team"],d["away_team"],d["scheduled_tipoff_utc"])==(p["game_id"],p["home_team"],p["away_team"],p["scheduled_tipoff_utc"]),"Packet identity mismatch")
    from matchup_scope import packet_scope
    packet_scope(d,p)
    generated=instant(d["generated_at_utc"]);cutoff=instant(p["data_cutoff_utc"])
    require(generated<=instant(ref["retrieved_at_utc"])<=cutoff and generated<instant(p["scheduled_tipoff_utc"]),"Packet time leakage")
    cfg=read(root/"config/warehouse.json")
    require(cutoff-generated<=timedelta(hours=cfg["max_packet_age_hours"]),"Packet stale; refresh before research")
    require(all(instant(s["retrieved_at_utc"])<=generated for s in d["sources"].values()),"Packet contains future source")
    require(all(cutoff-instant(s["retrieved_at_utc"])<=timedelta(hours=cfg["max_packet_age_hours"]) for s in d["sources"].values()),"Original source stale; repackaging does not refresh statistics")
    require("research" in ref["covers"],"Packet must map to research")
    require(p.get("research") and name[:-5] in p["research"]["sections"]["team_strength"],"Report must acknowledge packet hash and coverage")
    if d["coverage_status"]=="degraded_no_approved_external_data":
        require("degraded_no_approved_external_data" in p["research"]["sections"]["team_strength"],"Disclose degraded packet")
def latest_packets(root=PROJECT):
    idx=root/"warehouse/index.json"
    return read(idx).get("packets",{}) if idx.exists() else {}
def build(root=PROJECT,download=False,bootstrap=False):
    from zoneinfo import ZoneInfo
    from concurrent.futures import ThreadPoolExecutor
    reg=read(root/"config/warehouse.json"); data={};manifest={};missing={}
    previous=read(root/"warehouse/index.json") if (root/"warehouse/index.json").exists() else {}
    # Bootstrap is a single publisher-licensed snapshot, not authority for recurring collection.
    if bootstrap and previous.get("initial_snapshot_imported"):
        print("Initial snapshot already published; leaving it intact")
        return previous
    reg["_initial_snapshot"]=bootstrap
    dual_config=read(root/"config/dual_source_supply.json") if (root/"config/dual_source_supply.json").exists() else {"enabled":False}
    dual_profiles=None;dual_receipt=None
    if dual_config.get("enabled") and not bootstrap:
        from dual_source_supply import assemble,production_authorized
        from longitudinal import source_attempt,refresh_packets
        # No silent fallback to the superseded source, and no repeated download of a rejected candidate.
        # Record the effective provider IDs before any attempt, including failure.
        reg["sources"].update(dual_config.get("providers",{}))
        for k in ("team_log","player_log","team_advanced","team_fourfactors","player_advanced","lineups","shots"):
            provider="ramiro" if k=="lineups" else "billmill"
            reg["sources"].setdefault(provider,{"status":"permission_pending"})
            reg["assets"][k]={"source":provider,"url":""}
        try:
            require(production_authorized(dual_config,now()),"Dual production scope unconfirmed")
            require(download,"Dual source refresh needs actual download")
            data,dual_profiles,manifest,dual_receipt,dual_at,dual_cutoff=assemble(root,dual_config,"production")
        except Exception as exc:
            print("::warning::Core statistics refresh blocked: "+str(exc),flush=True)
            missing={k:"dual_source_refresh_blocked: "+str(exc)[:600] for k in reg["assets"]}
            # Supplements are independent of the core gate: fetch and persist
            # them even though no new packet will be built this run.
            supplemental_context=fetch_supplemental(data,manifest,missing) if download else None
            safe_publish_supplemental(root,data.get("injury",[]),supplemental_context,manifest,missing,now())
            source_attempt(root,reg,manifest,missing,now(),"retained_previous_incomplete_or_blocked_refresh")
            if previous.get("team_paths"):return refresh_packets(root,Ledger(root).load(),now()) or previous
            raise
        for k in tuple(reg["assets"]):
            if k not in manifest:missing[k]="not_available_from_dual_source"
        for k,m in manifest.items():reg["assets"][k]={"source":m["source"],"url":m["url"]}
    selected={}
    for key,asset in reg["assets"].items():
        if dual_profiles is not None:continue
        if bootstrap and key in ("game_lineups","possessions","metric_curves"):
            missing[key]="not_used_by_current_summary_processor";continue
        if not approved(reg,asset) and not snapshot_allowed(reg,asset):missing[key]="permission_pending";continue
        if not download:missing[key]="download_not_requested";continue
        selected[key]=asset
    def fetch(item):
        key,asset=item
        try:
            rows,meta=load_asset(asset,reg);return key,rows,meta,None
        except Exception as exc:return key,None,None,"download_failed: "+str(exc)[:180]
    with ThreadPoolExecutor(max_workers=3) as pool:
        for key,rows,meta,error in pool.map(fetch,selected.items()):
            if error:missing[key]=error
            else:data[key]=rows;manifest[key]=meta
    context=fetch_supplemental(data,manifest,missing) if download else None
    from longitudinal import source_attempt,refresh_packets
    source_attempt(root,reg,manifest,missing,now(),"inputs_retrieved" if manifest else "no_permitted_fresh_inputs")
    if bootstrap:
        require(all(k in data for k in ("team_log","player_log","team_advanced","team_fourfactors","player_advanced","lineups","shots")),"Core bootstrap source failed; do not publish empty replacement")
    elif previous.get("team_paths") and not all(k in data for k in ("team_log","player_log","team_advanced","team_fourfactors","player_advanced","lineups","shots")):
        # Do not replace a populated baseline with an incomplete or unauthorized refresh.
        safe_publish_supplemental(root,data.get("injury",[]),context,manifest,missing,now())
        source_attempt(root,reg,manifest,missing,now(),"retained_previous_incomplete_or_blocked_refresh")
        print("::warning::Core fresh inputs incomplete; preserving original source dates and repacking missing fixtures. Data refresh NOT successful.")
        return refresh_packets(root,Ledger(root).load(),now()) or previous
    at=now();cutoff_day=instant(at).astimezone(ZoneInfo("America/New_York")).date().isoformat()
    # Aggregate tables have no row-level end time: only use as contemporaneous snapshots, never backdate.
    # Team logs are filtered conservatively to strictly earlier US dates.
    pairs=pair_games(data.get("team_log",[]),cutoff_day)
    if pairs:
        require(len({r["team"] for r in pairs})==30,"League coverage incomplete")
    ledger=Ledger(root).load()
    teams=read(root/"config/policy.json")["teams"]
    if dual_profiles is not None:require(cutoff_day==dual_cutoff,"Date cutoff changed during acquisition")
    profiles=dual_profiles if dual_profiles is not None else {t:profile(data,pairs,t,cutoff_day) for t in teams}
    from free_game_feed import optional_results
    free_rows,free_state=optional_results(reg,at)
    at=now()
    # Licensed free feed is a distinct result-only source; do not mix it with NBA IDs or fabricated box scores.
    from warehouse_features import schedule_features
    for t in teams:
        profiles[t]["free_results_context"]=schedule_features(free_rows,t) if free_rows else None
    # Cross-check exact scores by team/date/opponent when optional second source is approved.
    if data.get("crosscheck") and pairs:
        c=defaultdict(list)
        for r in data["crosscheck"]:c[(team(r["team"]),str(r["game_date"])[:10],team(r["opponent"]))].append(r)
        conflicts=[];matched=0
        for row in pairs:
            rs=c[(row["team"],row["day"],row["opponent"])]
            if len(rs)==1 and number(rs[0]["points"])==row["stats"]["pts"] and number(rs[0]["opponent_points"])==row["opponent_stats"]["pts"]:matched+=1
            elif rs:conflicts.append(row["game_id"])
        require(not conflicts,"Cross-source score conflicts")
    else:matched=0
    snapshot={"version":"1.3.0","created_at_utc":at,"date_only_log_cutoff_exclusive":cutoff_day,"sources":manifest,
              "missing_sources":missing,"paired_game_count":len(pairs)//2,"unresolved_venue_game_count":sum(r["home"] is None for r in pairs)//2,"crosscheck_matched_team_games":matched,"profiles":profiles}
    snapshot["scope"]="initial_attributed_research_summary" if bootstrap else "public_third_party_factual_derived_research" if dual_receipt is not None and dual_config.get("usage_mode")=="private_factual_research" else "approved_sources"
    if dual_receipt is not None:snapshot["dual_source_quality"]=dual_receipt
    if bootstrap:snapshot["license_notice"]=reg["initial_snapshot"]
    if dual_receipt is not None and not bootstrap and pairs:
        from opponent_strength import derive, NAME
        try:
            snapshot[NAME] = derive(pairs,cutoff_day)
        except (ArithmeticError,ValueError,KeyError,TypeError) as exc:
            snapshot[NAME] = {"status":"unavailable","error":type(exc).__name__}
            print("::warning::Opponent model unavailable. Check snapshot diagnostics.")
        from form_signal import derive as derive_form, KEY
        try:
            snapshot[KEY] = derive_form(pairs,cutoff_day)
        except (ArithmeticError,ValueError,KeyError,TypeError) as exc:
            snapshot[KEY] = {"status":"unavailable","error":type(exc).__name__}
            print("::warning::Form comparison unavailable. Check snapshot diagnostics.")
        from rotation_absence import derive as rotation, KEY as ROTATION
        try:
            snapshot[ROTATION] = rotation(root,ledger,pairs,data["player_log"],cutoff_day)
        except (ArithmeticError,ValueError,KeyError,TypeError,OSError,AttributeError) as exc:
            snapshot[ROTATION] = {"status":"unavailable","error":type(exc).__name__}
            print("::warning::Rotation comparison unavailable. Check snapshot diagnostics.")
    snap_id=digest(encode(snapshot))
    save_once(root/"warehouse/snapshots"/(snap_id+".json"),snapshot)
    # Small readable per-team files with full provenance; never persist raw source rows.
    team_paths={}
    for t,p in profiles.items():
        record={"team":t,"snapshot_sha256":snap_id,"generated_at_utc":at,"source_manifest":manifest,
                "scope":snapshot["scope"],"profile":p}
        path=root/"warehouse/teams"/t/(snap_id+".json")
        save_once(path,record)
        team_paths[t]=path.relative_to(root).as_posix()
    packets={}
    for file in sorted((root/"schedules").glob("????-??-??.json")):
        book=read(file)
        if book.get("coverage_stale"):continue
        for gid,g in book["games"].items():
            if g.get("disposition") or g.get("status_code") in (2,3) or instant(at)>=instant(g["scheduled_tipoff_utc"]):continue
            if instant(g["scheduled_tipoff_utc"])-instant(at)>timedelta(days=3):continue
            if any(x in g["status_text"].lower() for x in ("cancel","postpon","suspend")):continue
            pkt=prepare_packet(g,profiles,manifest,at,missing,ledger,cutoff_day,data.get("injury",[]))
            from zoneinfo import ZoneInfo
            fixture_day=instant(g["scheduled_tipoff_utc"]).astimezone(ZoneInfo("America/New_York")).date().isoformat()
            pkt["fixture_context"]={t:{"log_based":schedule_features(pairs,t,fixture_day),"free_result_based":schedule_features(free_rows,t,fixture_day) if free_rows else None} for t in (g["home_team"],g["away_team"])}
            pkt["free_results_source"]=free_state
            if context is not None:
                from context_feed import packet_context
                pkt["context"]=packet_context(context,g)
            pkt["warehouse_snapshot_sha256"]=snap_id
            if dual_receipt is not None:pkt["dual_source_quality"]=dual_receipt
            if bootstrap:
                pkt["coverage_status"]="populated_bounded_research_snapshot"
                pkt["license_notice"]=reg["initial_snapshot"]
            packets[gid]=packet_file(root,pkt)
    index={"version":"1.3.0","generated_at_utc":at,"snapshot":"warehouse/snapshots/"+snap_id+".json","sources_available":list(manifest),
           "sources_unavailable":missing,"free_results_source":free_state,"paired_games":len(pairs)//2,"packets":packets,"gate":"required_for_new_production_forecasts",
           "mode":"public_third_party_factual_derived_research" if dual_receipt is not None and dual_config.get("usage_mode")=="private_factual_research" else "permission_gated_private_noncommercial_research","limitations":"No upstream permission assumed; empty fields are unavailable, not zeros."}
    index["team_paths"]=team_paths
    index["initial_snapshot_imported"]=bootstrap or previous.get("initial_snapshot_imported",False)
    if bootstrap:
        index["mode"]="initial_attributed_research_summary"
        index["limitations"]="One-time derived summaries under publisher's stated license; recurring upstream rights unresolved. No raw-data mirror, gambling use or claim of NBA consent. Original source dates apply."
    (root/"warehouse/index.json").write_bytes(encode(index))
    safe_publish_supplemental(root,data.get("injury",[]),context,manifest,missing,at)
    print(json.dumps({"generated_at":at,"packets":len(packets),"sources_available":len(manifest),"sources_unavailable":len(missing),"paired_games":len(pairs)//2,"snapshot":snap_id}))
    return index
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--download",action="store_true");p.add_argument("--bootstrap",action="store_true");args=p.parse_args();build(download=args.download,bootstrap=args.bootstrap)
