#!/bin/bash
# X106 K6 pilot: 5 pairs per acceptance and nonregression cell (seeds per comparison plan rev 2).
set -u
P=/home/user/cleverly-tmle/.venv/bin/python
cd "$(dirname "$0")"
$P drive.py kern 100000 5 pilot --seed 51
$P drive.py pub 100000 5 pilot --seed 53
$P drive.py pub 10000 5 pilot --seed 55
echo pilot-done
