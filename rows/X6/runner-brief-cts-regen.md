# X6 PR A: local-queue brief for the regeneration of `continuous-time-survival`

Mechanical brief for the local Study queue (Remote Control on the 16-core machine). If anything
differs from this brief, stop and report to the X6 thread ("Add continuous-time survival and
competing risks").

## What

The regeneration of the registered study `continuous-time-survival` (X91 part G) under PR A's
switched default interval and stable clever covariate (X6 plan 5.2): same declaration, law,
cells, seeds and sizes (7,600 primary replicates of `both_cf_1k`, 3,200 calibration, 4,800 per
robustness cell, plus the reported cells including three at n = 4,000).

- Repo: esbraun/cleverly-tmle, branch `claude/x6-part-a`, commit `01c425bd`.
- Budget: about 100 CPU-hours (the last run took 10 h 57 min on 9 jobs). Stop and report past
  30 hours of wall time.
- **Jobs: at most 8.** The n = 4,000 cells predict about 3.1 GB per fit under the memory guard,
  which refuses a fit (fatal in the driver) when its predicted peak exceeds the memory free at
  that moment. Check `jobs × 3.4 GB ≤ available memory` before launch (WSL/Docker VM limits
  count), and use fewer jobs if it fails.

## Setup

```bash
cd <the cleverly-tmle checkout used for studies>
git fetch origin claude/x6-part-a
git checkout -B x6-part-a origin/claude/x6-part-a
test "$(git rev-parse --short=8 HEAD)" = 01c425bd
git status -s   # must be empty
git branch --set-upstream-to=origin/claude/x6-part-a
```

If the branch has moved past 01c425bd, stop and report. Build or refresh `.venv` so it imports
`cleverly` from this tree (`uv pip install -e ".[dev,docs]"`). The declared run refuses a dirty
tree, a `HEAD` that differs from its upstream, or a `cleverly` imported from elsewhere. The
2-replicate smoke was run on this commit in the cloud; it ends with "independent performance
gates failed", as two replicates always do.

## Run

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
nohup .venv/bin/python -m tests.canonical.continuous_survival.regenerate \
  --jobs 8 --output /tmp/x6-cts-run1 > /tmp/x6-cts-run1.log 2>&1 &
```

Pass no other flag. After any stop, relaunch with a **new empty** `--output` (`/tmp/x6-cts-run2`,
...) and the same command otherwise, never `--fresh`; the checkpoints are reused.

## When it finishes

1. The run copies its record into `tests/canonical/continuous_survival/` whenever the driver
   wrote a manifest, even when a gated verdict fails.
2. Commit exactly the changed and new files under `tests/canonical/continuous_survival/`
   ("Regenerate continuous-time-survival at 01c425bd", with the session's trailer lines) and push
   to `claude/x6-part-a` (`git fetch` and `git rebase origin/claude/x6-part-a` first if the branch
   moved; only record files differ, so it rebases cleanly, otherwise stop and report). Do this
   whether the verdicts pass or fail.
3. Change nothing else; do not rerun to change a result; no PR.
4. Report to the X6 thread: the commit, wall time, scratch and checkpoint paths, failed fits per
   cell, whether every verdict passed (paste the error if not), and the output of
   `.venv/bin/python -m pytest -q tests/unit/test_continuous_survival_design.py`.
