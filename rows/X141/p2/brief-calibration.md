# X141 part 2 step 2b runner brief (cloud): direct Riesz memory calibration

Status: READY (2026-12-18). This measures the direct Riesz representer's memory on the grid of
plan step 2b, so the row thread can fit the guard's Riesz phase. It is a measurement, not a
validation study: no verdict, no threshold. A pilot of 16 cells ran in the row thread
(4-core cloud container, 15 GB): every cell finished, the widest (`arm4-33614-theorem-m2`,
2,402 columns) in 115 s, `user-1729-theorem-m2` in 310 s, `user-1729-appendix-m2` in 79 s at
1.2 GB.

Departures from the plan's step 2b grid, decided in the pilot: members are 2 and 3 (the
point route fits every treatment level's representer, so a binary treatment always gives 2);
the rank-deficient declared basis is replaced by the three-node `RieszLTMLE` cells, whose last
node reaches `linprog` (60 calls at 2,000 rows) while a rank-deficient basis took 20 min a
fit; the wide cells (2,402, 1,729 and 3,376 columns) use two outer folds, since the stage
fits one fold at a time (same peak, a fifth of the time), with `n = 33,614` keeping
`n_train = 16,807` for the 2,402-column cell.

## Placement

34 cells, one fit each in a fresh process, one BLAS thread. Expected about 3 h of wall:
phase A runs 30 cells in three parallel streams (under 1.5 GB each), phase B runs the four
widest cells one at a time (up to about 7 GB each). Choice: **cloud**, one run-only Sonnet
medium runner. Cap: 8 h; a cell still running after 90 min is killed and reported, not retried.

## What runs

- Repository: cleverly-tmle, **frozen run branch `claude/x141-p2-cal-run`** at commit
  `2161ec079d`. The row thread never moves it. Fetch it once in step 1; never fetch, pull or
  reset the code clone after that.
- Command per cell: `python -m tests.diagnostics.x141_riesz_memory.run <cell> --out $O`. It
  fits the cell, writes `$O/<cell>.json` and prints one line. A cell whose JSON exists is done
  (that is the checkpoint).
- Records go to cleverly-beta-plans branch **`claude/x141-p2-cal-records`**, folder
  `rows/X141/p2/calibration/records/`.

Every block below is one Bash call and starts by sourcing the env file.

## Sequence

**1. Setup, once per container.**

```bash
mkdir -p /tmp/x141p2
cat > /tmp/x141p2/env.sh <<'EOF2'
export O=/tmp/x141p2/records
export W=/tmp/x141p2/plans
export B=claude/x141-p2-cal-records
export PY=/tmp/x141p2/venv/bin/python
export PYTHONPATH=/home/user/cleverly-tmle/src:/home/user/cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
EOF2
source /tmp/x141p2/env.sh && cd /home/user/cleverly-tmle
git fetch origin claude/x141-p2-cal-run
git checkout --detach 2161ec079d
git status --porcelain                      # must print nothing
UV_PROJECT_ENVIRONMENT=/tmp/x141p2/venv uv sync --locked --extra dev
$PY -c "import cleverly; print(cleverly.__file__)"   # must be /home/user/cleverly-tmle/src/cleverly/__init__.py
nproc --all; free -g | head -2
mkdir -p $O
```

If `uv sync --locked` fails, stop and report; install nothing else. Report the core count and
memory in your final message.

**2. Records worktree and push script, once per container.**

```bash
source /tmp/x141p2/env.sh && cd /home/user/cleverly-beta-plans
git worktree prune
if git -C $W rev-parse --is-inside-work-tree > /dev/null 2>&1; then
  echo "worktree already there"
else
  rm -rf $W
  git ls-remote --exit-code origin refs/heads/$B > /dev/null; code=$?
  if [ $code -eq 0 ]; then
    git fetch origin $B && git worktree add -B $B $W FETCH_HEAD || { echo "STOP"; exit 1; }
    cp $W/rows/X141/p2/calibration/records/*.json $O/ 2>/dev/null || true
  elif [ $code -eq 2 ]; then
    git fetch origin main && git worktree add -B $B $W origin/main || { echo "STOP"; exit 1; }
  else
    echo "STOP: could not reach the remote; run this block again in a minute"; exit 1
  fi
fi
cat > /tmp/x141p2/push.sh <<'EOF2'
set -eu
source /tmp/x141p2/env.sh
mkdir -p $W/rows/X141/p2/calibration/records
cp $O/*.json $W/rows/X141/p2/calibration/records/ 2>/dev/null || true
cd $W
git add -A rows/X141/p2/calibration
git diff --cached --quiet || git commit -qm "X141 part 2 calibration records checkpoint"
git push -q origin HEAD:$B
[ "$(git rev-parse HEAD)" = "$(git ls-remote origin refs/heads/$B | cut -f1)" ] || { echo "push not at tip"; exit 1; }
echo "pushed $(ls $O/*.json | wc -l) records"
EOF2
cat > /tmp/x141p2/stream.sh <<'EOF2'
# Run the named cells in order, skipping any whose record exists; each cell at most 90 min.
source /tmp/x141p2/env.sh
cd /home/user/cleverly-tmle
for c in "$@"; do
  [ -f $O/$c.json ] && continue
  timeout 5400 $PY -m tests.diagnostics.x141_riesz_memory.run $c --out $O >> /tmp/x141p2/stream.log 2>&1 \
    || echo "FAILED $c exit $?" >> /tmp/x141p2/stream.log
done
echo "STREAM DONE $1" >> /tmp/x141p2/stream.log
EOF2
echo ok
```

A `STOP` ends the block with an error: run it again a minute later; never go on before `ok`.

**3. Phase A: three streams, in the background.**

```bash
source /tmp/x141p2/env.sh
A1="arm-2000-theorem-m2 arm-8000-theorem-m2 arm-30000-theorem-m2 arm-100000-theorem-m2 arm-2000-appendix-m2 arm-8000-appendix-m2 arm-30000-appendix-m2 arm-100000-appendix-m2 ltmle-2-n2000 ltmle-2-n8000 ltmle-2-n30000"
A2="arm-2000-theorem-m3 arm-8000-theorem-m3 arm-30000-theorem-m3 arm-100000-theorem-m3 arm-2000-appendix-m3 arm-8000-appendix-m3 arm-30000-appendix-m3 arm-100000-appendix-m3 ltmle-3-n2000 ltmle-3-n8000 ltmle-3-n30000"
A3="arm4-33614-theorem-m2 arm4-33614-theorem-m3 user-1729-theorem-m2 user-1729-theorem-m3 user-1729-appendix-m2 user-1729-appendix-m3 user-3376-theorem-m2 arm4-33614-appendix-m2"
for s in "$A1" "$A2" "$A3"; do nohup bash /tmp/x141p2/stream.sh $s > /dev/null 2>&1 & done
sleep 5; pgrep -fc "x141_riesz_memory.run"
```

**4. Poll in the foreground until phase A is done.** Never end your turn while a stream runs:
the container restarts when the session sits idle, which kills the streams. Repeat this block
(each call waits about 5 minutes) until the log shows three `STREAM DONE` lines:

```bash
source /tmp/x141p2/env.sh
sleep 290
tail -n 5 /tmp/x141p2/stream.log; grep -c "STREAM DONE" /tmp/x141p2/stream.log
bash /tmp/x141p2/push.sh
```

**5. Phase B: the four widest cells, one at a time.** Start it, then poll with the step 4
block until the log shows `STREAM DONE user-3376-theorem-m3`:

```bash
source /tmp/x141p2/env.sh
nohup bash /tmp/x141p2/stream.sh user-3376-theorem-m3 arm4-33614-appendix-m3 user-3376-appendix-m2 user-3376-appendix-m3 > /dev/null 2>&1 &
sleep 5; pgrep -fc "x141_riesz_memory.run"
```

**6. Finish.** Push once more, then open a plans PR from `claude/x141-p2-cal-records` to main
titled "X141 part 2: Riesz memory calibration records" (do not merge it). Body: the cell count,
any `FAILED` lines from the log, the core count and memory, and the run commit `2161ec079d`.
Then report to the row thread: the PR link, the failed cells, and each cell's `whole` and
`wall` (`for f in $O/*.json; do $PY -c "import json,sys; r=json.load(open('$f')); print(r['cell'], r['whole']>>20, 'MiB', round(r['wall']), 's', r['error'])"; done`).

## After a restart

Run steps 1 and 2 again (step 2 copies the pushed records back into `$O`), then step 3 if any
phase A record is missing, else step 5. A cell that was running when the container stopped
has no record and runs again from its start; that is expected.

## Rules

Do not change code, cells, settings or records, and do not rerun a cell that has a record.
A cell that fails or times out is reported, not retried. Push after every poll.
