#!/bin/bash
cd /home/claude/x39-boot2-wt
export X39_PILOT_SCRATCH=/home/claude/x39root PYTHONPATH=/home/claude/x39-boot2-wt/src:/home/claude/x39-boot2-wt OMP_NUM_THREADS=1
PY=/home/claude/cleverly-tmle/.venv/bin/python
$PY -m tests.long_horizon_pilots run --family truth_boot --to 3497 --jobs ${JOBS:-4} || exit $?
$PY -m tests.long_horizon_pilots run --family truth_boot --jobs ${JOBS:-4}
echo "exit $?"
