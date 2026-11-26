"""Context features; explicitly observational and time-safe. No fitted prediction weights."""
from collections import defaultdict
from datetime import date,timedelta
from statistics import fmean
import re
from itertools import combinations
from providers import instant

PLAYTYPES=("cut","handoff","isolation","misc","offrebound","offscreen","postup","prballhandler","prrollman","spotup","transition")
DEF_UNAVAILABLE={"cut","misc","offrebound","transition"}
def schedule_features(rows,team,day=None):
    r=sorted([x for x in rows if x["team"]==team],key=lambda x:(x["day"],x["game_id"]))
    if day:r=[x for x in r if x["day"]<day]
    def margin(x):return x["stats"]["pts"]-x["opponent_stats"]["pts"]
    def summary(seq):
        return {"games":len(seq),"wins":sum(x["win"] for x in seq),"mean_margin":fmean(map(margin,seq)) if seq else None}
    split=defaultdict(list); streak=0;prior=None
    for x in r:
        if prior:
            gap=(date.fromisoformat(x["day"])-date.fromisoformat(prior["day"])).days
            if gap>0:
                rest="b2b" if gap==1 else ("one_day_rest" if gap==2 else "two_plus_days_rest")
                split[rest].append(x)
                if prior["home"] is not None and x["home"] is not None:
                    split[rest+"_"+("H" if prior["home"] else "A")+("H" if x["home"] else "A")].append(x)
        prior=x
        streak=streak+1 if x["win"] and streak>0 else (streak-1 if not x["win"] and streak<0 else (1 if x["win"] else -1))
    gap=(date.fromisoformat(day)-date.fromisoformat(r[-1]["day"])).days if day and r else None
    return {"current_streak":streak if r else None,"last_game_date":r[-1]["day"] if r else None,
        "date_gap_to_fixture":gap,"b2b_date_proxy":gap==1 if gap is not None else None,
        "games_last_four_calendar_days":sum((date.fromisoformat(day)-date.fromisoformat(x["day"])).days<=4 for x in r) if day else None,
        "venue_splits":{"home":summary([x for x in r if x["home"] is True]),"away":summary([x for x in r if x["home"] is False])},
        "rest_splits":{k:summary(v) for k,v in sorted(split.items())},
        "recent5":summary(r[-5:]),"recent10":summary(r[-10:]),
        "interpretation":"Date-based rest proxy, not elapsed hours. Calendar gaps need schedule completeness and injury check. Streak is not a reversal signal."}
def pair_evidence(lineups,team_id,min_poss=100):
    """Use non-overlapping five-player groups only; weight by provider-reported possessions."""
    from warehouse import number
    groups={};unknown=0
    for x in lineups:
        if str(x.get("team_id"))!=str(team_id) or number(x.get("group_quantity"))!=5:continue
        ids=re.findall(r"\d+",str(x.get("group_id","")))
        p=number(x.get("poss"));n=number(x.get("net_rating"))
        mode=str(x.get("per_mode","Totals")).lower()
        if mode=="pergame" and p is not None:
            gp=number(x.get("gp"))
            p=p*gp if gp is not None and gp>0 else None
        elif mode!="totals":p=None
        if len(ids)!=5 or len(set(ids))!=5 or p is None or p<=0 or n is None:
            unknown+=1;continue
        key=tuple(sorted(ids))
        if key in groups:
            if groups[key]!=(p,n):return {"status":"conflicting_duplicate_lineups","pairs":[]}
            continue
        groups[key]=(p,n)
    ids=sorted({i for k in groups for i in k})
    def summarize(seq):
        p=sum(v[0] for v in seq)
        return {"poss":p,"net_rating_weighted":sum(v[0]*v[1] for v in seq)/p if p else None,"lineup_groups":len(seq)}
    out=[]
    for a,b in combinations(ids,2):
        cells={"both":[],"a_only":[],"b_only":[],"neither":[]}
        for k,v in groups.items():
            cells["both" if a in k and b in k else "a_only" if a in k else "b_only" if b in k else "neither"].append(v)
        stats={k:summarize(v) for k,v in cells.items()}
        if stats["both"]["poss"]<min_poss:continue
        enough=all(v["poss"]>=min_poss for v in stats.values())
        net=lambda k:stats[k]["net_rating_weighted"]
        contrast=net("both")-net("a_only")-net("b_only")+net("neither") if enough else None
        out.append({"player_ids":[a,b],"cells":stats,"raw_interaction_contrast":contrast,
                    "status":"exploratory_unadjusted" if enough else "insufficient_comparison_cells"})
    out.sort(key=lambda x:-x["cells"]["both"]["poss"])
    return {"status":"observational_partial_lineup_coverage" if groups else "unavailable","pairs":out[:30],"group_count":len(groups),"invalid_groups":unknown,
            "definition":"both - A only - B only + neither; possession-weighted lineup NetRtg; not causal or adjusted for teammates/opponents; minimum 100 possessions in each comparison cell."}
def derived_zone(r):
    """Coarse, explicitly custom distance/coordinate buckets, not NBA official zone labels."""
    from warehouse import number
    value=number(r.get("shot_value"));distance=number(r.get("shot_distance"))
    x,y=number(r.get("x_legacy")),number(r.get("y_legacy"))
    if value==3:
        if x is None or y is None:return "three_unspecified"
        return "corner_three_proxy" if abs(x)>=220 and -60<=y<=90 else "noncorner_three"
    if value==2 and distance is not None and distance>=0:
        return "two_0_to_lt4ft" if distance<4 else "two_4_to_lt14ft" if distance<14 else "two_14ft_plus"
    return None
def shot_zones(rows,team_id,game_ids,opponent_ids=None,expected=None):
    """Shot-level records, with conservative deduplication and coverage vs eligible box scores."""
    from warehouse import number
    allowed=set(game_ids); opp=opponent_ids or {}
    zones={"offense":defaultdict(lambda:[0,0]),"defense":defaultdict(lambda:[0,0])}
    seen=set();invalid=0;derived=0;ambiguous=0
    for r in rows:
        gid=str(r.get("game_id","")).zfill(10)
        if gid not in allowed:continue
        shooting=str(r.get("team_id"))
        side="offense" if shooting==str(team_id) else "defense" if shooting==str(opp.get(gid,"")) else None
        if side is None:continue
        event=r.get("game_event_id",r.get("event_id"))
        zone=r.get("shot_zone_basic",r.get("zone_basic"))
        if not zone:
            zone=derived_zone(r)
            if zone:derived+=1
        made=number(r.get("shot_made_flag",r.get("shot_made")))
        if made not in (0,1):
            made={"made":1,"missed":0,"made shot":1,"missed shot":0,"make":1,"miss":0}.get(str(r.get("shot_result","")).strip().lower())
        attempt=number(r.get("shot_attempted_flag",1))
        if not zone or made not in (0,1) or attempt!=1:invalid+=1;continue
        if event is not None:key=(gid,str(event))
        else:
            # No event ID in this published schema. Distinct same-clock shots can collide;
            # keep one and report ambiguity, never imply a complete feed.
            identity=tuple(str(r.get(k,"")) for k in ("period","clock","person_id","team_id","x_legacy","y_legacy","shot_value","shot_result","description"))
            if not r.get("period") or r.get("clock") is None or r.get("person_id") is None:invalid+=1;continue
            key=(gid,identity)
        if key in seen:ambiguous+=1;continue
        seen.add(key);z=zones[side][str(zone)];z[0]+=1;z[1]+=int(made)
    result={}
    for side,group in zones.items():
        total=sum(v[0] for v in group.values())
        exp=(expected or {}).get(side)
        result[side]={"attempts":total,"expected_box_fga":exp,"coverage_ratio":total/exp if exp and exp>0 else None,
          "zones":{k:{"fga":v[0],"fgm":v[1],"frequency":v[0]/total,"fg_pct":v[1]/v[0]} for k,v in sorted(group.items())}}
    return {"status":"partial_observed_shots" if seen else "unavailable","invalid_rows":invalid,"ambiguous_duplicate_rows":ambiguous,
        "derived_zone_rows":derived,"data":result,"definition":"Official labels when present; otherwise custom two-point distance buckets <4/4–<14/14+ ft and three-point corner proxy |x|>=220, -60<=y<=90 in tenths of feet. Not official restricted-area labels; observed valid attempts denominator. Compare box FGA before treating as complete."}
def tactics_coverage(evidence):
    return {p:{s:("player_sample_only" if evidence.get("synergy_"+p+"_"+s,{}).get("covered_player_rows",0)>0 else "not_published_for_defense" if s=="defensive" and p in DEF_UNAVAILABLE else "missing") for s in ("offensive","defensive")} for p in PLAYTYPES}
