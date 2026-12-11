# X138 runner brief: recalibration of the default library's cost model (p02b)

Run-only, Sonnet 5.5 medium. Do not change code, the probe, its cells or its settings; do not
rerun a finished fit to change its number; do not open, print or summarise `holdout.jsonl` or
`engine.jsonl` (the row thread reads them only after its model is frozen). Report once, to the
X138 thread ("Finish X138 part A"), when the run finishes or fails.

## What runs

`rows/X138/probes/p02b_calibrate.py` (read its docstring), plan `rows/X138/plan-a1.md` rev 5.
Three steps, one after another, never two at once:

1. `grid`: one process, one thread (the probe sets OMP/BLAS to 1). Core, interior, plain and
   holdout cells for both tasks. Expected 14 to 20 h; after the core cells it writes
   `trim.json` and trims itself to fit 20 h. That is planned, not a failure.
2. `threads`: the thread arm at 1, 2 and 4 threads. About 4 h.
3. `engine`: the engine-design holdouts, about 1 h, once `rows/X138/probes/p02b-designs/` is on
   `claude/x138-plan` (the row thread pushes it during step 1; fetch it as shown below).

## Setup

```bash
cd /home/user/cleverly-tmle && git fetch origin claude/x138-cost \
  && git checkout 471a051d24f8dcc7b3a9140187d20f8524146231
uv venv --python 3.13 && uv sync --locked --extra dev
PY=/home/user/cleverly-tmle/.venv/bin/python
cd /home/user/cleverly-beta-plans && git fetch origin claude/x138-plan \
  && git checkout -B claude/x138-calibrate-b FETCH_HEAD
OUT=rows/X138/probes/p02b-records
mkdir -p $OUT
```

PIN: cleverly-tmle commit `471a051d24f8dcc7b3a9140187d20f8524146231`. `nproc --all` should be 4
or more; write its value into the report. Run nothing else on the machine during the run.

Scratch: none outside `$OUT` and `/tmp/p02b-*.log`; delete the logs at the end.

## Commands (each resumable: rerun unchanged after any restart; it skips fits already done)

```bash
cd /home/user/cleverly-beta-plans
CKPT='git add -f rows/X138/probes/p02b-records && git commit -qm "X138 p02b checkpoint" ; git push -q origin claude/x138-calibrate-b'

# step 1
nohup $PY rows/X138/probes/p02b_calibrate.py grid --out $OUT > /tmp/p02b-grid.log 2>&1 &
echo $! > /tmp/p02b.pid

# step 2, after the grid log ends with "GRID COMPLETE"
nohup $PY rows/X138/probes/p02b_calibrate.py threads --out $OUT --threads 1,2,4 > /tmp/p02b-threads.log 2>&1 &
echo $! > /tmp/p02b.pid

# step 3, after the threads log ends with "THREADS COMPLETE"
git fetch origin claude/x138-plan && git checkout FETCH_HEAD -- rows/X138/probes/p02b-designs
nohup $PY rows/X138/probes/p02b_calibrate.py engine --out $OUT --designs rows/X138/probes/p02b-designs > /tmp/p02b-engine.log 2>&1 &
echo $! > /tmp/p02b.pid
```

If `p02b-designs` is not on `claude/x138-plan` when step 2 ends, push, report the grid and
threads results as finished, and say step 3 is waiting on the designs; do not wait for them.

## Keep the session alive

Cloud machines restart when a session sits idle, which kills background jobs. Never end the
turn while a step runs. Check with `tools/wait_run.py` (from `origin/main` of the plans repo:
`git show origin/main:tools/wait_run.py > /tmp/wait_run.py`), one call per check, with the Bash
tool's timeout at 3300000:

```bash
$PY /tmp/wait_run.py --pid $(cat /tmp/p02b.pid) --log /tmp/p02b-grid.log \
  --progress-cmd "wc -l $OUT/grid.jsonl $OUT/holdout.jsonl" \
  --checkpoint-cmd "$CKPT" --checkpoint-every 60 --max-minutes 50
```

(swap the log and the progress files for steps 2 and 3). `running`: call again. `stopped`:
read the log tail; if the machine restarted or the process died without a Python error, rerun
the setup's `cd`s and the step's command unchanged; if it raised, push and report the
traceback. `ckpt-failed`: run `$CKPT` by hand and fix the git problem (not the data).

## Checkpoints and results

The checkpoint command pushes `$OUT` to `claude/x138-calibrate-b` hourly and when each step
ends. When all three steps end (or step 3 waits on designs), push, then open a plans PR from
`claude/x138-calibrate-b` into main titled "X138 recalibration records (p02b)". Report to the
X138 thread once: the PR link, `nproc --all`, the line count of each file, `trim.json`'s
content, and any fit that raised. Do not report holdout or engine timings.

## Laptop arm (local queue on eudaimonia; separate job, may run any time)

Boosting thread ratios at 1, 2, 4, 8 and 16 threads, about 2 h. Nothing else may run on the
laptop during it (the ratios are what count, so contention would spoil them). Same pin and
probe; from the local plans checkout on `claude/x138-plan` (fetched at or after `cfec4d3`) with
the cleverly-tmle venv at the pin:

```powershell
python rows/X138/probes/p02b_calibrate.py threads --out rows/X138/probes/p02b-laptop --threads 1,2,4,8,16 --members boosting
```

Leave `OMP_NUM_THREADS` unset. Resumable as above. When it prints `THREADS COMPLETE`, commit
`rows/X138/probes/p02b-laptop/` (both files) to a new branch `claude/x138-laptop-threads`, push
it, and report the branch and line count to the X138 thread. No PR (the row thread folds it into
its own).
