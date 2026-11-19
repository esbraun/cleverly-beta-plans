#!/bin/bash
# K2a pilots (plan rev 2): 5 pairs each, arm-order seeds 401 (A1) and 403 (N1).
set -u
D="/home/user/cleverly-tmle/.venv/bin/python drive.py"
$D greedy 100000 5 pilot --arms base,k2a --seed 401
$D greedy 10000 5 pilot --arms base,k2a --seed 403
echo PILOTDONE
