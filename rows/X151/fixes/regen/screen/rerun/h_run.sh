#!/bin/bash
# h_run.sh: the study's one run. Started by h_start.sh.
. "$(dirname "$0")/h_env.sh"
cd "$R" || exit 1
drive() { echo "+ $*" >> "$LOG"; "$PY" -u -m "$@" >> "$LOG" 2>&1; }
M=tests.canonical.$DIR.regenerate
case $DIR in
  continuous_time_longitudinal)   # each shard resumes only into its own --output, so O is kept
    rc=0
    for i in 1 2 3; do
      [ -f "$O/$i.done" ] && continue
      mkdir -p "$O/$i"
      drive $M --output "$O/$i" --jobs "$JOBS" --shard $i/3 && touch "$O/$i.done" || { rc=1; break; }
    done
    if [ $rc = 0 ]; then
      # --fresh clears only the joined copy a killed merge left, which the driver refuses otherwise
      rm -rf "$W/merged"; mkdir -p "$W/merged"
      drive $M --output "$W/merged" --jobs "$JOBS" --fresh --merge "$O/1" "$O/2" "$O/3"; rc=$?
    fi ;;
  few-cluster-confirm)
    rm -rf "$O"; mkdir -p "$O"
    drive tests.studies.few_cluster_confirm run --output "$O" --jobs "$JOBS" \
      && drive tests.studies.few_cluster_confirm summarize --output "$O"; rc=$? ;;
  *)                              # a declared run refuses a used --output; the checkpoints are in CK
    rm -rf "$O"; mkdir -p "$O"
    drive $M --output "$O" --jobs "$JOBS" $FLAGS; rc=$?
    if [ "$DIR" = omitted_variable_bound_plugin ] && [ -f "$O/manifest.json" ]; then
      rm -rf "$W/x26"; mkdir -p "$W/x26"
      drive tests.diagnostics.x26_crossfit_bias.run --output "$W/x26" --jobs "$JOBS" || rc=26
    fi ;;
esac
echo $rc > "$DONE"
