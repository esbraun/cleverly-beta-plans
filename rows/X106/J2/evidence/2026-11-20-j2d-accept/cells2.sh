#!/bin/bash
# J2d registered cells, second pass: the studies cells.sh could not start (reference prefixes need 100 replicates;
# two studies refuse --skip-reference). Run under a 10-minute timeout: the hook records fits as they happen.
HERE=$(cd "$(dirname "$0")" && pwd)
WT=${J2D_WT:-/tmp/claude-0/wt_j2d}
P=/home/user/cleverly-tmle/.venv/bin/python
export J2D_CELLS_OUT=$HERE/cells.jsonl OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cd "$WT"
run() { s=$1; shift; echo "== $s $(date -u +%H:%M:%S)"; OUT=/tmp/claude-0/scratch/cells-out/$s; mkdir -p $OUT
  J2D_STUDY=$s PYTHONPATH=$HERE/hook:$WT/src:$WT timeout 600 $P -m tests.canonical.$s.regenerate --jobs 1 --skip-properties --primary-only --allow-failures --output $OUT "$@" > $OUT/log2 2>&1
  echo "exit $? rows $(grep -c "\"study\": \"$s\"" "$J2D_CELLS_OUT")"; }
for s in long_horizon_categorical_ltmle long_horizon_ltmle long_horizon_sdr; do run $s --replicates 100 --skip-reference; done
run npcausal_longitudinal_incremental --replicates 2
run weighted_lmtp_ltmle --replicates 2
