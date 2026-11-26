#!/usr/bin/env bash
# One immutable research shadow and one verified remote receipt. No formal import.
set -euo pipefail
Q="$1"
export Q
if [ ! -f "$Q" ]; then exit 1; fi
git add "$Q"
git config user.name 'NBA shadow research'
git config user.email 'github-actions[bot]@users.noreply.github.com'
publish() {
  if git diff --cached --quiet; then return; fi
  git commit -qm "$1"
  for attempt in 1 2 3; do
    if git push origin "HEAD:refs/heads/$GITHUB_REF_NAME"; then return; fi
    git fetch origin "$GITHUB_REF_NAME"
    git rebase FETCH_HEAD
  done
  return 1
}
publish 'Freeze NBA research-only shadow output'
git fetch origin "$GITHUB_REF_NAME"
python - <<'PY'
import os,hashlib,json,subprocess
from datetime import datetime,timezone
from pathlib import Path
p=Path(os.environ["Q"]);q=p.with_name(p.stem+"_readback.json")
if q.exists():raise SystemExit(0)
raw=subprocess.check_output(["git","show","FETCH_HEAD:"+str(p)])
assert raw==p.read_bytes()
x=json.loads(raw);at=datetime.now(timezone.utc);tip=datetime.fromisoformat(x["fixture"]["scheduled_tipoff_utc"].replace("Z","+00:00"))
valid=bool(x["forecast_created"] and datetime.fromisoformat(x["data_cutoff_utc"].replace("Z","+00:00"))<=datetime.fromisoformat(x["created_at_utc"].replace("Z","+00:00"))<=at<tip)
q.write_text(json.dumps({"source_path":str(p),"sha256":hashlib.sha256(raw).hexdigest(),"remote_commit_sha":subprocess.check_output(["git","rev-parse","FETCH_HEAD"],text=True).strip(),"remote_readback_at_utc":at.isoformat(),"forecast_created":x["forecast_created"],"predicted_and_readback_before_scheduled_tip":valid,"actual_tip_verified":False,"eligible_for_scoring":False,"shadow_only":True},indent=2)+"\n")
PY
git add "${Q%.json}_readback.json"
publish 'Record independent remote shadow readback'
