"""Dual-source conversion adapter. Pure conversion; no production writes.
Only admitted input may be supplied by a future production caller. This module does
not authorize access or activate the warehouse.
"""
import json, math, re
from collections import Counter, defaultdict
from records import require
from warehouse import FIELDS, pair_games, aggregate, profile, team, prepare_packet, team_game_minutes
from warehouse_features import shot_zones
from public_data_audit import normalize_shot, check_rotations

CORE=("team_log","player_log","team_advanced","team_fourfactors","player_advanced","lineups","shots")
def gid(v):return str(v).zfill(10)
def key(v):return str(v)
def groups(rows):
    out=defaultdict(list)
    for r in rows:out[gid(r["game_id"])].append(r)
    return out
def ratio(a,b):return a/b if b>0 else None
def valid(x):return isinstance(x,(float,int)) and not isinstance(x,bool) and math.isfinite(x)
def numeric(v):require(valid(v),"Missing or non-finite metric");return v
def normalized_name(s):return " ".join(str(s).casefold().split())
def tokens(v):
    if isinstance(v,(list,tuple)):return [str(x).strip() for x in v]
    if isinstance(v,str):
        try:
            x=json.loads(v)
            if isinstance(x,list):return [str(a).strip() for a in x]
        except (ValueError,TypeError):pass
        for sep in (" | ","|",";"," / "," - "," -","- ",", ","_",","):
            x=v.split(sep)
            if len(x)==5:return [a.strip() for a in x]
    raise ValueError("Unrecognized five-player encoding")
def exact_lineup(v,roster,names):
    lookup=defaultdict(set)
    for p in roster:
        lookup[normalized_name(p)].add(p)
        if p in names:lookup[normalized_name(names[p])].add(p)
    pids=[]
    for x in tokens(v):
        # Actual publisher token is "NBA_ID Player Name"; the numeric ID
        # must be in the exact team/game played roster. No fuzzy name join.
        m=re.fullmatch(r"(\d+)\s+\S.*",x)
        if m:
            require(m.group(1) in roster,"Embedded NBA ID not in team/game roster")
            candidates={m.group(1)}
        else:candidates=lookup[normalized_name(x)]
        require(len(candidates)==1,"Unresolved exact player identity")
        pids.append(next(iter(candidates)))
    require(len(pids)==len(set(pids))==5,"Invalid five-player lineup")
    return tuple(sorted(pids))
def lineup_key(v):
    x=tuple(sorted(normalized_name(y) for y in tokens(v)))
    require(len(x)==len(set(x))==5,"Invalid source lineup token set")
    return x

def stable_rotation_group(rows,tid,start,end):
    # Positive-duration interval only. Do not assign a same-clock free throw by guessing.
    require(end>start,"Zero-length stint has no clock identity")
    eps=min(.1,(end-start)/4)
    a,b=start+eps,end-eps
    covering=set();overlapping=set()
    for r in rows:
        if key(r["team_id"])!=tid:continue
        p=key(r["player_id"]);lo=r["in_time"];hi=r["out_time"]
        if lo<=a and hi>=b:covering.add(p)
        if lo<b and hi>a:overlapping.add(p)
    require(len(covering)==5 and overlapping==covering,"Rotation changes inside source stint")
    return tuple(sorted(covering))

def clock_lineup_mapping(stints,rotations,inverse,rosters,names):
    """Map complete five-player groups, not individual abbreviated names.
    Same token group must have one stable clock-derived identity; reverse
    uniqueness is mandatory. Zero-duration groups need a positive match.
    """
    forward={};reverse={}
    for r in stints:
        a,b=r["secs_game_start"],r["secs_game_end"]
        if not valid(a) or not valid(b) or b<=a:continue
        for side,field in (("team","lineup_team"),("opp","lineup_opp")):
            tid=inverse[team(r[side])];tok=lineup_key(r[field])
            pids=stable_rotation_group(rotations,tid,a,b)
            require(set(pids)<=rosters[tid],"Clock-derived group outside played roster")
            try:direct=exact_lineup(r[field],rosters[tid],names)
            except ValueError:direct=None
            require(direct is None or direct==pids,"Exact identity contradicts clock mapping")
            fk=(tid,tok);rk=(tid,pids)
            require(fk not in forward or forward[fk]==pids,"One source group maps to different player sets")
            require(rk not in reverse or reverse[rk]==tok,"Two source groups map to one player set")
            forward[fk]=pids;reverse[rk]=tok
    return forward

def aggregate_lineup(stints):
    out=[]
    for (tid,pids),rr in sorted(stints.items()):
        po=sum(x["poss_team"] for x in rr);pd=sum(x["poss_opp"] for x in rr)
        off=ratio(100*sum(x["pts_team"] for x in rr),po);de=ratio(100*sum(x["pts_opp"] for x in rr),pd)
        if off is None or de is None:continue
        out.append({"team_id":tid,"group_id":"-".join(pids),"group_quantity":5,"group_set":"Lineups","per_mode":"Totals","gp":len({gid(x["game_id"]) for x in rr}),"min":sum(x["secs_played"] for x in rr)/60,"poss":po,"off_rating":off,"def_rating":de,"net_rating":off-de,"defensive_possessions":pd,"definition":"Ramiro stint aggregates; separate offensive and defensive possessions; not official NBA lineup table"})
    return out
def convert(raw,cutoff,*,final_duration=None):
    """Convert same contemporaneous season files to warehouse's seven layers.
    Explicit exclusions are layer-specific; never infer zero from an excluded game.
    """
    labels={key(r["team_id"]):team(r["nba_abbrev"]) for r in raw["billmill_team_seasons"] if r["is_nba"] is True}
    require(len(labels)==30,"Not 30 NBA team identities")
    names={key(r["player_id"]):r["name"] for r in raw["billmill_player_seasons"]}
    schedule=groups(raw["billmill_schedule"]);teamlogs=groups(raw["billmill_team_game_logs"])
    players=groups(raw["billmill_player_game_logs"]);rot=groups(raw["billmill_game_rotations"])
    events=groups(raw["billmill_game_events"]);stints=groups(raw["ramiro_lineup_stats"]);poss=groups(raw["ramiro_possessions"])
    data={k:[] for k in CORE};excluded=defaultdict(dict);good={};paired=[];rosters={};neutral=[]
    minute_repairs={}
    expected={g for g,rs in schedule.items() if g.startswith("002") and len(rs)==1 and str(rs[0]["status"]).lower()=="final" and str(rs[0]["game_date"])[:10]<cutoff}
    for g in sorted(expected):
        try:
            rr=teamlogs[g];sc=schedule[g][0]
            require(len(rr)==2 and {key(r["team_id"]) for r in rr}=={key(sc["home_team_id"]),key(sc["away_team_id"])},"Team identity or coverage")
            require(all(str(r["game_date"])[:10]==str(sc["game_date"])[:10] for r in rr),"Date mismatch")
            a=[]
            for r in rr:
                tid=key(r["team_id"]);opp=key(r["opp_team_id"]);isneutral=sc["neutral_site"] is True
                require(type(r["win"]) is bool and (isneutral or type(r["home"]) is bool),"Venue or win unresolved")
                # Identical away labels deliberately cause warehouse.pair_games to retain counts but mark both venue splits unknown.
                home=False if isneutral else r["home"]
                a.append(dict(r,game_id=g,team_id=tid,team_abbreviation=labels[tid],game_date=str(r["game_date"])[:10],matchup=labels[tid]+(" vs. " if home else " @ ")+labels[opp],wl="W" if r["win"] else "L"))
            invalid=[r for r in a if team_game_minutes(r.get("min")) is None]
            repair=None
            if invalid and final_duration is not None:
                scores={r["team_id"]:r["pts"] for r in a}
                repair=final_duration(g,scores[key(sc["home_team_id"])],scores[key(sc["away_team_id"])])
                if repair is not None:
                    minutes=repair["minutes"]
                    require(all(team_game_minutes(r.get("min")) in (None,minutes) for r in a),
                            "Team minutes conflict with archived final")
                    for r in invalid:
                        r["min"]=minutes
            pp=pair_games(a,cutoff);require(len(pp)==2,"Team pair rejected")
            if sc["neutral_site"] is True:neutral.append(g)
            data["team_log"].extend(a);paired.extend(pp);good[g]=a
            if repair is not None:
                minute_repairs[g]={**repair,"team_ids":sorted(r["team_id"] for r in invalid)}
        except (ValueError,KeyError,TypeError) as e:excluded["team_log"][g]=str(e)
    for g,rr in good.items():
        try:
            rs=players[g];require(rs and len({(key(r["team_id"]),key(r["player_id"])) for r in rs})==len(rs),"Missing/duplicate player rows")
            totals=defaultdict(float);player_ids=defaultdict(set);new=[]
            for r in rs:
                tid=key(r["team_id"]);pid=key(r["player_id"])
                require(pid in names and str(r["game_date"])[:10]<cutoff,"Player identity or date")
                totals[tid]+=numeric(r["pts"]);player_ids[tid].add(pid)
                new.append(dict(r,game_id=g,team_id=tid,player_id=pid,team_abbreviation=labels[tid],player_name=names[pid],game_date=str(r["game_date"])[:10]))
            require(dict(totals)=={key(r["team_id"]):r["pts"] for r in rr},"Player points mismatch")
            rosters[g]=player_ids;data["player_log"].extend(new)
        except (ValueError,KeyError,TypeError) as e:excluded["player_log"][g]=str(e)
        try:
            sh=[normalize_shot(r) for r in events[g] if r["is_field_goal"] is True]
            require(len({r["game_event_id"] for r in sh})==len(sh),"Duplicate shot event")
            for r in rr:
                t=key(r["team_id"]);opp=key(r["opp_team_id"]);z=shot_zones(sh,t,[g],{g:opp},{"offense":r["fga"]})["data"]["offense"]
                require(z["attempts"]==r["fga"] and sum(x["fgm"] for x in z["zones"].values())==r["fgm"],"Shot denominator mismatch")
            data["shots"].extend(sh)
        except (ValueError,KeyError,TypeError) as e:excluded["shots"][g]=str(e)
    by=defaultdict(list)
    for x in paired:by[x["team"]].append(x)
    # Explicitly derived team aggregates. Counted possessions for efficiency; existing estimated four-factor basis remains separate.
    raw_by=defaultdict(list)
    for g,rr in good.items():
        for r,o in ((rr[0],rr[1]),(rr[1],rr[0])):raw_by[key(r["team_id"])].append((r,o))
    for tid,seq in raw_by.items():
        name=labels[tid];ag=aggregate(sorted(by[name],key=lambda r:(r["day"],r["game_id"])))
        po=sum(numeric(r["poss"]) for r,o in seq);pd=sum(numeric(o["poss"]) for r,o in seq)
        off=ratio(100*sum(r["pts"] for r,o in seq),po);de=ratio(100*sum(o["pts"] for r,o in seq),pd)
        dur=sum(r["minutes"] for r in by[name])
        data["team_advanced"].append(dict(team_id=tid,gp=len(seq),poss=po,off_rating=off,def_rating=de,net_rating=off-de,pace=48*(po+pd)/2/dur,efg_pct=ag["efg_pct"],ts_pct=ag["ts_pct"],oreb_pct=ag["orb_pct"],dreb_pct=ag["drb_pct"],tm_tov_pct=ag["tov_per_est_possession"],definition="Derived from Bill Mill game counts, not official season endpoint; turnover fraction estimated"))
        data["team_fourfactors"].append(dict(team_id=tid,gp=len(seq),efg_pct=ag["efg_pct"],fta_rate=ag["fta_rate"],tm_tov_pct=ag["tov_per_est_possession"],oreb_pct=ag["orb_pct"],opp_efg_pct=ag["opp_efg_pct"],opp_fta_rate=ag["opp_fta_rate"],opp_tov_pct=ag["opp_tov_per_est_possession"],opp_oreb_pct=ag["opp_orb_pct"],definition="Box-count derived, not official season endpoint"))
    # Reported season player metrics only when eligible historical game counts reconcile.
    pl=defaultdict(list)
    for r in data["player_log"]:pl[r["player_id"]].append(r)
    for r in raw["billmill_player_season_stats"]:
        if r["season_type"]!="regular_season":continue
        pid=key(r["player_id"]);tid=key(r["team_id"])
        try:
            rr=pl[pid]
            require(rr and tid in labels and pid in names,"Player season coverage/identity")
            require(all(r[k]==sum(x[k] for x in rr) for k in ("pts","fgm","fga","fg3m","fg3a","ftm","fta","oreb","dreb","tov")) and r["gp"]==len(rr),"Player season cutoff/count mismatch")
            # Do not turn undefined TS on zero attempts into a real zero.
            ts=ratio(r["pts"],2*(r["fga"]+.44*r["fta"]))
            require(ts is None or valid(r["ts_pct"]) and abs(r["ts_pct"]-ts)<=.0011,"Player TS mismatch")
            data["player_advanced"].append(dict(r,player_id=pid,team_id=tid,team_abbreviation=labels[tid],player_name=names[pid],ts_pct=ts if ts is None else r["ts_pct"]))
        except (ValueError,KeyError,TypeError) as e:excluded["player_advanced"][pid]=str(e)
    lgroup=defaultdict(list);raw_lineup_valid=0;pos_bad=[];rot_bad=[];encoding=Counter();identity_methods=Counter();named_checks=[]
    for g,rr in good.items():
        rgood,rbad=check_rotations(rot.get(g,[]))
        if g not in rgood or rbad:rot_bad.append(g)
        # Keep possession points independently excluded; stint totals may still be evaluated.
        expected_pts={labels[key(x["team_id"])]:x["pts"] for x in rr}
        point_totals=defaultdict(float)
        for x in poss.get(g,[]):
            if valid(x["pts_poss"]):point_totals[team(x["team_poss"])]+=x["pts_poss"]
        if dict(point_totals)!=expected_pts:pos_bad.append(g)
        try:
            require(g in rosters,"Missing validated player roster")
            ss=stints[g];require(ss,"Missing lineup stints")
            inverse={v:k for k,v in labels.items()};per=defaultdict(list)
            dur=60*team_game_minutes(rr[0]["min"])
            mapping=None
            try:
                for x in ss:
                    for side,field in (("team","lineup_team"),("opp","lineup_opp")):
                        tid=inverse[team(x[side])]
                        exact_lineup(x[field],rosters[g][tid],names)
            except ValueError:
                require(g in rgood and not rbad,"Unresolved identity and invalid rotation reference")
                mapping=clock_lineup_mapping(ss,rot[g],inverse,rosters[g],names)
            for x in ss:
                t=team(x["team"]);opp=team(x["opp"]);tid=inverse[t];oid=inverse[opp]
                require(t in expected_pts and opp in expected_pts and t!=opp,"Wrong lineup sides")
                for k in ("secs_game_start","secs_game_end","secs_played","poss_team","poss_opp","pts_team","pts_opp"):numeric(x[k])
                require(x["secs_game_start"]>=0 and x["secs_game_end"]>=x["secs_game_start"] and abs(x["secs_game_end"]-x["secs_game_start"]-x["secs_played"])<=.2,"Stint clock mismatch")
                require(all(x[k]>=0 for k in ("poss_team","poss_opp","pts_team","pts_opp")),"Negative stint counts")
                encoding[type(x["lineup_team"]).__name__]+=1
                pids=exact_lineup(x["lineup_team"],rosters[g][tid],names) if mapping is None else mapping[(tid,lineup_key(x["lineup_team"]))]
                oppids=exact_lineup(x["lineup_opp"],rosters[g][oid],names) if mapping is None else mapping[(oid,lineup_key(x["lineup_opp"]))]
                per[tid].append((pids,oppids,x))
            for tid,rows in per.items():
                ordered=sorted(rows,key=lambda y:(y[2]["secs_game_start"],y[2]["secs_game_end"]))
                end=0
                for _,_,x in ordered:
                    require(abs(x["secs_game_start"]-end)<=.2,"Stint gap/overlap")
                    end=x["secs_game_end"]
                require(abs(end-dur)<=.2 and sum(x["pts_team"] for _,_,x in rows)==expected_pts[labels[tid]],"Stint duration/score mismatch")
                # Independent check against the opposing reciprocal rows occurs below.
            require(len(per)==2,"Missing lineup side")
            # Same published box observations, not an independent tracking oracle.
            mins=defaultdict(float);pm=defaultdict(float)
            for tid,rows in per.items():
                for pids,_,x in rows:
                    for pid in pids:
                        mins[(tid,pid)]+=x["secs_played"]
                        pm[(tid,pid)]+=x["pts_team"]-x["pts_opp"]
            box={(key(x["team_id"]),key(x["player_id"])):x for x in players[g]}
            require(set(mins)==set(box),"Player minute identity set mismatch")
            max_secs=max(abs(mins[k]-60*numeric(v["min"])) for k,v in box.items())
            pm_diff=sum(pm[k]!=numeric(v["plus_minus"]) for k,v in box.items())
            named_checks.append({"id":g,"max_seconds_delta":max_secs,"plus_minus_mismatch_players":pm_diff})
            require(max_secs<=1.00001,"Named player minutes mismatch above 1 second")
            require(pm_diff==0,"Named player plus-minus mismatch")
            a,b=per.values()
            def reciprocal(rows,reverse=False):
                return Counter((round(x["secs_game_start"],1),round(x["secs_game_end"],1),op if reverse else p,p if reverse else op,x["pts_opp"] if reverse else x["pts_team"],x["pts_team"] if reverse else x["pts_opp"],x["poss_opp"] if reverse else x["poss_team"],x["poss_team"] if reverse else x["poss_opp"]) for p,op,x in rows)
            require(reciprocal(a)==reciprocal(b,True),"Non-reciprocal lineup stints")
            raw_lineup_valid+=1
            identity_methods['exact_names_or_ids' if mapping is None else 'stable_verified_rotation_group']+=1
            for tid,rows in per.items():
                for p,_,x in rows:lgroup[(tid,p)].append(x)
        except (ValueError,KeyError,TypeError) as e:excluded["lineups"][g]="Unresolved lineup group key" if isinstance(e,KeyError) else str(e)
    data["lineups"]=aggregate_lineup(lgroup)
    for r in data["lineups"]:
        r["team_abbreviation"]=labels[r["team_id"]]
        r["group_name"]=" - ".join(names[p] for p in r["group_id"].split("-"))
    # All derived profiles use existing warehouse logic; label derived aggregates rather than official endpoints.
    profiles={t:profile(data,paired,t,cutoff) for t in sorted(labels.values())}
    for p in profiles.values():
        for k in ("official_season_advanced","official_season_fourfactors"):
            p["derived_"+k.removeprefix("official_")]=p.pop(k)
        p["limitations"].extend(["Team aggregate is derived; not official season endpoint.","Lineups and shots exclude explicitly quarantined games; denominators must be checked."])
    receipt={"expected_games":len(expected),"team_games":len(good),"neutral":neutral,"core_rows":{k:len(v) for k,v in data.items()},"excluded":dict(excluded),"rotation_quarantined":rot_bad,"ramiro_possession_points_quarantined":pos_bad,"lineup_valid_games":raw_lineup_valid,"lineup_encoding_types":dict(encoding),"lineup_identity_methods":dict(identity_methods),"named_lineup_checks":{"games_checked":len(named_checks),"seconds_within_1":sum(x["max_seconds_delta"]<=1.00001 for x in named_checks),"plus_minus_exact":sum(x["plus_minus_mismatch_players"]==0 for x in named_checks),"exceptions":[x for x in named_checks if x["max_seconds_delta"]>1.00001 or x["plus_minus_mismatch_players"]>0]},"latest_game_date":max((r["day"] for r in paired),default=None),"profile_count":len(profiles),"candidate_core_nonempty":all(data[k] for k in CORE)}
    if minute_repairs:
        receipt["game_minute_repairs"]=minute_repairs
    return data,profiles,receipt
