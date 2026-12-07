# X163 runner brief: LTMLE scale cells with CatBoost (R1, R2, threads, default)

Run-only. Do not change code, specs, thresholds, seeds or the route; do not rerun a finished
cell to change its number. Report back to the X163 thread ("Audit LTMLE end of study, regimes,
MSMs and panel ingestion").

## What runs

The audit harness (plans `external-review/library-audit-2026-12-06/harness/`, see its
`HOWTO.md`) on the X163 route `rows/X163/probes/ltmle_route.py:build`: LTMLE, 5 nodes,
`RegimeContrast` always vs never, 100 baseline covariates plus 10 time-varying per node, binary
outcome, censoring, moderate overlap, categoricals stored as codes. The groups are fixed by plan
section 4: `R1` (100k x 100, CatBoost), `R2` (100k x 300, CatBoost), `threads` (CatBoost with
`thread_limit(4)`, and `n_jobs=4` with CatBoost on one thread), `default` (the default learner
library, one cold fit, recorded only). Wall budgets come from the harness (5 h per cell; a cold
fit past 30 min gets no warm repeats).

Two runners split the groups so they run in parallel:

| runner | groups | out folder |
| --- | --- | --- |
| A | `R1,threads` | `$SCRATCH/ladder-A` |
| B | `R2,default` | `$SCRATCH/ladder-B` |

## Setup

```bash
cd /home/user/cleverly-tmle && git fetch origin main && git checkout b90d68cc8e63cc0499363cd8a6252e7af58d9a07
uv venv --python 3.13 && uv sync --locked --extra dev && uv pip install catboost psutil
PY=/home/user/cleverly-tmle/.venv/bin/python
cd /home/user/cleverly-beta-plans && git fetch origin claude/project-thread-tv7w2e \
  && git checkout -B x163-scale FETCH_HEAD
cd external-review/library-audit-2026-12-06
SCRATCH=/tmp/audit-X163
```

PIN: cleverly-tmle commit `b90d68cc8e63cc0499363cd8a6252e7af58d9a07` (main after the X163-F1 and F4 merges).

## Command (resumable)

```bash
$PY -m harness ladder --route ../../rows/X163/probes/ltmle_route.py:build \
  --data '{"family": "longitudinal", "categorical": "codes"}' \
  --groups GROUPS --out $SCRATCH/ladder-X > $SCRATCH/ladder-X.log 2>&1
```

with `GROUPS` and `X` from the table. A rerun of the same command skips every finished cell, so
after any restart run it again unchanged.

## Keep the session alive

Cloud machines restart when a session sits idle, which kills background jobs. Start the command
in the background, then keep the turn going with foreground sleep-and-check polling every few
minutes (for example an until-loop that sleeps 240 s and prints the tail of the log), and never
end the turn while a cell runs. After a restart, rerun the setup's `cd`s and the same command.

## Checkpoints and results

After each finished cell, and at least hourly, copy every `record.json` and `spec.json` (not
the learner logs or data) to `rows/X163/scale/ladder-X/<cell_id>/` on plans branch
`claude/x163-scale-X` and push it. At the end run

```bash
$PY -m harness table $SCRATCH/ladder-X > ../../rows/X163/scale/ladder-X/table.md
```

commit and push it, and open a plans PR from `claude/x163-scale-X` into main titled
"X163 scale cells (runner X)". Report to the X163 thread: the table, each cell's status, and
anything that is not `completed`. Delete `$SCRATCH` at the end.
