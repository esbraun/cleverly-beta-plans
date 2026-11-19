#!/bin/bash
# K1a memory cells: 3 traced runs per arm (pairs), deterministic tracemalloc peaks.
set -e
cd "$(dirname "$0")"
PY=/home/user/cleverly-tmle/.venv/bin/python
$PY drive.py K1a bin:50:ate:0 300000 3 M1 --trace --seed 101
$PY drive.py K1a bin:4:ate:0 1000000 3 M2 --trace --seed 102
$PY drive.py K1a arms4:20 100000 3 M3 --trace --seed 103
$PY drive.py K1a cde:20 100000 3 M4 --trace --seed 104
