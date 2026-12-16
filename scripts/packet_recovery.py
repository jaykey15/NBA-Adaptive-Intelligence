"""One shared warehouse recovery inside an existing observation tick."""
from datetime import timedelta
from records import read, utc, now
from research_brief import CORE_SOURCES, full_packet_status
from warehouse import build, digest


def due(books, at, excluded):
    t = utc(at)
    for book in books.values():
        if not book.get("source_url") or book.get("coverage_stale") or not book.get("retrieved_at_utc"):
            continue
        if not timedelta() <= t - utc(book["retrieved_at_utc"]) <= timedelta(minutes=90):
            continue
        for gid, g in book["games"].items():
            if gid in excluded or g.get("disposition") or g.get("status_code") in (2, 3):
                continue
            if any(s in g.get("status_text", "").lower() for s in ("postpon", "cancel", "suspend")):
                continue
            lead = utc(g["scheduled_tipoff_utc"]) - t
            if timedelta(minutes=15) < lead <= timedelta(hours=3):
                yield gid, g


def packet_status(root, index, gid, g, at, limit):
    meta = index.get("packets", {}).get(gid)
    if not meta:
        return "missing"
    sha = meta["sha256"]
    if meta["path"] != f"match_packets/{gid}/{sha}.json" or len(sha) != 64 or not sha.isalnum():
        return "invalid_reference"
    path = root / meta["path"]
    if digest(path.read_bytes()) != sha:
        return "invalid_hash"
    packet = read(path)
    if packet["game_id"] != gid or any(packet[k] != g[k] for k in ("home_team","away_team","scheduled_tipoff_utc")):
        return "identity_mismatch"
    return full_packet_status(packet, at, limit)


def recover(root, books, excluded, at):
    games = dict(due(books, at, excluded))
    if not games:
        return {"status":"outside_window"}
    if not (root/"warehouse/index.json").is_file() or not (root/"reports/warehouse/source_attempt.json").is_file():
        return {"status":"unavailable"}
    limit = read(root/"config/warehouse.json")["max_packet_age_hours"]
    index = read(root/"warehouse/index.json")
    def check(current, stamp):
        return {gid:packet_status(root,current,gid,g,stamp,limit) for gid,g in games.items()}
    before = check(index, at)
    report = {"before":before}
    if "blocked_stale_sources" not in before.values():
        return dict(report,status="no_stale_packet")
    last = read(root/"reports/warehouse/source_attempt.json")
    # Shared cooldown includes regular warehouse attempts, including failed ones.
    if utc(at)-utc(last["attempted_at_utc"]) < timedelta(hours=3):
        return dict(report,status="cooldown")
    if not read(root/"config/dual_source_supply.json").get("enabled"):
        return dict(report,status="disabled")
    build(root,download=True)
    attempt = read(root/"reports/warehouse/source_attempt.json")
    after = check(read(root/"warehouse/index.json"), now())
    missing = [k for k in CORE_SOURCES if attempt["sources"].get(k,{}).get("outcome") != "downloaded"]
    ok = (utc(at) <= utc(attempt["attempted_at_utc"]) and not missing and
          all(after[k]=="within_age_limit" for k,v in before.items() if v=="blocked_stale_sources"))
    return dict(report,status="refreshed" if ok else "blocked",after=after,missing=missing)
