#!/bin/bash
cd /home/claude/cleverly-beta-plans/_x46/rem
PY=/home/claude/cleverly-tmle/.venv/bin/python
export X46_G=0.01
for spec in "DL 8000 2000 46200000" "M 8000 1400 46200000" "S 8000 1400 46200000" "C 8000 1000 46200000"; do
  set -- $spec
  $PY pilot3.py $1 $2 $3 4 $4 > pilot3_g01b_$1_$2.log 2>&1
  mv pilot3_g01_$1_$2.csv pilot3_g01b_$1_$2.csv.tmp 2>/dev/null
  echo "$spec exit $?" >> pilots5.status
done
echo done >> pilots5.status
