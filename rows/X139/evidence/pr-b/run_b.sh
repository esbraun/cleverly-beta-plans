#!/usr/bin/env bash
# X139 PR B performance cells. Usage: run_b.sh <group>   (group: side | alone | fix)
# Each cell writes <name>.json; a cell with a .started marker but no .json was killed (out of
# memory or a restart) and is recorded as such and skipped, never rerun with other settings.
set -u
OUT=${OUT:-/tmp/x139b/out/perf}
P=${PLANS:-$HOME/cleverly-beta-plans}/rows/X139/evidence/pr-b/perf_b.py
PY=${PY:-$HOME/cleverly-tmle/.venv/bin/python}
mkdir -p "$OUT"
cell() {  # cell <name> <tree> <args...>
  local name=$1 tree=$2; shift 2
  if [ -f "$OUT/$name.json" ]; then echo "skip $name (done)"; return; fi
  if [ -f "$OUT/$name.started" ]; then
    echo "skip $name (started before, no result: killed)"; [ -f "$OUT/$name.killed" ] || date -u > "$OUT/$name.killed"; return
  fi
  date -u > "$OUT/$name.started"
  echo "start $name $(date -u +%T)"
  (cd "/tmp/x139b/$tree" && env PYTHONPATH="/tmp/x139b/$tree/src:/tmp/x139b/$tree" "$PY" "$P" one "$@" --out "$OUT/$name.json")
  echo "exit $name $? $(date -u +%T)" | tee -a "$OUT/exits.txt"
}
G=$((64 << 30))
case "$1" in
side)  # beside the equivalence run (Part 1): memory-light or long cells
  for n in 300 2000; do for p in 2 50; do
    cell "L4-n$n-p$p-whole" cand L4 --n $n --p $p --trace --budget $G
    cell "L4-n$n-p$p-stream" cand L4 --n $n --p $p --trace --force-stream
  done; done
  cell L2-base base L2
  cell L5-cand cand L5 --budget $((8 << 30))
  ;;
alone)  # after Part 1, nothing else running: the timed cells
  for r in 1 2 3; do
    if [ $((r % 2)) -eq 1 ]; then o="base cand"; else o="cand base"; fi
    for arm in $o; do cell "L1-$arm-$r" $arm L1 --budget $G; done
  done
  cell L2-cand cand L2
  cell L2s-cand cand L2s
  cell L2s-cand-traced cand L2s --trace
  cell L3-cand cand L3 --budget $G
  cell L3-cand-traced cand L3 --trace
  ;;
fix)  # after the L4 fix (runner brief B, Part 3): the traced cells on the fixed tree
  for n in 300 2000; do for p in 2 50; do
    cell "L4-n$n-p$p-whole" fix L4 --n $n --p $p --trace --budget $G
    cell "L4-n$n-p$p-stream" fix L4 --n $n --p $p --trace --force-stream
  done; done
  cell L3-fix-traced fix L3 --trace
  ;;
esac
