# X174 runner brief: longitudinal refutation tests at R1 (CatBoost, 100k x 100)

Run-only. Model: Sonnet 5.5, medium effort. Report back to the X174 thread ("Deliver audit row
X174"). Do not change code, specs, thresholds, seeds or the route; do not rerun a finished cell to
change a result.

Scratch: `/tmp/audit-X174-R1` and `/tmp/audit-X174-R1.log` (delete once the X174 thread confirms
it has read the results).

## What runs

Four harness cells (X145 harness, `external-review/library-audit-2026-12-06/harness/HOWTO.md`),
longitudinal family, n = 100,000, p = 100, 5 nodes, binary outcome, learner L1 (CatBoost), on an
LTMLE fit with static always/never regimens:

| cell | spec | what it measures |
| --- | --- | --- |
| `R1-fit` | `external-review/library-audit-2026-12-06/evidence/X143/x174/specs/R1-fit.json` | the base LTMLE fit itself (the per-refit reference) |
| `R1-future_treatment` | `external-review/library-audit-2026-12-06/evidence/X143/x174/specs/R1-future_treatment.json` | `refute(tests=("future_treatment",))`, standard-normal control at node 1 |
| `R1-placebo` | `external-review/library-audit-2026-12-06/evidence/X143/x174/specs/R1-placebo.json` | `refute(tests=("placebo",), n_replicates=4)`, Markov kernel |
| `R1-rcc-noise` | `external-review/library-audit-2026-12-06/evidence/X143/x174/specs/R1-rcc-noise.json` | `refute(tests=("random_common_cause",), n_replicates=4, noise_nodes=True)` |

Each refutation cell fits the base LTMLE once (build stage), then times `refute()` cold, and a warm
repeat only if the cold call takes under 1800 s. Wall budget 5 h per cell. Four replicates are
enough: the cells measure cost per refit against `R1-fit` and peak memory, not a rejection rate.
Expected total about 3 to 5 h.

## Setup

```bash
cd /home/user/cleverly-tmle && git fetch origin && git checkout --detach 4b50873d
uv venv --python 3.13 && uv sync --locked --extra dev && uv pip install catboost psutil
cd /home/user/cleverly-beta-plans && git fetch origin claude/project-thread-cgo7mq && git checkout --detach FETCH_HEAD
git checkout -b claude/x174-r1-runner
PY=/home/user/cleverly-tmle/.venv/bin/python
SCRATCH=/tmp/audit-X174-R1
mkdir -p $SCRATCH external-review/library-audit-2026-12-06/evidence/X143/x174/scale
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
```

## Commands (run from `external-review/library-audit-2026-12-06`)

```bash
cd /home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06
nohup sh -c 'for c in R1-fit R1-future_treatment R1-placebo R1-rcc-noise; do
  OMP_NUM_THREADS=1 '"$PY"' -m harness cell ../../external-review/library-audit-2026-12-06/evidence/X143/x174/specs/$c.json --out '"$SCRATCH"'/$c
done' > $SCRATCH.log 2>&1 &
```

Start the loop in the background, then keep the session active with **foreground**
sleep-and-check polling every 5 minutes (`sleep 290; tail -2 $SCRATCH.log; tail -1
$SCRATCH/*/markers.jsonl`) until all four cells print their line. Never end the turn mid-run: an
idle cloud session restarts and kills background jobs. After a restart, rerun the same loop: a cell
with a final `record.json` is skipped automatically, an unfinished one runs again from its start.

Nothing else may run on the machine during a cell. If a printed line says `LOADED`, note it in the
report; do not rerun.

## Checkpoints and results

After each cell finishes, write the table and push:

```bash
$PY -m harness table $SCRATCH > ../../external-review/library-audit-2026-12-06/evidence/X143/x174/scale/R1-table.md
git add ../../external-review/library-audit-2026-12-06/evidence/X143/x174/scale && git commit -m "X174 R1: <cell> table" && git push -u origin claude/x174-r1-runner
```

Push at least hourly while a cell runs (commit the partial `R1-table.md` if the harness can render
it, else a one-line note of the elapsed time in `external-review/library-audit-2026-12-06/evidence/X143/x174/scale/R1-notes.md`). Do not open a
PR: the X174 thread folds the results into a plans PR.

Records stay in scratch (HOWTO rules); only the table is committed.

## Report

Message the X174 thread once, when all cells have finished (or one fails): each cell's printed line
(status, wall, learner, overhead, peak, fits, planned), whether warm repeats ran, any `LOADED`
flag, and the branch and commit.
