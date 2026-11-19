#!/bin/bash
# J2f rev 6 stage 1: bitwise (48 cells, both arms), traced P1/R1 (2 runs per arm), pilots.
cd "$(dirname "$0")"
P=/home/user/cleverly-tmle/.venv/bin/python
CELLS=$($P -c "import re;print(' '.join(re.findall(r'^def c_(\w+)', open('bitcells.py').read(), re.M)))")
bash bitrun.sh base /tmp/claude-0/wt_post bit-base.jsonl $CELLS > bit-base.log 2>&1 &
bash bitrun.sh cand /tmp/claude-0/wt_a2a4 bit-cand.jsonl $CELLS > bit-cand.log 2>&1 &
wait
export J2_COMPONENT=J2f J2_SENTINELS=sentinels-J2f.json
for c in e8 d8 i8 i32 s8 w8; do $P drive.py $c 100000 2 traced --trace --seed 120 --out traced.jsonl >> traced.log 2>&1; done
J2_SENTINELS=sentinels-J2f-a2.json J2_CAND=/tmp/claude-0/wt_a2only $P drive.py i8 100000 5 pilot-t3 --balanced --seed 137 --out pilot.jsonl > pilot-t3.log 2>&1
for c in e8 d8 i8 i32 s8; do $P drive.py $c 100000 5 pilot --seed 123 --out pilot.jsonl >> pilot-p2.log 2>&1; done
$P drive.py long_tmle 10000 5 pilot --laps 5 --seed 125 --out pilot.jsonl > pilot-n1.log 2>&1
$P drive.py s8 50000 5 pilot --seed 127 --out pilot.jsonl > pilot-n2.log 2>&1
