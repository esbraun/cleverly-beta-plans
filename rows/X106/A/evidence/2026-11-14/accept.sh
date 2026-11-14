#!/bin/bash
# X106 part A acceptance runs (fresh pairs; pilot pairs excluded) and A4 rev-2 pilots.
set -u
D="/home/user/cleverly-tmle/.venv/bin/python drive.py"
$D a4:20 1000000 3 trace-r2 --trace --seed 2
$D a4:20 1000000 5 pilot-r2 --seed 3
$D a4:20 10000 5 pilot-r2 --seed 4
$D a4:100 100000 5 stress-r2 --seed 5
$D a4:20:dup 100000 1 bitwise-r2 --seed 6
$D a1 100000 7 accept --seed 11
$D a1sat 100000 7 accept --seed 12
$D a1 10000 7 accept --seed 13
$D a3k:unique 1000000 8 accept --seed 14
$D a3p 1000000 7 accept --seed 15
$D a3p 10000 7 accept --seed 16
echo ALLDONE
