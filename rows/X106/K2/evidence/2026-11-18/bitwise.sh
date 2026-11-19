#!/bin/bash
# Untimed bitwise cells, one pair each at 2k, arm-order seed 431 (plan rev 2). Label bitwise2:
# rerun after the implementation review (harness findings 1-2; K2b at 20afa1a). The first
# run (label bitwise, K2b at ae7de2b, old harness) is kept in results.jsonl and bitwise.log.first.
set -u
D="/home/user/cleverly-tmle/.venv/bin/python drive.py"
for c in greedy greedy:patience ordered ordered_pc discrete lasso_default lasso learners derivative oat oat_per_arm greedy:arms=3 greedy:weights_missing greedy:nopenalty; do
  $D $c 2000 1 bitwise2 --arms base,k2b --seed 431
done
echo BITWISEDONE
