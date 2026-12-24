#!/bin/bash
# h_run.sh: the study's one run. Started by h_start.sh.
. "$(dirname "$0")/h_env.sh"
cd "$R" || exit 1
drive() { echo "+ $*" >> "$LOG"; "$PY" -u -m "$@" >> "$LOG" 2>&1; }
rm -rf "$O"; mkdir -p "$O"                       # a declared run refuses a used --output; the checkpoints are in CK
drive tests.canonical.$DIR.regenerate --output "$O" --jobs "$JOBS"
echo $? > "$DONE"
