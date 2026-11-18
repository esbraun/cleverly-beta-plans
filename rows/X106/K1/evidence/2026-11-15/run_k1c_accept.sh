#!/bin/bash
# K1c (rev 3) acceptance: pair counts from the pilots (bands 10, fit 8 -> 10 at 100k; S 7), plus 3 descriptive 1m pairs.
set -e
cd "$(dirname "$0")"
PY=/home/user/cleverly-tmle/.venv/bin/python
C=bin:4:ate+att+atc+ey0+ey1+rr+or:1
$PY drive.py K1c $C 100000 10 K1c-A --seed 411
$PY drive.py K1c $C 10000 7 K1c-S --seed 412
$PY drive.py K1c $C 1000000 3 K1c-L --seed 413
echo DONE
