# X173 runner brief: generated-outcome tests at R1 (CatBoost, 100k x 100)

Run-only. Model: Sonnet 5.5, medium effort. Report back to the X173 thread ("Deliver audit row
X173"). Do not change code, specs, thresholds, seeds or the route; do not rerun a finished cell to
change a result.

Scratch: `/tmp/audit-X173-R1` (delete once the X173 thread confirms it has read the results).

## What runs

Two harness cells (X145 harness, `external-review/library-audit-2026-12-06/harness/HOWTO.md`):

| cell | spec | what it measures |
| --- | --- | --- |
| `R1-sim` | `external-review/library-audit-2026-12-06/evidence/X143/x173/specs/R1-sim.json` | `refute(tests=("simulated_outcome",), n_replicates=20)` on a CatBoost point TMLE fit (binary outcome, `BernoulliAdjustmentOutcome`) |
| `R1-plasmode` | `external-review/library-audit-2026-12-06/evidence/X143/x173/specs/R1-plasmode.json` | the same for `plasmode` |

Each cell fits the base point TMLE once (build stage), then times `refute()` cold, and three warm
repeats only if the cold call takes under 1800 s. Wall budget 5 h per cell. Expected: each cell
1 to 2 h cold only (20 cross-fitted refits at about 170 s each on CatBoost). Total about 2 to 4 h.
`R1-reassign` is not run: at R0 the reassignment law runs out of memory before any refit
(finding X173-F5); it runs after the F5 fix.

## Setup

```bash
cd /home/user/cleverly-tmle && git fetch origin && git checkout --detach 828bb2c7
uv venv --python 3.13 && uv sync --locked --extra dev && uv pip install catboost psutil
cd /home/user/cleverly-beta-plans && git fetch origin claude/project-thread-js8wuo && git checkout --detach FETCH_HEAD
git checkout -b claude/x173-r1-runner
PY=/home/user/cleverly-tmle/.venv/bin/python
SCRATCH=/tmp/audit-X173-R1
mkdir -p $SCRATCH ../cleverly-beta-plans/rows/X173/scale
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
```

## Commands (run from `external-review/library-audit-2026-12-06`)

```bash
cd /home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06
nohup sh -c 'for c in R1-plasmode R1-sim; do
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
$PY -m harness table $SCRATCH > ../../external-review/library-audit-2026-12-06/evidence/X143/x173/scale/R1-table.md
git add ../../rows/X173/scale && git commit -m "X173 R1: <cell> table" && git push -u origin claude/x173-r1-runner
```

Push at least hourly while a cell runs (commit the partial `R1-table.md` if the harness can render
it, else a one-line note of the elapsed time in `external-review/library-audit-2026-12-06/evidence/X143/x173/scale/R1-notes.md`). Do not open a PR:
the X173 thread folds the results into its plans PR.

Records stay in scratch (HOWTO rules); only the table is committed.

## Report

Message the X173 thread once, when all cells have finished (or one fails): each cell's printed line
(status, wall, learner, overhead, peak, fits, planned), whether warm repeats ran, any `LOADED`
flag, and the branch and commit.
