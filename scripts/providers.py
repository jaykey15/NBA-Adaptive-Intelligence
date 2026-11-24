"""Small public NBA adapters. An incomplete or unavailable feed never means zero games."""
import hashlib
import json
import re
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

CDN = "https://cdn.nba.com/static/json"
SCHEDULE = [CDN + "/staticData/scheduleLeagueV2_1.json", CDN + "/staticData/scheduleLeagueV2.json",
            "https://www.nba.com/schedule"]
BOARD = CDN + "/liveData/scoreboard/todaysScoreboard_00.json"
STAMP = lambda: datetime.now(timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")


def instant(value):
    stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if stamp.tzinfo is None:
        raise ValueError("Missing timezone")
    return stamp.astimezone(timezone.utc)


def league(payload):
    if isinstance(payload, dict):
        if isinstance(payload.get("gameDates"), list):
            return payload
        for item in payload.values():
            found = league(item)
            if found:
                return found
    return None


def endpoint(kind, gid):
    if not re.fullmatch(r"\d{10}", gid):
        raise ValueError("Invalid NBA game ID")
    folder, prefix = {"box": ("boxscore", "boxscore"), "pbp": ("playbyplay", "playbyplay")}[kind]
    return f"{CDN}/liveData/{folder}/{prefix}_{gid}.json"


class Feed:
    def __init__(self, cache, timeout=8, spacing=0.3):
        self.cache, self.timeout, self.spacing = Path(cache), timeout, spacing
        self.cache.mkdir(parents=True, exist_ok=True)
        self.lock = threading.Lock()
        self.last = 0

    def get(self, url, ttl=0):
        key = self.cache / hashlib.sha256(url.encode()).hexdigest()
        if key.exists() and time.time() - key.stat().st_mtime < ttl:
            return json.loads(key.read_text())
        for attempt in range(3):
            with self.lock:
                time.sleep(max(0, self.spacing - (time.monotonic() - self.last)))
                self.last = time.monotonic()
            try:
                req = Request(url, headers={"User-Agent": "NBA-Adaptive-Intelligence/1.2", "Accept":"application/json,text/html"})
                with urlopen(req, timeout=self.timeout) as response:
                    raw = response.read(16_000_001)
                if len(raw) > 16_000_000:
                    raise ValueError("Feed too large")
                empty_message = False
                if url.startswith("https://www.nba.com/"):
                    match = re.search(rb'<script[^>]+id="__NEXT_DATA__"[^>]*>(.*?)</script>', raw, re.S)
                    if not match:
                        raise ValueError("No structured NBA schedule")
                    visible=re.sub(rb"<script\b[^>]*>.*?</script>",b"",raw,flags=re.S|re.I)
                    empty_message=bool(re.search(rb"no (?:nba )?games (?:are )?(?:scheduled|available|found|to display)",visible,re.I))
                    raw = match[1]
                result = {"source_url": url, "retrieved_at_utc": STAMP(), "payload": json.loads(raw)}
                if empty_message: result["explicit_empty_message"]=True
                tmp = key.with_suffix(".tmp")
                tmp.write_text(json.dumps(result, separators=(",", ":")))
                tmp.replace(key)
                return result
            except HTTPError as exc:
                if exc.code not in (429, 500, 502, 503, 504) or attempt == 2:
                    raise
                delay = exc.headers.get("Retry-After", "")
                if delay and (not delay.isdigit() or int(delay) > 10):
                    raise
                time.sleep(max(int(delay or 0), 2**attempt))
            except (TimeoutError, OSError):
                if attempt == 2:
                    raise
                time.sleep(2**attempt)
