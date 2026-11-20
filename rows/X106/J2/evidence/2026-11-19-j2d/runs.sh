#!/bin/sh
# J2d stage 0, as run on main 2e52eb6 (worktree /tmp/claude-0/wt_post), cloud class, threads at 1.
# Each grid appends to its JSONL; the copies here carry a grid- prefix.
export PYTHONPATH=$WT/src OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
PY=python
$PY grid.py 20000 grid-20k.jsonl                         # first pass, no warm-up (record only)
$PY grid2.py 5000 g5.jsonl extra hz_point hz_back hz_path
$PY grid2.py 5000 g5.jsonl im
$PY grid2.py 2000 g2.jsonl im extra hz_point
$PY grid2.py 20000 g20.jsonl                             # hz_back stopped by its time limit at T 8
$PY grid2.py 100000 g100.jsonl im extra hz_point hz_path hz_back   # time limit inside hz_back
$PY grid2.py 20000 p20.jsonl hz_path
$PY grid2.py 100000 p100.jsonl hz_path
$PY grid3.py 5000 v5.jsonl; $PY grid3.py 20000 v20.jsonl
for N in 5000 20000 100000; do $PY grid4.py $N h$N.jsonl; done
for N in 5000 20000 100000; do $PY grid5.py $N w$N.jsonl; done
$PY workers.py 100000 workers-100k.jsonl
$PY fit2.py constants.json grid-g2.jsonl grid-g5.jsonl grid-g20.jsonl grid-g100.jsonl grid-h5000.jsonl \
    grid-h20000.jsonl grid-h100000.jsonl grid-p20.jsonl grid-p100.jsonl grid-w5000.jsonl grid-w20000.jsonl \
    grid-v5.jsonl grid-v20.jsonl > fit2.out
$PY pathcheck.py grid-g5.jsonl grid-p20.jsonl grid-p100.jsonl > pathcheck.out
