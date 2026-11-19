#!/bin/bash
# J2f rev 7: a4 alone. Bitwise (48), pilots for T4 and N1a, the from_frame kernel.
cd "$(dirname "$0")"
P=/home/user/cleverly-tmle/.venv/bin/python
CELLS=$($P -c "import re;print(' '.join(re.findall(r'^def c_(\w+)', open('bitcells.py').read(), re.M)))")
bash bitrun.sh cand /tmp/claude-0/wt_a4only bit-a4.jsonl $CELLS > bit-a4.log 2>&1
export J2_COMPONENT=J2f J2_SENTINELS=sentinels-J2f-a4only.json J2_CAND=/tmp/claude-0/wt_a4only
$P drive.py i8 100000 5 pilot-t4 --balanced --seed 143 --out pilot.jsonl > pilot-t4.log 2>&1
$P drive.py long_tmle 10000 5 pilot-a4 --laps 5 --seed 145 --out pilot.jsonl > pilot-n1a.log 2>&1
$P drive.py k_presence 100000 3 kernel --seed 147 --out kernel.jsonl > kernel.log 2>&1
