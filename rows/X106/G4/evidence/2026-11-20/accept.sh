#!/bin/bash
# X106 G4 acceptance: n = 7 per acceptance and nonregression cell (plan 2.2 rule on the pilots),
# then the descriptive cells. Label "accept" / "desc".
cd "$(dirname "$0")"
PY=/home/user/cleverly-tmle/.venv/bin/python
$PY drive.py tip 10000 7 accept --seed 5101
$PY drive.py marg1 10000 7 accept --seed 5102
$PY drive.py marg 30000 7 accept --seed 5103
$PY drive.py tip 100000 7 accept --seed 5104
echo ACCEPT-DONE
$PY drive.py tilt 100000 3 desc --seed 5201
$PY drive.py tiprep 100000 1 desc --seed 5202 --budget 1800
$PY drive.py marg 100000 1 desc --seed 5203
$PY drive.py tip 300000 1 desc --seed 5204
$PY drive.py tip 1000000 1 desc --seed 5205
echo DESC-DONE
