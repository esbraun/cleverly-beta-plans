#!/bin/bash
# J2e rev 5: traced M1/P1 (2 runs per arm), pilots for hazard_t8 100k (seed 105) and hazard 10k laps (seed 107).
cd "$(dirname "$0")"
P=/home/user/cleverly-tmle/.venv/bin/python
$P drive.py hazard_t8 100000 2 traced --trace --seed 104 --out traced.jsonl > traced.log 2>&1
$P drive.py hazard_t8 100000 5 pilot --seed 105 --out pilot.jsonl > pilot-t8.log 2>&1
$P drive.py hazard 10000 5 pilot --laps 5 --seed 107 --out pilot.jsonl > pilot-n1.log 2>&1
