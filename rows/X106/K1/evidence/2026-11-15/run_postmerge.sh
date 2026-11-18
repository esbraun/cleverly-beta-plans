#!/bin/bash
# K1a post-merge check: main before K1a (b2cc2573) against main after #698 (96b09c65), 3 pairs each.
set -e
cd "$(dirname "$0")"
PY=/home/user/cleverly-tmle/.venv/bin/python
$PY drive.py K1a bin:50:ate:0 300000 3 post-M1 --trace --seed 501
$PY drive.py K1a bin:4:ate:0 100000 3 post-T1 --seed 502
echo DONE
