"""Pure checks for normalized approved game files, before any admission.
Does not infer actual start/final time or replace official ledger results.
"""
from records import require,utc
from collections import defaultdict
import math
def unique_fixture(provider_game,fixtures,tolerance_seconds=300):
    """Never match by score/name alone; score is a separate reconciliation."""
    hits=[]
    for f in fixtures:
        if (provider_game["home_team"],provider_game["away_team"],provider_game["season"],provider_game["league"])!=(f["home_team"],f["away_team"],f["season"],f["league"]):continue
        if abs((utc(provider_game["scheduled_tipoff_utc"])-utc(f["scheduled_tipoff_utc"])).total_seconds())<=tolerance_seconds:hits.append(f)
    require(len(hits)==1,"No unique cross-provider fixture")
    return hits[0]["game_id"]
def count(x):
    require(isinstance(x,int) and not isinstance(x,bool) and x>=0,"Invalid count")
    return x
def check_game(g,minute_tolerance_seconds=10):
    """Input is normalized with source-specific mapping checked by an analyst; IDs stay namespaced."""
    teams=(g["home_team"],g["away_team"]);require(teams[0]!=teams[1],"Duplicate teams")
    points={t:count(g["score"][t]) for t in teams}
    require(points[teams[0]]!=points[teams[1]],"Completed game tie")
    ot=count(g["overtime_periods"]);length=2880+300*ot
    periods=g.get("period_scores")
    if periods is not None:
        require(len(periods)==4+ot,"Wrong number of periods")
        for t in teams:require(sum(count(p[t]) for p in periods)==points[t],"Quarter sum mismatch")
    players=g.get("players");mins=defaultdict(float);pts=defaultdict(int);ids=set()
    if players is not None:
        for p in players:
            t=p["team"];pid=p["player_id"]
            require(t in teams and isinstance(pid,str) and pid and (t,pid) not in ids,"Unknown or duplicate player")
            ids.add((t,pid))
            played=p["played"]
            require(isinstance(played,bool),"Played flag must be explicit")
            if not played:
                require(p.get("seconds") in (0,None) and p.get("points") in (0,None),"DNP row inconsistent")
                continue
            sec=p["seconds"];require(isinstance(sec,(int,float)) and not isinstance(sec,bool) and math.isfinite(sec) and 0<=sec<=length,"Invalid playing time")
            mins[t]+=sec;pts[t]+=count(p["points"])
        for t in teams:
            require(abs(mins[t]-5*length)<=minute_tolerance_seconds,"Player time total mismatch")
            require(pts[t]==points[t],"Player points do not reconcile")
    stints=g.get("stints")
    if stints is not None:
        require(players is not None,"Rotation reconciliation needs boxscore")
        totals=defaultdict(float);group=defaultdict(list);changes={t:defaultdict(int) for t in teams}
        for s in stints:
            t,pid=s["team"],s["player_id"];a,b=s["in_seconds"],s["out_seconds"]
            require((t,pid) in ids and s["matches_box_score"] is True,"Unverified rotation row")
            require(all(isinstance(x,(float,int)) and not isinstance(x,bool) and math.isfinite(x) for x in (a,b)) and 0<=a<=b<=length,"Invalid stint times")
            group[(t,pid)].append((a,b));totals[(t,pid)]+=b-a
            if a<b:changes[t][a]+=1;changes[t][b]-=1
        for key,seq in group.items():
            seq.sort();require(all(x[1]<=y[0] for x,y in zip(seq,seq[1:])),"Player stint overlap")
        for p in players:
            require(abs(totals[(p["team"],p["player_id"])]-(p.get("seconds") or 0))<=minute_tolerance_seconds,"Stint vs player minutes mismatch")
        for t in teams:
            active=0;last=0
            for at,delta in sorted(changes[t].items()):
                if at>last:require(active==5,"Rotation does not cover five players")
                active+=delta;last=at
            require(last==length and active==0,"Incomplete rotation coverage")
    return {"status":"normalized_consistency_passed","period_scores":periods is not None,"player_box":players is not None,"rotations":stints is not None,"note":"Arithmetic consistency only. Source authority, actual game timestamps and formal result admission are separate."}
