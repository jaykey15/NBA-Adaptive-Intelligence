"""Cross-check independent wall times with the matching NBA event, period and score."""
from providers import instant
from livegame import seconds


def align(obs,envelope,game):
    payload=envelope["payload"]
    comp=payload["header"]["competitions"][0]
    from dayfeed import ALIASES
    sides={p["homeAway"]:ALIASES.get(p["team"]["abbreviation"],p["team"]["abbreviation"]) for p in comp["competitors"]}
    if any(sides[s]!=game[s+"_team"] for s in ("home","away")) or str(comp["id"])!=str(game.get("espn_event_id")):
        return False
    for play in reversed(payload.get("plays") or []):
        stamp=play.get("wallclock")
        if not stamp or (play.get("period") or {}).get("number")!=obs["period"]:
            continue
        if any(play.get(s+"Score")!=obs["sides"][s]["score"] for s in sides):
            continue
        label=(play.get("clock") or {}).get("displayValue","")
        try:
            m,s=label.split(":")
            clock=int(m)*60+float(s)
        except (ValueError,AttributeError):continue
        nba_clock=seconds(obs["game_clock"])
        if nba_clock is None or abs(clock-nba_clock)>2: continue
        age=(instant(obs["retrieved_at_utc"])-instant(stamp)).total_seconds()
        if age<0: continue
        obs["clock_evidence"]={"source_url":envelope["source_url"],"event_id":play.get("id"),
                               "nba_period":obs["period"],"game_clock":label,"score_home":play["homeScore"],"score_away":play["awayScore"]}
        obs["sources"].append({k:envelope[k] for k in ("source_url","retrieved_at_utc")})
        obs["source_event_time_utc"]=stamp
        obs["lag_seconds"]=age
        return True
    return False
