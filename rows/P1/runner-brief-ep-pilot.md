# P1 runner brief: learned-rule-ep-declared pilot, then the declared run

Runner model and effort: Eric's project instructions (study runners). Mechanical work only: no
design judgment, and no code, threshold, seed, test or artifact edits. Never rerun to change a
result.

Where: the local queue is preferred (16 cores: pilot about 3 to 4 h wall, run about 10 to 12 h).
A cloud runner works for the pilot (about 12 h wall on 4 cores). It is a fix-tier study for an
in-flight row, so it queues behind fix studies and ahead of net-new feature studies.

## Machine and setup

- Repo `esbraun/cleverly-tmle`, branch `claude/project-thread-p7j75p`, commit `fe674c963d4f52421c7f7aa92a077baa5a46feba`.
  Stage 2 uses the commit the P1 thread names when it hands back.
- Venv: `uv venv --python 3.13 && uv pip install -e ".[dev,docs]"`; use `.venv/bin/python`.
- Jobs: `J=$(nproc --all)`.
- Every command runs with
  `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1`.
- The run guard needs a clean tree with HEAD equal to its pushed upstream; it refuses to start otherwise.

## Keepalive (cloud only)

Start each command in the background, with output redirected to a log file outside the repo.
Keep the session active for the whole run by polling in the foreground every few minutes: check
the process and the log tail. Never end your turn mid-run. After a restart, relaunch as below.

## Stage 1: pilot (about 49 CPU-h single-thread)

```
.venv/bin/python -m tests.studies.learned_rule_ep_declared_pilot --raw /tmp/lred-pilot --jobs $J > /tmp/lred-pilot.log 2>&1
```

- The pilot has no checkpoints. After a stop, delete `/tmp/lred-pilot` and rerun in full.
- On success it writes `tests/studies/learned_rule_ep_declared_pilot.csv` and prints
  "calibration R from the pilot: ...".
- Commit that one file with the message "learned-rule-ep-declared pilot" and the session
  trailers, and push to `claude/project-thread-p7j75p`. If the push fails with "commit_refs",
  use GitHub `push_files` instead.
- Report to the P1 thread ("Extend EP learner compositions"): the commit, the printed R, the
  wall time and the log tail. Keep `/tmp/lred-pilot/pilot-rows.parquet` until the P1 thread
  says it has read the pilot.
- Then wait. The P1 thread declares R and hands back a new commit for stage 2.

## Stage 2: declared run (about 211 CPU-h single-thread as declared; measured nearer 150 to 160)

After the P1 thread names the commit: `git fetch origin && git checkout <commit>` (on the branch,
HEAD equal to upstream), then

```
.venv/bin/python -m tests.canonical.learned_rule_ep_declared.regenerate --output /tmp/lred-run-1 --jobs $J > /tmp/lred-run.log 2>&1
```

- Checkpoints: one per finished replicate under `~/.cache/cleverly/runs/<resume key>/checkpoints`.
  The driver prints both paths; record them in your report.
- To relaunch after a stop: move any untracked files the run wrote in
  `tests/canonical/learned_rule_ep_declared/` out of the tree, check that `git status -s` is
  empty, and run the same command with a new empty `--output` (`/tmp/lred-run-2`, and so on).
  Confirm that `run.log` reports the reused checkpoints. Never pass `--fresh`.
- On success, commit every file the run wrote in `tests/canonical/learned_rule_ep_declared/`
  (`RUN_FILES` in `tests/studies/learned_rule_ep_declared.py`). Include the three
  `property-failure*` files if present. Push to the branch and report to the P1 thread: the
  commit, the wall time, the failure count, and the verdict lines of `properties.csv`.
- Do not open a PR, and do not interpret red cells.
- On failure: stop, report the error and the log path, and edit nothing by hand.
