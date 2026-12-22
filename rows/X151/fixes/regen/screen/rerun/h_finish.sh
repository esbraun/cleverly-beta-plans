#!/bin/bash
# h_finish.sh "fix"|"invalidated": commit the finished record, red or green, and push it.
. "$(dirname "$0")/h_env.sh"
set -euo pipefail
reason=${1:?give the reason, fix or invalidated}
[ -f "$DONE" ] || { echo "not finished"; exit 1; }
rc=$(cat "$DONE")
bash "$HERE/h_push.sh"
if [ "$DIR" = few-cluster-confirm ]; then echo "results pushed to $BR in the plans repository, rc=$rc"; exit 0; fi
made=$O; [ "$DIR" = continuous_time_longitudinal ] && made=$W/merged
[ -f "$made/manifest.json" ] || { echo "rc=$rc and no manifest: the run failed. Nothing committed. Report it"; exit 1; }
cd "$R"
if [ "$DIR" = tmle_mar_arm_indexed_cvtmle ]; then cp -r "$made/." "tests/canonical/$DIR/"; fi   # the shared form copies nothing itself
git add -A "tests/canonical/$DIR"
git diff --cached --quiet && { echo "the run copied nothing: report it"; exit 1; }
git commit -qm "Regenerate $DIR at ${RUN:0:12} (X151 F5: $reason)"
git push -q origin "HEAD:refs/heads/$BR"
echo "pushed $(git rev-parse HEAD) to $BR, rc=$rc (non-zero with a manifest is a red verdict)"
