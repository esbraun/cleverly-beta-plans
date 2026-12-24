#!/bin/bash
# h_finish.sh "fix"|"invalidated": commit the finished record, red or green, and push it.
. "$(dirname "$0")/h_env.sh"
set -euo pipefail
reason=${1:?give the reason, fix or invalidated}
[ -f "$DONE" ] || { echo "not finished"; exit 1; }
rc=$(cat "$DONE")
bash "$HERE/h_push.sh"
[ -f "$O/manifest.json" ] || { echo "rc=$rc and no manifest: the run failed. Nothing committed. Report it"; exit 1; }
cd "$R"
git add -A "tests/canonical/$DIR"
git diff --cached --quiet && { echo "the run copied nothing: report it"; exit 1; }
git commit -qm "Regenerate $DIR at ${RUN:0:12} (X313: $reason)"
git push -q origin "HEAD:refs/heads/$BR"
echo "pushed $(git rev-parse HEAD) to $BR, rc=$rc (non-zero with a manifest is a red verdict)"
