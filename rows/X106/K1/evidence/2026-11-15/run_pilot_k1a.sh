#!/bin/bash
set -e
cd "$(dirname "$0")"
PY=/home/user/cleverly-tmle/.venv/bin/python
$PY drive.py K1a bin:4:ate:0 100000 5 T1-pilot --seed 201
$PY drive.py K1a bin:4:ate:0 10000 5 S-pilot --seed 202
$PY drive.py K1a single:20 100000 3 T3 --seed 203
$PY drive.py K1a bin:50:ate:0 300000 5 T2-pilot --seed 204
