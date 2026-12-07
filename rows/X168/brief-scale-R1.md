# X168 runner brief: CatBoost scale cells (R1, R2, threads, default)

Run-only brief for a Sonnet 5.5 (medium) runner thread. Audit row X168, discrete-time survival.
You run commands and report; you change no code, threshold, cell, seed or spec, and you do not rerun
to change a result.

## What runs

The audit harness (`external-review/library-audit-2026-12-06/harness/`, HOWTO.md there) times the
point-treatment survival fit (`TimeToEvent`, 20 intervals, binary treatment, 100,000 rows, 100
covariates) with CatBoost (learner L1) on two routes: the default iterated-mean fit and the hazard fit
with one-step targeting. The route is `rows/X168/probes/survival_route.py`.

## Setup

```bash
cd /home/user/cleverly-tmle && git fetch origin && git checkout 7fec4e78
uv venv --python 3.13 && uv sync --locked --extra dev && uv pip install catboost psutil
PY=/home/user/cleverly-tmle/.venv/bin/python
cd /home/user/cleverly-beta-plans && git fetch origin && git checkout claude/project-thread-xf4rn5
cd external-review/library-audit-2026-12-06
SCRATCH=/tmp/audit-X168
R=../../rows/X168/probes/survival_route.py:build
D='{"family": "discrete_survival", "categorical": "codes", "n_truth": 100000}'
```

## Commands, in this order

Each is resumable: rerunning the same command skips finished cells.

1. `$PY -m harness ladder --route $R --data "$D" --groups R1 --options '{"model": "iterated_mean"}' --out $SCRATCH/r1-im`
2. `$PY -m harness ladder --route $R --data "$D" --groups R1 --options '{"model": "hazard"}' --out $SCRATCH/r1-hz`
3. `$PY -m harness ladder --route $R --data "$D" --groups default --options '{"model": "iterated_mean"}' --out $SCRATCH/default-im`
4. `$PY -m harness ladder --route $R --data "$D" --groups threads --options '{"model": "iterated_mean"}' --out $SCRATCH/threads-im`
5. `$PY -m harness ladder --route $R --data "$D" --groups R2 --options '{"model": "iterated_mean"}' --out $SCRATCH/r2-im`
6. `$PY -m harness ladder --route $R --data "$D" --groups R2 --options '{"model": "hazard"}' --out $SCRATCH/r2-hz`

Wall budgets are the harness defaults (5 h per cell; a cold fit past 30 min gets no warm repeats).
A cell that times out is a result: record it and go on. Expect several hours per command.

## Keeping the run alive

Cloud machines restart when a session sits idle, which kills background jobs. Keep the session active
for the whole run with foreground sleep-and-check polling every few minutes (for example, a loop that
checks `ls $SCRATCH/*/*/record.json` and the ladder log, up to the tool's timeout, then runs again).
Never end your turn mid-run. After any restart, rerun the command in progress: it resumes from the
finished cells. No other heavy process may run on the machine (the record flags `LOADED`).

## Checkpoints and where results go

- After each finished cell, run `$PY -m harness table <that ladder dir>` and append its output to
  `rows/X168/scale/R1-results.md` on branch `claude/project-thread-xf4rn5` of cleverly-beta-plans;
  commit and push it (at least hourly). Commit tables only, never `record.json`, data or logs.
- Keep `$SCRATCH` until the X168 thread confirms it has read the tables.

## Report

When all six commands finish (or any fails with `error` twice), message the X168 thread "Audit
discrete-time survival and competing risks" with the tables, each cell's status, and anything odd
(`LOADED`, `killed`, `memory_budget`). Interpretation is the X168 thread's.
