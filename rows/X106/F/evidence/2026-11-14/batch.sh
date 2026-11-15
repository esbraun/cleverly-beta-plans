#!/bin/bash
# X106 part F acceptance batch, run in this order on an otherwise idle container.
cd "$(dirname "$0")"
P=/home/user/cleverly-tmle/.venv/bin/python
run() { echo "== $*"; timeout 5400 $P compare.py "$@" | tail -1; }
run f4c-overlap-100k accept 1.5 overlap 100000
run f4c-overlap-1m accept 1.5 overlap 1000000
run f4c-overlap-300k accept 1.5 overlap 300000
run f4c-overlap-three-arm-1m accept 1.5 overlap_three_arm 1000000
run f4c-overlap-10k small 1.10 overlap 10000
run f1c-influence-100k accept 1.25 influence 100000
run f1c-influence-1m accept 1.25 influence 1000000
run f1c-influence-300k accept 1.25 influence 300000
run f1c-influence-clustered-1m accept 1.25 influence_clustered 1000000
run f1c-influence-10k small 1.10 influence 10000
run f1a-influence-10k-limited small 1.10 influence 10000 '{"max_points": 2000}'
run f4e-balance-p5000 accept 1.5 balance_p5000 4000
run f4e-balance-p200-small small 1.10 balance_p200 4000
run f4f-balance-p200-page small 1.10 balance_p200 4000 '{"page": 1}'
run f2-curve-10k small 1.10 curve_effect 10000
run f2-curve-10k-limited small 1.10 curve_effect 10000 '{"max_rug_points": 2000}'
run f3-zipper-1k small 1.10 zipper_large 1000
run f3-zipper-1k-limited small 1.10 zipper_large 1000 '{"max_intervals": 500}'
echo "== display"; timeout 5400 $P display.py
echo "BATCH DONE"
