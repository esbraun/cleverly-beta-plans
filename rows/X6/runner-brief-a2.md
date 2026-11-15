# X6 PR A: runner brief for the declared run of `continuous-survival-variance` (relaunch)

The first launch at 2221f6b3 stopped after 5h20m on an uncaught `CapabilityError` (a draw whose
treated arm had no cause-2 event by the first target time). Commit 0cb80a56 makes that refusal,
and the follow-up one beside it, a `DataError`, which the driver records as a lost replicate, as
the pilot already counted them. The resume key includes the git HEAD, so the old checkpoints
(`/root/.cache/cleverly/runs/continuous-survival-variance/205384109d4a`) cannot be reused: the
run starts from zero. Delete that old scratch directory first to free disk
(`rm -rf /root/.cache/cleverly/runs/continuous-survival-variance/205384109d4a`), and never copy
checkpoints between scratch directories.

Mechanical brief for a run-only thread. If anything differs from this brief, stop and report to
the X6 thread ("Add continuous-time survival and competing risks").

## What

The declared run of the gated study `continuous-survival-variance` (the switched variance S):
6,000 primary fits per cell in five cells (V1, V3, V4, V7 gated; V2 reported), plus the study's
controls and property cells, as the record declares. The committed pilot and its diagnosis are in
place, so the run's pilot check passes (`regenerate.pilot_refusals()` is empty at this commit).

- Repo: esbraun/cleverly-tmle, branch `claude/x6-part-a`, commit `0cb80a56`.
- Budget: about 40 CPU-hours (median 2.3 to 6.0 s per fit), 60 with margin, so about 10 to 15
  hours on 4 cores. Stop and report if it passes 24 hours of wall time.
- I ran the 2-replicate smoke on this commit myself; skip it. (At 2 replicates the driver's
  "coverage below 50%" join guard can fire by chance, which is why the smoke is not part of this
  brief.)

## Setup

```bash
cd /home/user/cleverly-tmle
git fetch origin claude/x6-part-a
git checkout -B x6-part-a origin/claude/x6-part-a
test "$(git rev-parse --short=8 HEAD)" = 0cb80a56
git status -s   # must be empty
git branch --set-upstream-to=origin/claude/x6-part-a
.venv/bin/python -c "from tests.canonical.continuous_survival_variance import regenerate as r; print(r.pilot_refusals())"   # must print []
```

The declared run refuses a dirty tree, a `HEAD` that differs from its upstream, or a `cleverly`
imported from elsewhere, so keep the tree clean (logs go to `/tmp`). If the branch has moved past
0cb80a56 when you start, stop and report rather than run a newer commit.

## Run

```bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
JOBS=$(nproc --all)
nohup .venv/bin/python -m tests.canonical.continuous_survival_variance.regenerate \
  --jobs "$JOBS" --output /tmp/x6-variance-r2-run1 > /tmp/x6-variance-r2-run1.log 2>&1 &
```

Pass no other flag: a declared run takes `--output`, `--jobs` and `--fresh` only. Each finished
replicate is checkpointed outside the repository. After any stop or machine restart, relaunch
with a **new empty** `--output` (`/tmp/x6-variance-r2-run2`, and so on) and the same command
otherwise, never `--fresh`; the log then says how many checkpointed replicates it reused.

**Keepalive.** Keep the session active for the whole run with foreground sleep-and-check polling
every few minutes (tail the log), and never end the turn mid-run.

## When it finishes

1. Read the end of the log. The run copies its record into
   `tests/canonical/continuous_survival_variance/` whenever the driver wrote a manifest, even when
   a gated verdict fails (the run then ends with that error).
2. If files were copied: commit exactly the changed and new files under
   `tests/canonical/continuous_survival_variance/` ("Run continuous-survival-variance at
   0cb80a56", with the session's trailer lines) and push to `claude/x6-part-a`; on a server-side
   push failure use the GitHub `push_files` tool. Do this whether the verdicts pass or fail.
3. Change nothing else; do not rerun to change a result; no PR.
4. Report to the X6 thread: the commit, wall time, the scratch `--output` path(s) and the
   checkpoint path the driver printed, the failed fits per cell, whether every verdict passed
   (paste the error if not), the content of `ship-rule.csv` and `floors.csv` if written, and the
   output of `.venv/bin/python -m pytest -q tests/unit/test_continuous_survival_variance_design.py`.
