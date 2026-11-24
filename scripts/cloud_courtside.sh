#!/usr/bin/env bash
# Rerun against the newest ledger on a push conflict; no force pushes or shared checkouts.
set -eu
for attempt in 1 2 3; do
  git fetch -q origin "$GITHUB_REF_NAME"
  git checkout -q --detach FETCH_HEAD
  code=0
  args=(--burst-minutes "${BURST_MINUTES:-0}")
  if [ "${GITHUB_EVENT_NAME:-}" != "schedule" ]; then args+=(--probe); fi
  python scripts/courtside.py "${args[@]}" || code=$?
  if [ "$code" -ne 0 ] && [ "$code" -ne 2 ]; then exit "$code"; fi
  test -f reports/automation/latest.json
  python scripts/nba.py check
  python scripts/check_courtside.py
  git add -A -- .
  if git diff --cached --quiet; then exit "$code"; fi
  git -c user.name='NBA research operations' -c user.email='github-actions[bot]@users.noreply.github.com' commit -qm "Record NBA schedule and observation batch from run $GITHUB_RUN_ID"
  if git push -q origin "HEAD:refs/heads/$GITHUB_REF_NAME"; then exit "$code"; fi
done
exit 1
