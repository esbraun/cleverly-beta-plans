#!/bin/bash
cd /home/claude/cleverly-beta-plans/_x46/rem
PY=/home/claude/cleverly-tmle/.venv/bin/python
for spec in "DL 2000 1000" "DS 2000 1000" "M 2000 1000" "S 2000 1000" "C 2000 1000" "S 8000 600" "C 8000 600" "I 8000 600" "I 40000 400"; do
  set -- $spec
  $PY pilot.py $1 $2 $3 4 > pilot_$1_$2.log 2>&1
  echo "$spec exit $?" >> pilots.status
done
echo done >> pilots.status
