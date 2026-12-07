# X146 runner brief: learner cells at R1 (CatBoost, LightGBM, 100k x 100)

Run-only. Model: Sonnet 5.5, medium effort. Report back to the X146 thread ("Audit learners,
Super Learner and cross-fitting"). Do not change code, specs, thresholds, seeds or the route; do
not rerun a finished cell to change a result.

## What runs

Harness cells of X145 (`external-review/library-audit-2026-12-06/harness/HOWTO.md`), all on the
point ATE with a binary outcome at n = 100,000, p = 100 (355 encoded columns):

| cell | spec or command | what it measures |
| --- | --- | --- |
| `R1-keep` | `rows/X146/scale/specs/R1-keep.json` | CatBoost in both slots with `keep_learners=True`: wall, overhead, peak memory, and the pickled result's size (written to `/tmp/audit-X146-R1/R1-keep.size`) |
| `R1-lgbm` | `rows/X146/scale/specs/R1-lgbm.json` | LightGBM (500 trees, 63 leaves, 4 threads) in both slots |
| `R1-bigcat` | `rows/X146/scale/specs/R1-bigcat.json` | CatBoost with a 1,000-level categorical covariate added (one-hot: about 1,350 columns) |
| `threads` | `ladder --route point_tmle --groups threads` (below) | CatBoost under `thread_limit(4)`, and `n_jobs=4` with CatBoost on one thread each (finding X146-F4) |

Expected time, from a pilot at n = 5,000 (CatBoost about 2 s per fit there, 20 fits per estimate): about 15 to 30 min per cold fit for `R1-keep`, `R1-lgbm` and the two `threads` cells, so about 1 to 2 h each with warm repeats; `R1-bigcat` (four times the columns) 1 h or more cold, likely without warm repeats. About 5 to 8 h in all. A cold fit past 1,800 s gets no warm repeats (the harness decides); the
wall budget is 5 h per cell.

## Setup

```bash
cd /home/user/cleverly-tmle && git fetch origin && git checkout --detach 7fec4e78
uv venv --python 3.13 && uv sync --locked --extra dev && uv pip install catboost lightgbm psutil
cd /home/user/cleverly-beta-plans && git fetch origin claude/project-thread-u9vq1a && git checkout --detach FETCH_HEAD
git checkout -b claude/x146-r1-runner
PY=/home/user/cleverly-tmle/.venv/bin/python
SCRATCH=/tmp/audit-X146-R1
mkdir -p $SCRATCH
```

## Commands (run from `external-review/library-audit-2026-12-06`)

```bash
cd /home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06
( for c in R1-keep R1-lgbm R1-bigcat; do
    $PY -m harness cell ../../rows/X146/scale/specs/$c.json --out $SCRATCH/$c
  done
  $PY -m harness ladder --route point_tmle --data '{"family": "point", "outcome": "binary"}' \
      --groups threads --options '{"estimand": "ate"}' --out $SCRATCH/threads
) > $SCRATCH.log 2>&1
```

Start that block in the background, then keep the session active with **foreground**
sleep-and-check polling every 5 minutes (`sleep 290; tail -3 $SCRATCH.log; tail -qn1
$SCRATCH/*/markers.jsonl $SCRATCH/threads/*/markers.jsonl 2>/dev/null`) until every cell has
printed its line. Never end the turn mid-run: an idle cloud session restarts and kills background
jobs. After a restart, start the same block again: a cell with a final `record.json` is skipped,
an unfinished one runs again from its start.

Nothing else may run on the machine during a cell. If a printed line says `LOADED`, note it in the
report; do not rerun.

## Checkpoints and results

After each cell finishes, write the tables and push:

```bash
$PY -m harness table $SCRATCH > ../../rows/X146/scale/R1-table.md
$PY -m harness table $SCRATCH/threads > ../../rows/X146/scale/threads-table.md 2>/dev/null || true
cp $SCRATCH/R1-keep.size ../../rows/X146/scale/R1-keep-pickle-bytes.txt 2>/dev/null || true
git add ../../rows/X146/scale && git commit -m "X146 R1: <cell> table" && git push -u origin claude/x146-r1-runner
```

Push at least hourly while a cell runs (if no table can render yet, append a one-line note of the
cell and its elapsed time to `rows/X146/scale/R1-notes.md`). Do not open a PR: the X146 thread
folds the results into its plans PR.

Records stay in scratch (HOWTO rules); only tables and the size file are committed. Keep
`$SCRATCH` until the X146 thread confirms it has read the results.

## Report

Message the X146 thread with each cell's printed line (status, wall, learner, overhead, peak,
fits, planned), whether warm repeats ran, any `LOADED` flag, the pickled size of `R1-keep`, and
the branch and commit.
