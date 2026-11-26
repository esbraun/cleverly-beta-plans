# X125 runner briefs: the pilot and the declared run of `variable-importance`

Both runs happen only after the **code PR has merged** (design.md §16, step 1) and the study modules
are on the branch the row thread names. Until then neither brief may start. The row thread fills
the two placeholders, `<BRANCH>` and `<COMMIT>`, when it hands a brief to the coordinator.

Runner: a cloud runner thread on **Sonnet, medium effort**. Each brief is mechanical. The runner
makes no design judgment and edits no code, threshold, seed, test or artifact. It never reruns to
change a result and never interprets a red cell.

## Common setup (both briefs)

- Repo `esbraun/cleverly-tmle`, branch `<BRANCH>`, commit `<COMMIT>`. Run `git fetch origin &&
  git checkout <BRANCH> && git reset --hard origin/<BRANCH>`, then check `git rev-parse HEAD`
  equals `<COMMIT>` and `git status -s` is empty. The run guard refuses a dirty tree or a HEAD not
  equal to its pushed upstream.
- Venv: `uv venv --python 3.13 && uv sync --locked --extra dev --extra docs` (the lock decides
  table digits; `guide/environment.md`). Use `.venv/bin/python`.
- Jobs: `J=$(nproc --all)`.
- Every command runs with
  `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1`.
- Never run the fast suite or any other heavy job beside a run.
- **Keepalive.** Cloud machines restart when a session sits idle. Start each run in the background
  with output redirected to a log outside the repo. Keep the session active for the whole run with
  foreground sleep-and-check polling every few minutes (check the PID and `tail` of the log). Never
  end the turn mid-run. After a restart, relaunch as each brief says.
- **Push fallback.** When `git push` fails server-side ("commit_refs"), push the same files with the
  GitHub `push_files` tool.
- Commit trailers: the session attribution lines the environment gives.
- Report to the X125 row thread, not to the coordinator's chat.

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
     > /tmp/vi-smoke.log 2>&1; echo "exit $?" >> /tmp/vi-smoke.log
   ```

   It must end `exit 0` and print the per-cell smoke readings and "identity gate: passed". On any
   other result, stop and report the log.

2. Pilot:

   ```
   OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
     .venv/bin/python -m tests.studies.variable_importance_properties --pilot --raw /tmp/vi-pilot --jobs $J \
     > /tmp/vi-pilot.log 2>&1; echo "exit $?" >> /tmp/vi-pilot.log
   ```

   - **Checkpoints:** one file per finished (scenario, replicate) under
     `/tmp/vi-pilot/checkpoints/`. **Resume:** after a stop or a machine restart, check that
     `git status -s` is empty, then rerun the identical command with the same `--raw /tmp/vi-pilot`.
     The log must report the number of reused checkpoints. Never delete the checkpoint directory
     to start over, and never pass another `--raw` for the same pilot.
   - On success it writes `tests/studies/variable_importance_pilot.csv` and prints the declared R
     and the family pass probability.

3. Commit **only** `tests/studies/variable_importance_pilot.csv` (message "variable-importance
   pilot (X125)"). Push to `<BRANCH>`. Do not open a PR.

4. Report: the commit SHA, the printed R and pass probability, the wall time, the reused-checkpoint
   count if any, and the last 40 log lines. Then stop. The row thread writes the declaration commit
   and hands back brief 2.

## Brief 2: the declared run

Starts only after the row thread names the declaration commit (`<COMMIT>`), which holds the R
computed from the committed pilot and passed design re-review.

Budget: about 16.5 cloud vCPU-hours at R = 3,200 (≈ 21 with overhead), about 5 to 6 hours of wall
time on 4 vCPUs. CPU ceiling: 35 vCPU-hours. If the projected total passes it, stop and report.

```
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  .venv/bin/python -m tests.canonical.variable_importance.regenerate --output /tmp/vi-run-1 --jobs $J \
  > /tmp/vi-run.log 2>&1; echo "exit $?" >> /tmp/vi-run.log
```

- A declared run takes `--output` (a new empty directory outside the repo) and `--jobs`, and nothing
  else. Never pass `--fresh`, `--cache`, `--allow-failures` or `--replicates`.
- **Checkpoints:** the driver prints the resume key and the checkpoint path under
  `~/.cache/cleverly/runs/<resume key>/checkpoints`. Record both in the report.
- **Relaunch after a stop** (the relaunch trap): a run writes primary artifacts into
  `tests/canonical/variable_importance/` before its property phase ends, and the resume key hashes
  the tree. Move every untracked file the run wrote there out of the tree (to `/tmp/vi-moved-<n>/`),
  check `git status -s` is empty, and rerun the same command with a new empty output
  (`--output /tmp/vi-run-2`, then `-3`, ...). Confirm in `run.log` that the cached phases and
  checkpoints were reused.
- On success, commit from `tests/canonical/variable_importance/`: `replicates.parquet`,
  `summary.csv`, `performance-tests.csv`, `equivalence.csv`, `property-replicates.parquet`,
  `properties.csv`, `manifest.json`, `run.log`, plus any of `failures.csv`,
  `failure-accounting.csv`, `property-failures.csv`, `property-failure-accounting.csv` and
  `property-failure-witnesses.parquet` that the run wrote. Commit every file the run wrote and no
  other. Message: "variable-importance declared run (X125)". Push to `<BRANCH>`. Do not open a PR.
- Report: the commit SHA, the wall time, the resume key, the failure count, and the `passed` column
  of `properties.csv` copied verbatim with cell names. Do not interpret red cells. The row thread
  reads them.
- On a failure that stops the run (traceback, identity gate, shape gate), stop and report the error
  and the log path. Edit nothing.
