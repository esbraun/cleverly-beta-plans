# X157 runner brief: longitudinal IPSI scale cells with CatBoost (R1, R2, threads, default)

Run-only. Do not change code, specs, thresholds, seeds or the route; do not rerun a finished
cell to change its number. Report back to the X157 thread ("Audit incremental interventions
(X157)").

Where it runs: cloud, two runners in parallel. Estimate from the L0 smoke (350 learner fits per
fit at 5 nodes x 10 folds; CatBoost about 8 s per fit at 90k rows in the X145 pilot): R1 about
45 to 60 min per cold fit, so each R1 or R2 cell takes 1 to 4 h with its warm repeats; the
laptop has no advantage for this single-process cell.

## What runs

The audit harness (plans `external-review/library-audit-2026-12-06/harness/`, see its
`HOWTO.md`) on the X157 route `rows/X157/probes/ipsi_route.py:build`: `IncrementalEffect` with
three odds tilts (1, 2, 0.5) fitted by `method="ipsi"` through `CausalStudy`, default 10 folds,
5 nodes, 100 baseline covariates plus 10 time-varying per node, binary outcome, censoring,
categoricals stored as codes. Groups fixed by plan section 4: `R1` (100k x 100, CatBoost), `R2`
(100k x 300, CatBoost), `threads` (CatBoost with `thread_limit(4)`, and `n_jobs=4` with CatBoost
on one thread), `default` (the default learner library, one cold fit, recorded only). Wall
budgets come from the harness (5 h per cell; a cold fit past 30 min gets no warm repeats).

| runner | groups | out folder |
| --- | --- | --- |
| A | `R1,threads` | `$SCRATCH/ladder-A` |
| B | `R2,default` | `$SCRATCH/ladder-B` |

Run each runner alone on its machine: nothing else may share the 4 cores.

## Setup

```bash
cd /home/user/cleverly-tmle && git fetch origin main && git checkout 4e57880a
uv venv --python 3.13 && uv sync --locked --extra dev && uv pip install catboost psutil
PY=/home/user/cleverly-tmle/.venv/bin/python
cd /home/user/cleverly-beta-plans && git fetch origin claude/project-thread-5qwg4g \
  && git checkout -B x157-scale FETCH_HEAD
cd external-review/library-audit-2026-12-06
SCRATCH=/tmp/audit-X157-runner
mkdir -p $SCRATCH
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
nproc --all
```

PIN: cleverly-tmle commit `4e57880a` (X157's pinned main). Scratch: `$SCRATCH` (data, records,
logs); delete it at the end.

## Command (resumable)

```bash
$PY -m harness ladder --route ../../rows/X157/probes/ipsi_route.py:build \
  --data '{"family": "longitudinal", "categorical": "codes"}' \
  --groups GROUPS --out $SCRATCH/ladder-X > $SCRATCH/ladder-X.log 2>&1
```

with `GROUPS` and `X` from the table. A rerun of the same command skips every finished cell, so
after any restart run it again unchanged.

## Keep the session alive

Cloud machines restart when a session sits idle, which kills background jobs. Start the command
in the background, then keep the turn going with foreground sleep-and-check polling every few
minutes (an until-loop that sleeps 240 s and prints one status line: process alive, cells done,
last log line), and never end the turn while a cell runs. After a restart, rerun the setup and
the same command.

## Checkpoints and results

After each finished cell, and at least hourly, copy every `record.json` and `spec.json` (not
the learner logs or data) to `rows/X157/scale/ladder-X/<cell_id>/` on plans branch
`claude/x157-scale-X` (from a second worktree) and push it; post the commit to the X157 thread.
If `git push` fails server-side ("commit_refs"), push through the REST git data API
(`guide/environment.md`). At the end run

```bash
$PY -m harness table $SCRATCH/ladder-X > ../../rows/X157/scale/ladder-X/table.md
```

commit and push it, and open a plans PR from `claude/x157-scale-X` into main titled
"X157 IPSI scale cells (runner X)". Report to the X157 thread: the table, each cell's status,
and anything that is not `completed`. Delete `$SCRATCH` at the end.
