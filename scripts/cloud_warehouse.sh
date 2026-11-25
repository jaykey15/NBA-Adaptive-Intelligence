#!/usr/bin/env bash
set -euo pipefail
for attempt in 1 2 3; do
  git fetch -q origin "$GITHUB_REF_NAME"
  git checkout -q --detach FETCH_HEAD
  args=(--download)
  if [ "${WAREHOUSE_BOOTSTRAP:-false}" = true ]; then args+=(--bootstrap); fi
  python scripts/warehouse.py "${args[@]}"
  python scripts/reindex_courtside.py
  python scripts/nba.py check
  git add -- warehouse match_packets research_briefs reports daily jobs dashboard live/evaluation calibration SYSTEM_STATE.json
  if git diff --cached --quiet; then exit 0; fi
  git -c user.name='NBA warehouse' -c user.email='github-actions[bot]@users.noreply.github.com' commit -qm "Publish private warehouse packets from run $GITHUB_RUN_ID"
  if git push -q origin "HEAD:refs/heads/$GITHUB_REF_NAME"; then exit 0; fi
done
exit 1
