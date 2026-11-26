"""Derive official result only from a complete Final box and game-start/end PBP evidence."""
from livegame import seconds,ratio
from records import leaves
from providers import instant


def official_result(g,box,pbp,clock=None):
    b=box["payload"]["game"]
    a=pbp["payload"]["game"]["actions"]
    if b["gameId"]!=g["game_id"] or pbp["payload"]["game"]["gameId"]!=g["game_id"] or b["gameStatus"]!=3:
        raise ValueError("Need matching official Final box and play by play")
    start=next((x.get("timeActual") for x in a if x.get("actionType")=="jumpball" and x.get("period")==1 and x.get("timeActual")),None)
    end=next((x.get("timeActual") for x in reversed(a) if (x.get("actionType"),x.get("subType"))==("game","end")),None)
    if clock and not (start and end):
        start,end=clock["start"],clock["end"]
    if not start or not end or instant(end)>max(instant(pbp["retrieved_at_utc"]),instant((clock or pbp)["retrieved_at_utc"])):
        raise ValueError("Await verified jumpball and game end")
    sides=("home","away")
    periodmaps={}
    players, lineups, stats=[],{},{}
    for side,other in (("home","away"),("away","home")):
        t=b[side+"Team"]
        if t["teamTricode"]!=g[side+"_team"]: raise ValueError("Final box team mismatch")
        periodmaps[side]={v["period"]:v["score"] for v in t["periods"]}
        roster=t.get("players") or []
        starters=[p["name"] for p in roster if str(p.get("starter"))=="1"]
        lineups[side]=", ".join(starters) if len(starters)==5 else None
        team_points=0
        for p in roster:
            s=p.get("statistics") or {}
            if str(p.get("played"))=="0": continue
            played=seconds(s.get("minutes"))
            if played is None or any(s.get(k) is None for k in ("points","reboundsTotal","assists")):
                raise ValueError("Incomplete official player box")
            team_points+=s["points"]
            players.append(dict(team=t["teamTricode"],player=p["name"],points=s["points"],rebounds=s["reboundsTotal"],assists=s["assists"],minutes=round(played/60,3)))
        if not roster or team_points!=t["score"]: raise ValueError("Player points do not reconcile")
        s=t.get("statistics") or {}
        # Avoid mixing possession estimates with official efficiency data.
        stats[side]=dict(off_rating=None,def_rating=None,net_rating=None,pace=None,rebound_rate=None,
                         turnover_rate=None,three_pct=ratio(s.get("threePointersMade"),s.get("threePointersAttempted")),
                         paint_points=s.get("pointsInThePaint"),free_throw_rate=ratio(s.get("freeThrowsAttempted"),s.get("fieldGoalsAttempted")))
    n=b["period"]
    if n<4 or any(set(periodmaps[k])!=set(range(1,n+1)) for k in sides): raise ValueError("Incomplete periods")
    qs=[{s:periodmaps[s][i] for s in sides} for i in range(1,n+1)]
    final={s:b[s+"Team"]["score"] for s in sides}
    score_event=next((v for v in reversed(a) if str(v.get("scoreHome")).isdigit() and str(v.get("scoreAway")).isdigit()),{})
    if [str(final[s]) for s in sides]!=[str(score_event.get(k)) for k in ("scoreHome","scoreAway")]:
        raise ValueError("Final PBP / box conflict")
    result=dict(game_id=g["game_id"],synthetic=False,home_team=g["home_team"],away_team=g["away_team"],
                actual_tipoff_utc=start,final_at_utc=end,final_score=final,
                regulation_score={s:sum(x[s] for x in qs[:4]) for s in sides},overtime_periods=n-4,period_scores=qs,
                player_actuals=players,final_lineups=lineups,team_stats=stats,final_injuries=None,turning_points=None)
    result["source_references"]=[dict(source_id=key,url=e["source_url"],title=title,grade="official",
                    retrieved_at_utc=e["retrieved_at_utc"],published_at_utc=None,applies_to=g["game_id"],covers=covers)
                    for key,e,title,covers in (("box",box,"NBA Final box score",["final_score","regulation_score","overtime_periods","period_scores","team_stats","final_lineups","player_actuals"]),
                                             ("pbp",pbp,"NBA play by play",["actual_tipoff_utc","final_at_utc","final_score"]))]
    if clock:
        result["actual_tipoff_utc"]=instant(start).isoformat().replace("+00:00","Z")
        result["final_at_utc"]=instant(end).isoformat().replace("+00:00","Z")
        result["source_references"].append(dict(source_id="secondary_clock",url=clock["source_url"],
            title="ESPN wallclock matched to NBA jump and final events "+str(clock["ids"]),grade="corroborated",
            retrieved_at_utc=clock["retrieved_at_utc"],published_at_utc=None,applies_to=g["game_id"],covers=["actual_tipoff_utc","final_at_utc"]))
    result["missing_data"]={path:"来源未明确提供该项。投篮及罚球率按官方计数计算。" for path,v in leaves(result) if v is None}
    return result
