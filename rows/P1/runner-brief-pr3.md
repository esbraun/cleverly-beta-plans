# P1 runner brief: projection-methods pilot, then the declared run

Runner model and effort: Eric's project instructions (study runners). Mechanical work only: no
design judgment, and no code, threshold, seed, test or artifact edits. Never rerun to change a
result.

Where: a cloud runner is fine. The whole job is small (pilot about 0.5 CPU-h, declared run about
2.3 to 3.4 CPU-h, so under an hour of wall time on 4 cores for each stage). It is a feature study
for an in-flight row, so it queues behind fix studies.

## Machine and setup

- Repo `esbraun/cleverly-tmle`, branch `claude/p1-pr3`, commit `e0511702` (stage 1). Stage 2
  uses the commit the P1 thread names when it hands back.
- Venv: `uv venv --python 3.13 && uv pip install -e ".[dev,docs]"`; use `.venv/bin/python`.
- Jobs: `J=$(nproc --all)`.
- Every command runs with
  `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1`.
- The run guard needs a clean tree with HEAD equal to its pushed upstream.

## Keepalive

Start each command in the background with output to a log outside the repo, and poll in the
foreground every few minutes (process and log tail). Never end your turn mid-run.

## Stage 1: pilot

```
.venv/bin/python -m tests.studies.projection_methods_pilot --raw /tmp/pm-pilot --jobs $J > /tmp/pm-pilot.log 2>&1
```

- No checkpoints: after a stop, delete `/tmp/pm-pilot` and rerun in full.
- On success it writes `tests/studies/projection_methods_pilot.csv` and
  `tests/studies/projection_methods_pilot_correlations.csv`. Commit both with the message
  "projection-methods pilot" and the session trailers, and push to `claude/p1-pr3`. If the push
  fails with "commit_refs", use GitHub `push_files`.
- Report to the P1 thread ("Extend EP learner compositions"): the commit, the printed sizing
  line, the wall time and the log tail. Keep `/tmp/pm-pilot` until the P1 thread has read it.
- Then wait. The P1 thread declares R (or asks for `--stream pilot_2`) and hands back a commit.

## Stage 2: declared run

After the P1 thread names the commit: `git fetch origin && git checkout claude/p1-pr3 && git reset --hard origin/claude/p1-pr3`
and confirm HEAD is that commit, then

```
.venv/bin/python -m tests.canonical.projection_methods.regenerate --output /tmp/pm-run-1 --jobs $J > /tmp/pm-run.log 2>&1
```

- Checkpoints live under `~/.cache/cleverly/runs/<resume key>/checkpoints`; the driver prints the
  paths. To relaunch after a stop: move untracked files the run wrote in
  `tests/canonical/projection_methods/` out of the tree, check `git status -s` is empty, and rerun
  with a new empty `--output`. Never pass `--fresh`.
- On success, commit every file the run wrote in `tests/canonical/projection_methods/`
  (`RUN_FILES`, plus `CONDITIONAL_RUN_FILES` if written, in `tests/studies/projection_methods.py`),
  with `git add -f` for any `.gz`, message "projection-methods declared run" and the session
  trailers, and push to `claude/p1-pr3`.
- Report to the P1 thread: the commit, the verdict lines the driver prints, the wall time and
  CPU-h, and the log tail. Do not open a pull request.
