# X156 runner brief: modified treatment policies at R1 (CatBoost, 100k x 100)

Run-only. Model: Sonnet 5.5, medium effort. Report back to the X156 thread ("Audit learners, then
shift policies (X156)"). Do not change code, specs, thresholds, seeds or the route; do not rerun a
finished cell to change a result.

## What runs

Two harness cells (X145 harness, `external-review/library-audit-2026-12-06/harness/HOWTO.md`), a
point `ModifiedTreatmentPolicyEffect` of `Shift(0.0)` and `Shift(0.5)` on a continuous dose,
binary outcome, with CatBoost (L1) nuisances:

| cell | spec | what it measures |
| --- | --- | --- |
| `R1-cls` | `rows/X142/X156-scale/specs/R1-cls.json` | the default classifier ratio route; cold fit plus 3 warm repeats |
| `R1-den17` | `rows/X142/X156-scale/specs/R1-den17.json` | the binned density route at 17 bins, the largest count the memory guard admits at this size; cold fit plus 1 warm repeat |

Wall budget 5 h per cell. Expected: R1-cls under 1 h in total; R1-den17 1 to 4 h (the L0 run
took 210 s, of which 204 s was library overhead; CatBoost fits about 10 times more rows on the
density route than on the classifier route).

## Setup

```bash
cd /home/user/cleverly-tmle && git fetch origin && git checkout --detach 4e57880a
uv venv --python 3.13 && uv sync --locked --extra dev && uv pip install catboost psutil
cd /home/user/cleverly-beta-plans && git fetch origin claude/project-thread-u9vq1a && git checkout --detach FETCH_HEAD
git checkout -b claude/x156-r1-runner
PY=/home/user/cleverly-tmle/.venv/bin/python
SCRATCH=/tmp/audit-X156-R1
```

## Commands (run from `external-review/library-audit-2026-12-06`)

```bash
cd /home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06
for c in R1-cls R1-den17; do
  $PY -m harness cell ../../rows/X142/X156-scale/specs/$c.json --out $SCRATCH/$c
done > $SCRATCH.log 2>&1
```

Start the loop in the background, then keep the session active with **foreground**
sleep-and-check polling every 5 minutes (`sleep 290; tail -2 $SCRATCH.log; tail -1
$SCRATCH/*/markers.jsonl`) until both cells print their line. Never end the turn mid-run: an idle
cloud session restarts and kills background jobs. After a restart, rerun the same loop: a cell with
a final `record.json` is skipped automatically, an unfinished one runs again from its start.

Nothing else may run on the machine during a cell. If a printed line says `LOADED`, note it in the
report; do not rerun.

## Checkpoints and results

After each cell finishes, write the table and push:

```bash
$PY -m harness table $SCRATCH > ../../rows/X142/X156-scale/R1-table.md
git add ../../rows/X142/X156-scale && git commit -m "X156 R1: <cell> table" && git push -u origin claude/x156-r1-runner
```

Push at least hourly while a cell runs (commit the partial `R1-table.md` if the harness can
render it, else a one-line note of the elapsed time in `rows/X142/X156-scale/R1-notes.md`). Do not
open a PR: the X156 thread folds the results into its plans PR.

Records stay in scratch (HOWTO rules); only the table is committed. Keep `$SCRATCH` until
the X156 thread confirms it has read the results.

## Report

Message the X156 thread with: each cell's printed line (status, wall, learner, overhead, peak,
fits, planned), whether warm repeats ran, any `LOADED` flag, and the branch and commit.
