#!/bin/bash
cd /home/claude/cleverly-beta-plans/_x46/rem
until grep -q '^done' pilots3.status 2>/dev/null; do sleep 10; done
PY=/home/claude/cleverly-tmle/.venv/bin/python
export X46_G=0.01
for spec in "DL 2000 1000" "DS 2000 1000" "M 2000 1000" "DL 8000 1000" "DS 8000 600" "M 8000 600" "S 8000 600"; do
  set -- $spec
  $PY pilot3.py $1 $2 $3 4 > pilot3_g01_$1_$2.log 2>&1
  echo "$spec exit $?" >> pilots4.status
done
echo done >> pilots4.status
