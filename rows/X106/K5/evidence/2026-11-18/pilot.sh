#!/bin/bash
# Plan rev 2.1 pilots: 5 pairs per cell; they size n and do not count.
D="/home/user/cleverly-tmle/.venv/bin/python drive.py"
$D default2 100000 5 pilot --arms base,cand --seed 501
$D default5 100000 5 pilot --arms base,cand --seed 503
$D default2 10000 5 pilot --arms base,cand --seed 505
$D bspline 100000 5 pilot --arms base,cand --seed 507
$D fixed 100000 5 pilot --arms base,cand --seed 509
$D default2 1000000 5 pilot --arms base,cand --seed 510 --budget 600
echo PILOTDONE
