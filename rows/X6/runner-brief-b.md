# X6 PR B: runner brief for the declared run of `continuous-survival-causes`

Mechanical brief for a run-only thread. If anything differs from this brief, stop and report to
the X6 thread ("Add continuous-time survival and competing risks").

## What

The declared run of the new study `continuous-survival-causes` (X6 plan 5.3 and its amendment,
design review b): continuous-time survival TMLE with one cause (L1) and three causes (L3), default
cross-fitted fit at n = 1,000. 7,200 primary fits per law, 3,200 calibration fits per law, 1,600
double-robustness draws per law (three fits each).

- Repo: esbraun/cleverly-tmle, branch `claude/x6-part-b`, commit `820bdc39`.
- Budget: about 28 CPU-hours (42 with margin): about 7 to 11 hours on 4 cores, 3.5 to 5.3 on 8.
  Stop and report if it passes 20 hours of wall time.

## Setup

```bash
cd /home/user/cleverly-tmle
git fetch origin claude/x6-part-b
git checkout -B x6-part-b origin/claude/x6-part-b
test "$(git rev-parse --short=8 HEAD)" = 820bdc39
git status -s   # must be empty
git branch --set-upstream-to=origin/claude/x6-part-b
```

Build `.venv` with `uv venv --python 3.13 && uv pip install -e ".[dev,docs]"` if it does not
import `cleverly` from this tree. The declared run refuses a dirty tree, a `HEAD` that differs
from its upstream, or a `cleverly` imported from elsewhere, so keep the tree clean (logs go to
`/tmp`). If the branch has moved past 820bdc39 when you start, stop and report.

## Smoke (a few minutes; it was run on this commit and ends as described)

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
.venv/bin/python -m tests.canonical.continuous_survival_causes.regenerate \
  --replicates 2 --jobs 2 --output /tmp/x6-causes-smoke
```

Two replicates cannot pass a gated verdict, so the smoke ends with `RuntimeError: independent
performance gates failed` (or the "coverage below 50%" join guard) and exit 1; that is the
expected end. Any other error or traceback is a stop-and-report. Check that
`/tmp/x6-causes-smoke` holds `replicates.parquet`, `summary.csv` and `manifest.json`, then
`rm -rf /tmp/x6-causes-smoke` and check `git status -s` is still empty.

## Run

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
JOBS=$(nproc --all)
nohup .venv/bin/python -m tests.canonical.continuous_survival_causes.regenerate \
  --jobs "$JOBS" --output /tmp/x6-causes-run1 > /tmp/x6-causes-run1.log 2>&1 &
```

Pass no other flag: a declared run takes `--output`, `--jobs` and `--fresh` only. Each finished
replicate is checkpointed outside the repository. After any stop or machine restart, relaunch
with a **new empty** `--output` (`/tmp/x6-causes-run2`, and so on) and the same command
otherwise, never `--fresh`; the log says how many checkpointed replicates it reused.

**Keepalive.** Cloud runner machines restart when a session sits idle, which kills background
jobs. Keep the session active for the whole run with foreground sleep-and-check polling every few
minutes (tail the log), and never end the turn mid-run.

## When it finishes

1. Read the end of the log. The run copies its record into
   `tests/canonical/continuous_survival_causes/` whenever the driver wrote a manifest, even when
   a gated verdict fails (the run then ends with that error).
2. If files were copied: commit exactly the changed and new files under
   `tests/canonical/continuous_survival_causes/` ("Declared run of continuous-survival-causes at
   820bdc39", with the session's trailer lines) and push to `claude/x6-part-b`
   (`git push origin HEAD:claude/x6-part-b`); on a server-side push failure use the GitHub
   `push_files` tool. Do this whether the verdicts pass or fail.
3. Change nothing else; do not rerun to change a result; no PR.
4. Report to the X6 thread: the commit, wall time, the scratch `--output` path(s) and the
   checkpoint path the driver printed, the number of failed fits per cell, whether every verdict
   passed (paste the error if not), and the output of
   `.venv/bin/python -m pytest -q tests/unit/test_continuous_survival_causes_design.py tests/unit/test_continuous_survival_causes.py`.
