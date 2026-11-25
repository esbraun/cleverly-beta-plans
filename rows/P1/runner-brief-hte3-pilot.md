# P1 runner brief: the ep-hte3 numpy pilot (PR 4b)

Runner model and effort: Eric's project instructions (study runners). Mechanical work only: no
design judgment, and no code, threshold, seed, test or artifact edits. Never rerun to change a
result.

Where: a cloud runner is fine. The pilot is pure Python (no Docker, no R). A 2-replicate smoke
measured about 330 CPU-s per replicate over all ten parent groups, so the 30-replicate pilot is
about 2.7 CPU-h (the plan budgeted 6.7), under an hour of wall time on 4 cores. It is a feature
study for an in-flight row, so it queues behind fix studies.

## Machine and setup

- Repo `esbraun/cleverly-tmle`, branch `claude/p1-pr4b`, commit `aa94806d`.
- Venv: `uv venv --python 3.13 && uv pip install -e ".[dev,docs]"`; use `.venv/bin/python`.
- Jobs: `J=$(nproc --all)`.
- Every command runs with
  `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1`.

## Keepalive

Start the command in the background with output to a log outside the repo, and poll in the
foreground every few minutes (process and log tail). Never end your turn mid-run.

## The pilot

```
.venv/bin/python -m tests.studies.ep_hte3_pilot --raw /tmp/hte3-pilot --jobs $J > /tmp/hte3-pilot.log 2>&1
```

- It resumes: each finished replicate is appended to `/tmp/hte3-pilot/<parent>__<group>.jsonl`.
  After a stop, rerun the same command with the same `--raw`; do not delete the directory. Do not
  pass `--replicates`, `--groups` or `--csv`.
- Each log line is `parent group replicate seconds`. On success it prints `wall seconds: N` and
  five sizing lines from `design_numbers()`: `replicates:`, `reported:`, `family pass:`,
  `M1 miss probability:` and `declared run CPU-hours (Python phase):`.
- It writes `tests/studies/ep_hte3_pilot.csv`. Commit that one file with the message
  "ep-hte3 pilot" and the session trailers, and push to `claude/p1-pr4b`. If the push fails with
  "commit_refs", use GitHub `push_files`.
- Then run `.venv/bin/python -m pytest -q tests/unit/test_ep_hte3_design.py` and report its last
  line (the pilot-coverage test stops skipping; the declared-replicates test still skips).

## Report

To the P1 thread ("Extend EP learner compositions"): the commit, every sizing line the pilot
printed, the wall time and CPU-h, the pytest line, and the log tail. Keep `/tmp/hte3-pilot` until
the P1 thread has read it. Do not open a pull request. The R smoke and the declared run need
Docker and come in a later brief.
