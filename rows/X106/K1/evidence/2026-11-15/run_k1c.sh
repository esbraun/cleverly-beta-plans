#!/bin/bash
# K1c (rev 3): main after #692 vs claude/x106-k1c-main. Pilots, then acceptance with the counts in $1.. if given.
set -e
cd "$(dirname "$0")"
PY=/home/user/cleverly-tmle/.venv/bin/python
$PY drive.py K1c bin:4:ate+att+atc+ey0+ey1+rr+or:1 100000 5 K1c-A-pilot --seed 401
$PY drive.py K1c bin:4:ate+att+atc+ey0+ey1+rr+or:1 10000 5 K1c-S-pilot --seed 402
echo DONE
