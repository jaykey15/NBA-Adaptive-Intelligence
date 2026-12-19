"""Current NBA injury snapshot from ESPN's public injuries endpoint.

The warehouse dual-source supply covers only the seven core statistics
layers, and the legacy SportsDataverse injury asset stays permission
pending, so packets carried no injury rows. ESPN is already a source in
this repository (scoreboard/summary); its injuries endpoint needs no key
and returns one current snapshot for all 30 teams.

Rows are normalized to the warehouse injury_timeline schema. ESPN has no
NBA game_id or person_id, so rows are team-level snapshots: game_id is
empty, person_id is namespaced "espn:<name>", and match_method records
the provenance. A snapshot is current status only, never proof that an
unlisted player is available.
"""
import hashlib, json, urllib.request
from datetime import datetime, timezone

URL = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/injuries"

TEAM_ABBREV = {
    "Atlanta Hawks": "ATL", "Boston Celtics": "BOS", "Brooklyn Nets": "BKN",
    "Charlotte Hornets": "CHA", "Chicago Bulls": "CHI", "Cleveland Cavaliers": "CLE",
    "Dallas Mavericks": "DAL", "Denver Nuggets": "DEN", "Detroit Pistons": "DET",
    "Golden State Warriors": "GSW", "Houston Rockets": "HOU", "Indiana Pacers": "IND",
    "LA Clippers": "LAC", "Los Angeles Clippers": "LAC", "Los Angeles Lakers": "LAL",
    "Memphis Grizzlies": "MEM", "Miami Heat": "MIA", "Milwaukee Bucks": "MIL",
    "Minnesota Timberwolves": "MIN", "New Orleans Pelicans": "NOP",
    "New York Knicks": "NYK", "Oklahoma City Thunder": "OKC", "Orlando Magic": "ORL",
    "Philadelphia 76ers": "PHI", "Phoenix Suns": "PHX", "Portland Trail Blazers": "POR",
    "Sacramento Kings": "SAC", "San Antonio Spurs": "SAS", "Toronto Raptors": "TOR",
    "Utah Jazz": "UTA", "Washington Wizards": "WAS",
}


def parse(payload):
    """Normalize an ESPN injuries payload; unknown teams are skipped, not guessed."""
    rows = []
    for team_entry in payload.get("injuries", []):
        abbrev = TEAM_ABBREV.get(team_entry.get("displayName", ""))
        if not abbrev:
            continue
        for item in team_entry.get("injuries", []):
            name = (item.get("athlete") or {}).get("displayName", "").strip()
            status = str(item.get("status") or "").strip()
            stamp = str(item.get("date") or "").strip()
            if not name or not status or not stamp:
                continue
            details = item.get("details") or {}
            reason = " ".join(str(details.get(k) or "") for k in ("side", "location", "type", "detail")).strip()
            rows.append({
                "game_id": "",
                "team": abbrev,
                "person_id": "espn:" + name.lower().replace(" ", "-"),
                "report_player_name": name,
                "current_status": status,
                "previous_status": "",
                "reason": reason,
                "return_date": str(details.get("returnDate") or ""),
                "report_datetime": stamp,
                "match_method": "espn_team_snapshot",
            })
    return rows


def fetch(timeout=20):
    """Return (rows, manifest_entry). Raises on transport or shape failure."""
    req = urllib.request.Request(URL, headers={"User-Agent": "NBA-Research-Warehouse/1.3"})
    with urllib.request.urlopen(req, timeout=timeout) as response:
        raw = response.read(4 * 1024 * 1024 + 1)
    if len(raw) > 4 * 1024 * 1024:
        raise ValueError("Injury payload exceeds bounded size")
    payload = json.loads(raw.decode("utf-8"))
    rows = parse(payload)
    if not rows:
        raise ValueError("Injury payload produced no rows")
    retrieved = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    meta = {
        "url": URL,
        "source": "espn",
        "retrieved_at_utc": retrieved,
        "source_timestamp_utc": str(payload.get("timestamp") or ""),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "rows": len(rows),
        "attribution": "ESPN public injuries endpoint; current snapshot only",
        "rights_status": "public_endpoint_private_research",
        "permission_reference": None,
    }
    return rows, meta
