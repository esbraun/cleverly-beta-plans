# X161 runner brief: learned-rule values at R1 (CatBoost, 100k x 100)

Run-only. Model: Sonnet 5.5, medium effort. Report back to the X161 thread ("Deliver audit row
X161"). Do not change code, specs, thresholds, seeds or the route; do not rerun a finished cell to
change a result. Two runners run in parallel on separate machines: runner A takes part A, runner
B takes part B.

## What runs

Harness cells (X145 harness, `external-review/library-audit-2026-12-06/harness/HOWTO.md`) of a
point learned-rule value (`LearnedRuleValue`, binary treatment and outcome) through the study
API, default `CrossFitting()` (10 folds, stacked report) unless stated, with CatBoost (L1)
nuisances. Route: `rows/X161/probes/rule_routes.py`.

| part | cell | spec (`rows/X161/scale/specs/`) | expected |
| --- | --- | --- | --- |
| A | `R1-plugin` | `R1-plugin.json`: the plug-in rule, cold fit plus 3 warm repeats | 20 CatBoost fits per fit; about 1 h in all |
| A | `R1-insample` | `R1-insample.json`: `CrossFitting(enabled=False)`, cold plus 3 warm | 2 fits per fit; minutes |
| A | `R1-plugin-threadlimit4` | `R1-plugin-threadlimit4.json`: as `R1-plugin` under `thread_limit(4)`, cold plus 1 warm | about 20 min |
| A | `R1-plugin-njobs4` | `R1-plugin-njobs4.json`: `n_jobs=4`, CatBoost on 1 thread, cold plus 1 warm | about 20 min |
| B | `R1-blip` | `R1-blip.json`: `LearnedRule(loss="blip")` with a CatBoost rule learner, cold plus 1 warm (skipped past 30 min) | 130 fits; 1 to 3 h |
| B | `R1-ep` | `R1-ep.json`: `LearnedRule(loss="ep")`, default sieve on two modifiers, cold only if past 30 min | 620 fits; 3 to 5 h (it may time out at the 5 h budget, which is a result) |

Wall budget 5 h per cell.

## Setup

```bash
cd /home/user/cleverly-tmle && git fetch origin && git checkout --detach 7f92b9e2
uv venv --python 3.13 && uv sync --locked --extra dev && uv pip install catboost psutil
cd /home/user/cleverly-beta-plans && git fetch origin claude/project-thread-rapiq2 && git checkout --detach FETCH_HEAD
git checkout -b claude/x161-r1-runner-<a or b>
PY=/home/user/cleverly-tmle/.venv/bin/python
SCRATCH=/tmp/audit-X161-R1
```

Scratch: `/tmp/audit-X161-R1` (delete it once the X161 thread confirms it has read the results).

## Commands (run from `external-review/library-audit-2026-12-06`)

Part A:

```bash
cd /home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06
for c in R1-plugin R1-insample R1-plugin-threadlimit4 R1-plugin-njobs4; do
  $PY -m harness cell ../../rows/X161/scale/specs/$c.json --out $SCRATCH/$c
done >> $SCRATCH.log 2>&1
```

Part B: the same loop over `R1-blip R1-ep`.

Start the loop in the background, then keep the session active with **foreground**
sleep-and-check polling every 5 minutes (`sleep 290; tail -2 $SCRATCH.log; tail -1
$SCRATCH/*/markers.jsonl`) until every cell of your part prints its line. Never end the turn
mid-run: an idle cloud session restarts and kills background jobs. After a restart, rerun the same
loop: a cell with a final `record.json` is skipped automatically, an unfinished one runs again
from its start.

Nothing else may run on the machine during a cell. If a printed line says `LOADED`, note it in
the report; do not rerun.

## Checkpoints and results

After each cell finishes, write the table and push:

```bash
$PY -m harness table $SCRATCH > ../../rows/X161/scale/R1-table-<a or b>.md
git add ../../rows/X161/scale && git commit -m "X161 R1: <cell> table" && git push -u origin claude/x161-r1-runner-<a or b>
```

Push at least hourly while a cell runs (a one-line note of the elapsed time and the last marker
in `rows/X161/scale/R1-notes-<a or b>.md`). Do not open a PR: the X161 thread folds the results
into its plans PR. Records stay in scratch (HOWTO rules); only tables and notes are committed.

## Report

Message the X161 thread with: each cell's printed line (status, wall, learner, overhead, peak,
fits, planned), whether warm repeats ran, any `LOADED` flag, and the branch and commit.
