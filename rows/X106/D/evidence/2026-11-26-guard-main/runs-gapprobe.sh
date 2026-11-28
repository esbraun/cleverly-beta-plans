#!/bin/bash
# Gap probe, small: the default learner library on the binned route, at sizes a cell finishes in
# under an hour (the B 80, n 5,000 cell ran more than 3h50m, gap-5000.log).  Varies n at B 20 and
# B at n 1,000 and 2,000, to see whether predicted/peak keeps falling with the pooled rows.
set -u
E=$(dirname "$(readlink -f "$0")"); G="$E/../2026-11-25-j2d-recal/grid.py"
: "${MAIN:?set MAIN}"; PY=${PY:-python}
export PYTHONPATH="$MAIN/src" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
       VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
git -C "$MAIN" rev-parse HEAD > "$E/gapprobe-head.txt"
for n in 1000 1250 2000; do
  $PY "$G" $n "$E/gapprobe-$n.jsonl" "@$E/cases-gapprobe-$n.json" > "$E/gapprobe-$n.log" 2>&1 &
done
wait
