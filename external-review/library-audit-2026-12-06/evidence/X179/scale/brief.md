# X179 runner brief: `learners()` at R0 and R1 (100k x 100)

> Reissued 2026-12-15: the first runners (12-07) died without results. Pinned to cleverly-tmle main `5535a74b`; the audited modules are unchanged since `90ae450c` for findings F1 and F4.

Run-only. Model: Sonnet 5.5, medium effort. Report back to the X179 thread ("Audit nuisance
validation tools (X179)"). Do not change code, specs, thresholds, seeds or the route; do not
rerun a finished cell to change a result. You may commit the files your run writes, push them to
your branch below, and open a plans results PR into main (or report the branch and let X179 merge
it).

Two runners, one machine each, because each cell must have the machine to itself:

| runner | branch | cells, in order |
| --- | --- | --- |
| A | `claude/x179-scale2-a` | `R1-default` |
| B | `claude/x179-scale2-b` | `R1-history`, `R0-glm`, `R1-glm` |

## What runs

X145 harness cells (`external-review/library-audit-2026-12-06/harness/HOWTO.md`), route
`external-review/library-audit-2026-12-06/evidence/X179/probes/scale/learners_route.py`: a point TMLE ATE fit on the harness's binary point law
(100,000 rows, 100 covariates) runs once in the build stage; each timed fit stage is one
`result.diagnostics.learners()` call; the plan stage is `learners(plan_only=True)`.

| cell | spec | what it measures | expected |
| --- | --- | --- | --- |
| `R1-default` | `external-review/library-audit-2026-12-06/evidence/X179/scale/specs/R1-default.json` | the default checks with the default swap set (default library and GLM) on a CatBoost fit: the usability class of the default call (finding X179-F1) | likely `timed_out` at the 5 h budget; a timeout is a result, not a failure |
| `R1-history` | `external-review/library-audit-2026-12-06/evidence/X179/scale/specs/R1-history.json` | the history check alone on a CatBoost fit: time and peak memory (finding X179-F4) | minutes |
| `R0-glm` | `external-review/library-audit-2026-12-06/evidence/X179/scale/specs/R0-glm.json` | the default checks with `alternatives={"glm": GLM()}`, logistic learners (L0) | under 1 h |
| `R1-glm` | `external-review/library-audit-2026-12-06/evidence/X179/scale/specs/R1-glm.json` | the same on a CatBoost fit | 1 to 5 h |

A cell whose cold call passes 1800 s gets no warm repeats. Wall budget is in each spec (5 h for
the R1 cells and 3 h for R0).

## Setup

```bash
cd /home/user/cleverly-tmle && git fetch origin && git checkout --detach 5535a74b
uv venv --python 3.13 && uv sync --locked --extra dev && uv pip install catboost psutil
cd /home/user/cleverly-beta-plans && git fetch origin claude/x179-audit && git checkout --detach FETCH_HEAD
git checkout -b claude/x179-scale2-<a or b>
PY=/home/user/cleverly-tmle/.venv/bin/python
SCRATCH=/tmp/audit-X179
```

## Commands (from `external-review/library-audit-2026-12-06`)

Runner A:

```bash
cd /home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06
for c in R1-default; do
  $PY -m harness cell ../../external-review/library-audit-2026-12-06/evidence/X179/scale/specs/$c.json --out $SCRATCH/$c
done > $SCRATCH.log 2>&1
```

Runner B: the same loop over `R1-history R0-glm R1-glm`.

Start the loop in the background, then keep the session active with **foreground**
sleep-and-check polling every 5 minutes (`sleep 290; tail -2 $SCRATCH.log; tail -1
$SCRATCH/*/markers.jsonl`) until every cell prints its line. Never end the turn mid-run: an idle
cloud session restarts and kills background jobs. After a restart, rerun the same loop: a cell
with a final `record.json` is skipped automatically; an unfinished one runs again from its start.

Nothing else may run on the machine during a cell. If a printed line says `LOADED`, note it in
the report; do not rerun.

## Checkpoints and results

Every hour, and after each cell finishes, copy the records and push:

```bash
mkdir -p ../../external-review/library-audit-2026-12-06/evidence/X179/scale/<a or b>
for d in $SCRATCH/*/; do c=$(basename $d); mkdir -p ../../external-review/library-audit-2026-12-06/evidence/X179/scale/<a or b>/$c; cp $d/record.json $d/markers.jsonl ../../external-review/library-audit-2026-12-06/evidence/X179/scale/<a or b>/$c/ 2>/dev/null; done
$PY -m harness table $SCRATCH > ../../external-review/library-audit-2026-12-06/evidence/X179/scale/<a or b>/table.md
git add ../../external-review/library-audit-2026-12-06/evidence/X179/scale && git commit -m "X179 scale <a or b>: checkpoint" && git push -u origin claude/x179-scale2-<a or b>
```

## Report

Send the X179 thread: each cell's printed line, its `status`, the cold fit's wall time, its peak
memory, any `LOADED` flag, and the branch and commit with the records.
