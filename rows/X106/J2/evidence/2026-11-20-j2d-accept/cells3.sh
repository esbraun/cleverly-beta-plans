#!/bin/bash
# J2d registered cells, third pass: the long-horizon studies (scenario-major, 100 replicates each) with
# J2D_CELLS_MAX=2, so each fit shape is recorded twice and its later replicates are skipped by the hook.
HERE=$(cd "$(dirname "$0")" && pwd)
WT=${J2D_WT:-/tmp/claude-0/wt_j2d}
P=/home/user/cleverly-tmle/.venv/bin/python
export J2D_CELLS_OUT=$HERE/cells.jsonl J2D_CELLS_MAX=2 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cd "$WT"
for s in long_horizon_categorical_ltmle long_horizon_ltmle long_horizon_sdr; do
  echo "== $s $(date -u +%H:%M:%S)"; OUT=/tmp/claude-0/scratch/cells-out/$s; mkdir -p $OUT
  J2D_STUDY=$s PYTHONPATH=$HERE/hook:$WT/src:$WT timeout 2400 $P -m tests.canonical.$s.regenerate --replicates 100 --jobs 1 --skip-properties --primary-only --allow-failures --skip-reference --output $OUT > $OUT/log3 2>&1
  echo "exit $? rows $(grep -c "\"study\": \"$s\"" "$J2D_CELLS_OUT")"
done
