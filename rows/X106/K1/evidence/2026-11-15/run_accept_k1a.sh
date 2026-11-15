#!/bin/bash
set -e
cd "$(dirname "$0")"
PY=/home/user/cleverly-tmle/.venv/bin/python
$PY drive.py K1a bin:4:ate:0 100000 11 T1 --seed 301
$PY drive.py K1a bin:4:ate:0 10000 7 S --seed 302
$PY drive.py K1a bin:50:ate:0 300000 17 T2 --seed 303
echo DONE
