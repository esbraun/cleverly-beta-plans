# X173 runner brief: `reassignment` at R0 and R1 after the F5 fix

Run-only. Model: Sonnet 5.5, medium effort. Report back to the X173 thread ("Deliver audit row
X173"). Do not change code, specs, thresholds, seeds or the route; do not rerun a finished cell to
change a result.

Scratch: `/tmp/audit-X173-RA` (delete once the X173 thread confirms it has read the results).

## What runs

Two harness cells (X145 harness, `external-review/library-audit-2026-12-06/harness/HOWTO.md`),
on cleverly-tmle `0af2a366` (main with tmle #1121, the X173-F5 size bound):

| cell | spec | what it measures |
| --- | --- | --- |
| `R0-reassign` | `external-review/library-audit-2026-12-06/evidence/X143/x173/specs/R0-reassign.json` | `refute(tests=("reassignment",), n_replicates=20)` on the default-library point TMLE fit, 100k x 100; before F5 it raised `MemoryError` before any refit |
| `R1-reassign` | `external-review/library-audit-2026-12-06/evidence/X143/x173/specs/R1-reassign.json` | the same on a CatBoost fit |

Each cell fits the base point TMLE once, then times `refute()` cold, and three warm repeats only
if the cold call takes under 1800 s. Wall budgets: R0 3 h, R1 5 h. Expected: R0 well under 1 h,
R1 1 to 3 h. Acceptance (read by the X173 thread, not the runner): R0 completes, peak under 3 GB,
fits equal planned.

## Setup

```bash
cd /home/user/cleverly-tmle && git fetch origin && git checkout --detach 0af2a366
uv venv --python 3.13 && uv sync --locked --extra dev && uv pip install catboost psutil
cd /home/user/cleverly-beta-plans && git fetch origin main && git checkout --detach FETCH_HEAD
git checkout -b claude/x173-reassign-runner
PY=/home/user/cleverly-tmle/.venv/bin/python
SCRATCH=/tmp/audit-X173-RA
mkdir -p $SCRATCH rows/X173/scale
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
```

## Commands (run from `external-review/library-audit-2026-12-06`)

```bash
cd /home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06
nohup sh -c 'for c in R0-reassign R1-reassign; do
  '"$PY"' -m harness cell ../../external-review/library-audit-2026-12-06/evidence/X143/x173/specs/$c.json --out '"$SCRATCH"'/$c
done' > $SCRATCH.log 2>&1 &
```

Start the loop in the background, then keep the session active with **foreground**
sleep-and-check polling every 5 minutes (`sleep 290; tail -2 $SCRATCH.log; tail -1
$SCRATCH/*/markers.jsonl`) until both cells print their line. Never end the turn mid-run: an
idle cloud session restarts and kills background jobs. After a restart, rerun the same loop: a cell
with a final `record.json` is skipped automatically, an unfinished one runs again from its start.

Nothing else may run on the machine during a cell. If a printed line says `LOADED`, note it in the
report; do not rerun.

## Checkpoints and results

After each cell finishes, write the table and push:

```bash
$PY -m harness table $SCRATCH > ../../external-review/library-audit-2026-12-06/evidence/X143/x173/scale/reassign-table.md
git add ../../rows/X173/scale && git commit -m "X173 reassign: <cell> table" && git push -u origin claude/x173-reassign-runner
```

After `R0-reassign` finishes, also copy its record (the R0 records are committed):
`cp $SCRATCH/R0-reassign/record.json ../../external-review/library-audit-2026-12-06/evidence/X143/x173/records/R0-reassign-after-F5.json`
and commit it with the table.

Push at least hourly while a cell runs (the partial table, else a one-line elapsed-time note in
`external-review/library-audit-2026-12-06/evidence/X143/x173/scale/reassign-notes.md`). Do not open a PR: the X173 thread folds the results into
its plans PR.

## Report

Message the X173 thread once, when both cells have finished (or one fails): each cell's printed
line (status, wall, learner, overhead, peak, fits, planned), whether warm repeats ran, any
`LOADED` flag, and the branch and commit.
