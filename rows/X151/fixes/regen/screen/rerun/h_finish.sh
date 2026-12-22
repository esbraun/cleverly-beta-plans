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
if [ -n "$SHARED" ]; then
  cp -r "$made/." "tests/canonical/$DIR/"
  # a conditional file (failures.csv) that this run did not write stays from the old record: name it
  for f in $(git ls-files "tests/canonical/$DIR"); do
    case $f in *.csv | *.csv.gz | *.parquet) [ -f "$made/${f#tests/canonical/$DIR/}" ] || echo "not rewritten by this run, report it: $f" ;; esac
  done
fi
if [ "$DIR" = omitted_variable_bound_plugin ]; then
  [ "$rc" != 26 ] && [ -f "$W/x26/reading.csv" ] || { echo "the x26 diagnostic failed: nothing committed, report it"; exit 1; }
  cp "$W/x26/rows.csv.gz" "$W/x26/reading.csv" "$X26/" && git add "$X26"
fi
git add -A "tests/canonical/$DIR"
git diff --cached --quiet && { echo "the run copied nothing: report it"; exit 1; }
git commit -qm "Regenerate $DIR at ${RUN:0:12} (X151 F5: $reason)"
git push -q origin "HEAD:refs/heads/$BR"
echo "pushed $(git rev-parse HEAD) to $BR, rc=$rc (non-zero with a manifest is a red verdict)"
