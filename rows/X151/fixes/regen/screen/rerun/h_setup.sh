#!/bin/bash
# h_setup.sh: worktrees, environment and checkpoint restore. Run once, and again after a restart.
. "$(dirname "$0")/h_env.sh"
set -euo pipefail
branch() {  # repository, start commit, local worktree, local branch name
  git -C "$1" fetch -q origin
  git -C "$1" worktree prune
  if ! git -C "$1" ls-remote --exit-code --heads origin "$BR" > /dev/null; then
    git -C "$1" push -q origin "$2:refs/heads/$BR"
  fi
  git -C "$1" fetch -q origin "+refs/heads/$BR:refs/remotes/origin/$BR"
  [ -d "$3" ] || git -C "$1" worktree add -q -B "$4" --track "$3" "origin/$BR"
}
branch "$REPO" "$RUN" "$R" "x151-rerun-$DIR"
branch "$PLANS" origin/main "$P" "x151-rerun-out-$DIR"
if [ "$(git -C "$R" rev-parse HEAD)" != "$RUN" ]; then echo "$R is not at RUN: finished already, or stop and report"; exit 1; fi
if [ -n "$(git -C "$R" status --porcelain)" ]; then
  # a stopped run had begun to copy its artifacts; the relaunch writes them again
  git -C "$R" checkout -q -- "tests/canonical/$DIR"
  git -C "$R" clean -fdq -- "tests/canonical/$DIR"
fi
[ -z "$(git -C "$R" status --porcelain)" ] || { echo "$R is dirty outside the study: stop and report"; exit 1; }
if [ -z "${NOVENV:-}" ]; then
  (cd "$R" && uv sync -q --frozen --extra dev --python 3.13)
  "$PY" "$HERE/stack_check.py" "$R" | tee "$W/stack.txt"
fi
if [ -n "$CK" ] && [ ! -f "$W/pushed" ] && ls "$P/$Q"/parts/*.tar.* > /dev/null 2>&1; then
  mkdir -p "$CK"
  for first in "$P/$Q"/parts/*.tar.aaa; do cat "${first%aaa}"* | tar -xf - -C "$CK"; done
  touch "$W/pushed"
fi
echo "set-up ok, $([ -n "$CK" ] && [ -d "$CK" ] && find "$CK" -type f | wc -l || echo 0) checkpoint files present"
