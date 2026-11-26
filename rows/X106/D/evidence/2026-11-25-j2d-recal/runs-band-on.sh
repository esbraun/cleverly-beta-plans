#!/bin/bash
# The band-on twins (sim=True) of the band cells in cases-N.json, for band_check.py (rev 11e rule).
set -u
E=$(dirname "$(readlink -f "$0")")
: "${CAND:?set CAND}"; PY=${PY:-python}
export PYTHONPATH="$CAND/src" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for n in 2000 5000 20000; do
  $PY "$E/grid.py" $n "$E/band-on-$n.jsonl" "@$E/cases-band-on-$n.json" > "$E/band-on-$n.log" 2>&1 &
done
wait
