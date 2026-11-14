#!/bin/bash
# X106 part F acceptance batch 2 (revision R1, see revision-r1.md).
cd "$(dirname "$0")"
P=/home/user/cleverly-tmle/.venv/bin/python
export CAND_WORKTREE=/home/user/wt-x106f-cand2
run() { echo "== $*"; timeout 5400 $P compare.py "$@" | tail -1; }
run f1c-influence-1m-r1 accept 1.25 influence 1000000
run f1c-influence-100k-r1 accept 1.25 influence 100000
run f1c-influence-300k-r1 accept 1.25 influence 300000
run f1c-influence-clustered-1m-r1 accept 1.25 influence_clustered 1000000
run f1c-influence-10k-r1 small 1.10 influence 10000
run f1a-influence-10k-limited-r1 small 1.10 influence 10000 '{"max_points": 2000}'
export PROBE_WARM_REPEATS=5 COMPARE_STAGE=construction_warm
run f4e-balance-p200-small-r1 small 1.10 balance_p200 4000
run f3-zipper-1k-r1 small 1.10 zipper_large 1000
echo "BATCH2 DONE"
