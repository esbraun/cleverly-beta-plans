# X6 PR A: runner brief for the regeneration of `continuous-survival-functionals`

Mechanical brief for a run-only thread. If anything differs from this brief, stop and report to
the X6 thread ("Add continuous-time survival and competing risks").

## What

The regeneration of the registered study `continuous-survival-functionals` under PR A's switched
default interval and stable clever covariate (X6 plan 5.2): same declaration, 14,800 primary
fits, 3,200 calibration fits and 1,000 targeting-necessity fits, all at n = 1,000.

- Repo: esbraun/cleverly-tmle, branch `claude/x6-part-a`, commit `4736c5a3`.
- Budget: about 19,000 fits at about 6.5 s on one core, about 34 CPU-hours, about 9 hours on
  4 cores (13 with margin). Stop and report if it passes 20 hours of wall time.

## Setup

```bash
cd /home/user/cleverly-tmle
git fetch origin claude/x6-part-a
git checkout -B x6-part-a origin/claude/x6-part-a
test "$(git rev-parse --short=8 HEAD)" = 4736c5a3
git status -s   # must be empty
git branch --set-upstream-to=origin/claude/x6-part-a
```

Build `.venv` with `uv venv --python 3.13 && uv pip install -e ".[dev,docs]"` if it does not
import `cleverly` from this tree. The declared run refuses a dirty tree, a `HEAD` that differs
from its upstream, or a `cleverly` imported from elsewhere, so keep the tree clean (the log goes
to `/tmp`).

If the branch has moved past 4736c5a3 when you start, stop and report (another regeneration may
have pushed; I'll send a new SHA).

## Smoke (about 1 minute; I ran it on this commit, it ends as described)

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
.venv/bin/python -m tests.canonical.continuous_survival_functionals.regenerate \
  --replicates 2 --jobs 2 --output /tmp/x6-functionals-smoke
```

Two replicates cannot pass a gated verdict, so the smoke ends with `RuntimeError: independent
performance gates failed` and exit 1; that is the expected end. Any other error or traceback is a
stop-and-report. Check that `/tmp/x6-functionals-smoke` holds `replicates.parquet`,
`summary.csv` and `manifest.json`, then `rm -rf /tmp/x6-functionals-smoke` and check
`git status -s` is still empty.

## Run

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
JOBS=$(nproc --all)
nohup .venv/bin/python -m tests.canonical.continuous_survival_functionals.regenerate \
  --jobs "$JOBS" --output /tmp/x6-functionals-run1 > /tmp/x6-functionals-run1.log 2>&1 &
```

Pass no other flag: a declared run takes `--output`, `--jobs` and `--fresh` only. Each finished
replicate is checkpointed outside the repository. After any stop or machine restart, relaunch
with a **new empty** `--output` (`/tmp/x6-functionals-run2`, and so on) and the same command
otherwise, never `--fresh`; the log then says how many checkpointed replicates it reused.

**Keepalive.** Cloud runner machines restart when a session sits idle, which kills background
jobs. Keep the session active for the whole run with foreground sleep-and-check polling every few
minutes (tail the log), and never end the turn mid-run.

## When it finishes

1. Read the end of the log. The run copies its record into
   `tests/canonical/continuous_survival_functionals/` whenever the driver wrote a manifest, even
   when a gated verdict fails (the run then ends with that error).
2. If files were copied: commit exactly the changed and new files under
   `tests/canonical/continuous_survival_functionals/` ("Regenerate continuous-survival-functionals at
   4736c5a3", with the session's trailer lines) and push to the new branch `claude/x6-functionals-regen`
   (`git push origin HEAD:claude/x6-functionals-regen`), not to `claude/x6-part-a`; on a
   server-side push failure use the GitHub `push_files` tool. Do this whether the verdicts
   pass or fail.
3. Change nothing else; do not rerun to change a result; no PR.
4. Report to the X6 thread: the commit, wall time, the scratch `--output` path(s) and the
   checkpoint path the driver printed, the number of failed fits, whether every verdict passed
   (paste the error if not), and the output of
   `.venv/bin/python -m pytest -q tests/unit/test_continuous_survival_functionals_design.py tests/unit/test_continuous_survival_functionals.py`.
