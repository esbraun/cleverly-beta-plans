# X166-F8 GLM density calibration grid: runner brief

Run-only. Do not change code, cells, seeds or scripts, and do not rerun a finished cell to change
its result. Report back to the X166 thread (the "Audit positivity, truncation and balance (X177)"
thread, which now works X166) when done or blocked.

## What

83 cells (68 base, 11 check, 4 sealed final) of a memory measurement. Each cell fits an MTP
`LTMLE` or `SDR` with `treatment_learner=GLM()` on the binned density route, in a fresh process.
It records the guard's `FitCounts` beside the traced peak (`tracemalloc`) or the resident rise
(psutil). The cell runner is a copy of the X106 D allowance runner. It is not a registered study,
so no manifest is needed.

## Setup

1. cleverly-tmle at commit `85c8b395` (origin/main on 2026-12-15), detached:
   `git clone https://github.com/esbraun/cleverly-tmle && cd cleverly-tmle && git checkout 85c8b395`.
   Create a venv and install `-e ".[dev]"` (or reuse a venv that imports cleverly from this
   checkout). `psutil` and `scipy` must import.
2. cleverly-beta-plans: branch `claude/x166-audit`, commit named in the thread message. Work in
   `external-review/library-audit-2026-12-06/evidence/X166/fixes/F8/run/`.
3. Push results to a NEW branch `claude/x166-f8-grid`, created from that commit. Don't push to
   `claude/x166-audit`, because the row thread pushes there.

## Run

From `external-review/library-audit-2026-12-06/evidence/X166/fixes/F8/run/`, start three drivers in the background. Each drains the shared
queue, longest cells first:

```
export PYTHONPATH=/path/to/cleverly-tmle/src
for i in 1 2 3; do nohup python run.py base check final > driver-$i.log 2>&1 & done
```

`run.py` pins BLAS and OpenMP threads to 1 for each cell. Each finished cell writes
`out/<id>.json`. A failed cell moves to `out/failed/`, and the queue frees it for another try.
Expected: about 2 hours of CPU in total, so about 45 to 60 minutes on three drivers. The largest
cells take 6 to 10 minutes and up to about 4 GB each. Use three drivers, not four, so that three
large cells fit in memory at once.

## Keep the session alive and checkpoint

Cloud machines restart when a session sits idle, and a restart kills background jobs. Keep the
session active for the whole run: poll in the foreground with `sleep 240` and then check
`ls out/*.json | wc -l` and `tail -2 driver-*.log`. Never end the turn mid-run.

After every poll that shows new cells, commit `out/*.json` and `driver-*.log` and push them to
`claude/x166-f8-grid`.

After a restart, run `python run.py --reset` once (it releases the claims of unfinished cells),
then start the three drivers again. Finished cells are skipped.

## Done

All 83 ids in `cells-*.json` have an `out/<id>.json`. Commit and push. Then tell the X166 thread:
- the branch and commit;
- the count per set;
- any cell that failed twice, with its `out/failed/` log tail. A `DataError` such as a singular
  GLM counts as a result to report, not a cell to retry.

Open no PR. The row thread folds the records into cleverly-tmle.
