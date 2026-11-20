#!/bin/bash
# J2d acceptance on the final candidate (rev 11c, 98082ffa5): bitwise cand again, cost, the two bins studies.
HERE=$(cd "$(dirname "$0")" && pwd); WT=/tmp/claude-0/wt_j2d; P=/home/user/cleverly-tmle/.venv/bin/python
CELLS=$(grep '^CELLS=' $HERE/bitall.sh | cut -d'"' -f2)
bash $HERE/bitrun.sh cand $WT $HERE/bit-cand-final.jsonl $CELLS > $HERE/bit-cand-final.log 2>&1
PYTHONPATH=$WT/src OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 $P $HERE/cost.py 100000 2>&1 | grep -v Warn > $HERE/cost-final.out
cd $WT; rm -f $HERE/cells-final.jsonl
for s in longitudinal_mtp longitudinal_sdr; do OUT=/tmp/claude-0/scratch/cells-out/f-$s; mkdir -p $OUT
  J2D_CELLS_OUT=$HERE/cells-final.jsonl J2D_STUDY=$s OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=$HERE/hook:$WT/src:$WT timeout 900 $P -m tests.canonical.$s.regenerate --replicates 2 --jobs 1 --skip-properties --primary-only --allow-failures --output $OUT --skip-reference > $OUT/log 2>&1; done
echo done
