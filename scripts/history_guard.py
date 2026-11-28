"""Compare Git trees to reject edits/deletions of archived records (including reports)."""
import os
import subprocess
import sys
from pathlib import Path

from records import read, require, utc


def git(*args):
    return subprocess.check_output(["git", *args])


def protected(path):
    if path.startswith(("reports/automation/supervision/","reports/automation/supervision-corrections/")) and path.endswith(".json"):return True
    if path.startswith("reports/automation/execution/") and path.endswith(".json"):return True
    if path.startswith("reports/quantitative/shadow/") and path.endswith("/ai-feedback.md"):return True
    if path=="reports/historical/score_quality_sample_v1862.json" or path.startswith("reports/historical/score_quality_receipts_v1862/"):return True
    parts = path.split("/")
    if parts[:2]==["jobs","dispatch-outcomes"]:return len(parts)>=3
    if parts[:2] in (["live","observations"],["live","events"],["live","forecasts"],["live","dynamic_v185"],["jobs","decisions"],["schedules","revisions"]):
        return len(parts)>=3
    if parts[0] in ("match_packets","research_briefs") or parts[:2] in (["warehouse","snapshots"],["warehouse","teams"],["warehouse","quant_forecasts"],["warehouse","quant_receipts"],["warehouse","historical"],["market","benchmark_observations"],["market","benchmark_receipts"]):
        return len(parts)>=3
    if parts[0] in ("predictions","results","reviews"):
        return len(parts) >= 3
    if parts[:2] in (["evolution","candidates"],["evolution","studies"],["evolution","decisions"],["market","quotes"],["reports","source-audits"]):
        return len(parts) >= 4
    return parts[0] == "knowledge" and parts[1:2] in (["teams"],["players"],["tactics"]) and len(parts)>=5


def guard(base, admission=None):
    if set(base) == {"0"}:
        base = subprocess.check_output(["git","hash-object","-t","tree","--stdin","-w"],input=b"").decode().strip()
    parts = git("diff","--no-renames","--name-status","-z",base,"HEAD").decode().split("\0")
    for mode,name in zip(parts[::2],parts[1::2]):
        if not protected(name):
            continue
        require(mode=="A", f"Archived file changed: {name}")
        if name.startswith("evolution/decisions/") and name.endswith("/data.json"):
            from governance import verify_approval
            verify_approval(read(Path(name)))
        if admission and name.startswith("evolution/studies/") and name.endswith("/data.json"):
            require(utc(admission)<utc(read(Path(name))["test_start_utc"]), "Late study registration")
        if admission and name.startswith("predictions/") and name.endswith("/data.json"):
            d = read(Path(name))
            require(utc(admission) < utc(d["scheduled_tipoff_utc"]), "New forecast reached CI after tipoff")


if __name__ == "__main__":
    guard(sys.argv[1],os.getenv("RUN_CREATED_UTC"))
