"""Paired full-game research forecasts. No roster or injury imputations."""
from collections import defaultdict
from datetime import date
from statistics import NormalDist, fmean

from evaluation import paired_delta
from records import require

KEY = "form_experiment_v1"
MODELS = ("season_points_v1", "recent_points_v1", "recent_three_reset_v1")
WINDOW = 5
WEIGHT = .25
SD = 13


def profile(rows):
    if len(rows) < 2*WINDOW:
        return None
    out = {"n":len(rows)}
    for side in ("stats","opponent_stats"):
        full = [r[side] for r in rows]
        last = full[-WINDOW:]
        attempts = sum(x["fg3a"] for x in full)
        if not attempts:
            return None
        rate = sum(x["fg3m"] for x in full)/attempts
        season = fmean(x["pts"] for x in full)
        recent = fmean(x["pts"] for x in last)
        excess = 3*fmean(x["fg3m"]-rate*x["fg3a"] for x in last)
        mixed = season + WEIGHT*(recent-season)
        out[side] = dict(zip(MODELS,(season,mixed,mixed-WEIGHT*excess)))
        out[side]["recent_excess_three_points_pg"] = excess
    return out


def forecast(home,away):
    result = {}
    for name in MODELS:
        h = (home["stats"][name]+away["opponent_stats"][name])/2
        a = (away["stats"][name]+home["opponent_stats"][name])/2
        require(0 < h < 300 and 0 < a < 300,"Invalid form estimate")
        result[name] = dict(home_score=h,away_score=a,margin=h-a,total=h+a,
                            home_probability=NormalDist(0,SD).cdf(h-a))
    return result


def derive(pairs,cutoff):
    days = defaultdict(list)
    seen = set()
    require(len(pairs)%2 == 0,"Unpaired form inputs")
    for i in range(0,len(pairs),2):
        x,y = pairs[i:i+2]
        require(x["game_id"] == y["game_id"] and x["game_id"] not in seen
                and x["day"] == y["day"] and date.fromisoformat(x["day"]) < date.fromisoformat(cutoff)
                and x["team"] != y["team"] and x["opponent"] == y["team"] and y["opponent"] == x["team"],
                "Invalid form fixture or cutoff")
        seen.add(x["game_id"])
        for a,b in ((x,y),(y,x)):
            s = a["stats"]
            require(s == b["opponent_stats"] and 0 <= s["fg3m"] <= s["fg3a"] and
                    3*s["fg3m"] <= s["pts"],"Invalid shooting inputs")
        days[x["day"]].append((x,y))

    history = defaultdict(list)
    scored = []
    skipped = 0
    for day,slate in sorted(days.items()):
        for x,y in slate:
            if {x["home"],y["home"]} != {True,False}:
                skipped += 1
                continue
            h,a = (x,y) if x["home"] else (y,x)
            hp,ap = profile(history[h["team"]]),profile(history[a["team"]])
            if hp is None or ap is None:
                continue
            u,v = h["stats"]["pts"],a["stats"]["pts"]
            scored.append((day,{k:((p["home_probability"]-(u>v))**2,
                                    abs(p["margin"]-u+v),abs(p["total"]-u-v))
                                for k,p in forecast(hp,ap).items()}))
        # Neutral games still inform the venue-independent points averages.
        for pair in sorted(slate,key=lambda z:z[0]["game_id"]):
            for r in pair:
                history[r["team"]].append(r)
    metrics = {}
    for i,label in enumerate(("brier","margin_mae","total_mae")):
        metrics[label] = {m:fmean(row[m][i] for _,row in scored) if scored else None for m in MODELS}
        for title,left,right in (("recent_minus_season",1,0),("reset_minus_recent",2,1),("reset_minus_season",2,0)):
            metrics[label][title] = paired_delta([(d,row[MODELS[left]][i]-row[MODELS[right]][i]) for d,row in scored])
    return {"status":"research_only","cutoff_exclusive":cutoff,"last_day":max(days),
            "window":WINDOW,"weight":WEIGHT,"margin_sd":SD,
            "profiles":{k:profile(v) for k,v in history.items()},
            "replay":{"n":len(scored),"unresolved_venue":skipped,"metrics":metrics,
                      "scope":"Retrospective daily replay. Date bootstrap is descriptive. No historical availability claim."}}


def preview(root, ref, fixture, at, cfg, cache):
    from opponent_strength import verified_snapshot
    obj,sha,status = verified_snapshot(root,ref,fixture,at,cfg,cache,KEY)
    if obj is None:
        return {},status
    require((obj["window"],obj["weight"],obj["margin_sd"]) == (WINDOW,WEIGHT,SD),"Form parameters changed")
    home,away = (obj["profiles"].get(fixture[k]) for k in ("home_team","away_team"))
    if not home or not away:
        return {},"insufficient_history"
    models = forecast(home,away)
    for p in models.values():
        p.update(packet_sha256=ref["sha256"],snapshot_sha256=sha,home_games=home["n"],away_games=away["n"],
                 assumptions="Final scores incl OT. Fixed normal SD 13. Uncalibrated research only.")
    return models,"available_unvalidated"
