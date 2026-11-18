# X6 PR C: runner brief for the pilot extension of `continuous-survival-functionals`

Mechanical brief for a run-only thread. If anything differs from this brief, stop and report to
the X6 thread ("Add continuous-time survival and competing risks").

## What

Extend the committed 800-draw pilot to 3,200 draws on the same stream. The first 800 read a
plug-in calibration pass probability of 0.54 (SE ratio 1.035 on 797 fits), and
`guide/studies.md` (Sizing) extends a pilot below 0.90 before the declaration.

- Repo: esbraun/cleverly-tmle, branch `claude/project-thread-jceyf4`, commit `3846a090`
  (sets `PILOT_REPLICATES = 3_200`; the committed csv.gz holds draws 0 to 799).
- Budget: 2,400 more fits at about 6.5 s on one core, about 4.3 CPU-hours, about 70 minutes on
  4 cores. Stop and report if it passes 4 hours of wall time.

## Setup

```bash
cd /home/user/cleverly-tmle
git fetch origin claude/project-thread-jceyf4
git checkout -B claude/project-thread-jceyf4 origin/claude/project-thread-jceyf4
test "$(git rev-parse --short=8 HEAD)" = 3846a090
git status -s   # must be empty
```

Build `.venv` with `uv venv --python 3.13 && uv pip install -e ".[dev,docs]"` if it does not
import `cleverly` from this tree.

## Run

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
JOBS=$(nproc --all)
nohup .venv/bin/python -m tests.studies.continuous_survival_functionals_pilot --jobs "$JOBS" --resume \
  > /tmp/x6-functionals-pilot2.log 2>&1 &
```

`--resume` continues from draw 800 (the first draw the file does not hold) and writes the file
every 100 draws. Relaunch after any stop or restart with the same command.

**Keepalive.** Cloud runner machines restart when a session sits idle, which kills background
jobs. Keep the session active for the whole run with foreground sleep-and-check polling every few
minutes, and never end the turn mid-run.

## When it finishes

1. Check exit 0, no traceback, and 3,200 distinct replicates in the csv.gz.
2. Commit only `tests/studies/continuous_survival_functionals_pilot.csv.gz` ("Extend the
   continuous-survival-functionals pilot to 3,200 draws at 3846a090", with the session's trailer
   lines) and push to `claude/project-thread-jceyf4`; on a server-side push failure use the
   GitHub `push_files` tool.
3. Change nothing else; do not rerun to change a result; no PR.
4. Report to the X6 thread: the commit, wall time, failed draws, and the output of
   `.venv/bin/python -m pytest -q tests/unit/test_continuous_survival_functionals_design.py`.
