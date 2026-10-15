#!/bin/bash
cd /home/claude/x39-head-wt
export X39_PILOT_SCRATCH=/home/claude/x39root PYTHONPATH=/home/claude/x39-head-wt/src:/home/claude/x39-head-wt OMP_NUM_THREADS=1
SRC=/home/claude/x39root/x39-pilots/5e36a688467681c81277/parts
DST=/mnt/project-files/x39/pilots/x39-pilots/5e36a688467681c81277/parts
mkdir -p "$DST" 2>/dev/null
( while sleep 600; do cp -nu "$SRC"/* "$DST"/ 2>/dev/null; done ) &
SYNC=$!
/home/claude/cleverly-tmle/.venv/bin/python -m tests.long_horizon_pilots run --jobs ${JOBS:-4} --from 3288 --to 3449
rc=$?
kill $SYNC
cp -nu "$SRC"/* "$DST"/ 2>/dev/null
echo "exit $rc"
