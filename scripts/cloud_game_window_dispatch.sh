#!/usr/bin/env bash
# Emit only nonempty, newly due or bounded retry game batches to the already connected draft PR.
# Never alter main, open a PR, force push or trigger an empty ChatGPT call.
set -euo pipefail
branch=automation/nba-game-window-events
tmp=$(mktemp -d)
cleanup() {
  git worktree remove --force "$tmp/main" >/dev/null 2>&1 || true
  git worktree remove --force "$tmp/dispatch" >/dev/null 2>&1 || true
  rm -rf "$tmp"
}
trap cleanup EXIT
# Resolve both remote branch refs to concrete commits before creating either worktree.
# FETCH_HEAD is shared by worktrees and is ambiguous after a multi-ref fetch.
git fetch -q --no-tags origin "refs/heads/$GITHUB_REF_NAME:refs/remotes/origin/$GITHUB_REF_NAME" "refs/heads/$branch:refs/remotes/origin/$branch"
main_sha=$(git rev-parse --verify "refs/remotes/origin/$GITHUB_REF_NAME^{commit}")
dispatch_sha=$(git rev-parse --verify "refs/remotes/origin/$branch^{commit}")
git worktree add --quiet --detach "$tmp/main" "$main_sha"
git worktree add --quiet --detach "$tmp/dispatch" "$dispatch_sha"
(
  cd "$tmp/main"
  python scripts/game_window_dispatch.py --previous "$tmp/dispatch/jobs/chatgpt-dispatch.json" --output "$tmp/batch.json" --report "$GITHUB_WORKSPACE/reports/automation/dispatch-reconciliation.json"
)
if [ ! -f "$tmp/batch.json" ]; then exit 0; fi
cp "$tmp/batch.json" "$tmp/dispatch/jobs/chatgpt-dispatch.json"
git -C "$tmp/dispatch" add jobs/chatgpt-dispatch.json
git -C "$tmp/dispatch" -c user.name='NBA research dispatch' -c user.email='github-actions[bot]@users.noreply.github.com' commit -qm "Dispatch due NBA research batch from run $GITHUB_RUN_ID"
git -C "$tmp/dispatch" push origin "HEAD:refs/heads/$branch"
git -C "$tmp/dispatch" fetch -q --no-tags origin "refs/heads/$branch"
# A successful transport is not a research receipt.
git -C "$tmp/dispatch" show FETCH_HEAD:jobs/chatgpt-dispatch.json | cmp - "$tmp/batch.json"
echo "Remote batch verified. Awaiting external AI and eligible receipts."
