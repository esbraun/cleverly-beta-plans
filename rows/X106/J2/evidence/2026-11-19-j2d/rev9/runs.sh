#!/bin/bash
# J2d rev 9 calibration on the J2g base (claude/x106-part-j2d a4ac5ab, frozen copy /tmp/claude-0/wt_j2d_grid), threads at 1,
# four shards in parallel (traced peaks are per process; seconds are not compared).
cd "$(dirname "$0")"
export PYTHONPATH=/tmp/claude-0/wt_j2d_grid/src OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
P=/home/user/cleverly-tmle/.venv/bin/python
ALL="im f10 wide extra mtp msm hz_point hz_back hz_path hz_policy ext variants"
$P grid.py 20000 g20a.jsonl im > g20-a.log 2>&1 &
$P grid.py 20000 g20b.jsonl mtp msm f10 > g20-b.log 2>&1 &
$P grid.py 20000 g20c.jsonl wide extra hz_point hz_back hz_path hz_policy ext variants > g20-c.log 2>&1 &
($P grid.py 5000 g5.jsonl $ALL > g5.log 2>&1; $P grid.py 100000 g100.jsonl big > g100.log 2>&1) &
wait
$P grid.py 5000 gap.jsonl gap > gap.log 2>&1 &
($P rss.py 20000 rss.jsonl 1; $P rss.py 20000 rss.jsonl default) > rss20.log 2>&1 &
wait
($P rss.py 100000 rss.jsonl 1; $P rss.py 100000 rss.jsonl default) > rss100.log 2>&1
$P workers.py 100000 workers-100k.jsonl > workers-100k.log 2>&1
$P fit.py constants.json g5.jsonl g20a.jsonl g20b.jsonl g20c.jsonl g100.jsonl gap.jsonl > fit.out 2>&1
