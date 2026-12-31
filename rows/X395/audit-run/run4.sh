#!/usr/bin/env bash
# bash run4.sh FIRST_PART    runs four parts, one process each, and ends when all have ended
cd "$(dirname "$0")" || exit 1
for k in 0 1 2 3; do
  p=$(($1 + k))
  "$PY" audit_shard.py $p >> /tmp/x395-part$p.log 2>&1 &
done
wait
"$PY" audit_shard.py --summary > /tmp/x395-summary.txt
touch /tmp/x395.done
