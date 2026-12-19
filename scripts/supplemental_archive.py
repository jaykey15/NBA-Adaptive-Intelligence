"""As-of selection over the supplemental (injury/context) archive index.

Snapshots are immutable hash files under warehouse/supplemental/; the
index carries an append-only supplemental_history (path, generated_at,
status). Injury backtests need "the last snapshot published at or
before time T" -- this helper answers that from the index alone.
Fetch-failure tombstones (path=None) are returned as-is so callers can
distinguish "no data" from "no injuries".
"""
from datetime import datetime


def _instant(value):
    return datetime.fromisoformat(str(value).replace("Z", "+00:00"))


def as_of(history, at_utc):
    """Latest history entry with generated_at_utc <= at_utc, or None."""
    try:
        cutoff = _instant(at_utc)
    except (TypeError, ValueError, AttributeError):
        return None
    best = None
    for entry in history or []:
        if not isinstance(entry, dict):
            continue
        try:
            stamp = _instant(entry.get("generated_at_utc"))
        except (TypeError, ValueError, AttributeError):
            continue
        if stamp <= cutoff and (best is None or stamp >= _instant(best["generated_at_utc"])):
            best = entry
    return best


def age_hours(entry, at_utc):
    """Age of a history entry at at_utc in hours, or None if unknown.

    Uses context_generated_at_utc when present so carried-forward
    context reports its true age, not the republish time.
    """
    if not entry:
        return None
    stamp_value = entry.get("context_generated_at_utc") or entry.get("generated_at_utc")
    try:
        return round((_instant(at_utc) - _instant(stamp_value)).total_seconds() / 3600.0, 1)
    except (TypeError, ValueError, AttributeError):
        return None
