# X171-F5 calibration runner brief: the walk price (2026-12-11)

PRIORITY: fix study (gates release 0.2.11; audit row X171, TRACKER 9t)

Calibration cells of the continuous-time longitudinal walk price, as
[plan.md](plan.md) section 7 declares them. The row thread fits the price constants
(`KEPT_SECONDS`, `STREAMED_SECONDS`, `SPREAD`, `SPEEDUP`) from these cells and checks acceptance A1
against the held-out cells. Mechanical: no design judgment. Never change code, thresholds, seeds,
tests or artifacts, never rerun a cell to change its result. Report to the row thread
"Implement X171 cost and memory fixes", once, at the finish or a failure.

**Run commit:** cleverly-tmle `33774c2e6b`, frozen as branch `claude/x171-f5-cal`. Never move it.
**Probe:** plans `rows/X171/probes/p20_walk_calibrate.py` from plans main (this brief's PR).
**Results branch:** plans `claude/x171-f5-cal-results`, folder `rows/X171/fixes/F5/calibration/`.
**Scratch:** `/tmp/x171-cal/`. Delete it after the final push and the row thread's receipt.

Placement: cloud, one runner, cells strictly one after another (timings must not share cores).
Expected wall about 6 to 9 h in all.

| cell | n | budget arg | n_jobs | repeats | role |
| --- | --- | --- | --- | --- | --- |
| a500 | 500 | 0 | 1 | 3 | fit (kept) |
| a1000 | 1000 | 0 | 1 | 3 | fit (kept) |
| a2000 | 2000 | 0 | 1 | 3 | fit (kept) |
| b1000 | 1000 | zero | 1 | 3 | fit (streamed) |
| b2000 | 2000 | zero | 1 | 3 | fit (streamed) |
| j2 | 2000 | 0 | 2 | 3 | speedup |
| j4 | 2000 | 0 | 4 | 3 | speedup |
| h4000 | 4000 | 0 | 1 | 3 | held out (capped, part kept) |
| h3000z | 3000 | zero | 1 | 3 | held out (streamed) |

## Setup

```bash
cd /home/user/cleverly-tmle
git fetch origin
git checkout -B claude/x171-f5-cal --track origin/claude/x171-f5-cal
git status -s                                 # must be empty
git rev-parse HEAD @{u}                       # both 33774c2e6b...
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=.
uv sync --locked --extra dev                  # never `uv lock` or upgrade
cd /home/user/cleverly-beta-plans && git fetch -q origin && git checkout -q origin/main -- rows/X171/probes/p20_walk_calibrate.py
mkdir -p /tmp/x171-cal
```

## Run (one cell at a time, in table order)

Skip a cell whose JSON already exists in `/tmp/x171-cal/` (resume). For each remaining cell:

```bash
cd /home/user/cleverly-tmle
nohup .venv/bin/python /home/user/cleverly-beta-plans/rows/X171/probes/p20_walk_calibrate.py \
  <n> /tmp/x171-cal/<cell>.json <budget arg> <n_jobs> 3 > /tmp/x171-cal/<cell>.log 2>&1 &
echo $! > /tmp/x171-cal/run.pid
```

Keep the session active for the whole run: a foreground check every 3 to 5 minutes, never end the
turn mid-run (an idle cloud session restarts and kills background jobs). Each check:
`kill -0 $(cat /tmp/x171-cal/run.pid) 2>/dev/null && echo alive || echo stopped; ls /tmp/x171-cal/*.json | wc -l`.
A traceback stops the run: report it, patch nothing. Run nothing else on the machine meanwhile.

## Push after every finished cell

```bash
cd /home/user/cleverly-beta-plans
git fetch -q origin
git checkout -q -B claude/x171-f5-cal-results origin/claude/x171-f5-cal-results 2>/dev/null \
  || git checkout -q -B claude/x171-f5-cal-results origin/main
mkdir -p rows/X171/fixes/F5/calibration && cp /tmp/x171-cal/*.json /tmp/x171-cal/*.log rows/X171/fixes/F5/calibration/
git add -f rows/X171/fixes/F5/calibration && git commit -qm "X171-F5 calibration: $(ls /tmp/x171-cal/*.json | wc -l) cells"
git push -q -u origin claude/x171-f5-cal-results
```

**After a restart:** redo Setup, copy the pushed JSONs from `claude/x171-f5-cal-results` back into
`/tmp/x171-cal/`, and continue with the first missing cell (a cell without a JSON reruns whole).

## When it finishes

Push the last cell. Report: each cell's three `walk_s` and `priced.core_seconds`, the results
branch and commit, and `nproc --all`. Do not open a PR.
