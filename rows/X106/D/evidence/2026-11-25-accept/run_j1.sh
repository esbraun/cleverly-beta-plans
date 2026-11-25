#!/bin/bash
# Review M1: J1 against main with main's preflight lifted (both arms get --bypass-preflight;
# the candidate passes its own preflight anyway).  Pilot 5 pairs, n by plan 2.2, fresh pairs.
# Then M1 again on the candidate after the review fixes (recheck-M1), 7 pairs.
set -u
E=$(dirname "$(readlink -f "$0")")
export BASE=/home/user/x106-d-base CAND=/home/user/x106-d-impl
PY=/home/user/x106-d/.venv/bin/python
$PY "$E/pairs.py" J1 5 "$E/pilot-J1.jsonl" --bypass-preflight > "$E/pilot-J1.log" 2>&1
n=$($PY "$E/size.py" pilot | awk '$1=="J1" && $2=="wall_s" {print $NF}')
echo "J1 n=$n" >> "$E/pilot-J1.log"
if [ "$n" != "None" ] && [ "$n" -le 30 ]; then
  $PY "$E/pairs.py" J1 "$n" "$E/accept-J1.jsonl" --bypass-preflight > "$E/accept-J1.log" 2>&1
fi
$PY "$E/pairs.py" M1 7 "$E/recheck-M1.jsonl" > "$E/recheck-M1.log" 2>&1
echo j1 done
