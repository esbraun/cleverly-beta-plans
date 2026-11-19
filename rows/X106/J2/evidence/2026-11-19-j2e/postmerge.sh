#!/bin/bash
# J2e post-merge: main 2e52eb6 against its parent 51e1f9a, hazard_t8 100k, traced (1 per arm) and 3 RSS pairs.
cd "$(dirname "$0")"
P=/home/user/cleverly-tmle/.venv/bin/python
export J2_CAND=/tmp/claude-0/wt_post J2_SENTINELS=sentinels-J2e-post.json
$P drive.py hazard_t8 100000 1 post-traced --trace --seed 117 --out postmerge.jsonl > postmerge.log 2>&1
$P drive.py hazard_t8 100000 3 post --seed 119 --out postmerge.jsonl >> postmerge.log 2>&1
