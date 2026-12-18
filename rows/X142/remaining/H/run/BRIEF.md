# X142 part H calibration grid: runner brief

Run-only. Sonnet 5.5, medium effort. Do not change code, cells, seeds or scripts, and do not
rerun a finished cell to change its result. Report back to the X142 thread when done or blocked.

## What

A memory measurement, not a registered study (no manifest). Each cell fits an MTP `LTMLE` or
`SDR` on the binned or index-only density route in a fresh process and records the guard's
`FitCounts` beside the traced peak (`tracemalloc`) or the resident rise (psutil). The runner is a
copy of the X166-F8 runner (itself a copy of the X106 D allowance runner). The cells are in
`cells-{heavy,mid,rerun,width,tpair,allow,final}.json` (written by `cells.py`; do not regenerate them):

| set | cells | what |
| --- | --- | --- |
| heavy | 8 | GLM cells at n 20,000, expected 6 to 12 GiB: one driver alone |
| mid | 21 | cells expected at 3 to 6 GiB: two drivers |
| rerun | 745 | the X106 part D continuous cells, on current main |
| width | 66 | widths 30, 60, 100 at bins 20, 40, 93, n 20,000, and off-shape width-100 cells |
| tpair | 12 | the T = 4 pairing cells |
| allow | 28 | default-library and GLM allowance cells at widths 60 and 100 |
| final | 6 | sealed cells, run like the rest |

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

From `rows/X142/remaining/H/run/`, with `export PYTHONPATH=/path/to/cleverly-tmle/src`. Run the
three phases in order, each in the background and polled as below:

1. `heavy`, ONE driver alone: `python run.py heavy > driver-heavy.log 2>&1`. Two of these cells
   would not fit in memory together. About 2 to 4 hours.
2. `mid`, TWO drivers: `for i in 1 2; do nohup python run.py mid > driver-mid-$i.log 2>&1 & done`.
   About 2 hours.
3. The rest, THREE drivers:
   `for i in 1 2 3; do nohup python run.py width tpair allow final rerun > driver-$i.log 2>&1 & done`.
   About 20 CPU-hours, so 7 hours on three drivers.

Start a phase only when every driver of the one before has exited. When a phase's drivers have
all exited, start that phase's command once more with ONE driver (for example
`python run.py heavy > driver-heavy-pass2.log 2>&1`): it retries any cell that failed once.

`run.py` pins BLAS and OpenMP threads to 1 for each cell and writes `out/<id>.json` for each
finished cell. Each try of a cell leaves `out/<id>.attempt.N`, and a cell is tried at most twice,
even across restarts. A failed try's raw output moves to `out/failed/`; its traceback is in
`out/<id>.log`.

## Keep the session alive and checkpoint

Cloud machines restart when a session sits idle, and a restart kills background jobs. Keep the
session active for the whole run: poll in the foreground with `sleep 240`, then check
`ls out/*.json | wc -l` and `tail -2 driver-*.log`. Never end the turn mid-run.

At least every 30 minutes, commit `out/` (every file in it, logs and attempt markers too) and
`driver-*.log` (use
`git add -f`, the plans .gitignore drops some extensions) and push to `claude/x142-h-grid`.

After a restart, run `python run.py --reset` once (it releases the claims of unfinished cells),
then start the phase that was running again, with its own number of drivers. Finished cells, and
cells already tried twice, are skipped.

## Done

Every id in the seven `cells-*.json` has an `out/<id>.json`, or has two attempt markers. Commit and
push. Then tell the X142 thread:
- the branch and commit;
- the count of finished cells per set;
- each cell that failed twice, with the tail of its `out/<id>.log`. A guard refusal, a
  `DataError` (such as a singular GLM) or a `MemoryError` is a result to report, not a cell to
  retry a third time.

Open no PR. The X142 thread fits the records and folds them into cleverly-tmle.
