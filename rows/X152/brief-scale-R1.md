# X152 runner brief: point-estimand-extension scale cells with CatBoost (R1)

Run-only. Do not change code, specs, thresholds, seeds or the route; do not rerun a finished
cell to change its number. Report back to the thread "Work through unclaimed audit rows" (X152).

## What runs

The audit harness (plans `external-review/library-audit-2026-12-06/harness/`, see its
`HOWTO.md`) on the X152 route `rows/X152/probes/scale/x152_routes.py:x152`: point TMLE at
n = 100,000, p = 100, binary outcome, CatBoost (L1: 500 iterations, depth 6, 4 threads), the
library's default cross-fitting (10 folds), one cold fit and 3 warm repeats (a cold fit past
30 min gets no warm repeats). Five cells, run in this order:

| spec | what it measures |
| --- | --- |
| `R1-ey-complete.json` | natural-course mean with complete outcomes (finding X152-F1: it fits 20 learners for `mean(Y)`) |
| `R1-known-ate.json` | ATE with a declared treatment mechanism (10 outcome fits, no treatment learner) |
| `R1-missing-ey.json` | natural-course mean with 20% MAR missing outcomes (outcome and response learners) |
| `R1-missing-par.json` | PAR with missing outcomes (outcome, treatment and response learners) |
| `R1-cde.json` | controlled direct effect (outcome, treatment and intermediate learners) |

Expected wall: 1 to 2 h per cell, about 6 to 8 h in all.

Scratch: `/tmp/audit-X152` (generated data and outputs; deleted at the end, never committed).

## Setup

```bash
cd /home/user/cleverly-tmle && git fetch origin main && git checkout 7f92b9e292e14fbe27235650daef9f5495dbd4c7
uv venv --python 3.13 && uv sync --locked --extra dev && uv pip install catboost psutil
PY=/home/user/cleverly-tmle/.venv/bin/python
cd /home/user/cleverly-beta-plans && git fetch origin main && git checkout -B claude/x152-scale-R1 origin/main
cd external-review/library-audit-2026-12-06
SCRATCH=/tmp/audit-X152 && mkdir -p $SCRATCH
```

PIN: cleverly-tmle commit `7f92b9e292e14fbe27235650daef9f5495dbd4c7` (X152's pinned main). If `rows/X152/probes/scale/` is
missing on plans main, fetch branch `claude/project-thread-beu2vb` instead of main.

## Command (resumable)

```bash
for c in ey-complete known-ate missing-ey missing-par cde; do
  $PY -m harness cell ../../rows/X152/probes/scale/R1-$c.json --out $SCRATCH/R1-$c
done > $SCRATCH/R1.log 2>&1
```

A rerun skips every cell whose `record.json` is final, so after any restart run the same loop
again unchanged.

## Keep the session alive

Cloud machines restart when a session sits idle, which kills background jobs. Start the loop in
the background, then keep the turn going with foreground sleep-and-check polling every few
minutes (for example an until-loop that sleeps 240 s and prints the tail of the log), and never
end the turn while a cell runs. After a restart, rerun the setup's `cd`s and the same loop.

## Checkpoints and results

After each finished cell, and at least hourly, copy each finished cell's `record.json` and
`spec.json` (not the learner logs or data) to `rows/X152/probes/scale/records/R1-<name>/` on
plans branch `claude/x152-scale-R1` and push it (`git add -f` if ignored). At the end run

```bash
$PY -m harness table $SCRATCH > ../../rows/X152/probes/scale/records/R1-table.md
```

commit and push it, and open a plans PR from `claude/x152-scale-R1` into main titled
"X152 scale cells (R1)". Report to the X152 thread: the table, each cell's status, and anything
that is not `completed`. Delete `$SCRATCH` at the end.
