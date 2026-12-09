# X164 runner brief: SDR repeated-outcome scale cells (R0, n, p, R1, R2, threads)

Run-only. Do not change code, specs, thresholds, seeds or the route; do not rerun a finished cell
to change its number. Report back to the X164 thread ("Deliver audit row X164").

## What runs

The audit harness (plans `external-review/library-audit-2026-12-06/harness/`, see its `HOWTO.md`)
on the X164 route `rows/X164/probes/sdr_route.py:build`: `SDR` through the study API
(`method="sdr"`, default 10 folds), `RegimeContrast` always vs never, 5 nodes, 100 baseline
covariates plus 10 time-varying per node, censoring, moderate overlap, and a repeated binary
outcome at every node (`route_options: {"repeated": true}`). The groups are fixed by plan
section 4. Wall budgets come from the harness (3 h for R0, n, p; 5 h for R1, R2, threads; a cold
fit past 30 min gets no warm repeats). An X164 pilot read one R0 fit at 440 s.

Three runners split the groups so they run in parallel:

| runner | groups | out folder | expected |
| --- | --- | --- | --- |
| A | `R1,threads` | `$SCRATCH/ladder-A` | about 3 to 4 h |
| B | `R0,n` | `$SCRATCH/ladder-B` | about 3 h |
| C | `p,R2` | `$SCRATCH/ladder-C` | about 3 to 4 h |

The `default` group is not run: X163-F10 already records the default library as unusable on the
same five-node panel (owner X138).

## Setup

```bash
cd /home/user/cleverly-tmle && git fetch origin main && git checkout 7f92b9e2
uv venv --python 3.13 && uv sync --locked --extra dev && uv pip install catboost psutil
PY=/home/user/cleverly-tmle/.venv/bin/python
cd /home/user/cleverly-beta-plans && git fetch origin claude/project-thread-l5sit3 \
  && git checkout -B x164-scale FETCH_HEAD
cd external-review/library-audit-2026-12-06
SCRATCH=/tmp/audit-X164
mkdir -p $SCRATCH
```

PIN: cleverly-tmle commit `7f92b9e2` (main, 2026-12-09). Scratch: `$SCRATCH` (`/tmp/audit-X164`).

## Command (resumable)

```bash
nohup $PY -m harness ladder --route ../../rows/X164/probes/sdr_route.py:build \
  --data '{"family": "longitudinal", "nodes": 5}' --options '{"repeated": true}' \
  --groups GROUPS --out $SCRATCH/ladder-X > $SCRATCH/ladder-X.log 2>&1 &
```

with `GROUPS` and `X` from the table. A rerun of the same command skips every finished cell, so
after any restart run it again unchanged. Run nothing else on the machine while a cell runs
(the harness flags a loaded machine).

## Keep the session alive

Cloud machines restart when a session sits idle, which kills background jobs. Start the command
in the background, then keep the turn going with foreground sleep-and-check polling every 4
minutes (an until-loop that sleeps 240 s and prints one line: process alive, cells finished, the
last log line), and never end the turn while a cell runs. After a restart, rerun the setup and the
same command.

## Checkpoints and results

After each finished cell, and at least hourly, copy every `record.json` and `spec.json` (not the
learner logs, markers or data) to `rows/X164/scale/ladder-X/<cell_id>/` on plans branch
`claude/x164-scale-X` (from a second clone or worktree of the plans repo, not the one you run
from) and push it; post the commit to the X164 thread. At the end run

```bash
$PY -m harness table $SCRATCH/ladder-X > ../../rows/X164/scale/ladder-X/table.md
```

(runner B also: `$PY -m harness exponent $SCRATCH/ladder-B --axis n --group n >> ../../rows/X164/scale/ladder-B/table.md`;
runner C: `$PY -m harness exponent $SCRATCH/ladder-C --axis p --group p >> ../../rows/X164/scale/ladder-C/table.md`),
commit and push it, and open a plans PR from `claude/x164-scale-X` into main titled
"X164 scale cells (runner X)". If `git push` fails server-side ("commit_refs"), push through the
REST git data API (plans `guide/environment.md`). Report to the X164 thread: the table, each
cell's status, and anything that is not `completed`. Delete `$SCRATCH` at the end.
