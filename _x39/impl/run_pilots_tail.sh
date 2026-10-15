#!/bin/bash
cd /home/claude/x39-pilots-wt
export X39_PILOT_SCRATCH=/home/claude/x39root PYTHONPATH=/home/claude/x39-pilots-wt/src:/home/claude/x39-pilots-wt
SRC=/home/claude/x39root/x39-pilots/c66e0eb60813e687347c/parts
DST=/mnt/project-files/x39/pilots/x39-pilots/c66e0eb60813e687347c/parts
( while sleep 600; do cp -nu "$SRC"/* "$DST"/ 2>/dev/null; done ) &
SYNC=$!
/home/claude/cleverly-tmle/.venv/bin/python -m tests.long_horizon_pilots run --jobs ${JOBS:-4} --from 3056 --to 3288
rc=$?
kill $SYNC
cp -nu "$SRC"/* "$DST"/ 2>/dev/null
echo "exit $rc"
