# P1 runner brief: projection-compositions pilot, then the declared run

Runner model and effort: Eric's project instructions (study runners). Mechanical: no design judgment,
no code, threshold, seed, test or artifact edits, no reruns to change a result.

## Machine and setup

- Repo `esbraun/cleverly-tmle`, branch `claude/project-thread-p7j75p`, commit `d26841492ee8592d53c23b845146aa84541975f9`
  (stage 2 uses the commit the P1 thread names when it hands back).
- Build the venv: `uv venv --python 3.13 && uv pip install -e ".[dev,docs]"`; use `.venv/bin/python`.
- Jobs: `J=$(nproc --all)`.
- Every command runs with
  `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1`.
- The run guard needs a clean tree with HEAD equal to its pushed upstream; it refuses to start otherwise.

## Keepalive (cloud machines restart when a session sits idle)

Start each command in the background with output redirected to a log file outside the repo.
Keep the session active for the whole run with foreground sleep-and-check polling every few
minutes (check the process and the log tail). Never end your turn mid-run. After a restart,
relaunch as below.

## Stage 1: pilot (about 25 CPU-h single-thread, about 6 to 7 h wall on 4 cores)

```
.venv/bin/python -m tests.studies.projection_compositions_pilot --raw /tmp/pc-pilot --jobs $J > /tmp/pc-pilot.log 2>&1
```

- No checkpoints: after a stop, delete `/tmp/pc-pilot` and rerun in full.
- On success it writes `tests/studies/projection_compositions_pilot.csv` and
  `tests/studies/projection_compositions_pilot_correlations.csv` and prints the computed R.
- Commit those two files (message "projection-compositions pilot", with the session trailers),
  push to `claude/project-thread-p7j75p` (fallback: GitHub `push_files` when push fails with
  "commit_refs"), and report to the P1 thread ("Extend EP learner compositions"): the commit, the
  printed R, the wall time and the log tail.
- Then wait: the P1 thread sets the budget and hands back a new commit for stage 2.

## Stage 2: declared run (about 58 CPU-h single-thread at R = 6,000; about 15 h wall on 4 cores)

After the P1 thread names the commit: `git fetch origin && git checkout <commit>` (on the branch,
HEAD equal to upstream), then

```
.venv/bin/python -m tests.canonical.projection_compositions.regenerate --output /tmp/pc-run-1 --jobs $J > /tmp/pc-run.log 2>&1
```

- Checkpoints: one per finished replicate under `~/.cache/cleverly/runs/<resume key>/checkpoints`;
  the driver prints both paths. Record them in your report.
- Relaunch after a stop: move any untracked files the run wrote into
  `tests/canonical/projection_compositions/` out of the tree, check `git status -s` is empty, and run
  the same command with a new empty `--output` (`/tmp/pc-run-2`, ...). Confirm `run.log` reports the
  reused checkpoints. Never pass `--fresh`.
- On success commit `tests/canonical/projection_compositions/` files: `replicates.parquet`,
  `summary.csv`, `equivalence.csv`, `performance-tests.csv`, `property-replicates.parquet`,
  `properties.csv`, `manifest.json`, `run.log`, and `property-failures.csv`,
  `property-failure-accounting.csv`, `property-failure-witnesses.parquet` if present. Push to the
  branch and report to the P1 thread: commit, wall time, failures count, and the verdict lines of
  `properties.csv`. Do not open a PR. Do not interpret red cells.
- On failure: stop, report the error and log path, edit nothing by hand.
