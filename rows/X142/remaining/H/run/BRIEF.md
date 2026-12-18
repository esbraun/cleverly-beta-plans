# X142 part H calibration grid: runner brief

Run-only. Sonnet 5.5, medium effort. Do not change code, cells, seeds or scripts, and do not
rerun a finished cell to change its result. Report back to the X142 thread when done or blocked.

## What

A memory measurement, not a registered study (no manifest). Each cell fits an MTP `LTMLE` or
`SDR` on the binned or index-only density route in a fresh process and records the guard's
`FitCounts` beside the traced peak (`tracemalloc`) or the resident rise (psutil). The runner is a
copy of the X166-F8 runner (itself a copy of the X106 D allowance runner). The cells are in
`cells-{heavy,rerun,width,tpair,allow}.json` (written by `cells.py`; do not regenerate them):

| set | cells | what |
| --- | --- | --- |
| heavy | 10 | cells expected above 3 GiB traced (up to 11 GiB) |
| rerun | 745 | the X106 part D continuous cells, on current main |
| width | 36 | widths 30, 60, 100 at bins 20, 40, 93, n 20,000 |
| tpair | 12 | the T = 4 pairing cells |
| allow | 52 | default-library (traced n 500, resident n 500 and 2,000) and GLM (n 5,000, 20,000) cells at widths 60 and 100 |

## Setup

1. cleverly-tmle at commit `<MAIN>` (named in the message that started you), detached:
   `git clone https://github.com/esbraun/cleverly-tmle && cd cleverly-tmle && git checkout <MAIN>`.
   Create a venv and install `-e ".[dev]"`. `psutil` and `scipy` must import, and
   `python -c "import cleverly; print(cleverly.__file__)"` must print this checkout's `src`.
2. cleverly-beta-plans: branch `claude/x142-remaining-f`, the commit named in the message. Work
   in `rows/X142/remaining/H/run/`.
3. Push results to a NEW branch `claude/x142-h-grid` created from that commit. Never push to
   `claude/x142-remaining-f` (the row thread pushes there).

## Run

From `rows/X142/remaining/H/run/`, with `export PYTHONPATH=/path/to/cleverly-tmle/src`:

1. Heavy cells first, ONE driver alone (two of them would not fit in memory together):
   `python run.py heavy > driver-heavy.log 2>&1` (in the background, polled as below). About
   2 hours.
2. When `cells-heavy.json`'s ids all have `out/<id>.json` (or have failed twice, see below),
   start three drivers on the rest; each drains the shared longest-first queue:
   `for i in 1 2 3; do nohup python run.py width tpair allow rerun > driver-$i.log 2>&1 & done`
   Expected: about 20 to 25 CPU-hours, so 7 to 9 hours on three drivers. The default-library
   `allow` cells are the slowest (tens of minutes each). Use three drivers, not
   four.

`run.py` pins BLAS and OpenMP threads to 1 for each cell, writes `out/<id>.json` for each
finished cell, and moves a failed cell to `out/failed/` so the queue frees it for one more try.

## Keep the session alive and checkpoint

Cloud machines restart when a session sits idle, and a restart kills background jobs. Keep the
session active for the whole run: poll in the foreground with `sleep 240`, then check
`ls out/*.json | wc -l` and `tail -2 driver-*.log`. Never end the turn mid-run.

At least every 30 minutes, commit `out/*.json`, `out/failed/`, and `driver-*.log` (use
`git add -f`, the plans .gitignore drops some extensions) and push to `claude/x142-h-grid`.

After a restart, run `python run.py --reset` once (it releases the claims of unfinished cells),
then start the drivers again as in Run (heavy alone if any heavy cell is unfinished). Finished
cells are skipped.

## Done

Every id in the five `cells-*.json` has an `out/<id>.json`, or has failed twice. Commit and
push. Then tell the X142 thread:
- the branch and commit;
- the count of finished cells per set;
- each cell that failed twice, with the tail of its `out/failed/` log. A guard refusal, a
  `DataError` (such as a singular GLM) or a `MemoryError` is a result to report, not a cell to
  retry a third time.

Open no PR. The X142 thread fits the records and folds them into cleverly-tmle.
