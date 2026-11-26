#!/bin/bash
# Held-out cells for the default-library allowance (fitted on the gap probe cells at 28 to 80 bins,
# T 2, F 3): 160 bins at n 500 and 1,000; T 4; F 1 and F 10; sdr_mtp at 80 bins.  Each cell can run
# one to four hours with the default library.  One process per cell, so up to six run at once;
# grid.py resumes from an existing OUT, skipping finished cells.
set -u
E=$(dirname "$(readlink -f "$0")"); G="$E/../2026-11-25-j2d-recal/grid.py"
: "${MAIN:?set MAIN}"; PY=${PY:-python}
export PYTHONPATH="$MAIN/src" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
       VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
git -C "$MAIN" rev-parse HEAD > "$E/heldout-head.txt"
$PY "$E/split_cases.py" "$E"
for f in "$E"/heldout-case-*.json; do
  s=$(basename "$f" .json); n=${s#heldout-case-}; n=${n%%-*}
  $PY "$G" "$n" "$E/$s.jsonl" "@$f" > "$E/$s.log" 2>&1 &
done
wait
echo done
