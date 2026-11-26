#!/bin/bash
# X106 D: refit of the J2d continuous-density families on the part D candidate (in-place hazard
# table lowers the binned peaks).  Re-runs every continuous, non-classifier case that completed in
# J2d rev 9 (cases-N.json, family kept per case) on the candidate code.  Traced peaks
# (tracemalloc) do not depend on machine load, so shards at n 2,000, 5,000 and 20,000 run in
# parallel; the 100k shard runs alone afterwards.  grid.py resumes from an existing OUT.
# Usage: CAND=<cleverly-tmle checkout at claude/x106-part-d> PY=<python with cleverly deps> ./runs.sh
set -u
E=$(dirname "$(readlink -f "$0")")
: "${CAND:?set CAND}"; PY=${PY:-python}
export PYTHONPATH="$CAND/src" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
       VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
git -C "$CAND" rev-parse HEAD > "$E/candidate-head.txt"
$PY -c "import cleverly, sys; print(cleverly.__file__); sys.exit(0 if cleverly.__file__.startswith('$CAND') else 1)" || { echo "wrong cleverly"; exit 1; }
for n in 2000 5000 20000; do
  $PY "$E/grid.py" $n "$E/grid-$n.jsonl" "@$E/cases-$n.json" > "$E/grid-$n.log" 2>&1 &
done
wait
$PY "$E/grid.py" 100000 "$E/grid-100000.jsonl" "@$E/cases-100000.json" > "$E/grid-100000.log" 2>&1
echo done
