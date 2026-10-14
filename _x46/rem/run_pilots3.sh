#!/bin/bash
cd /home/claude/cleverly-beta-plans/_x46/rem
until grep -q '^done' pilots.status 2>/dev/null; do sleep 10; done
PY=/home/claude/cleverly-tmle/.venv/bin/python
for spec in "DL 2000 1000" "DS 2000 1000" "M 2000 1000" "S 2000 1000" "C 2000 1000" "C 8000 600" "DL 8000 1000" "DS 8000 1000" "I 40000 200"; do
  set -- $spec
  $PY pilot3.py $1 $2 $3 4 > pilot3_$1_$2.log 2>&1
  echo "$spec exit $?" >> pilots3.status
done
echo done >> pilots3.status
