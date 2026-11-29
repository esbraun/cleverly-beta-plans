# X125 runner briefs: the pilot and the declared run of `variable-importance`

Both runs happen on the code branch before its PR merges: the project rule is that a row merges only after its Python studies pass and are committed to the branch. Brief 1 runs on branch `claude/x125-max-t` at commit `1dff5402393ae1541886decb0b040982c8cd493f` (cleverly-tmle PR #875, kept in draft until the declared run passes). The row thread names `<COMMIT>` for brief 2 after the declaration commit.

Runner: a cloud runner thread on **Sonnet, medium effort**. Each brief is mechanical. The runner
makes no design judgment and edits no code, threshold, seed, test or artifact. It never reruns to
change a result and never interprets a red cell.

## Common setup (both briefs)

- Repo `esbraun/cleverly-tmle`, branch `claude/x125-max-t`, commit as the brief names. Run `mkdir -p ~/x125-runs && git fetch origin &&
  git checkout claude/x125-max-t && git reset --hard origin/claude/x125-max-t`, then check `git rev-parse HEAD`
  equals that commit and `git status -s` is empty. The run guard refuses a dirty tree or a HEAD not
  equal to its pushed upstream.
- Venv: `uv venv --python 3.13 && uv sync --locked --extra dev --extra docs` (the lock decides
  table digits; `guide/environment.md`). Use `.venv/bin/python`.
- Jobs: `J=$(nproc --all)`.
- Every command runs with
  `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1`.
- Never run the fast suite or any other heavy job beside a run.
- **Keepalive.** Cloud machines restart when a session sits idle. Start each run with the shell's
  background mode (`run_in_background`), output redirected to a log under `~/x125-runs/`, and
  watch it with the Monitor tool (an until-loop on the log's `exit` line), checking the PID and the
  log tail every few minutes. Foreground `sleep` is blocked in this environment. Never end the turn
  mid-run. After a restart, relaunch as each brief says.
- **Push fallback.** When `git push` fails server-side ("commit_refs"), push the same files with the
  GitHub `push_files` tool.
- Commit trailers: the session attribution lines the environment gives.
- Report to the X125 row thread ("Redesign X125 variable importance study", cmsg_013CscbJrJhves7imeu355zq6ZDadkTgpnTz84nMfKxjad) with `message_thread`, not to the coordinator's chat.

## Brief 1: the declared pilot

Purpose: per-row planning readings at n = 4,000 for the 12 scenarios, 800 replicates each, on the
salted stream `variable-importance/pilot`. The pilot fixes R through the design test, and its draws
enter no verdict.

Budget: about 3.2 cloud vCPU-hours (≈ 4 with overhead), about 1 hour of wall time on 4 vCPUs.
CPU ceiling: 8 vCPU-hours. If the log's progress line projects past it, stop and report.

1. Smoke (writes nothing):

   ```
   OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
     .venv/bin/python -m tests.studies.variable_importance_properties --smoke --jobs $J \
     > ~/x125-runs/vi-smoke.log 2>&1; echo "exit $?" >> ~/x125-runs/vi-smoke.log
   ```

   It must end `exit 0` and print the per-cell smoke readings and "identity gate: passed". It also
   prints the projected size of each output file; if the replicates CSV or the Parquet file is
   projected over 90 MB, stop and report. On any other result, stop and report the log.

2. Pilot:

   ```
   OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
     .venv/bin/python -m tests.studies.variable_importance_properties --pilot --raw ~/x125-runs/vi-pilot --jobs $J \
     > ~/x125-runs/vi-pilot.log 2>&1; echo "exit $?" >> ~/x125-runs/vi-pilot.log
   ```

   - **Checkpoints:** one file per finished (scenario, replicate) under
     `~/x125-runs/vi-pilot/checkpoints/`. **Resume:** after a stop or a machine restart, check that
     `git status -s` is empty, then rerun the identical command with the same `--raw ~/x125-runs/vi-pilot`.
     The log must report the number of reused checkpoints. Never delete the checkpoint directory
     to start over, and never pass another `--raw` for the same pilot.
   - On success it writes `tests/studies/variable_importance_pilot.csv` and prints the declared R
     and the family pass probability.

3. Commit **only** `tests/studies/variable_importance_pilot.csv` (message "variable-importance
   pilot (X125)"). Push to `claude/x125-max-t`. Do not open a PR.

4. Report: the commit SHA, the printed R and pass probability, the wall time, the reused-checkpoint
   count if any, and the last 40 log lines. Then stop. The row thread writes the declaration commit
   and hands back brief 2.

## Brief 1b: the pilot extension (design rev 3, §9a)

Runs on branch `claude/x125-max-t` at commit `6cfe8d16cce703f125ef59d33da3f83286391cef` (the
rev-3 sizing after its design review). Brief 1 is done (pilot committed at `69e2ad302`).

Purpose: read the four calibration arms (`nulls_beside_signals`, rows X1 and X5, both
configurations) on 4,000 fresh draws each: replicates 800 to 4,799 on the stream
`variable-importance/pilot-extension`. The draws enter no verdict.

Budget: about 2.7 cloud vCPU-hours, about 45 minutes of wall time on 4 vCPUs. CPU ceiling:
6 vCPU-hours. If the log's progress line projects past it, stop and report.

1. Extension:

   ```
   OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
     .venv/bin/python -m tests.studies.variable_importance_properties --pilot-extension --raw ~/x125-runs/vi-extension --jobs $J \
     > ~/x125-runs/vi-extension.log 2>&1; echo "exit $?" >> ~/x125-runs/vi-extension.log
   ```

   - **Checkpoints and resume** as in brief 1, with `--raw ~/x125-runs/vi-extension`. Never
     reuse brief 1's `~/x125-runs/vi-pilot` directory.
   - On success it writes `tests/studies/variable_importance_pilot_extension.csv` and prints the
     declared R and family pass. A `RuntimeError` ("no R up to 8000 sizes the family") after the
     CSV exists is an expected outcome, not a run failure: the log then ends with a nonzero
     exit. Commit the CSV and report the error line. Any traceback before the CSV exists is a
     failure: stop and report the log.
   - Report the `failure records:` count whatever it is. Do not rerun to change it.

2. Commit **only** `tests/studies/variable_importance_pilot_extension.csv` (message
   "variable-importance pilot extension (X125)"). Push to `claude/x125-max-t`. Do not open a PR.

3. Report: the commit SHA, the printed R and pass probability (or the error line), the wall
   time, the reused-checkpoint count if any, and the last 40 log lines. Then stop.

## Brief 1c: the second pilot extension (design rev 3.1, Eric's choice of 2026-11-28)

Brief 1b ran (`287cbcf8c`): its 4,000 draws read the cross-fitted X5 SE ratio at 1.040 and no R
up to 8,000 sized the family. Brief 1c carries the extension to 8,000 fresh draws.

Runs on branch `claude/x125-max-t` at commit `85a65e77a` (fill the full SHA from
`git rev-parse origin/claude/x125-max-t` and check it starts with `85a65e77a`).

Budget: about 5.4 cloud vCPU-hours, about 70 minutes of wall time on 4 vCPUs (replicates 800 to
4,799 are refitted identically, 4,800 to 8,799 are new). CPU ceiling: 10 vCPU-hours.

1. The command of brief 1b, step 1, with `--raw ~/x125-runs/vi-extension-2` and the log
   `~/x125-runs/vi-extension-2.log`. Never reuse `~/x125-runs/vi-extension`. Checkpoints,
   resume and the expected `RuntimeError` read as in brief 1b.
2. It overwrites `tests/studies/variable_importance_pilot_extension.csv`. Commit **only** that
   file (message "variable-importance pilot extension to 8,000 (X125)"). Push to
   `claude/x125-max-t`. Do not open a PR.
3. Report as in brief 1b, step 3.

## Brief 2: the declared run

Runs on branch `claude/x125-max-t` at the declaration commit
`6ea56fa93f71fb4b681cce889298a7d43030172f` (`<COMMIT>` below; the first launch at `013b36b86` stopped before any fit on a missing `PRIMARY_N`), which holds R = 12,000 computed
from the committed pilot and its extension, and passed the declaration re-review.

Budget (rev 3.1, declared R = 12,000, R_primary = 1,600): about 48 cloud vCPU-hours (≈ 60 with
overhead), about 15 hours of wall time on 4 vCPUs. CPU ceiling: 75 vCPU-hours. If the projected
total passes it, stop and report. (Raised to 90 vCPU-hours after the runner's smoke measured
1.87 s per fit, about 74 CPU-hours and 19 hours of wall time; use `~/x125-runs/vi-run-2`.)

Before the run, at `<COMMIT>`: run the smoke of brief 1, step 1 (it projects file sizes at the
declared R). If any file is projected over 90 MB, stop and report. Also read its "s per fit"
line: if that number × 143,200 / 3,600 exceeds 90 (about 2.26 s per fit), stop and report.

```
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  .venv/bin/python -m tests.canonical.variable_importance.regenerate --output ~/x125-runs/vi-run-1 --jobs $J \
  > ~/x125-runs/vi-run.log 2>&1; echo "exit $?" >> ~/x125-runs/vi-run.log
```

- A declared run takes `--output` (a new empty directory outside the repo) and `--jobs`, and nothing
  else. Never pass `--fresh`, `--cache`, `--allow-failures` or `--replicates`.
- **Checkpoints:** the driver prints the resume key and the checkpoint path under
  `~/.cache/cleverly/runs/<resume key>/checkpoints`. Record both in the report.
- **Relaunch after a stop** (the relaunch trap): a run writes primary artifacts into
  `tests/canonical/variable_importance/` before its property phase ends, and the resume key hashes
  the tree. Move every untracked file the run wrote there out of the tree (to `~/x125-runs/vi-moved-<n>/`),
  check `git status -s` is empty, and rerun the same command with a new empty output
  (`--output ~/x125-runs/vi-run-2`, then `-3`, ...). Confirm in `run.log` that the cached phases and
  checkpoints were reused.
- On success, list the untracked files under `tests/canonical/variable_importance/`
  (`git status -s --untracked-files=all tests/canonical/variable_importance/`): commit exactly
  that list. Expected today: `replicates.parquet`,
  `summary.csv`, `performance-tests.csv`, `equivalence.csv`, `property-replicates.parquet`,
  `properties.csv`, the twelve `variable-importance-replicates-<configuration>-<law>.csv`
  files, `manifest.json`, `run.log`, plus any of `failures.csv`,
  `failure-accounting.csv`, `property-failures.csv`, `property-failure-accounting.csv` and
  `property-failure-witnesses.parquet` that the run wrote. Commit every file the run wrote and no
  other. Message: "variable-importance declared run (X125)". Before committing, check each file is under 90 MB. Push to `claude/x125-max-t`. Do not open a PR.
- Report: the commit SHA, the wall time, the resume key, the failure count, and the `passed` column
  of `properties.csv` copied verbatim with cell names. Do not interpret red cells. The row thread
  reads them.
- On a failure that stops the run (traceback, identity gate, shape gate), stop and report the error
  and the log path. Edit nothing.
- **Red gates are a result.** If the log shows the files copied into
  `tests/canonical/variable_importance/` and then "gates failed" with a nonzero exit, that is a
  finished run with red cells, not a crash. Commit and push the untracked file list exactly as on
  success, then report the failed gates verbatim with the `passed` and `property_passed` columns.
  Do not rerun.
