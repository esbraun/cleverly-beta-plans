#!/bin/bash
# X106 part F acceptance batch 3 (revision R2, see revision-r1.md).
cd "$(dirname "$0")"
P=/home/user/cleverly-tmle/.venv/bin/python
export CAND_WORKTREE=/home/user/wt-x106f-cand2
run() { echo "== $*"; timeout 5400 $P compare.py "$@" | tail -1; }
run f1c-influence-1m-r2 accept 1.25 influence 1000000
run f1c-influence-100k-r2 accept 1.25 influence 100000
run f1c-influence-300k-r2 accept 1.25 influence 300000
run f1c-influence-clustered-1m-r2 accept 1.25 influence_clustered 1000000
run f1c-influence-10k-r2 small 1.10 influence 10000
run f1a-influence-10k-limited-r2 small 1.10 influence 10000 '{"max_points": 2000}'
echo "BATCH3 DONE"
