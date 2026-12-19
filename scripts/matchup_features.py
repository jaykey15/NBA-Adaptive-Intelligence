"""Matchup / style-clash descriptive features for a fixture.

Built from warehouse team profiles (derived four factors, shot-zone
profile, player minute logs). These describe *how* the two teams'
styles interact: three-point reliance vs opponent three-point
defense, rim frequency vs rim defense, turnover pressure, rebounding
clash, pace, and coach rotation concentration.

Backtest (2026-12-19, walk-forward, see docs/model-discipline.md):
adding the full set as a margin adjustment showed no robust gain
across seasons. Compromise adopted: only the three-point clash term
(the one feature that helped consistently, by a small amount, across
seasons) enters mu at small weight, capped at +/-0.5 points and
labelled uncalibrated. All other clash/rotation features remain
descriptive review context (observation only) and must NOT be added
to mu until re-validated on a larger frozen sample.
"""

def _num(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if v == v else None

def _zone(profile, side, names):
    zones = (((profile.get("shot_zone_profile") or {}).get("data") or {})
             .get(side) or {}).get("zones") or {}
    freq = pct_num = pct_den = 0.0
    found = False
    for name in names:
        z = zones.get(name) or {}
        f, fga, fgm = _num(z.get("frequency")), _num(z.get("fga")), _num(z.get("fgm"))
        if f is not None:
            freq += f; found = True
        if fga and fgm is not None:
            pct_num += fgm; pct_den += fga
    if not found:
        return None, None
    return freq, (pct_num / pct_den if pct_den else None)

def _rotation(profile):
    rows = profile.get("players_from_logs") or []
    mins = []
    for r in rows:
        season = r.get("season") or {}
        mpg, games = _num(season.get("min")), _num(season.get("games"))
        if mpg is not None and games:
            mins.append(mpg * games)
    if not mins:
        return {"rotation_players": None, "top5_minute_share": None,
                "minute_hhi": None}
    mins.sort(reverse=True)
    total = sum(mins)
    # Players averaging under ~5 mpg are garbage-time; count the rest.
    gp = max((_num((r.get("season") or {}).get("games")) or 0) for r in rows) or 1
    rotation = sum(1 for m in mins if m / gp >= 5)
    return {"rotation_players": rotation,
            "top5_minute_share": sum(mins[:5]) / total if total else None,
            "minute_hhi": sum((m / total) ** 2 for m in mins) if total else None}

def team_style(profile):
    ff = profile.get("derived_season_fourfactors") or {}
    adv = profile.get("derived_season_advanced") or {}
    fg3_freq, fg3_pct = _zone(profile, "offense",
                               ("corner_three_proxy", "noncorner_three"))
    opp_fg3_freq, opp_fg3_pct = _zone(profile, "defense",
                                       ("corner_three_proxy", "noncorner_three"))
    rim_freq, rim_pct = _zone(profile, "offense", ("two_0_to_lt4ft",))
    opp_rim_freq, opp_rim_pct = _zone(profile, "defense", ("two_0_to_lt4ft",))
    style = {
        "fg3_frequency": fg3_freq, "fg3_pct": fg3_pct,
        "opp_fg3_frequency": opp_fg3_freq, "opp_fg3_pct": opp_fg3_pct,
        "rim_frequency": rim_freq, "rim_pct": rim_pct,
        "opp_rim_frequency": opp_rim_freq, "opp_rim_pct": opp_rim_pct,
        "fta_rate": _num(ff.get("fta_rate")),
        "opp_fta_rate": _num(ff.get("opp_fta_rate")),
        "tov_pct": _num(ff.get("tm_tov_pct")),
        "forced_tov_pct": _num(ff.get("opp_tov_pct")),
        "oreb_pct": _num(ff.get("oreb_pct")),
        "dreb_pct": _num(adv.get("dreb_pct")),
        "opp_oreb_pct": _num(ff.get("opp_oreb_pct")),
        "pace": _num(adv.get("pace")),
        "efg_pct": _num(ff.get("efg_pct")),
        "opp_efg_pct": _num(ff.get("opp_efg_pct")),
    }
    style.update(_rotation(profile))
    return style

# Three-point clash -> mu: small weight, hard cap. fg3_clash is in
# units of (3P frequency x opponent 3P% deviation from 0.36) x100,
# home perspective; typical |value| ~1-2, extremes ~3. Coefficient
# 0.20 points per unit is a shrunk, uncalibrated prior (the full
# matchup set showed no robust cross-season gain; only this term
# helped consistently and slightly), capped so it can never move mu
# by more than half a point.
FG3_CLASH_COEF = 0.20
FG3_CLASH_CAP = 0.5

def fg3_clash_adjustment(features):
    """Mu adjustment (points, home perspective) from fg3_clash.

    None when fg3_clash is unavailable (missing is not zero)."""
    v = (features or {}).get("fg3_clash")
    if v is None:
        return None
    return max(-FG3_CLASH_CAP, min(FG3_CLASH_CAP, FG3_CLASH_COEF * v))

def _diff(a, b):
    return a - b if a is not None and b is not None else None

def matchup_features(home_profile, away_profile):
    """Home-perspective style-clash features; None where unavailable."""
    h, a = team_style(home_profile), team_style(away_profile)
    def clash(h_freq, a_def_pct, a_freq, h_def_pct, center):
        if None in (h_freq, a_def_pct, a_freq, h_def_pct):
            return None
        return (h_freq * (center - a_def_pct)
                - a_freq * (center - h_def_pct)) * 100
    features = {
        "fg3_clash": clash(h["fg3_frequency"], a["opp_fg3_pct"],
                           a["fg3_frequency"], h["opp_fg3_pct"], 0.36),
        "rim_clash": clash(h["rim_frequency"], a["opp_rim_pct"],
                           a["rim_frequency"], h["opp_rim_pct"], 0.65),
        "fg3_frequency_diff": _diff(h["fg3_frequency"], a["fg3_frequency"]),
        "rim_frequency_diff": _diff(h["rim_frequency"], a["rim_frequency"]),
        "fta_clash": _diff(_diff(h["fta_rate"], a["opp_fta_rate"]),
                           _diff(a["fta_rate"], h["opp_fta_rate"])),
        "tov_clash": _diff(_diff(a["tov_pct"], h["forced_tov_pct"]),
                           _diff(h["tov_pct"], a["forced_tov_pct"])),
        "forced_tov_diff": _diff(h["forced_tov_pct"], a["forced_tov_pct"]),
        "rebound_clash": _diff(
            _diff(h["oreb_pct"], _diff(1.0, a["dreb_pct"]) if a["dreb_pct"] is not None else None),
            _diff(a["oreb_pct"], _diff(1.0, h["dreb_pct"]) if h["dreb_pct"] is not None else None)),
        "oreb_diff": _diff(h["oreb_pct"], a["oreb_pct"]),
        "pace_diff": _diff(h["pace"], a["pace"]),
        "rotation_players_diff": _diff(h["rotation_players"], a["rotation_players"]),
        "top5_minute_share_diff": _diff(h["top5_minute_share"], a["top5_minute_share"]),
        "minute_hhi_diff": _diff(h["minute_hhi"], a["minute_hhi"]),
    }
    return {
        "home_style": h, "away_style": a, "features": features,
        "mu_adjustment_fg3_clash": fg3_clash_adjustment(features),
        "note": ("Only mu_adjustment_fg3_clash (0.20 x fg3_clash, capped "
                 "+/-0.5 points, uncalibrated) enters mu. All other "
                 "style-clash/rotation features are descriptive divergence-"
                 "review context under observation; walk-forward backtest "
                 "2026-12-19 found no robust cross-season margin gain for "
                 "the full set, so do not add them to mu. Missing fields "
                 "are unavailable, not zero."),
    }
