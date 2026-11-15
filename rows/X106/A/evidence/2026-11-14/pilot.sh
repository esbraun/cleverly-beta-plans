#!/bin/bash
# X106 part A pilots and descriptive cells, run sequentially. Output: results.jsonl, pilot.log.
set -u
D="python3 drive.py"
PY=/home/user/cleverly-tmle/.venv/bin/python
D="$PY drive.py"
$D a1witness 2000 1 witness
$D a1 100000 5 pilot
$D a1sat 100000 5 pilot
$D a1 10000 5 pilot
$D a3k:unique 1000000 5 pilot
$D a3k:tied 100000 1 bitwise
$D a3k:alltied 100000 1 bitwise
$D a3p 1000000 5 pilot
$D a3p 10000 5 pilot
$D a4:20 1000000 3 trace --trace
$D a4:20 1000000 5 pilot
$D a4:20 10000 5 pilot
$D a4:20:dup 100000 1 bitwise
$D a4:100 100000 1 bitwise
$D a2:plain 10000 1 bitwise
$D a2:tied 10000 1 bitwise
$D a2:nan 10000 1 bitwise
$D a1 300000 3 descriptive
$D a2:plain 300000 1 descriptive --budget 600
$D a1 1000000 3 descriptive
echo ALLDONE
