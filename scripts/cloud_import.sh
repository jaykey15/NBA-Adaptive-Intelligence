#!/usr/bin/env bash
# Each attempt re-evaluates pending requests against a fresh default-branch snapshot.
set -euo pipefail
for attempt in 1 2 3; do
  git fetch origin "$GITHUB_REF_NAME"
  base=$(git rev-parse FETCH_HEAD)
  tmp=$(mktemp -d)
  git worktree add --quiet --detach "$tmp/job" "$base"
  (
    cd "$tmp/job" || exit 1
    status=0
    if [ -f scripts/compile_gemini_draft.py ]; then
      python scripts/compile_gemini_draft.py || status=$?
      if [ -d inbox ]; then git add -- inbox || exit 1; fi
    fi
    python scripts/ingest.py || status=$?
    python scripts/v202p0_shadow_review.py || echo 'Shadow review blocked; formal import unaffected' >&2
    python scripts/nba.py check || exit 1
    # Refresh job and context handoffs immediately after imports, not only on the next live tick.
    if [ -f scripts/reindex_courtside.py ] && [ -f config/operations.json ]; then
      python scripts/reindex_courtside.py || exit 1
      git add -- daily jobs dashboard live/evaluation || exit 1
      if [ -d research_briefs ]; then git add -- research_briefs warehouse match_packets || exit 1; fi
    fi
    git add -- predictions results reviews knowledge evolution market reports calibration SYSTEM_STATE.json || exit 1
    if ! git diff --cached --quiet; then
      git -c user.name='NBA archive' -c user.email='github-actions[bot]@users.noreply.github.com' commit -qm "Archive import results from run $GITHUB_RUN_ID" || exit 1
      git push origin "HEAD:refs/heads/$GITHUB_REF_NAME" || exit 75
    fi
    exit "$status"
  ) && result=0 || result=$?
  git worktree remove --force "$tmp/job"
  rmdir "$tmp"
  if [ "$result" -ne 75 ]; then exit "$result"; fi
done
echo "Concurrent pushes prevented publication; rerun on the current default branch" >&2
exit 1
