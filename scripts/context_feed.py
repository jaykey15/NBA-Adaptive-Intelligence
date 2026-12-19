"""Pregame context supplements: player weights, lineups, rest, market odds.

The warehouse packet already carries team efficiency, the ESPN injury
snapshot (injury_feed) and a date-proxy rest split. This module adds the
context that was previously estimated by hand:

- Player importance weights from ESPN season per-athlete statistics
  (minutes and scoring), so an absence costs points by data, not by
  ad-hoc tiers. The impact formula is a documented heuristic, not a
  fitted model: impact = min(6, max(0, mpg-12)/24*2 + ppg/10).
- Expected/confirmed starters and play probability from the public
  RotoWire lineups page. The pct-play bands (0/25/50/75/100) double as
  the Questionable/Probable proxy ESPN lacks: 50 ~ questionable,
  75 ~ probable. It is a proxy, not the official report.
- Schedule rest from ESPN scoreboard tipoff times (actual hours, not
  calendar-date proxy): rest hours, back-to-back, games in last 4/7 days.
- Market benchmark odds from ESPN summary pickcenter (DraftKings):
  spread, total and de-vigged moneyline implied probability. Stored as
  a paper-research benchmark only; no trading integration.

Every source is fetched independently and non-blocking: a failure is
recorded in the returned ``missing`` map and never blocks the packet.
Derived fields only; no raw source rows are persisted.
"""
import hashlib, json, re, unicodedata, urllib.request
from datetime import datetime, timedelta, timezone

UA = {"User-Agent": "NBA-Research-Warehouse/1.3"}
STATS_URL = ("https://site.api.espn.com/apis/common/v3/sports/basketball/nba/"
             "statistics/byathlete?region=us&lang=en&contentorigin=espn&page=1&limit=400")
SCOREBOARD_URL = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard"
SUMMARY_URL = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/summary?event="
LINEUPS_URL = "https://www.rotowire.com/basketball/nba-lineups.php"

# ESPN/RotoWire abbreviations -> warehouse abbreviations.
ABBREV = {"GS": "GSW", "NO": "NOP", "NY": "NYK", "SA": "SAS", "WSH": "WAS",
          "PHO": "PHX", "BRK": "BKN", "UTAH": "UTA"}


def normalize_name(name):
    """Accent/punctuation-insensitive player key (Doncic vs Doncic-with-caron)."""
    text = unicodedata.normalize("NFKD", str(name or ""))
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = re.sub(r"[^a-z0-9 ]", " ", text.lower())
    parts = [p for p in text.split() if p not in ("jr", "sr", "ii", "iii", "iv")]
    return " ".join(parts)


def team_abbrev(x):
    x = str(x or "").strip().upper()
    return ABBREV.get(x, x)


def _get(url, timeout=20, limit=8 * 1024 * 1024):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as response:
        raw = response.read(limit + 1)
    if len(raw) > limit:
        raise ValueError("Payload exceeds bounded size: " + url)
    return raw


def _get_json(url, timeout=20):
    return json.loads(_get(url, timeout).decode("utf-8"))


def impact_points(mpg, ppg):
    """Heuristic absence cost in points; documented, not fitted."""
    try:
        mpg, ppg = float(mpg), float(ppg)
    except (TypeError, ValueError):
        return None
    return round(min(6.0, max(0.0, mpg - 12.0) / 24.0 * 2.0 + ppg / 10.0), 2)


def parse_player_weights(payload):
    """name -> {mpg, ppg, games, impact_points} from ESPN byathlete stats."""
    names = {}
    for cat in payload.get("categories", []):
        names[cat.get("name")] = cat.get("names", [])
    out = {}
    for entry in payload.get("athletes", []):
        name = ((entry.get("athlete") or {}).get("displayName") or "").strip()
        if not name:
            continue
        vals = {}
        for cat in entry.get("categories", []):
            for key, value in zip(names.get(cat.get("name"), []), cat.get("values", [])):
                vals[key] = value
        mpg, ppg = vals.get("avgMinutes"), vals.get("avgPoints")
        impact = impact_points(mpg, ppg)
        if impact is None:
            continue
        out[normalize_name(name)] = {"player_name": name, "mpg": round(float(mpg), 1),
                             "ppg": round(float(ppg), 1),
                             "games_played": vals.get("gamesPlayed"),
                             "impact_points": impact}
    return out


def fetch_player_weights(timeout=25):
    payload = _get_json(STATS_URL, timeout)
    weights = parse_player_weights(payload)
    if len(weights) < 100:
        raise ValueError("Player weights payload too small: %d" % len(weights))
    return weights


# Explicit status factors (audit P1): Available must cost 0, unknown
# statuses are NOT silently charged at 0.5 -- they are listed separately.
STATUS_FACTOR = {"out": 1.0, "doubtful": 0.85, "questionable": 0.5,
                 "day-to-day": 0.5, "day to day": 0.5, "probable": 0.15,
                 "available": 0.0, "active": 0.0}
TEAM_IMPACT_CAP = 8.0


def status_factor(status):
    return STATUS_FACTOR.get(str(status or "").strip().lower())


def injury_impact(injury_rows, weights):
    """Per-team expected absence cost using data weights, capped.

    Season NetRtg already reflects long-term absences, so this is an
    incremental estimate for the executor to apply with judgement, not
    an automatic point adjustment. Unknown players are listed, not
    silently treated as zero-impact stars.
    """
    teams = {}
    seen = {}
    for row in injury_rows or []:
        abbrev = team_abbrev(row.get("team"))
        name = str(row.get("report_player_name") or "").strip()
        status = str(row.get("current_status") or "").strip()
        if not abbrev or not name:
            continue
        weight = (weights or {}).get(normalize_name(name))
        factor = status_factor(status)
        entry = {"player_name": name, "status": status, "status_factor": factor,
                 "impact_points": weight["impact_points"] if weight else None,
                 "mpg": weight["mpg"] if weight else None,
                 "ppg": weight["ppg"] if weight else None,
                 "expected_cost": round(weight["impact_points"] * factor, 2)
                 if weight and factor is not None else None}
        # Dedupe repeated rows for the same player: keep the highest
        # status factor so duplicates never double-count toward the cap.
        key = (abbrev, normalize_name(name))
        prev = seen.get(key)
        if prev is not None and (prev["status_factor"] or -1) >= (factor if factor is not None else -1):
            continue
        if prev is not None:
            teams[abbrev].remove(prev)
        seen[key] = entry
        teams.setdefault(abbrev, []).append(entry)
    out = {}
    for abbrev, entries in teams.items():
        entries.sort(key=lambda e: -(e["expected_cost"] or 0))
        total = min(TEAM_IMPACT_CAP, sum(e["expected_cost"] or 0 for e in entries))
        out[abbrev] = {"expected_absence_cost_points": round(total, 2),
                       "cap_points": TEAM_IMPACT_CAP,
                       "unweighted_players": [e["player_name"] for e in entries
                                              if e["impact_points"] is None],
                       "unknown_status_players": [e["player_name"] for e in entries
                                                  if e["status_factor"] is None],
                       "players": entries,
                       "method": "ESPN mpg/ppg heuristic impact x status factor "
                                 "(Out 1.0, Day-To-Day 0.5), team cap 8; incremental "
                                 "to season NetRtg, not automatic adjustment"}
    return out


_LINEUP_TEAM = re.compile(r'lineup__abbr">([A-Z]{2,4})<')
_LINEUP_LIST = re.compile(r'<ul class="lineup__list is-(visit|home)">(.*?)</ul>', re.S)
_LINEUP_STATUS = re.compile(r'lineup__status is-(\w+)"[^>]*>.*?(Confirmed|Expected) Lineup', re.S)
_LINEUP_PLAYER = re.compile(
    r'lineup__player is-pct-play-(\d+)"[^>]*>\s*<div class="lineup__pos"[^>]*>([^<]+)</div>\s*'
    r'<a title="([^"]+)"', re.S)


def parse_lineups(html):
    """RotoWire lineups page -> {abbrev: {status, starters:[...]}}.

    pct_play is RotoWire's play-probability band; 50/75 are the
    questionable/probable proxy. Only the first five listed players per
    team are the expected starters.
    """
    teams = _LINEUP_TEAM.findall(html)
    lists = _LINEUP_LIST.findall(html)
    # Positional pairing is only safe when counts match and sides
    # strictly alternate visit/home; otherwise every lineup after the
    # mismatch would silently shift to the wrong team. Fail loudly
    # (fetch_lineups records missing) instead of emitting wrong starters.
    if len(teams) != len(lists) or not teams:
        raise ValueError("Lineup team/list count mismatch: %d vs %d"
                         % (len(teams), len(lists)))
    if [side for side, _ in lists] != ["visit", "home"] * (len(lists) // 2) + (["visit"] if len(lists) % 2 else []):
        raise ValueError("Lineup visit/home alternation broken")
    if len({team_abbrev(t) for t in teams}) != len(teams):
        raise ValueError("Duplicate lineup team abbreviation")
    out = {}
    for abbrev, (side, block) in zip(teams, lists):
        status_match = _LINEUP_STATUS.search(block)
        # pct-play-0 rows are ruled-out players listed below the starters.
        starters = [{"position": pos.strip(), "player_name": name.strip(),
                     "pct_play": int(pct)} for pct, pos, name in _LINEUP_PLAYER.findall(block)
                    if int(pct) > 0][:5]
        if not starters:
            continue
        out[team_abbrev(abbrev)] = {
            "lineup_status": (status_match.group(2).lower() if status_match else "unknown"),
            "starters": starters,
            "questionable_proxy": [s["player_name"] for s in starters if s["pct_play"] == 50],
            "probable_proxy": [s["player_name"] for s in starters if s["pct_play"] == 75],
            "source": "rotowire_lineups_public_page",
            "note": "pct_play bands are a proxy, not the official injury report"}
    return out


def fetch_lineups(timeout=20):
    html = _get(LINEUPS_URL, timeout).decode("utf-8", "ignore")
    lineups = parse_lineups(html)
    if len(lineups) < 4:
        raise ValueError("Lineups payload too small: %d teams" % len(lineups))
    return lineups


def _scoreboard_events(day):
    payload = _get_json(SCOREBOARD_URL + "?dates=" + day.strftime("%Y%m%d") + "&limit=100")
    events = []
    for ev in payload.get("events", []):
        comp = (ev.get("competitions") or [{}])[0]
        sides = {}
        for c in comp.get("competitors", []):
            abbrev = team_abbrev((c.get("team") or {}).get("abbreviation"))
            if abbrev:
                sides[c.get("homeAway")] = abbrev
        if sides.get("home") and sides.get("away") and ev.get("date"):
            events.append({"event_id": str(ev.get("id") or ""), "tipoff_utc": ev["date"],
                           "home_team": sides["home"], "away_team": sides["away"],
                           "state": ((ev.get("status") or {}).get("type") or {}).get("state", "")})
    return events


def schedule_context(events, tipoff_utc):
    """Rest features per team from actual tipoff times before a fixture."""
    try:
        tip = datetime.fromisoformat(str(tipoff_utc).replace("Z", "+00:00"))
    except (TypeError, ValueError, AttributeError):
        return {}
    events = [e for e in (events or []) if isinstance(e, dict)
              and e.get("home_team") and e.get("away_team") and e.get("tipoff_utc")]
    out = {}
    for abbrev in {e["home_team"] for e in events} | {e["away_team"] for e in events}:
        prior = []
        for e in events:
            if abbrev not in (e["home_team"], e["away_team"]):
                continue
            try:
                when = datetime.fromisoformat(str(e["tipoff_utc"]).replace("Z", "+00:00"))
            except (TypeError, ValueError, AttributeError):
                continue
            if when < tip:
                prior.append(e["tipoff_utc"])
        prior.sort()
        if not prior:
            continue
        last = datetime.fromisoformat(prior[-1].replace("Z", "+00:00"))
        rest_hours = (tip - last).total_seconds() / 3600.0
        out[abbrev] = {
            "last_tipoff_utc": prior[-1],
            "rest_hours": round(rest_hours, 1),
            "back_to_back": rest_hours < 30,
            "games_last_4_days": sum(
                (tip - datetime.fromisoformat(p.replace("Z", "+00:00"))).days < 4 for p in prior),
            "games_last_7_days": sum(
                (tip - datetime.fromisoformat(p.replace("Z", "+00:00"))).days < 7 for p in prior),
            "method": "ESPN scoreboard tipoff times; rest is tip-to-tip hours"}
    return out


def _implied(moneyline):
    try:
        ml = float(moneyline)
    except (TypeError, ValueError):
        return None
    return (-ml / (-ml + 100.0)) if ml < 0 else (100.0 / (ml + 100.0))


def parse_odds(summary, home_team, away_team):
    """DraftKings pickcenter -> spread/total/de-vigged implied probability."""
    for book in summary.get("pickcenter") or []:
        home_ml = (book.get("homeTeamOdds") or {}).get("moneyLine")
        away_ml = (book.get("awayTeamOdds") or {}).get("moneyLine")
        home_imp, away_imp = _implied(home_ml), _implied(away_ml)
        if home_imp is None or away_imp is None:
            continue
        total_imp = home_imp + away_imp
        return {"provider": (book.get("provider") or {}).get("name", ""),
                "details": book.get("details", ""),
                "spread_home": book.get("spread"),
                "over_under": book.get("overUnder"),
                "home_moneyline": home_ml, "away_moneyline": away_ml,
                "home_implied_probability_devigged": round(home_imp / total_imp, 4),
                "away_implied_probability_devigged": round(away_imp / total_imp, 4),
                "home_team": home_team, "away_team": away_team,
                "scope": "paper_research_benchmark_only_no_trading"}
    return None


def fetch_context(injury_rows, days_back=10, days_forward=3, timeout=20,
                  previous_market_history=None):
    """Fetch all supplements; each source fails independently.

    Returns (context, manifest_entry, missing). Context teams are keyed
    by warehouse abbreviation; odds are keyed "AWAY@HOME" plus tipoff.
    """
    now = datetime.now(timezone.utc)
    context = {"teams": {}, "odds": {}, "market_compare": {},
               "generated_at_utc": now.isoformat().replace("+00:00", "Z")}
    missing = {}
    sources = []

    weights = {}
    try:
        weights = fetch_player_weights(timeout)
        sources.append("espn_player_statistics")
    except Exception as exc:
        missing["player_weights"] = "espn_player_statistics_failed: " + str(exc)[:140]
    if weights:
        for abbrev, impact in injury_impact(injury_rows, weights).items():
            context["teams"].setdefault(abbrev, {})["injury_impact"] = impact
    elif injury_rows:
        missing["injury_impact"] = "player weights unavailable; injury rows unweighted"

    try:
        for abbrev, lineup in fetch_lineups(timeout).items():
            context["teams"].setdefault(abbrev, {})["lineup"] = lineup
        sources.append("rotowire_lineups")
    except Exception as exc:
        missing["lineups"] = "rotowire_lineups_failed: " + str(exc)[:140]

    events = []
    try:
        for offset in range(-days_back, days_forward + 1):
            events.extend(_scoreboard_events(now + timedelta(days=offset)))
        if not events:
            raise ValueError("No scoreboard events")
        sources.append("espn_scoreboard")
    except Exception as exc:
        missing["schedule_rest"] = "espn_scoreboard_failed: " + str(exc)[:140]
    context["_events"] = events

    odds_ok = 0
    for ev in events:
        tip = datetime.fromisoformat(ev["tipoff_utc"].replace("Z", "+00:00"))
        if tip < now or tip > now + timedelta(days=days_forward):
            continue
        try:
            odds = parse_odds(_get_json(SUMMARY_URL + ev["event_id"], timeout),
                              ev["home_team"], ev["away_team"])
        except Exception:
            odds = None
        if odds:
            odds["tipoff_utc"] = ev["tipoff_utc"]
            context["odds"][ev["away_team"] + "@" + ev["home_team"]] = odds
            odds_ok += 1
    if odds_ok:
        sources.append("espn_pickcenter_odds")
    else:
        missing["market_odds"] = "espn_pickcenter_no_odds_for_upcoming_events"

    # Multi-book comparison + slow line tracking (market_compare):
    # Action Network books plus ESPN DraftKings as an extra book.
    # History rides the supplemental snapshot cadence (hours).
    try:
        from market_compare import (compare_books, divergence_review,
                                    fetch_action_network, line_movement)
        action = fetch_action_network(now=now, timeout=timeout)
        history_by_matchup = previous_market_history or {}
        for matchup, entry in action.items():
            books = list(entry["books"])
            espn_odds = context["odds"].get(matchup)
            if espn_odds:
                books.append({
                    "book": "espn_pickcenter_" + str(espn_odds.get("provider") or "draftkings").lower(),
                    "source": "espn_pickcenter",
                    "home_moneyline": espn_odds.get("home_moneyline"),
                    "away_moneyline": espn_odds.get("away_moneyline"),
                    "spread_home": espn_odds.get("spread_home"),
                    "over_under": espn_odds.get("over_under"),
                    "home_implied_probability_devigged":
                        espn_odds.get("home_implied_probability_devigged"),
                    "away_implied_probability_devigged":
                        espn_odds.get("away_implied_probability_devigged")})
            comparison = compare_books(books)
            history = list(history_by_matchup.get(matchup) or [])
            history.append({
                "generated_at_utc": context["generated_at_utc"],
                "consensus_home_probability_devigged":
                    comparison["consensus_home_probability_devigged"],
                "spread_home_median": comparison["spread_home_median"],
                "total_median": comparison["total_median"]})
            context["market_compare"][matchup] = {
                "home_team": entry["home_team"], "away_team": entry["away_team"],
                "tipoff_utc": entry["tipoff_utc"], "books": books,
                "comparison": comparison,
                "history": history[-48:],
                "line_movement": line_movement(history),
                "divergence_review_template": divergence_review(None, comparison)}
        if context["market_compare"]:
            sources.append("action_network_multi_book_odds")
        else:
            missing["market_compare"] = "action_network_no_matchups"
    except Exception as exc:
        missing["market_compare"] = "action_network_failed: " + str(exc)[:140]

    manifest = {"url": SCOREBOARD_URL, "source": "espn+rotowire",
                "retrieved_at_utc": context["generated_at_utc"],
                "sources": sources,
                "teams": len(context["teams"]), "odds_matchups": len(context["odds"]),
                "attribution": "ESPN public endpoints and RotoWire public lineups page; derived fields only",
                "rights_status": "public_endpoint_private_research",
                "permission_reference": None,
                "sha256": hashlib.sha256(json.dumps(
                    {k: v for k, v in context.items() if k != "_events"},
                    sort_keys=True).encode()).hexdigest()}
    return context, manifest, missing


def packet_context(context, game):
    """Slice the context for one fixture; rest computed vs its tipoff.

    Malformed tipoff/odds must degrade to missing fields, never raise
    and abort the whole warehouse build (audit P1).
    """
    if not context or not isinstance(game, dict):
        return None
    home, away = game.get("home_team"), game.get("away_team")
    if not home or not away:
        return None
    try:
        rest = schedule_context(context.get("_events") or [],
                                game.get("scheduled_tipoff_utc"))
    except Exception:
        rest = {}
    teams = {}
    for abbrev in (home, away):
        entry = dict((context.get("teams") or {}).get(abbrev) or {})
        if abbrev in rest:
            entry["schedule_rest"] = rest[abbrev]
        teams[abbrev] = entry or None
    odds = (context.get("odds") or {}).get(away + "@" + home)
    odds_note = None
    if odds:
        # Odds are keyed by matchup only; verify they belong to THIS
        # fixture's tipoff, not another date's same matchup.
        try:
            odds_tip = datetime.fromisoformat(str(odds.get("tipoff_utc")).replace("Z", "+00:00"))
            game_tip = datetime.fromisoformat(str(game.get("scheduled_tipoff_utc")).replace("Z", "+00:00"))
            if abs((odds_tip - game_tip).total_seconds()) > 6 * 3600:
                odds, odds_note = None, "odds_tipoff_mismatch_dropped"
        except (TypeError, ValueError, AttributeError):
            odds, odds_note = None, "odds_tipoff_unverifiable_dropped"
    market_compare = (context.get("market_compare") or {}).get(away + "@" + home)
    if market_compare:
        try:
            mc_tip = datetime.fromisoformat(
                str(market_compare.get("tipoff_utc")).replace("Z", "+00:00"))
            game_tip = datetime.fromisoformat(
                str(game.get("scheduled_tipoff_utc")).replace("Z", "+00:00"))
            if abs((mc_tip - game_tip).total_seconds()) > 6 * 3600:
                market_compare = None
        except (TypeError, ValueError, AttributeError):
            market_compare = None
    age_at_tipoff = None
    freshness_warning = None
    try:
        generated = datetime.fromisoformat(
            str(context.get("generated_at_utc")).replace("Z", "+00:00"))
        game_tip = datetime.fromisoformat(
            str(game.get("scheduled_tipoff_utc")).replace("Z", "+00:00"))
        age_at_tipoff = round((game_tip - generated).total_seconds() / 3600.0, 1)
        if age_at_tipoff > 36:
            freshness_warning = "context_stale_over_36h_at_tipoff"
        elif age_at_tipoff > 12:
            freshness_warning = "context_over_12h_old_at_tipoff_recheck_injury_odds"
        elif age_at_tipoff < 0:
            freshness_warning = "context_generated_after_tipoff"
    except (TypeError, ValueError, AttributeError):
        freshness_warning = "context_age_unverifiable"
    return {"teams": teams,
            "context_age_hours_at_tipoff": age_at_tipoff,
            "freshness_warning": freshness_warning,
            "market_odds": odds,
            "market_odds_note": odds_note,
            "market_compare": market_compare,
            "generated_at_utc": context.get("generated_at_utc"),
            "note": "Supplemental context; missing fields are unavailable, not zero. "
                    "Odds are a paper benchmark only."}
