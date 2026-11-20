#!/bin/bash
# Rev 5 a2/a4 profile: I8 100k stage wall, main 2e52eb6 (base) against main + a2 + a4 + the held store
# (local 32e9813, profile only), 5 pairs seed 113. a2/a4 come back only if the lower 95% bound of
# baseline over candidate is at least 1.10.
cd "$(dirname "$0")"
export J2_BASE=/tmp/claude-0/wt_post J2_CAND=/tmp/claude-0/wt_a2a4 J2_COMPONENT=J2a J2_SENTINELS=sentinels-J2a-a2a4.json
/home/user/cleverly-tmle/.venv/bin/python drive.py i8 100000 5 a2a4 --seed 113 --out a2a4.jsonl > a2a4.log 2>&1
