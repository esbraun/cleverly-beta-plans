#!/bin/bash
# Two workers over the pilot-2 cells; 400 replicates each from replicate 400 (A1 seeds).
PY=/home/user/cleverly-tmle/.venv/bin/python
cd "$(dirname "$0")"
run() { for c in "$@"; do for s in 400 600; do
  done_n=$(cat p02/$c.$s.jsonl 2>/dev/null | wc -l); left=$((200-done_n))
  [ $left -gt 0 ] && $PY p02_fitted.py $c $((s+done_n)) $left p02/$c.$s.jsonl >> p02/$c.log 2>&1
done; done; }
run alarm-a-2000 alarm-mis-2000 alarm-b contrast &
run alarm-a-4000 dial alarm-a-lin alarm-a-1000 &
wait
echo ALLDONE
