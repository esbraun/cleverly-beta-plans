#!/bin/bash
# K2a acceptance (plan rev 2.1): A1 n = 8 and N1 n = 7 from the pilot by the 2.2 rule;
# then descriptive cells D1-D5 (3 pairs each) and the K2b-over-K2a 10k rerun.
set -u
D="/home/user/cleverly-tmle/.venv/bin/python drive.py"
$D greedy 100000 8 accept --arms base,k2a --seed 411
$D greedy 10000 7 accept --arms base,k2a --seed 413
$D greedy 300000 3 desc --arms base,k2a --seed 421
$D greedy 1000000 3 desc --arms base,k2a --seed 422 --budget 900
$D lasso_default 100000 3 desc --arms base,k2a --seed 423 --budget 600
$D greedy:p=10 100000 3 desc --arms base,k2a --seed 424
$D greedy:arms=3 100000 3 desc --arms base,k2a --seed 425
$D greedy 10000 3 desc --arms k2a,k2b --seed 426
echo ACCEPTDONE
# Rerun of the K2b 10k cell after the K2b sentinel fix (the seed-426 run above checked the
# pre-rename field name, so its isolation flag reads false). Label desc2, seed 427.
# $D greedy 10000 3 desc2 --arms k2a,k2b --seed 427
