"""Time-zone aware discovery, reconciliation and durable research queue."""
import re
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
from providers import instant, league

ZONES = {}
for zone, teams in {"New_York":"ATL BOS BKN CHA CLE DET IND MIA NYK ORL PHI WAS",
                    "Chicago":"CHI DAL HOU MEM MIL MIN NOP OKC SAS", "Denver":"DEN UTA",
                    "Phoenix":"PHX", "Los_Angeles":"GSW LAC LAL POR SAC", "Toronto":"TOR"}.items():
    ZONES.update(dict.fromkeys(teams.split(), "America/"+zone))


def utcstr(at):
    return at.isoformat().replace("+00:00","Z")


def parse_schedule(envelope, day, zone):
    book = league(envelope["payload"])
    if not book or not book["gameDates"]:
        raise ValueError("Empty/unrecognized official schedule response")
    dates, games, all_games = [], {}, {}
    target = date.fromisoformat(day)
    for block in book["gameDates"]:
        day_label = str(block.get("gameDate","")).split(" ")[0]
        for fmt in ("%m/%d/%Y","%Y-%m-%d"):
            try:
                dates.append(datetime.strptime(day_label,fmt).date())
                break
            except ValueError:
                continue
        for g in block["games"]:
            gid = str(g["gameId"])
            if not re.fullmatch(r"\d{10}",gid):
                raise ValueError("Invalid game ID")
            raw = g.get("gameDateTimeUTC")
            if not raw:
                raw = g["gameDateUTC"][:10]+"T"+g["gameTimeUTC"].split("T")[-1]
            tip = instant(raw)
            local = tip.astimezone(ZoneInfo(zone))
            dates.append(local.date())
            arena = g.get("arenaName")
            home, away = g["homeTeam"]["teamTricode"], g["awayTeam"]["teamTricode"]
            # Venue timezone is independent of the designated home team at neutral sites.
            tz = g.get("arenaTimezone")
            if not tz and str(g.get("isNeutral", "")).lower() in ("false","0") and home in ZONES:
                tz = ZONES[home]
            status = str(g.get("gameStatusText") or "")
            row = dict(game_id=gid, home_team=home, away_team=away, venue=arena,
                       competition=g.get("gameLabel") or g.get("gameSubtype") or
                       {"001":"preseason","002":"regular season","003":"All-Star","004":"playoffs",
                        "005":"play-in","006":"NBA Cup final"}.get(gid[:3]),
                       scheduled_tipoff_utc=utcstr(tip), research_time=local.isoformat(),
                       beijing_time=tip.astimezone(ZoneInfo("Asia/Shanghai")).isoformat(),
                       venue_time=tip.astimezone(ZoneInfo(tz)).isoformat() if tz else None,
                       venue_timezone=tz, status_text=status, status_code=g.get("gameStatus"),
                       research_date=local.date().isoformat())
            if g.get("espn_event_id"): row["espn_event_id"]=g["espn_event_id"]
            if gid in all_games and all_games[gid] != row:
                raise ValueError(f"Conflicting duplicate game {gid}")
            all_games[gid] = row
            if local.date() == target:
                games[gid] = row
    if not dates or not min(dates) <= target <= max(dates):
        raise ValueError("Requested date outside published schedule coverage")
    return games, all_games


def reconcile(previous, games, all_games):
    output = dict(games)
    for gid, old in previous.items():
        if gid not in output:
            moved = all_games.get(gid)
            output[gid] = dict(moved or old, disposition="rescheduled" if moved else "unconfirmed_listing")
    return output


def jobs(games, at, predictions, reviews, finals, prior, statements, verified_finals=None, verified_results=None):
    # Explicit set in production; legacy callers may pass verified finals as finals.
    verified_finals = finals if verified_finals is None else verified_finals
    tasks = {}
    for gid, game in games.items():
        tip = instant(game["scheduled_tipoff_utc"])
        frozen = [(d,instant(stamp)) for d,stamp in predictions if d["game_id"]==gid and d.get("research",{}).get("variant")!="challenger" and instant(stamp)<tip]
        stopped = game.get("disposition") or next((s for s in ("postpon","cancel","suspend")
                                                   if s in game["status_text"].lower()),None)
        for phase, minutes, end in (("initial",None,0),("injury",120,60),("lineup",60,0),("review",0,0)):
            key = f"{gid}-{phase}"
            due = tip-timedelta(minutes=minutes or 0) if minutes is not None else None
            if phase=="initial":
                due=tip-timedelta(minutes=120)
            old = prior.get(key,{})
            reason = None
            if stopped:
                state, reason = "on_hold", str(stopped)
            elif phase == "review":
                ended=gid in finals or game.get("status_code")==3
                if ended and not frozen:
                    state,reason="no_pregame_record","no eligible version to review"
                elif ended and gid not in verified_finals:
                    state,reason="awaiting_verified_result","Final reported; official result not yet admitted"
                elif ended:
                    state="complete" if all(d["prediction_id"] in reviews for d,_ in frozen) else "due"
                    if verified_results and gid in verified_results:
                        from reliability import review_due_at
                        r,receipt=verified_results[gid];due=review_due_at(r,receipt)
                        if state=="due" and at<due:
                            state,reason="waiting_media","Deep review due 120 minutes after verified final"
                else:
                    state="awaiting_final"
            elif any((phase=="initial" or due is None or t>=due) and (not end or t<tip-timedelta(minutes=end)) for _,t in frozen):
                state = "frozen"
            elif key in statements and statements[key]["action"] == "abstain":
                state,reason = "abstained", statements[key]["reason"]
            elif at>=tip-timedelta(minutes=end) or game.get("status_code") in (2,3):
                state,reason = "missed","window closed without eligible freeze"
            elif due and at<due:
                state = "scheduled"
            else:
                state = "due"
            tasks[key] = {"game_id":gid,"phase":phase,"state":state,"reason":reason,
                          "due_utc":utcstr(due) if due else None,"tipoff_utc":utcstr(tip),
                          "last_change_utc":old.get("last_change_utc") if old.get("state")==state and
                          old.get("tipoff_utc")==utcstr(tip) else utcstr(at)}
    return tasks


def schedule_path(revisions, before, after, cutoff):
    """Connect two published tips using only revisions already observed at admission."""
    visited={before}
    for r in sorted(revisions,key=lambda v:instant(v["retrieved_at_utc"])):
        if instant(r["retrieved_at_utc"])<=instant(cutoff) and r["from_utc"] in visited:
            visited.add(r["to_utc"])
    return after in visited
