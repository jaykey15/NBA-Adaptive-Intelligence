#!/usr/bin/env bash
# Preserve original retrieval times if an inbox import publishes during capture.
set -euo pipefail
git fetch -q origin "$GITHUB_REF_NAME"
git checkout -q --detach FETCH_HEAD
args=(--burst-minutes "${BURST_MINUTES:-0}")
if [ "${RUN_HISTORICAL_PROBE:-false}" = "true" ]; then args+=(--probe); fi
python scripts/archive_result_recovery.py --apply
code=0
python scripts/courtside.py "${args[@]}" || code=$?
if [ "$code" -ne 0 ] && [ "$code" -ne 2 ]; then exit "$code"; fi
# Exit 2 is partial schedule coverage, not a failed archive. Only allow the
# next dispatch step after archive validation and successful publication.
# The dispatcher independently filters stale/missing books and active leases.
finish_archive() {
  if [ "$code" -eq 2 ]; then
    echo "::warning::Partial schedule coverage; only verified fresh date books may be dispatched."
  fi
  exit 0
}
python scripts/archive_result_recovery.py --apply
# Cheap read-only shadow comparison; no new polling or LLM calls.
python scripts/v202p0_shadow_review.py || echo 'Shadow review blocked; formal archive unaffected' >&2
# Separate descriptive comparisons; no additional network/model calls.
python scripts/unscored_live.py || echo '::warning::Unscored comparison failed; formal archive unaffected' >&2
python scripts/nba.py check
python scripts/check_courtside.py
git add -A -- .
if git diff --cached --quiet; then finish_archive; fi
git config user.name 'NBA research operations'
git config user.email 'github-actions[bot]@users.noreply.github.com'
git commit -qm "Record NBA schedule and observation batch from run $GITHUB_RUN_ID"
for attempt in 1 2 3; do
  if git push -q origin "HEAD:refs/heads/$GITHUB_REF_NAME"; then
    # Read back the published baseline before dispatch; do not wait for the next scheduled tick.
    if git fetch -q origin "$GITHUB_REF_NAME" && python scripts/confirm_quantitative_receipts.py; then
      if [ -n "$(git ls-files --others --exclude-standard warehouse/quant_receipts)" ]; then
      git add -- warehouse/quant_receipts
      if ! git diff --cached --quiet; then
        git commit -qm "Confirm independently published quantitative baselines"
        git push -q origin "HEAD:refs/heads/$GITHUB_REF_NAME" || echo "::warning::Quantitative receipt publication raced; next archive will retry."
      fi
      fi
    else
      echo "::warning::Quantitative readback failed; formal archive and dispatch unaffected."
    fi
    finish_archive
  fi
  git fetch -q origin "$GITHUB_REF_NAME"
  if ! git merge --no-commit --no-ff FETCH_HEAD; then
    while IFS= read -r -d '' file; do
      case "$file" in
        reports/automation/matchups/*)
          if git cat-file -e ":2:$file" 2>/dev/null; then git checkout --ours -- "$file" && git add -- "$file"; else git rm -f -- "$file"; fi ;;
        SYSTEM_STATE.json|calibration/latest.json|reports/context_index.json|reports/evaluation.json|reports/performance.json|reports/latest.md|reports/quality.json|reports/rule-trials.json|reports/independent-checks.json|daily/*|dashboard/*|jobs/????-??-??.json|live/evaluation/latest.json|reports/automation/handoff.json|reports/automation/reliability.json|reports/market/live_dynamic_v185.json|reports/market/prospective.json|reports/quantitative/latest.json|reports/quantitative/game_mart.json|warehouse/research_index.json|reports/blowout/latest.json|reports/evidence/latest.json|reports/warehouse/longitudinal.json|warehouse/index.json)
          git checkout --ours -- "$file" && git add -- "$file" ;;
        *) echo "Diverging source record requires reconciliation: $file" >&2; exit 1 ;;
      esac
    done < <(git diff --name-only --diff-filter=U -z)
  fi
  python scripts/reindex_courtside.py
  python scripts/nba.py check
  python scripts/check_courtside.py
  git add -A -- .
  git commit -qm 'Reconcile private archive with concurrent changes'
done
exit 1
