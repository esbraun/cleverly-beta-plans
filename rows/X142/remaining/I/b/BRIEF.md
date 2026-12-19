# X142 part I-b calibration grid: runner brief

Run-only. Sonnet 5.5, medium effort. Do not change code, cells, seeds or scripts, and do not
rerun a finished cell to change its result. Report back to the X142 thread when done or blocked.

## What

A memory measurement, not a registered study (no manifest). Each cell fits an MTP `LTMLE` or
`SDR` with the table-free treatment learner `PooledHazardLogistic` in a fresh process and records
the guard's `FitCounts` beside the traced peak (`tracemalloc`) or the resident rise (psutil),
some at 2 or 4 workers. Design: `design.md` (rev 3, two Opus reviews). The cells are in
`cells-{heavy,mid,jobs,rss,scale,width,rerun}.json` (written by `cells.py`; do not regenerate
them), 871 cells.

## Setup

1. cleverly-tmle at commit `<COMMIT>` (named in the message that started you), detached:
   `git clone https://github.com/esbraun/cleverly-tmle && cd cleverly-tmle && git checkout <COMMIT>`.
   Create a venv and install `-e ".[dev]"`. `psutil` and `scipy` must import, and
   `python -c "import cleverly; print(cleverly.__file__)"` must print this checkout's `src`.
2. cleverly-beta-plans: branch `claude/x142-ib`, the commit named in the message. Work in
   `rows/X142/remaining/I/b/`.
3. Push results to a NEW branch `claude/x142-ib-grid` created from that commit. Never push to
   `claude/x142-ib` (the row thread pushes there).

## Run

From `rows/X142/remaining/I/b/`, with the venv active:

```
export PYTHONPATH=/path/to/cleverly-tmle/src EXPECT_COMMIT=<COMMIT>
nohup bash run.sh > run.log 2>&1 &
```

`run.sh` runs three phases in order: `heavy` on one driver alone (smallest first; cells of 7 to
12 GiB expected, n 200,000 to 1,000,000), then `mid` on two drivers, then the rest on three. Each
phase ends with one single-driver pass that retries a cell that failed once. `run.py` exits at
once if the checkout is not at `<COMMIT>`; if every driver log says so, stop and report.
Expected: heavy about 3 hours, the rest about 6 hours.

`run.py` pins BLAS and OpenMP threads to 1 for each cell (two `threads: "default"` cells unpin
them) and writes `out/<id>.json` for each finished cell. Each try of a cell leaves
`out/<id>.attempt.N`, and a cell is tried at most twice, even across restarts. A failed try's raw
output moves to `out/failed/`; its traceback is in `out/<id>.log`.

## Keep the session alive and checkpoint

Cloud machines restart when a session sits idle, and a restart kills background jobs. Keep the
session active for the whole run: poll in the foreground with `sleep 240`, then check
`ls out/*.json | wc -l`, `tail -2 driver-*.log` and `free -g`. Never end the turn mid-run.

At least every 30 minutes, commit `out/` (every file in it, logs and attempt markers too), the
`driver-*.log` files and `run.log` (use `git add -f`, the plans .gitignore drops some extensions)
and push to `claude/x142-ib-grid`.

After a restart: run `python run.py --reset` once (it releases the claims of unfinished cells),
then start `run.sh` again the same way. Finished cells, and cells already tried twice, are
skipped, so the finished phases pass through quickly.

## Done

Every id in the seven `cells-*.json` has an `out/<id>.json`, or has two attempt markers. Commit and
push. Then tell the X142 thread:
- the branch and commit;
- the count of finished cells per list;
- each cell that failed twice, with the tail of its `out/<id>.log`. A `MemoryError`, an
  out-of-memory kill or a `DataError` is a result to report, not a cell to retry a third time.

Open no PR. The X142 thread fits the records and folds them into cleverly-tmle.
