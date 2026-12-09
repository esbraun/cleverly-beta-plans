# X159 runner brief: conditional-effect scale cells with CatBoost (R1, R2, threads, default)

Run-only. Do not change code, specs, thresholds, seeds or the route; do not rerun a finished
cell to change its number. Report back to the X159 thread ("Audit conditional effects and EP
learner (X159)").

## What runs

The audit harness (plans `external-review/library-audit-2026-12-06/harness/`, see its
`HOWTO.md`) on the X159 route `rows/X159/probes/routes.py:build`: a point design with a binary
outcome, `ConditionalContrast` with five modifiers, and the curve, band and heterogeneity test in
the report stage. Two fits, one per runner:

| runner | fit (route options) | prefix | out folder |
| --- | --- | --- | --- |
| A | projection TMLE, `Linear` on 5 modifiers: `{"method":"tmle","basis":"linear","k":5,"curve":true}` | `X159-proj-linear5` | `$SCRATCH/ladder-A` |
| B | EP learner at the ep-cate schedule: `{"method":"ep","basis":"none","k":5,"size":"schedule","curve":true}` | `X159-ep-sched5` | `$SCRATCH/ladder-B` |

Each runner runs the groups `R1,R2,threads,default` (plan section 4: R1 100k x 100 CatBoost, R2
100k x 300 CatBoost, threads, the default library once). Wall budgets come from the harness
(5 h per cell; a cold fit past 30 min gets no warm repeats).

## Setup

```bash
cd /home/user/cleverly-tmle && git fetch origin main && git checkout 4e57880a0739bc129c4f112cf04093514d49396d
uv venv --python 3.13 && uv sync --locked --extra dev && uv pip install catboost psutil
PY=/home/user/cleverly-tmle/.venv/bin/python
cd /home/user/cleverly-beta-plans && git fetch origin claude/project-thread-txmphh \
  && git checkout -B x159-scale FETCH_HEAD
cd external-review/library-audit-2026-12-06
SCRATCH=/tmp/audit-X159
```

PIN: cleverly-tmle commit `4e57880a0739bc129c4f112cf04093514d49396d` (the audit's pinned main).

## Command (resumable)

```bash
$PY -m harness ladder --route ../../rows/X159/probes/routes.py:build \
  --data '{"family": "point", "outcome": "binary"}' \
  --groups R1,R2,threads,default --options 'OPTIONS' --prefix PREFIX \
  --out $SCRATCH/ladder-X > $SCRATCH/ladder-X.log 2>&1
```

with `OPTIONS`, `PREFIX` and `X` from the table. A rerun of the same command skips every
finished cell, so after any restart run it again unchanged.

## Keep the session alive

Cloud machines restart when a session sits idle, which kills background jobs. Start the command
in the background, then keep the turn going with foreground sleep-and-check polling every few
minutes (for example an until-loop that sleeps 240 s and prints the tail of the log), and never
end the turn while a cell runs. After a restart, rerun the setup's `cd`s and the same command.

## Checkpoints and results

After each finished cell, and at least hourly, copy every `record.json` and `spec.json` (not
the learner logs or data) to `rows/X159/scale/ladder-X/<cell_id>/` on plans branch
`claude/x159-scale-X` and push it. At the end run

```bash
$PY -m harness table $SCRATCH/ladder-X > ../../rows/X159/scale/ladder-X/table.md
```

commit and push it, and open a plans PR from `claude/x159-scale-X` into main titled
"X159 scale cells (runner X)". Report to the X159 thread: the table, each cell's status, and
anything that is not `completed`. Delete `$SCRATCH` at the end.
