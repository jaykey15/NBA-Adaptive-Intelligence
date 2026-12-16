"""Full-game research comparator. Persist coefficients and aggregate diagnostics only."""
from collections import Counter, defaultdict
from datetime import date
from math import isfinite
from statistics import NormalDist, fmean
from zoneinfo import ZoneInfo

from records import require, utc

NAME = "opponent_ridge_v1"
PENALTY = 10
MIN_GAMES = 5
SD = 13


def fit(games):
    from quantitative import fit_ridge
    teams = sorted({t for h, a, _, _ in games for t in (h, a)})
    counts = Counter(t for h, a, _, _ in games for t in (h, a))
    # Margin uses opposite signs. Both teams contribute additively to total.
    margin = fit_ridge([{"x":[int(t == h)-int(t == a) for t in teams], "y":x-y}
                        for h,a,x,y in games], "y", PENALTY)
    total = fit_ridge([{"x":[int(t in (h,a)) for t in teams], "y":x+y}
                       for h,a,x,y in games], "y", PENALTY)
    return {"n":len(games), "counts":dict(counts), "home_edge":margin[0],
            "league_total":total[0], "strength":dict(zip(teams,margin[1:])),
            "total_effect":dict(zip(teams,total[1:]))}


def predict(model, h, a, neutral=False):
    if min(model["counts"].get(h,0), model["counts"].get(a,0)) < MIN_GAMES:
        return None
    edge = 0 if neutral else model["home_edge"]
    margin = edge + model["strength"][h] - model["strength"][a]
    total = model["league_total"] + model["total_effect"][h] + model["total_effect"][a]
    require(isfinite(margin) and isfinite(total) and total > abs(margin), "Invalid projection")
    return {"margin":margin, "total":total, "home_probability":NormalDist(0,SD).cdf(margin),
            "home_score":(total+margin)/2, "away_score":(total-margin)/2,
            "home_court_points":edge, "train_games":model["n"]}


def derive(pairs, cutoff):
    by_day = defaultdict(list)
    seen = set()
    require(len(pairs)%2 == 0, "Incomplete team pairs")
    for i in range(0,len(pairs),2):
        x,y = pairs[i:i+2]
        require(x["game_id"] == y["game_id"] and x["game_id"] not in seen and
                x["day"] == y["day"] and date.fromisoformat(x["day"]) < date.fromisoformat(cutoff)
                and x["team"] != y["team"] and x["opponent"] == y["team"] and y["opponent"] == x["team"],
                "Invalid game identity or date")
        seen.add(x["game_id"])
        if {x["home"],y["home"]} != {True,False}:
            continue
        h,a = (x,y) if x["home"] else (y,x)
        by_day[h["day"]].append((h["team"],a["team"],h["stats"]["pts"],a["stats"]["pts"]))

    games, losses = [], []
    for day, slate in sorted(by_day.items()):
        if games:
            model = fit(games)
            # Identical team samples for the unadjusted points-for/against control.
            scores = defaultdict(list)
            for h,a,x,y in games:
                scores[h].append((x,y))
                scores[a].append((y,x))
            means = {}
            for team,rows in scores.items():
                scored,allowed = zip(*rows)
                means[team] = (fmean(scored),fmean(allowed))
            for h,a,x,y in slate:
                p = predict(model,h,a)
                if not p:
                    continue
                raw_h = (means[h][0]+means[a][1])/2
                raw_a = (means[a][0]+means[h][1])/2
                def errors(m,t):
                    return ((NormalDist(0,SD).cdf(m)-(x>y))**2,abs(m-x+y),abs(t-x-y))
                losses.append((errors(p["margin"],p["total"]),errors(raw_h-raw_a,raw_h+raw_a),
                               errors(raw_h-raw_a+model["home_edge"],raw_h+raw_a)))
        games.extend(sorted(slate))
    if not games:
        return {"status":"no_resolved_games"}
    metrics = {}
    for i,k in enumerate(("brier","margin_mae","total_mae")):
        metrics[k] = {name:fmean(pair[j][i] for pair in losses) if losses else None
                      for j,name in enumerate(("ridge","raw","raw_plus_fitted_home_edge"))}
    return {"status":"research_only","name":NAME,"cutoff_exclusive":cutoff,"last_day":max(by_day),
            "penalty":PENALTY,"margin_sd":SD,"min_team_games":MIN_GAMES,"fit":fit(games),
            "unresolved_venue":len(seen)-len(games),
            "replay":{"n":len(losses),"metrics":metrics,
                      "scope":"Retrospective daily expanding window from current logs. Revision times unknown. No independent validation."}}


def verified_snapshot(root, ref, fixture, at, cfg, cache, key):
    from quantitative import admitted_packet, load_snapshot
    from research_brief import full_packet_status
    packet,status = admitted_packet(root,ref,fixture,at,cfg)
    if packet is None:
        return None,None,status
    status = full_packet_status(packet,at,cfg["efficiency"]["max_source_age_hours"])
    if status != "within_age_limit":
        return None,None,status
    sha = packet.get("warehouse_snapshot_sha256")
    snap = load_snapshot(root,sha,cache)
    if not snap or key not in snap:
        return None,None,"awaiting_snapshot"
    obj = snap[key]
    if obj["status"] != "research_only":
        return None,None,obj["status"]
    day = utc(at).astimezone(ZoneInfo("America/New_York")).date().isoformat()
    require(snap["sources"] == packet["sources"]
            and obj["cutoff_exclusive"] == snap["date_only_log_cutoff_exclusive"] == packet["date_only_log_cutoff_exclusive"]
            and obj["last_day"] < obj["cutoff_exclusive"] <= day
            and utc(snap["created_at_utc"]) <= utc(packet["generated_at_utc"]) <= utc(at) < utc(fixture["scheduled_tipoff_utc"]),
            "Snapshot timing, version or provenance mismatch")
    return obj,sha,"ok"


def preview(root, ref, fixture, at, cfg, cache):
    obj,sha,status = verified_snapshot(root,ref,fixture,at,cfg,cache,NAME)
    if obj is None:
        return None,status
    require(obj["name"] == NAME and obj["penalty"] == PENALTY and obj["margin_sd"] == SD
            and obj["min_team_games"] == MIN_GAMES,"Snapshot version mismatch")
    p = predict(obj["fit"],fixture["home_team"],fixture["away_team"],bool(fixture.get("neutral_site")))
    if not p:
        return None,"insufficient_history"
    return dict(p,packet_sha256=ref["sha256"],snapshot_sha256=sha,
                assumptions="Final scores including OT. Normal SD 13, uncalibrated. Research only."),"available_unvalidated"
