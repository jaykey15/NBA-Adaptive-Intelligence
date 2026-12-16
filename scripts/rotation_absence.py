"""Conditional rotation scenarios, independent of official probabilities and injury status."""
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
from math import sqrt
from statistics import fmean

from evaluation import paired_delta
from player_rotation_v190 import PriorRotation, allocate, rotation_error
from records import read, require, utc

KEY = "rotation_absence_v1"
METHODS = ("proportional", "headroom")


def redistribute(base, out):
    """Allocate only the vacated minutes. Never reduce another player's baseline."""
    remaining = {p:m for p,m in sorted(base.items()) if p != out and m > 0}
    require(out in base and len(remaining)>=5, "Insufficient replacement pool")
    methods = {"proportional":allocate(remaining)}
    # sqrt gives more weight to reserves than proportional, with limited headroom near 48.
    weights = {p:sqrt(m)*(48-m) for p,m in remaining.items()}
    den = sum(weights.values())
    proposed = {p:m+base[out]*weights[p]/den for p,m in remaining.items()}
    if max(proposed.values()) > 48:
        # Water-fill any overflow while respecting capacity.
        excess = sum(max(0,m-48) for m in proposed.values())
        spare = sum(max(0,48-m) for m in proposed.values())
        proposed = {p:min(48,m)+max(0,48-m)*excess/spare for p,m in proposed.items()}
    methods["headroom"] = proposed
    for distribution in methods.values():
        require(abs(sum(distribution.values())-240)<1e-7 and
                all(remaining[p]-1e-7<=m<=48+1e-7 for p,m in distribution.items()),"Invalid allocation")
    return methods


def scenarios(prior, team, day):
    base = prior.predict(team,day,"season")
    if not base or len(base)<6:
        return None
    leaders = sorted(base,key=lambda p:(-base[p],p))[:3]
    return {"base":base,"if_out":{p:redistribute(base,p) for p in leaders}}


def evaluate(d, actual):
    # Score exactly one missing leader. Other players remain unknown at prediction time.
    absent = [p for p in d["if_out"] if actual.get(p,0)==0]
    if len(absent)!=1:
        return None
    candidates = d["if_out"][absent[0]]
    return {k:rotation_error(candidates[k],actual)["absolute_minute_error"]/2 for k in METHODS}


def summary(losses):
    return {"team_games":len(losses),
            "mean_minutes_reassigned":{k:fmean(v[k] for _,v in losses) if losses else None for k in METHODS},
            "headroom_minus_proportional":paired_delta([(day,v["headroom"]-v["proportional"]) for day,v in losses])}


def minutes(rows, game):
    result = {}
    duration = game["minutes"]
    require(sum(float(r["pts"]) for r in rows)==game["stats"]["pts"],"Unreconciled player points")
    for r in rows:
        pid = str(r["player_id"])
        m = float(r["min"])
        require(pid not in result and pid not in ("","None") and 0<=m<=duration+.1
                and str(r["game_date"])[:10]==game["day"],"Invalid player line")
        result[pid] = m
    total = sum(result.values())
    require(abs(total-duration*5)<=1,"Unreconciled player minutes")
    return {p:240*m/total for p,m in result.items() if m>0}


def frozen(root, ledger, gid, games):
    paths = list((root/"warehouse/quant_forecasts"/gid).glob("*.json"))
    if len(paths)!=1 or gid not in ledger.rows["result"]:
        return {}
    path = paths[0]
    receipt = root/"warehouse/quant_receipts"/gid/path.name
    if not receipt.exists():
        return {}
    q,r = read(path),read(receipt)
    if KEY not in q:
        return {}
    result,_ = ledger.rows["result"][gid]
    tip = utc(result["actual_tipoff_utc"])
    scores = {g["team"]:g["stats"]["pts"] for g in games}
    require(q[KEY]["packet_sha256"]==q["packet"]["sha256"] and q["game_id"]==gid and r["source_path"]==path.relative_to(root).as_posix()
            and sha256(path.read_bytes()).hexdigest()==path.stem==r["forecast_sha256"]
            and utc(q["data_cutoff_utc"])<=utc(q["created_at_utc"])<=utc(r["remote_readback_at_utc"])<tip
            and all(q[s+"_team"]==result[s+"_team"] and scores[q[s+"_team"]]==result["final_score"][s]
                    for s in ("home","away")),"Ineligible rotation freeze")
    return q[KEY]["teams"]


def derive(root,ledger,pairs,logs,cutoff):
    from warehouse import team
    by_game = defaultdict(list)
    by_player = defaultdict(list)
    for r in logs:
        by_player[str(r["game_id"]),team(r["team_abbreviation"])].append(r)
    for g in pairs:
        require(date.fromisoformat(g["day"])<date.fromisoformat(cutoff),"Future rotation input")
        by_game[g["game_id"]].append(g)
    prior = PriorRotation()
    days = defaultdict(list)
    counts = Counter()
    for gid,games in sorted(by_game.items()):
        try:
            require(len(games)==2 and games[0]["day"]==games[1]["day"] and
                    games[0]["team"]!=games[1]["team"],"Bad pairing")
            actual = {g["team"]:minutes(by_player[gid,g["team"]],g) for g in games}
            require(not set.intersection(*(set(v) for v in actual.values())),"Conflicting player teams")
        except (ValueError,KeyError,TypeError):
            counts["excluded_games"]+=1
            continue
        try:
            archived = frozen(root,ledger,gid,games)
        except (ValueError,OSError,KeyError,TypeError):
            counts["ineligible_archives"]+=1
            archived = {}
        days[games[0]["day"]].append((actual,archived))
    replay,prospective = [],[]
    for day,slate in sorted(days.items()):
        updates = []
        for actual,archived in slate:
            for t,obs in actual.items():
                updates.append(("season",t,obs))
                counts["valid_team_games"]+=1
                for tag,entry,store in (("replay",scenarios(prior,t,day),replay),
                                        ("prospective",archived.get(t),prospective)):
                    if not entry:
                        continue
                    counts[tag+"_eligible"]+=1
                    loss = evaluate(entry,obs)
                    if loss is not None:
                        store.append((day,loss))
        prior.update_day(day,updates)
    require(days,"No complete player records")
    return {"status":"research_only","last_day":max(days),"cutoff_exclusive":cutoff,
            "counts":dict(counts),"replay":summary(replay),"prospective":summary(prospective),
            "teams":{t:scenarios(prior,t,cutoff) for t in sorted({k[1] for k in prior.team_games})},
            "scope":"Exactly one top-three rotation player logged zero minutes. Cause unknown. Retrospective and verified freezes scored separately."}


def preview(root,ref,g,at,cfg,cache):
    from opponent_strength import verified_snapshot
    obj,sha,status = verified_snapshot(root,ref,g,at,cfg,cache,KEY)
    if not obj:
        return None,status
    teams = {g[k]:obj["teams"].get(g[k]) for k in ("home_team","away_team")}
    if not all(teams.values()):
        return None,"insufficient_rotation"
    return {"packet_sha256":ref["sha256"],"snapshot_sha256":sha,"teams":teams,
            "scope":"Conditional scenarios only. Verify availability separately."},"conditional_only"
