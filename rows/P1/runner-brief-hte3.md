# P1 runner brief: the ep-hte3 R smoke, then the declared run (PR 4b)

Runner model and effort: Eric's project instructions (study runners). Mechanical work only: no
design judgment, and no code, threshold, seed, test or artifact edits. Never rerun to change a
result.

Where: the local laptop, because both stages need Docker. Stage 1 (the smoke) ran at
`005b1dad` and is committed as `0112674c`; only stage 2 remains. It starts only when the laptop
is otherwise idle: no other study, build or container running. Its expected cost is about 35 to
40 local CPU-h uncontended (R = 100 per reading cell, 20 for M1 and M2). The committed smoke
projects 73.4 CPU-h (Python 70.1, R 3.3), measured about 2x oversubscribed; the 35 to 40 figure
assumes that oversubscription explains the difference. The in-run projection below is the
guard.

## Machine and setup

- Repo `esbraun/cleverly-tmle`, branch `claude/p1-pr4b`, commit `005b1dad` (stage 1). Stage 2
  uses the commit the P1 thread names when it hands back.
- Venv: `uv venv --python 3.13 && uv pip install -e ".[dev,docs]"`; use `.venv/bin/python`.
- Docker running; at least 8 GB free disk for the image.
- Jobs: `J=$(( $(nproc --all) - 2 ))`.
- Every command runs with
  `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1`.

## Keepalive

Start each long command in the background with output to a log outside the repo, and poll in
the foreground every few minutes (process and log tail). Never end your turn mid-run.

## Stage 1: image and smoke (done: `0112674c`)

Build the image (the driver also builds it on first use; building first makes a failure
cheap to read):

```
docker build -t cleverly-hte3:eac64673 tests/canonical/hte3_ep > /tmp/hte3-build.log 2>&1
```

The build ends with a `stopifnot` on the package versions. If it fails, stop and report the
log tail; do not edit the Dockerfile. Then:

```
.venv/bin/python -m tests.canonical.hte3_ep.regenerate --smoke 2 --output /tmp/hte3-smoke --jobs $J > /tmp/hte3-smoke.log 2>&1
```

- A failure that names the nuisance round trip, an unknown scale, missing ISE points, glmnet
  seeing no fit or an empty coefficient vector is a `study_fatal_error`: stop and report the
  log tail. Do not rerun.
- On success copy `agreement.csv points.csv sieve-index.csv timings.csv recost.csv session.txt`
  from `/tmp/hte3-smoke` into `tests/canonical/hte3_ep/smoke/`, then run
  `.venv/bin/python -m pytest -q tests/unit/test_ep_hte3_design.py tests/unit/test_ep_hte3_comparator.py`.
- **Stop rule.** If the last smoke line says `STOP` (the declared run projects above the 45
  CPU-h local budget), commit nothing and report. Python seconds against the pilot's are
  reported only.
- Otherwise commit the six smoke files, whether pytest passes or not, with the message
  "ep-hte3 R smoke" and the session trailers, and push to `claude/p1-pr4b`. If the push fails
  with "commit_refs", use GitHub `push_files`.

Report to the P1 thread ("Extend EP learner compositions"):

- the commit, the wall time, and the pytest summary line with the name of each failing test;
- the 4.2 API checks: that no run stopped on the round trip, the `glmnet fits per replicate`
  line, the `EP-step warnings` line, and the R package lines from `session.txt`;
- the agreement on the new gates: the `log_ise_gap`, `rms_ratio` and `cutoff_gap` lines (with
  their share of the gate; a share above 10% is flagged in the line), and the largest per-point
  gap;
- the mutation lines: `C6 without the truncation exceeds a gate in ...`, and the `M1:` and
  `M2:` oracle comparisons;
- the timings: the `recost` table and the `Python seconds per replicate` line.

Then wait. The P1 thread re-declares a gate if the smoke used more than 10% of it, pins
`REPLICATES` and hands back a declaration commit.

## Stage 2: declared run

Stage 2 runs at the declaration commit `2d5b4b49`, the commit that sets `REPLICATES` in
`tests/studies/ep_hte3.py`, which the P1 thread names when it hands back; never at an earlier
one (the driver refuses while `REPLICATES` is empty). Start only when the laptop is otherwise
idle. `git fetch origin && git checkout claude/p1-pr4b && git reset --hard origin/claude/p1-pr4b`
and confirm HEAD is that commit, then

```
.venv/bin/python -m tests.canonical.hte3_ep.regenerate --output /tmp/hte3-run-1 --jobs $J > /tmp/hte3-run.log 2>&1
```

- The run guard needs a clean tree with HEAD equal to its pushed upstream, and the thread
  variables above set to 1.
- **Budget.** The driver prints `<cell>: done at N s` after each reading cell (M1 runs with
  E8, M2 with C6). After each line, project the total as elapsed CPU-h (wall hours times `J`)
  divided by the completed share. The share weights each cell by its Python plus R seconds per
  replicate in `tests/canonical/hte3_ep/smoke/recost.csv` times 100, and M1 and M2 by their R
  seconds only (times 20). From the committed smoke, the completed share after each cell is:
  E1 0.045, E2 0.108, E3 0.164, E4 0.244, E5 0.471, E6 0.628, E7 0.656, E8 0.692, C1 0.757,
  C2 0.831, C3 0.900, C4 0.945, C5 0.969, C6 1.000. Example: E5 done at 6,000 s with `J = 14`
  is 23.3 CPU-h / 0.471 = 49.5 CPU-h, so stop. If the projection exceeds 45 CPU-h, stop the run
  (Ctrl-C the driver, then remove its containers as below) and report the projection and the
  log tail. Do not relaunch without the P1 thread.
- Checkpoints live under `~/.cache/cleverly/runs/hte3-ep-<resume key>/`; the driver prints the
  path. To relaunch after a stop: move untracked files the run wrote in
  `tests/canonical/hte3_ep/` out of the tree, check `git status -s` is empty, and rerun with a
  new empty `--output`. Never pass `--fresh`.
- A lost replicate is recorded in `failures.csv` and counted in `comparison.csv`; it is never
  refilled. Do not rerun to recover one.
- On success commit every file the run copied into `tests/canonical/hte3_ep/`
  (`replicates.csv.gz comparison.csv manifest.json run.log`, plus `failures.csv` if written),
  with `git add -f` for the `.gz`, message "ep-hte3 declared run" and the session trailers, and
  push to `claude/p1-pr4b`.
- Report to the P1 thread: the commit, the `comparison.csv` table the driver prints (including
  `emulation_agrees` and `failed`), the wall time and CPU-h, and the log tail. Do not open a
  pull request.

## Docker cleanup

After each stage's report, remove what the job left: `docker ps -a --filter ancestor=cleverly-hte3:eac64673 -q | xargs -r docker rm`.
After stage 2 also remove the image (`docker rmi cleverly-hte3:eac64673`) and run
`docker builder prune -f`. Keep the image between stages 1 and 2. Delete `/tmp/hte3-smoke`
and `/tmp/hte3-run-1` once the P1 thread has read them.
