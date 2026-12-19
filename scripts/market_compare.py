"""Multi-book odds comparison, slow line tracking, divergence review.

Sources are free public endpoints only:
- Action Network public scoreboard API: several books per game
  (moneyline/spread/total). Book ids are labelled as-is; we do not
  guess book names we cannot verify from the payload.
- ESPN pickcenter (DraftKings) is merged in by context_feed as an
  additional book.

This is slow tracking, not real-time: snapshots ride the warehouse
supplemental cadence (hours), so line movement is opening-snapshot ->
latest-snapshot, not minute-level sharp-money detection. Paper
research only; no trading integration.
"""
import json, statistics, urllib.request
from datetime import datetime, timedelta, timezone

UA = {"User-Agent": "Mozilla/5.0 (NBA-Research-Warehouse)"}
ACTION_URL = "https://api.actionnetwork.com/web/v2/scoreboard/nba?date="
DIVERGENCE_PROB_THRESHOLD = 0.08
DIVERGENCE_SPREAD_THRESHOLD = 4.0
REVIEW_CHECKLIST = ["sos_schedule_strength", "injury_attribution_new_vs_baseline",
                    "rest_back_to_back_altitude", "confirmed_starters",
                    "snapshot_freshness", "market_news_not_in_model"]


def _implied(moneyline):
    try:
        ml = float(moneyline)
    except (TypeError, ValueError):
        return None
    if ml == 0:
        return None
    return (-ml / (-ml + 100.0)) if ml < 0 else (100.0 / (ml + 100.0))


def devig(home_ml, away_ml):
    home_imp, away_imp = _implied(home_ml), _implied(away_ml)
    if home_imp is None or away_imp is None:
        return None, None
    total = home_imp + away_imp
    return round(home_imp / total, 4), round(away_imp / total, 4)


def parse_action_network(payload):
    """Action Network scoreboard -> {"AWAY@HOME": {tipoff, books:[...]}}."""
    out = {}
    for game in payload.get("games") or []:
        if not isinstance(game, dict):
            continue
        teams = {t.get("id"): str(t.get("abbr") or "").upper()
                 for t in game.get("teams") or [] if isinstance(t, dict)}
        home = teams.get(game.get("home_team_id"))
        away = teams.get(game.get("away_team_id"))
        if not home or not away:
            continue
        books = []
        for book_id, markets in (game.get("markets") or {}).items():
            event = (markets or {}).get("event") or {}
            book = {"book": "actionnetwork_book_" + str(book_id),
                    "source": "action_network_public_api"}
            for outcome in event.get("moneyline") or []:
                if outcome.get("side") in ("home", "away"):
                    book[outcome["side"] + "_moneyline"] = outcome.get("odds")
            for outcome in event.get("spread") or []:
                if outcome.get("side") == "home":
                    book["spread_home"] = outcome.get("value")
                    book["spread_home_odds"] = outcome.get("odds")
                elif outcome.get("side") == "away":
                    book["spread_away_odds"] = outcome.get("odds")
            for outcome in event.get("total") or []:
                book["over_under"] = outcome.get("value")
                if outcome.get("side") in ("over", "under"):
                    book[outcome["side"] + "_odds"] = outcome.get("odds")
            home_devig, away_devig = devig(book.get("home_moneyline"),
                                           book.get("away_moneyline"))
            book["home_implied_probability_devigged"] = home_devig
            book["away_implied_probability_devigged"] = away_devig
            if home_devig is not None or book.get("spread_home") is not None:
                books.append(book)
        if books:
            out[away + "@" + home] = {
                "home_team": home, "away_team": away,
                "tipoff_utc": game.get("start_time"), "books": books}
    return out


def fetch_action_network(now=None, timeout=20):
    """Fetch today/tomorrow (UTC) scoreboards; merge by matchup."""
    now = now or datetime.now(timezone.utc)
    merged = {}
    for offset in (0, 1):
        day = (now + timedelta(days=offset)).strftime("%Y%m%d")
        req = urllib.request.Request(ACTION_URL + day, headers=UA)
        with urllib.request.urlopen(req, timeout=timeout) as response:
            payload = json.loads(response.read(8 * 1024 * 1024).decode("utf-8"))
        for key, entry in parse_action_network(payload).items():
            merged.setdefault(key, entry)
    if not merged:
        raise ValueError("Action Network returned no games with markets")
    return merged


def compare_books(books):
    """Consensus (median de-vig), best prices and dispersion across books."""
    books = [b for b in books or [] if isinstance(b, dict)]
    probs = [b["home_implied_probability_devigged"] for b in books
             if b.get("home_implied_probability_devigged") is not None]
    spreads = [b["spread_home"] for b in books if b.get("spread_home") is not None]
    totals = [b["over_under"] for b in books if b.get("over_under") is not None]

    def best(side):
        candidates = [(b.get(side + "_moneyline"), b.get("book")) for b in books
                      if b.get(side + "_moneyline") is not None]
        if not candidates:
            return None
        # Best price for the bettor = highest American odds value.
        price, book = max(candidates)
        return {"moneyline": price, "book": book}

    return {
        "books_count": len(books),
        "consensus_home_probability_devigged":
            round(statistics.median(probs), 4) if probs else None,
        "home_probability_range": [min(probs), max(probs)] if probs else None,
        "home_probability_dispersion":
            round(max(probs) - min(probs), 4) if len(probs) > 1 else None,
        "best_home_price": best("home"),
        "best_away_price": best("away"),
        "spread_home_median": statistics.median(spreads) if spreads else None,
        "spread_home_range": [min(spreads), max(spreads)] if spreads else None,
        "total_median": statistics.median(totals) if totals else None,
        "total_range": [min(totals), max(totals)] if totals else None,
        "scope": "paper_research_benchmark_only_no_trading"}


def line_movement(history):
    """Slow tracking: first snapshot -> latest snapshot movement.

    history: [{generated_at_utc, consensus_home_probability_devigged,
               spread_home_median, total_median}, ...] oldest first.
    """
    rows = [h for h in history or [] if isinstance(h, dict)
            and h.get("consensus_home_probability_devigged") is not None]
    if len(rows) < 2:
        return {"snapshots": len(rows), "movement": None,
                "note": "need >=2 snapshots for movement; cadence is hours, not real-time"}
    first, last = rows[0], rows[-1]
    prob_move = round(last["consensus_home_probability_devigged"]
                      - first["consensus_home_probability_devigged"], 4)
    spread_move = None
    if first.get("spread_home_median") is not None and last.get("spread_home_median") is not None:
        spread_move = round(last["spread_home_median"] - first["spread_home_median"], 2)
    direction = ("toward_home" if prob_move > 0.01 else
                 "toward_away" if prob_move < -0.01 else "flat")
    return {"snapshots": len(rows),
            "first_snapshot_utc": first.get("generated_at_utc"),
            "latest_snapshot_utc": last.get("generated_at_utc"),
            "consensus_home_probability_move": prob_move,
            "spread_home_move": spread_move,
            "direction": direction,
            "note": "slow snapshot tracking (hours); not minute-level sharp money"}


def divergence_review(model_home_probability, comparison, model_mu=None):
    """Flag model-vs-market divergence and emit the review checklist."""
    consensus = (comparison or {}).get("consensus_home_probability_devigged")
    if model_home_probability is None or consensus is None:
        return {"flagged": None, "reason": "model or market probability missing",
                "review_checklist": REVIEW_CHECKLIST}
    prob_diff = round(float(model_home_probability) - consensus, 4)
    spread_diff = None
    median_spread = (comparison or {}).get("spread_home_median")
    if model_mu is not None and median_spread is not None:
        # Market spread_home is points given to home; implied home margin
        # is -spread_home. Compare with model expected home margin mu.
        spread_diff = round(float(model_mu) - (-float(median_spread)), 2)
    opposite_favorite = (float(model_home_probability) - 0.5) * (consensus - 0.5) < 0
    flagged = (abs(prob_diff) >= DIVERGENCE_PROB_THRESHOLD or opposite_favorite
               or (spread_diff is not None
                   and abs(spread_diff) >= DIVERGENCE_SPREAD_THRESHOLD))
    return {"flagged": flagged,
            "model_home_probability": float(model_home_probability),
            "market_consensus_home_probability": consensus,
            "probability_difference": prob_diff,
            "spread_difference_points": spread_diff,
            "opposite_favorite": opposite_favorite,
            "thresholds": {"probability": DIVERGENCE_PROB_THRESHOLD,
                           "spread_points": DIVERGENCE_SPREAD_THRESHOLD},
            "review_checklist": REVIEW_CHECKLIST if flagged else [],
            "note": "divergence means review inputs first; it is not by itself "
                    "evidence the market is wrong"}
