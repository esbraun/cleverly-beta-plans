#!/bin/bash
# X106 G4 pilots: 5 pairs per acceptance and nonregression cell, label "pilot".
cd "$(dirname "$0")"
PY=/home/user/cleverly-tmle/.venv/bin/python
$PY drive.py tip 10000 5 pilot --seed 4101
$PY drive.py marg1 10000 5 pilot --seed 4102
$PY drive.py marg 30000 5 pilot --seed 4103
$PY drive.py tip 100000 5 pilot --seed 4104
echo PILOT-DONE
