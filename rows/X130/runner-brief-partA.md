# X130 Part A runner brief: the `learner-assessment-point` declared run

Runner model and effort: Sonnet 5.5 at medium effort (project instructions). Mechanical work only:
no design judgment, and no code, threshold, seed, test or artifact edits. Never rerun to change a
result.

**Where: one cloud runner, now.** Cloud estimate: about 21.5 CPU-h (re-review 2's projection from
the smoke at scale 0.01 and the pilot's per-pipeline times), so about 5.5 to 6 hours on 4 cores,
plus about an hour to set up and push. Local estimate: the laptop holds X6 item 63 until about
12-01, so a local start waits a day or more. Cloud wins.

| phase | keys | CPU-h |
| --- | --- | --- |
| ladder (cell 2) | 500 | 13.0 |
| drift (cell 3) | 450 | 3.75 |
| tuning sets | 400 | 4.2 |
| P-slow direct simulation | 4,000 | 0.24 |
| primary (P-ok) | 1,000 | 0.36 |

The longest single key is about 3 minutes.

## Machine and setup

- Repo `esbraun/cleverly-tmle`, branch `claude/project-thread-2q1eja`, commit `5a646ef0`.
  `git fetch origin claude/project-thread-2q1eja && git checkout --detach 5a646ef0`, then create a
  local branch tracking a pushed ref that points at that same commit (the run guard needs HEAD
  equal to its pushed upstream on a clean tree). If the X130 thread has moved the branch, push
  `5a646ef0` to your own session branch and track that.
- Venv: `uv venv --python 3.13 && uv pip install -e ".[dev]"`; use `.venv/bin/python`.
- Jobs: `J=$(nproc --all)`.
- Every command runs with
  `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1`.

## Keepalive

Start the run in the background with output to a log outside the repo, and poll in the
foreground every few minutes with one short status line (process alive, keys done out of total,
last log line). Never end your turn mid-run. After a machine restart, relaunch as below.

## The run

```
.venv/bin/python -m tests.canonical.learner_assessment_point.regenerate --output /tmp/lap-run-1 --jobs $J > /tmp/lap-run.log 2>&1
```

- The primary phase (1,000 P-ok fits) runs first, then the property phase (5,350 keys, the
  ladder first).
- **Budget check.** At the first checkpoint after an hour, compare keys done with the table
  above. If the run is on track to take over 9 hours of wall time on 4 cores, report to the X130
  thread ("Plan and build nuisance validation tools") and keep running unless it says stop.
- **Checkpoints** live under `~/.cache/cleverly/runs/learner-assessment-point-<resume key>/`;
  the driver prints the path. Push them at least hourly from a second worktree (never the running
  tree) to the branch `<your session branch>-ckpt`, and post each push's commit to the X130 thread.
  A successor restores them by copying that directory back to the same path before relaunching.
- **Relaunch after a stop:** move any untracked files the run wrote in
  `tests/canonical/learner_assessment_point/` out of the tree, check `git status -s` is empty,
  restore checkpoints if the machine is new, and rerun with a new empty `--output`. Never pass
  `--fresh`. Confirm the log says it reused the cached phase.
- A lost key is recorded in `property-failures.csv` and turns its gated row red; it is never
  refilled. Do not rerun to recover one.
- The run is `reporting`: a red verdict still publishes. The red-cell reading is in the
  docstring of `tests/canonical/learner_assessment_point/regenerate.py`.

## When it finishes

- Commit every file the run copied into `tests/canonical/learner_assessment_point/`
  (`replicates.parquet`, `property-replicates.parquet` or its parts, `summary.csv`,
  `properties.csv`, `performance-tests.csv`, `equivalence.csv`, `manifest.json`, `run.log`, and
  the failure files if written), message "learner-assessment-point declared run" with the
  session trailers, and push to your session branch. If the push fails with "commit_refs", use
  the REST git data API.
- Report to the X130 thread: the commit, the `properties.csv` rows (property, cell, role,
  passed), the count of lost keys, the wall time and CPU-h, and the log tail. Do not open a pull
  request; the X130 thread registers the result.
