# X160 runner brief: targeting-curve and exposure-ranking scale cells with CatBoost (R1)

Run-only. Do not change code, specs, thresholds, seeds or the routes; do not rerun a finished
cell to change its number. Report back to the thread "Work through unclaimed audit rows" (X160).

Status: pending a runner.

## What runs

The audit harness (plans `external-review/library-audit-2026-12-06/harness/`, see its
`HOWTO.md`) on the X160 routes `rows/X160/probes/scale/x160_routes.py:rank` and `:curve`, at
n = 100,000, p = 100, CatBoost (L1: 500 iterations, depth 6, 4 threads), the library's default
cross-fitting (10 folds), one cold fit and 3 warm repeats (a cold fit past 30 min gets no warm
repeats). Four cells, run in this order:

| spec | what it measures |
| --- | --- |
| `R1-curve.json` | `targeting_curve` of a `ConditionalContrast` with an external score, continuous outcome (about 20 learner fits plus 2,000 half-sample draws) |
| `R1-rank20.json` | `rank_exposures` with 20 candidates and the default `keep_fits=True`: wall and memory with every CatBoost fit kept (finding X160-F2 measured 6.57 GB at R0) |
| `R1-rank20-nokeep.json` | the same with `keep_fits=False` |
| `R1-rank100-nokeep.json` | 100 candidates, `keep_fits=False` (2,000 fits); informational, may reach the 5 h budget |

Expected wall: about 10 min for the curve, 1 h or less for each 20-candidate cell, 4 to 5 h for
the 100-candidate cell; about 7 h in all. The 100-candidate default (`keep_fits=True`) is not
run: it ran out of memory at R0 (X160-F2).

Scratch: `/tmp/audit-X160` (generated data and outputs; deleted at the end, never committed).

## Setup

```bash
cd /home/user/cleverly-tmle && git fetch origin main && git checkout 6547af187949d012cf67a98f7cb0281c09dd8688
uv venv --python 3.13 && uv sync --locked --extra dev && uv pip install catboost psutil
PY=/home/user/cleverly-tmle/.venv/bin/python
cd /home/user/cleverly-beta-plans && git fetch origin main && git checkout -B claude/x160-scale-R1 origin/main
cd external-review/library-audit-2026-12-06
SCRATCH=/tmp/audit-X160 && mkdir -p $SCRATCH
```

PIN: cleverly-tmle commit `6547af187949d012cf67a98f7cb0281c09dd8688` (X160's pinned main). If
`rows/X160/probes/scale/R1-*.json` is missing on plans main, fetch branch
`claude/project-thread-beu2vb` instead of main.

## Command (resumable)

```bash
for c in curve rank20 rank20-nokeep rank100-nokeep; do
  $PY -m harness cell ../../rows/X160/probes/scale/R1-$c.json --out $SCRATCH/R1-$c
done > $SCRATCH/R1.log 2>&1
```

A rerun skips every cell whose `record.json` is final, so after any restart run the same loop
again unchanged. A `memory_budget` or `wall_budget` stop is a result: record it, do not rerun.

## Keep the session alive

Cloud machines restart when a session sits idle, which kills background jobs. Start the loop in
the background, then keep the turn going with foreground sleep-and-check polling every few
minutes (for example an until-loop that sleeps 240 s and prints the tail of the log), and never
end the turn while a cell runs. After a restart, rerun the setup's `cd`s and the same loop.

## Checkpoints and results

After each finished cell, and at least hourly, copy each finished cell's `record.json` and
`spec.json` (not the learner logs or data) to `rows/X160/probes/scale/records/R1-<name>/` on
plans branch `claude/x160-scale-R1` and push it (`git add -f` if ignored). `python -m harness
table` leaves wall and overhead blank for these routes, so at the end run

```bash
$PY ../../rows/X160/probes/scale/table.py $SCRATCH > ../../rows/X160/probes/scale/records/R1-table.md
```

commit and push it, and open a plans PR from `claude/x160-scale-R1` into main titled
"X160 scale cells (R1)". Report to the X160 thread: the table, each cell's status, and anything
that is not `completed`. Delete `$SCRATCH` at the end.
