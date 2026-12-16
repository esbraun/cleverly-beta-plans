# X170 runner brief: re-measure after the F3 and F4 fixes

Run-only (Sonnet 5.5, medium effort). Do not change code, specs, thresholds, seeds or the route;
do not rerun a finished cell to change its number. Report back to the X170 thread ("Speed up
continuous-time survival fits (X170)").

## What runs and why

Ten harness cells of `ContinuousSurvivalTMLE` on the X170 route (two causes, target times 0.5, 1
and 2, ten-fold cross-fitting, nearly all-distinct exact event times, L0 logistic treatment
model, p = 100), at cleverly-tmle `9cfc0cd6` (branch `claude/project-thread-8jhxx3-x170`: the
final pass on kept times, the walk's price before the fit, the 2 GiB default block cap from
X171-F6). Plan [plan-f3.md](plan-f3.md) section 6 names them:

| cell | n | what differs | compares with |
| --- | --- | --- | --- |
| after-n10000, after-n30000 | 10k, 30k | defaults, 3 warm repeats | ladder-C build-n10000 (153 s), build-n30000 (744 s) |
| all-n10000 | 10k | `max_memory_bytes=8e9`: every block kept | after-n10000 (default cap) |
| b1g-n10000, b1g-n30000 | 10k, 30k | `max_memory_bytes=1e9` | after-n* |
| model-n10000, model-all-n10000 | 10k | hazard models called to rebuild a block (a `CoxHazard` subclass), default cap / 8e9 | each other |
| long-n10000, long-all-n10000 | 10k | `tol=1e-10, max_iter=40`: a 40-step walk, default cap / 8e9 | each other |
| after-R0 | 100k | defaults; expected `timed_out` at 3 h; its peak verifies F4 | ladder-C build-R0 (8.9 GB peak, timed out) |

Expected: about 2.5 h of 10k and 30k cells, then R0's 3 h budget, about 6 h in all. The fit at
R0 warns before any learner that the walk takes about 1.9 to 6.3 hours (the X170 thread checked
this from the plan alone); `timed_out` is a valid result there.

## Setup

```bash
cd /home/user/cleverly-tmle && git fetch origin claude/project-thread-8jhxx3-x170 \
  && git checkout 9cfc0cd6
uv venv --python 3.13 && uv sync --locked --extra dev && uv pip install catboost psutil
PY=/home/user/cleverly-tmle/.venv/bin/python
cd /home/user/cleverly-beta-plans && git fetch origin claude/project-thread-8jhxx3-x170-brief \
  && git checkout -B x170-remeasure PLANS_PIN
cd external-review/library-audit-2026-12-06
SCRATCH=/tmp/audit-X170-remeasure
mkdir -p $SCRATCH
```

PIN: cleverly-tmle `9cfc0cd6`; plans `PLANS_PIN` (the brief's commit, filled in when the brief
merges). Scratch: `$SCRATCH`.

## Command (resumable)

```bash
nohup env PYTHONPATH=/home/user/cleverly-tmle/src $PY ../../rows/X170/scale/remeasure/run.py \
  $SCRATCH/cells > $SCRATCH/run.log 2>&1 &
```

`run.py` runs the cells in its `ORDER` (the 10k cells first, R0 last) and skips every finished
cell, so after any restart run the same command again. Run nothing else on the machine while a
cell runs (the harness flags a loaded machine).

## Keep the session alive

Cloud machines restart when a session sits idle, which kills background jobs. Start the command in
the background, then keep the turn going with foreground sleep-and-check polling every 4 minutes
(an until-loop that sleeps 240 s and prints one line: process alive, cells finished, the last log
line), and never end the turn while a cell runs. After a restart, rerun the setup and the same
command.

## Checkpoints and results

After each finished cell, and at least hourly, copy every `record.json` and `spec.json` (not the
learner logs, markers or data) to `rows/X170/scale/remeasure/cells/<cell_id>/` on plans branch
`claude/x170-remeasure` (from a second clone or worktree of the plans repo, not the one you run
from) and push it. At the end run

```bash
$PY -m harness table $SCRATCH/cells > ../../rows/X170/scale/remeasure/table.md
```

commit and push it with `run.log`, and open a plans PR from `claude/x170-remeasure` into main
titled "X170 re-measure cells". If `git push` fails server-side ("commit_refs"), push through
the REST git data API (plans `guide/environment.md`). Report once, at the end or on a failure, to
the X170 thread: the table, each cell's status, and anything that is not `completed` or
`timed_out`. Delete `$SCRATCH` at the end.
