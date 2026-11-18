# X6 PR C: runner brief for the `continuous-survival-functionals` pilot

Mechanical brief for a run-only thread. No design judgment: if anything differs from this brief,
stop and report to the X6 thread ("Add continuous-time survival and competing risks").

## What

The 800-draw sizing pilot of the study `continuous-survival-functionals` (X6 part (c)). It sets
the primary replicate count; the declared study runs later from a new brief.

- Repo: esbraun/cleverly-tmle, branch `claude/project-thread-jceyf4`, commit `bd03c0eb`.
- Budget: about 1.4 CPU-hours (800 fits at about 6.5 s on one core); about 25 minutes on 4 cores.
  Stop and report if it passes 3 hours of wall time.

## Setup

```bash
cd /home/user/cleverly-tmle
git fetch origin claude/project-thread-jceyf4
git checkout -B claude/project-thread-jceyf4 origin/claude/project-thread-jceyf4
test "$(git rev-parse --short=8 HEAD)" = bd03c0eb
git status -s   # must be empty
uv venv --python 3.13 && uv pip install -e ".[dev,docs]"   # skip if .venv exists and imports cleverly from this tree
```

## Run

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
JOBS=$(nproc --all)
nohup .venv/bin/python -m tests.studies.continuous_survival_functionals_pilot --jobs "$JOBS" \
  > /tmp/x6-functionals-pilot.log 2>&1 &
```

The driver writes `tests/studies/continuous_survival_functionals_pilot.csv.gz` every 100 draws.

**Keepalive.** Cloud runner machines restart when a session sits idle, which kills background
jobs. Keep the session active for the whole run with foreground sleep-and-check polling every few
minutes (for example `sleep 240; tail -3 /tmp/x6-functionals-pilot.log; ls -la
tests/studies/continuous_survival_functionals_pilot.csv.gz`), and never end the turn mid-run.

**Relaunch after a stop or restart.** Run the same command with `--resume` added; it continues
from the last 100-draw checkpoint in the csv.gz. Check that the log shows the resumed draw count.

## When it finishes

1. Check the process exited 0 and the log has no traceback; the csv.gz holds 800 draws.
2. Commit only `tests/studies/continuous_survival_functionals_pilot.csv.gz`, message
   "Commit the continuous-survival-functionals pilot (800 draws at bd03c0eb)" with the session's
   trailer lines, and push to `claude/project-thread-jceyf4`. If `git push` fails server-side
   ("commit_refs"), push the file with the GitHub `push_files` tool.
3. Do not change code, seeds, thresholds, tests or `PRIMARY_REPLICATES`; do not rerun to change a
   result. Do not open a PR.
4. Report to the X6 thread: the pushed commit, wall time, any failed draws, and the output of
   `.venv/bin/python -m pytest -q tests/unit/test_continuous_survival_functionals_design.py`
   (it is expected to fail on the placeholder count and print the count the rule gives).
