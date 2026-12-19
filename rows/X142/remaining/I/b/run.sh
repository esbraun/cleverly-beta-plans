#!/bin/bash
# X142 I-b grid, in order: heavy alone (smallest first), mid on two drivers, the rest on three.
# Each phase ends with one single-driver pass that retries a cell that failed once.
# Usage: EXPECT_COMMIT=<cleverly-tmle commit> PYTHONPATH=<cleverly-tmle>/src bash run.sh
set -u
cd "$(dirname "$0")"
: "${EXPECT_COMMIT:?set EXPECT_COMMIT to the commit named in the brief}"
export EXPECT_COMMIT
phase() {  # phase DRIVERS SET...
  local drivers=$1; shift
  for i in $(seq "$drivers"); do python run.py "$@" > "driver-$1-$i.log" 2>&1 & sleep 5; done
  wait
  python run.py "$@" > "driver-$1-pass2.log" 2>&1
}
python run.py --reset
ORDER=ascending phase 1 heavy
phase 2 mid
phase 3 jobs rss scale width rerun
