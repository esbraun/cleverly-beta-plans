#!/usr/bin/env bash
# Commit and push the pilot's checkpoints to the run branch. Run from anywhere inside the plans repo.
# TRAILERS: the runner session's commit trailer lines (attribution), passed in the environment.
# RESULTS_BRANCH: the branch to push to (default claude/project-thread-vt4nh2-a3-run; cell B's
# restart uses claude/project-thread-vt4nh2-a3-run-b).
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
git add -f rows/X130/a3-pilot/results
if git diff --cached --quiet; then
  echo "nothing new to push"
  exit 0
fi
git commit -q -m "X130 A3 pilot: results checkpoint $(date -u +%Y-%m-%dT%H:%MZ)" -m "${TRAILERS:-}"
git push -q origin "HEAD:${RESULTS_BRANCH:-claude/project-thread-vt4nh2-a3-run}"
git log -1 --format=%H
