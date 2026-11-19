#!/bin/bash
# J2g post-merge: main 8e339be (#724 merged) against its first parent 8950d56, path_tfix_t12 10k, one traced pair.
cd "$(dirname "$0")"
P=/home/user/cleverly-tmle/.venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
$P make_sentinels.py J2g-post /tmp/claude-0/wt_m1 /tmp/claude-0/wt_m2
export J2_BASE=/tmp/claude-0/wt_m1 J2_CAND=/tmp/claude-0/wt_m2 J2_SENTINELS=$PWD/sentinels-J2g-post.json
$P drive.py path_tfix_t12 10000 1 post-traced --trace --seed 213 --out postmerge.jsonl > postmerge.log 2>&1
