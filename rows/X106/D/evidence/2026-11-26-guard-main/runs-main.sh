#!/bin/bash
# X106 D follow-up: rerun every J2d rev 9 case of the longitudinal guard families that part D did
# not refit (ltmle, sdr, ipsi, hazard_*, the classifier families) on current main, plus a gap probe
# of the default learner library on the binned route (B 80 and 320 at n 5,000; B 20 and 80 at
# n 20,000).  Traced peaks do not depend on machine load, so the shards run in parallel; the 100k
# shard runs alone afterwards.  grid.py (the D recal copy) resumes from an existing OUT.
# Usage: MAIN=<cleverly-tmle checkout at main> PY=<python with cleverly deps> ./runs-main.sh
set -u
E=$(dirname "$(readlink -f "$0")"); G="$E/../2026-11-25-j2d-recal/grid.py"
: "${MAIN:?set MAIN}"; PY=${PY:-python}
export PYTHONPATH="$MAIN/src" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
       VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
git -C "$MAIN" rev-parse HEAD > "$E/main-head.txt"
$PY -c "import cleverly, sys; print(cleverly.__file__); sys.exit(0 if cleverly.__file__.startswith('$MAIN') else 1)" || { echo "wrong cleverly"; exit 1; }
for n in 2000 5000 20000; do
  $PY "$G" $n "$E/grid-$n.jsonl" "@$E/cases-$n.json" > "$E/grid-$n.log" 2>&1 &
done
$PY "$G" 5000 "$E/gap-5000.jsonl" "@$E/cases-gap-5000.json" > "$E/gap-5000.log" 2>&1 &
wait
$PY "$G" 100000 "$E/grid-100000.jsonl" "@$E/cases-100000.json" > "$E/grid-100000.log" 2>&1
$PY "$G" 20000 "$E/gap-20000.jsonl" "@$E/cases-gap-20000.json" > "$E/gap-20000.log" 2>&1
echo done
