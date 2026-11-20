#!/bin/bash
# J2d acceptance on the final candidate (rev 11e, 6a6e88589): bitwise cand and cost.
HERE=$(cd "$(dirname "$0")" && pwd); WT=/tmp/claude-0/wt_j2d; P=/home/user/cleverly-tmle/.venv/bin/python
CELLS=$(grep '^CELLS=' $HERE/bitall.sh | cut -d'"' -f2)
bash $HERE/bitrun.sh cand $WT $HERE/bit-cand-11e.jsonl $CELLS > $HERE/bit-cand-11e.log 2>&1
$P $HERE/bitcompare.py $HERE/bit-base.jsonl $HERE/bit-cand-11e.jsonl > $HERE/bitcompare-11e.out
PYTHONPATH=$WT/src OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 $P $HERE/cost.py 100000 2>&1 | grep -v Warn > $HERE/cost-11e.out
echo done
