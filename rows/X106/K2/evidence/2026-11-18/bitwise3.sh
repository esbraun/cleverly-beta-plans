#!/bin/bash
# Untimed bitwise cells against K2a alone (acceptance review minor 1): one pair each at 2k,
# arm-order seed 432, baseline against K2a at 075ac8b. Same 14 cases as bitwise2.
set -u
D="/home/user/cleverly-tmle/.venv/bin/python drive.py"
for c in greedy greedy:patience ordered ordered_pc discrete lasso_default lasso learners derivative oat oat_per_arm greedy:arms=3 greedy:weights_missing greedy:nopenalty; do
  $D $c 2000 1 bitwise3 --arms base,k2a --seed 432
done
echo BITWISEDONE
