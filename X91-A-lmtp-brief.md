# X91 part A runner brief: the `lmtp` comparator of `eliminated-competing-events` (queue item 66)

Runner model and effort: Eric's project instructions (study runners). Mechanical work only: no
design judgment, and no code, threshold, seed, test or artifact edits. Never rerun to change a
result.

**Placement.** Local, on the laptop: R package downloads are blocked in the cloud, so every R
phase runs locally (guide/studies.md, "Where a study runs"). It needs no Python gate run and blocks
nothing; it starts when the laptop has a free slot. Estimated cost (no smoke yet; the smoke below
measures it): about 5 fits of `lmtp` at n = 16,000 per replicate with saturated cell-mean
regressions and SL.glm ratio screens, so a few seconds a fit, about 10 to 15 local CPU-h for
2,800 replicates, about 1 h wall on 14 jobs. Budget cap: 50 local CPU-h (stage 2 stop rule; raised from 30 on 2026-12-02 after the smoke, so the full 2,800 replicates run).

**What it is.** A reference-only run (X59 machinery): it keeps the committed Python rows of
`tests/canonical/eliminated_competing_events/`, re-draws each replicate of the scenario
`ltmle_time_varying` from its seed, and runs only R `lmtp` 1.5.4 in the `cleverly-lmtp-crossfit:1.5.4`
image (built from `tests/canonical/lmtp_crossfit`). The gate is G1 in `parity.csv`: estimate
and standard error within 1e-6 of the committed subject on every paired replicate. Design and
review: `X91-A-lmtp-design-review.md`; inputs and claims in cleverly-tmle
`tests/studies/eliminated_competing_reference.py`.

## Machine and setup

- Repo `esbraun/cleverly-tmle`, branch `claude/project-thread-id4q1z`, commit `65b25435` (also
  in TRACKER item 66; use a later commit only if item 66 names one). `git fetch origin && git checkout claude/project-thread-id4q1z
  && git reset --hard origin/claude/project-thread-id4q1z`, then confirm HEAD is that commit.
- Venv: `uv venv --python 3.13 && uv pip install -e ".[dev,docs]"`; use `.venv/bin/python`.
- Docker running, at least 8 GB free disk.
- Jobs: `J=$(( $(nproc --all) - 2 ))`.
- Every command runs with
  `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1`.
- Every `--output` is a new empty directory outside the repo; logs go beside it, never into it.

## Keepalive

Start each long command in the background with output to a log outside the repo, and poll in
the foreground every few minutes with one short status line (process alive, last log line).
Never end your turn mid-run. After a restart, resume as described under each stage.

## Stage 1: smoke (three short runs, the plain one first)

**Rerun on 2026-12-02 at 65b25435.** The first stage 2 attempt (at 8573d1b2) stopped at
replicate 282 on the adapter's ratio screen: lmtp's own SL.glm ratios correlated 0.799 with the
correct saturated ones, under its 0.8 floor. 65b25435 fits those screen ratios with the
saturated learner. Rerun all three smokes into new directories (`smoke2-*`), push them under
`x91-smoke2/`, then start stage 2 with a new `--output` and a new `--cache` (the runner changed,
so the old checkpoints do not apply; delete `C:\Users\erics\x91-lmtp\cache`).

```
O=/tmp/x91-lmtp; mkdir -p $O
CLEVERLY_X91_MUTATION=none .venv/bin/python tests/canonical/eliminated_competing_events/regenerate.py --reference-only --reference-prefix 4 --jobs $J --reference-jobs $J --output $O/smoke-none > $O/smoke-none.log 2>&1
CLEVERLY_X91_MUTATION=total_effect .venv/bin/python tests/canonical/eliminated_competing_events/regenerate.py --reference-only --reference-prefix 4 --jobs $J --reference-jobs $J --output $O/smoke-total > $O/smoke-total.log 2>&1
CLEVERLY_X91_MUTATION=drop_death_factor .venv/bin/python tests/canonical/eliminated_competing_events/regenerate.py --reference-only --reference-prefix 4 --jobs $J --reference-jobs $J --output $O/smoke-drop > $O/smoke-drop.log 2>&1
```

The first builds the image. If the build or the source-time checks fail (`lmtp_competing_adapter.R`'s
SuperLearner check, `lmtp_saturated_learner.R`'s cell-mean and follower-rule self-checks), stop and report the log tail; do not edit anything. A
mutation smoke is expected to exit non-zero with failed parity rows: that is its purpose. Read
from each `parity.csv` (columns `quantity`, `estimand`, `max_abs_difference`):

- **none**: every G1 row's `max_abs_difference` at or below 1e-6. Replicate 2 has a node-2 cell
  whose relapse mean is 0 or 1, which `lmtp` clips, so a maximum of about 2e-7 to 3e-7 is
  expected and is not a defect. Any row above: stop, report
  the rows and the log tail, do not go on to stage 2.
- **total_effect**: at least one `estimate` row at or above 1e-5, or the driver stops after the R
  phase with "cells whose coverage is below 50%" on an lmtp cell. The second is what the smoke at
  8573d1b2 showed (coverage 0.0 on `ate_regimen[always vs never @ t=1]`): the total-effect fit is
  so far from the eliminated truth that it never covers, which is a move far above 1e-5. Accepted
  by the X91 thread on 2026-12-02.
- **drop_death_factor**: at least one `std_error` row at or above 1e-5, and every `estimate`
  row at or below 1e-6.
  At 65b25435 lmtp's own screen ratios are saturated, so the adapter's supplied-ratio screen may
  stop this smoke instead ("the supplied cumulative density ratio correlates ..."): that also
  counts as detection, since the screen saw the missing factor.

A mutation that does not reach its threshold: stop and report (the gate cannot see that
component). Also report the R seconds per replicate from the plain smoke log (the driver's
calibration or timing line) and the projected stage 2 CPU-h (seconds per replicate times
2,800 / 3600). If the projection exceeds 50 CPU-h, stop and report.

Push the three smoke output directories and logs (skip files over 20 MB) to cleverly-tmle branch
`claude/project-thread-id4q1z-ckpt` under `x91-smoke/`, from a second worktree, never the
running tree. Report to the X91 thread ("Prepare X91 lmtp comparator run") through the
coordinator: the commit of that push, the three verdicts above with their largest values, and
the timing. If all three pass, go on to stage 2 without waiting.

## Stage 2: declared reference-only run

Clean tree, HEAD equal to the pushed upstream, `CLEVERLY_X91_MUTATION` unset (or `none`).

```
.venv/bin/python tests/canonical/eliminated_competing_events/regenerate.py --reference-only --jobs $J --reference-jobs $J --output $O/ref --cache $O/cache > $O/ref.log 2>&1
```

- **Budget.** At the first progress line past 10% of the 2,800 replicates, project the total as
  elapsed CPU-h (wall hours times the worker count the driver's "worker plan" line prints) divided by the completed share. Above 50 CPU-h: stop the
  run (Ctrl-C, then remove its containers with `docker ps -q --filter ancestor=cleverly-lmtp-crossfit:1.5.4 | xargs -r docker rm -f`)
  and report the projection and the log tail. Do not relaunch without the X91 thread.
- **Resume.** Checkpoints live in `$O/cache` (the driver prints the path). After a stop, move any
  untracked files the run wrote under `tests/canonical/eliminated_competing_events/` out of the
  tree, check `git status -s` is empty, and rerun the same command with a new empty `--output`
  and the same `--cache`. Push `$O/cache` checkpoints to `claude/project-thread-id4q1z-ckpt`
  under `x91-ckpt/` at least hourly, from the second worktree.
- **On success** (exit 0): copy every file in `$O/ref` into
  `tests/canonical/eliminated_competing_events/` (it holds the updated `manifest.json`,
  `run.log`, `parity.csv`, `parity-replicates.csv`, `equivalence.csv`, `replicates.parquet` and
  the other artifacts it lists), commit them with message
  "X91: lmtp reference-only comparator run" and the session trailers, and push to
  `claude/project-thread-id4q1z`. If the push fails with "commit_refs", use the GitHub REST
  git data API. Do not change `pending_reference`; the X91 thread registers.
- **On failure** (non-zero exit): commit nothing; push `$O/ref.log` and `$O/ref` to the ckpt
  branch under `x91-failed/` and report the log tail. No rerun except to resume an interruption.

Read every exit code with `echo $?` straight after the command (a pipe or redirect wrapper can report 0 after a traceback). Report to the X91 thread through the coordinator: the results commit, the wall time, `J` and the worker count, the
G1 rows of `parity.csv` (largest `max_abs_difference` per quantity), the reference failure
count, and the exit code. Then run the docker hygiene from a `main` checkout
(`python -m tests.canonical.docker_hygiene`, read the plan, then `--apply`), and keep `$O`
until the X91 thread has read it.
