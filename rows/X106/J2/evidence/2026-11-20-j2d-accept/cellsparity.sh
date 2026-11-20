#!/bin/bash
# J2d rev 11d probe: the two parity studies need 500 replicates (their reference prefix).
HERE=$(cd "$(dirname "$0")" && pwd); WT=/tmp/claude-0/wt_j2d; P=/home/user/cleverly-tmle/.venv/bin/python
export J2D_CELLS_OUT=$HERE/cells-all.jsonl J2D_CELLS_MAX=2 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export HOME=/tmp/claude-0/scratch/home-j2d XDG_CACHE_HOME=/tmp/claude-0/scratch/home-j2d/.cache
cd $WT
for s in long_horizon_lmtp_parity long_horizon_ltmle_parity; do OUT=/tmp/claude-0/scratch/cellsall/$s
  J2D_STUDY=$s PYTHONPATH=$HERE/hook:$WT/src:$WT timeout 1800 $P -m tests.canonical.$s.regenerate --replicates 500 --jobs 1 --skip-properties --primary-only --allow-failures --skip-reference --output $OUT > $OUT/log2 2>&1
  echo "$s exit $? rows $(grep -c "\"study\": \"$s\"" $J2D_CELLS_OUT) refusals $(grep -c LongitudinalMemoryError $OUT/log2)" >> $HERE/cellsall.log
done
