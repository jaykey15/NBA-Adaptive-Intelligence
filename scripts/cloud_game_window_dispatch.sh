#!/usr/bin/env bash
# Emit only nonempty, newly due game batches to the already connected draft PR.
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
git fetch -q origin "refs/heads/$GITHUB_REF_NAME" "refs/heads/$branch:refs/remotes/origin/$branch"
git worktree add --quiet --detach "$tmp/main" FETCH_HEAD
# FETCH_HEAD may list both refs. Explicitly select the current main remote SHA.
git fetch -q origin "refs/heads/$GITHUB_REF_NAME"
git -C "$tmp/main" checkout -q --detach FETCH_HEAD
git worktree add --quiet --detach "$tmp/dispatch" "refs/remotes/origin/$branch"
(
  cd "$tmp/main"
  python scripts/game_window_dispatch.py --previous "$tmp/dispatch/jobs/chatgpt-dispatch.json" --output "$tmp/batch.json"
)
if [ ! -f "$tmp/batch.json" ]; then exit 0; fi
cp "$tmp/batch.json" "$tmp/dispatch/jobs/chatgpt-dispatch.json"
git -C "$tmp/dispatch" add jobs/chatgpt-dispatch.json
git -C "$tmp/dispatch" -c user.name='NBA research dispatch' -c user.email='github-actions[bot]@users.noreply.github.com' commit -qm "Dispatch due NBA research batch from run $GITHUB_RUN_ID"
git -C "$tmp/dispatch" push origin "HEAD:refs/heads/$branch"
