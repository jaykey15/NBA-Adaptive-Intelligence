#!/usr/bin/env bash
# Rerun against the newest ledger on a push conflict; no force pushes or shared checkouts.
set -eu
for attempt in 1 2 3; do
  git fetch -q origin "$GITHUB_REF_NAME"
  git checkout -q --detach FETCH_HEAD
  code=0
  python scripts/courtside.py || code=$?
  test -f reports/automation/latest.json
  git add --ignore-errors -- schedules jobs daily dashboard live reports/automation || {
    git add --all -- ':!predictions' ':!inbox'
  }
  if git diff --cached --quiet; then exit "$code"; fi
  git -c user.name='NBA research operations' -c user.email='github-actions[bot]@users.noreply.github.com' commit -qm "Record NBA schedule and observation batch from run $GITHUB_RUN_ID"
  if git push -q origin "HEAD:refs/heads/$GITHUB_REF_NAME"; then exit "$code"; fi
done
exit 1
