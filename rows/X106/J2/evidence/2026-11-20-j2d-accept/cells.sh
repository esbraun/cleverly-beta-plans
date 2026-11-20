#!/bin/bash
# J2d registered cells (plan rev 8 "Registered cells"): every registered study whose fits reach LTMLE, SDR or
# IPSI, one replicate at its declared n, run with the candidate and a hook that records each guarded fit's
# prediction and then runs the guard as usual (two replicates, the harness minimum). Output: cells.jsonl (one row per guarded fit).
HERE=$(cd "$(dirname "$0")" && pwd)
WT=${J2D_WT:-/tmp/claude-0/wt_j2d}
P=/home/user/cleverly-tmle/.venv/bin/python
export J2D_CELLS_OUT=$HERE/cells.jsonl OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cd "$WT"
for d in $(grep -l "LTMLE\|SDR\b\|IPSI\|longitudinal" tests/canonical/*/regenerate.py | xargs -n1 dirname); do
  s=$(basename $d)
  grep -q "\"study\": \"$s\"" "$J2D_CELLS_OUT" 2>/dev/null && continue
  echo "== $s $(date -u +%H:%M:%S)"
  OUT=/tmp/claude-0/scratch/cells-out/$s; mkdir -p $OUT
  extra=""; $P -c "import sys" ; grep -q "Reference(" $d/regenerate.py && extra="--skip-reference"
  J2D_STUDY=$s PYTHONPATH=$HERE/hook:$WT/src:$WT timeout 1200 $P -m tests.canonical.$s.regenerate --replicates 2 --jobs 1 --skip-properties --primary-only --allow-failures --output $OUT $extra > $OUT/log 2>&1
  echo "exit $? rows $(grep -c "\"study\": \"$s\"" "$J2D_CELLS_OUT" 2>/dev/null)"
done
