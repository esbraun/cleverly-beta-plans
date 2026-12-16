> Archived copy of X172's R1 runner brief (X172 closed 2026-12-07). Its output paths under
> `rows/X172/scale/` name the run as it happened, on plans branch `claude/x172-r1-runner`;
> the row folder itself is at plans commit 366f4a39.

# X172 runner brief: refute() at R1 (CatBoost, 100k x 100)

Run-only. Model: Sonnet 5.5, medium effort. Report back to the X172 thread ("Audit refutation
row-set and noise tests"). Do not change code, specs, thresholds, seeds or the route; do not
rerun a finished cell to change a result.

## What runs

Two harness cells (X145 harness, `external-review/library-audit-2026-12-06/harness/HOWTO.md`):

| cell | spec | what it measures |
| --- | --- | --- |
| `R1-default` | `external-review/library-audit-2026-12-06/evidence/X143/x172/specs/R1-default.json` | `refute()` defaults (placebo, random_common_cause, subset; 20 draws each: 60 cross-fitted refits) on a CatBoost point TMLE fit |
| `R1-sampled` | `external-review/library-audit-2026-12-06/evidence/X143/x172/specs/R1-sampled.json` | the same with `sample_limit=20000` |

Each cell fits the base point TMLE once (build stage), then times `refute()` cold, and three warm
repeats only if the cold call takes under 1800 s. Wall budget 5 h per cell. Expected: R1-default
1.5 to 5 h (cold only), R1-sampled under 1 h.

## Setup

```bash
cd /home/user/cleverly-tmle && git fetch origin && git checkout --detach 7fec4e78
uv venv --python 3.13 && uv sync --locked --extra dev && uv pip install catboost psutil
cd /home/user/cleverly-beta-plans && git fetch origin claude/project-thread-hl16lg && git checkout --detach FETCH_HEAD
git checkout -b claude/x172-r1-runner
PY=/home/user/cleverly-tmle/.venv/bin/python
SCRATCH=/tmp/audit-X172-R1
```

## Commands (run from `external-review/library-audit-2026-12-06`)

```bash
cd /home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06
for c in R1-sampled R1-default; do
  $PY -m harness cell ../../external-review/library-audit-2026-12-06/evidence/X143/x172/specs/$c.json --out $SCRATCH/$c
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

After each cell finishes, write its row and push:

```bash
$PY -m harness table $SCRATCH > ../../rows/X172/scale/R1-table.md
git add ../../rows/X172/scale && git commit -m "X172 R1: <cell> table" && git push -u origin claude/x172-r1-runner
```

Push at least hourly while a cell runs (commit the partial `R1-table.md` if the harness can
render it, else a one-line note of the elapsed time in `rows/X172/scale/R1-notes.md`). Do not
open a PR: the X172 thread folds the results into its plans PR.

Records stay in scratch (HOWTO rules); only the table is committed. Keep `$SCRATCH` until
the X172 thread confirms it has read the results.

## Report

Message the X172 thread with: each cell's printed line (status, wall, learner, overhead, peak,
fits, planned), whether warm repeats ran, any `LOADED` flag, and the branch and commit.
