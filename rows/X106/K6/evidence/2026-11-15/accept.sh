#!/bin/bash
# X106 K6 acceptance (comparison plan rev 2.1): acceptance cells, nonregression, descriptive and untimed bitwise cells.
set -u
P=/home/user/cleverly-tmle/.venv/bin/python
cd "$(dirname "$0")"
$P drive.py kern 100000 7 accept --seed 61
$P drive.py pub 100000 7 accept --seed 63
$P drive.py pub 10000 7 accept --seed 65
$P drive.py pub 300000 3 descriptive --seed 66
$P drive.py pub 1000000 3 descriptive --seed 67
for c in point cluster curveband; do $P drive.py $c 10000 1 bitwise --seed 68; done
echo accept-done
