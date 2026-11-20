#!/bin/bash
# J2g acceptance (declared before the runs). Base main 2e52eb6 (/tmp/claude-0/wt_post), candidate
# claude/x106-part-j2g 468e914 (/tmp/claude-0/wt_j2g); cloud class, 4 cores, nothing else running.
#  1. Memory: path_t12 at 10k, 5 pairs traced. Pass: candidate/baseline traced fit peak upper95 <= 0.25.
#  2. Nonregression of time (seconds, candidate over baseline, upper95 <= 1.05; stats.py --candidate-over-baseline):
#     path_t12 at 10k (the same 5 pairs, untraced laps: 3 laps median), hazard_t8 at 100k (7 pairs),
#     hazard at 10k (8 pairs, median of 5 laps). A cell short of pairs follows stats.py pairs_needed once.
#  3. Bitwise: every pair's result digest equal (and bitall.sh / bitcompare.out, 23 cells).
cd "$(dirname "$0")"
P=/home/user/cleverly-tmle/.venv/bin/python
[ -f sentinels-J2g.json ] || $P make_sentinels.py J2g /tmp/claude-0/wt_post /tmp/claude-0/wt_j2g
$P drive.py path_t12 10000 5 mem --trace --seed 201 --out accept.jsonl > accept-mem.log 2>&1
$P drive.py path_t12 10000 5 time --laps 3 --seed 202 --out accept.jsonl > accept-path.log 2>&1
$P drive.py hazard_t8 100000 7 time --seed 203 --out accept.jsonl > accept-t8.log 2>&1
$P drive.py hazard 10000 8 time --laps 5 --seed 204 --out accept.jsonl > accept-n1.log 2>&1
# Rev 9a (declared after the first pass, before these runs; see comparison-plan "Rev 9a"):
#  M1b: path_tfix_t12 at 10k, 3 pairs traced. Pass: candidate/baseline traced fit peak upper95 <= 0.25.
#  P1 extension: path_t12 at 10k to the 51 pairs stats.py asked for (one extension, as declared).
#  P3 is read on paired differences against the plan 2.2 small-data floor of 0.05 s (upper95 of the
#  mean difference <= 0.05 s), the rule J2e's N1 used; the declaration above omitted it.
# $P drive.py path_tfix_t12 10000 3 mem --trace --seed 205 --out accept.jsonl > accept-mem-b.log 2>&1
# $P drive.py path_t12 10000 51 time --laps 3 --seed 202 --out accept.jsonl >> accept-path.log 2>&1
# Rev 9b (after review-j2g.md; declared before these runs; candidate f01f9f5):
# $P make_sentinels.py J2g-b /tmp/claude-0/wt_post /tmp/claude-0/wt_j2g   (writes sentinels-J2g-b.json)
# export J2_SENTINELS=sentinels-J2g-b.json   (component stays J2g)
# $P drive.py path_t12 10000 5 pilot9b --laps 3 --seed 206 --out accept9b.jsonl > pilot9b-path.log 2>&1
# $P drive.py hazard 10000 5 pilot9b --laps 5 --seed 207 --out accept9b.jsonl > pilot9b-n1.log 2>&1
# (counts written into comparison-plan "Rev 9b" and committed), then:
# $P drive.py path_t12 10000 <count> accept9b --laps 3 --seed 208 --out accept9b.jsonl > accept9b-path.log 2>&1
# $P drive.py hazard 10000 <count> accept9b --laps 5 --seed 209 --out accept9b.jsonl > accept9b-n1.log 2>&1
# Rev 9b counts and P1c (declared in comparison-plan before these runs):
# $P drive.py hazard 10000 18 accept9b --laps 5 --seed 209 --out accept9b.jsonl > accept9b-n1.log 2>&1
# $P drive.py path_t12 10000 5 pilot9c --laps 7 --seed 210 --out accept9b.jsonl > pilot9c-path.log 2>&1
