# X170 runner brief: continuous-time survival scale cells (R0, R1, n, threads)

Run-only. Do not change code, specs, thresholds, seeds or the route; do not rerun a finished cell
to change its number. Report back to the X170 thread ("Deliver audit row X170").

## What runs

The audit harness (plans `external-review/library-audit-2026-12-06/harness/`, see its `HOWTO.md`)
on the X170 route `rows/X170/probes/scale/x170_route.py:build`: `ContinuousSurvivalTMLE` with its
default hazard, censoring and variance settings, two causes, target times 0.5, 1 and 2, ten-fold
cross-fitting, on nearly all-distinct exact event times drawn from the X170 law, with the cell's
treatment learner (`route_options: {"treatment": "cell"}`: L0 in R0 and n, CatBoost L1 in R1 and
threads). Groups are fixed by plan section 4; wall budgets come from the harness (3 h for R0 and
n, 5 h for R1 and threads; a cold fit past 30 min gets no warm repeats).

X170 pilots (one core, cleverly-tmle f29d9f85): n = 10k took 212 s, n = 30k took 1,537 s at a
9.4 GB peak. Expect R0 and the 100k and 300k n cells to reach their 3 h budget (`timed_out` is a
valid result: record it and move on), and R1 to run 4 to 5 h.

| runner | groups | out folder | expected |
| --- | --- | --- | --- |
| A | `R1` | `$SCRATCH/ladder-A` | about 5 h |
| B | `threads` | `$SCRATCH/ladder-B` | up to 10 h |
| C | `R0,n` | `$SCRATCH/ladder-C` | about 11 h |

The `p` group is not run: each of its 100k cells exceeds its 3 h budget on the walk's n cost alone
(the X170 thread reads p growth at n = 10k). The `default` group is the R0 configuration here (the
route uses the engine's defaults).

## Setup

```bash
cd /home/user/cleverly-tmle && git fetch origin main && git checkout f29d9f85b5f74949544717f11468c11482f2249c
uv venv --python 3.13 && uv sync --locked --extra dev && uv pip install catboost psutil
PY=/home/user/cleverly-tmle/.venv/bin/python
cd /home/user/cleverly-beta-plans && git fetch origin claude/x170-scale-route \
  && git checkout -B x170-scale 2a78792f37eb88db3eed656f839bb68a82cad7a3
cd external-review/library-audit-2026-12-06
SCRATCH=/tmp/audit-X170-run
mkdir -p $SCRATCH
```

PIN: cleverly-tmle commit `f29d9f85` (the X170 audit's pin); plans route commit `2a78792f3` on branch `claude/x170-scale-route` (kept until the X170 scale cells are registered).
Scratch: `$SCRATCH` (`/tmp/audit-X170-run`).

## Command (resumable)

```bash
nohup $PY -m harness ladder --route ../../rows/X170/probes/scale/x170_route.py:build \
  --data '{"family": "point", "outcome": "binary", "categorical": "codes"}' \
  --options '{"treatment": "cell"}' \
  --groups GROUPS --out $SCRATCH/ladder-X > $SCRATCH/ladder-X.log 2>&1 &
```

with `GROUPS` and `X` from the table. A rerun of the same command skips every finished cell, so
after any restart run it again unchanged. Run nothing else on the machine while a cell runs (the
harness flags a loaded machine).

## Keep the session alive

Cloud machines restart when a session sits idle, which kills background jobs. Start the command in
the background, then keep the turn going with foreground sleep-and-check polling every 4 minutes
(an until-loop that sleeps 240 s and prints one line: process alive, cells finished, the last log
line), and never end the turn while a cell runs. After a restart, rerun the setup and the same
command.

## Checkpoints and results

After each finished cell, and at least hourly, copy every `record.json` and `spec.json` (not the
learner logs, markers or data) to `rows/X170/scale/ladder-X/<cell_id>/` on plans branch
`claude/x170-scale-X` (from a second clone or worktree of the plans repo, not the one you run
from) and push it. At the end run

```bash
$PY -m harness table $SCRATCH/ladder-X > ../../rows/X170/scale/ladder-X/table.md
```

(runner C also: `$PY -m harness exponent $SCRATCH/ladder-C --axis n --group n >> ../../rows/X170/scale/ladder-C/table.md`),
commit and push it, and open a plans PR from `claude/x170-scale-X` into main titled
"X170 scale cells (runner X)". If `git push` fails server-side ("commit_refs"), push through the
REST git data API (plans `guide/environment.md`). Report once, at the end or on a failure, to the
X170 thread: the table, each cell's status, and anything that is not `completed` or `timed_out`.
Delete `$SCRATCH` at the end.
