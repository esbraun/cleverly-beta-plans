# X138 runner brief: calibration of the default library's cost model (p02)

Run-only. Do not change code, the probe, its cells or its settings; do not rerun a finished fit
to change its number. Report back to the X138 thread ("Audit LTMLE regimes, MSMs and panels",
which now carries X138).

## What runs

`rows/X138/probes/p02_calibrate.py` (read its docstring): one fit of each default-library
candidate on the audit harness's mixed design, grid rows {5k, 10k, 30k} x p {8, 30, 100},
holdout 90k at p 30 and 100, reserve 60k at p 60. Two processes, one per task, side by side.
Expected wall: about 2 h for classification and 6 to 8 h for regression (the 90k regression
forests dominate). It appends one JSON line per fit and resumes from its output.

## Setup

```bash
cd /home/user/cleverly-tmle && git fetch origin main && git checkout 00cf6a15e55845bda1bbc91c57ffc8bdef91dd87
uv venv --python 3.13 && uv sync --locked --extra dev
PY=/home/user/cleverly-tmle/.venv/bin/python
cd /home/user/cleverly-beta-plans && git fetch origin claude/x138-plan \
  && git checkout -B claude/x138-calibrate FETCH_HEAD
OUT=rows/X138/probes/p02-records
mkdir -p $OUT
```

PIN: cleverly-tmle commit `00cf6a15e55845bda1bbc91c57ffc8bdef91dd87`.

## Commands (resumable)

```bash
cd /home/user/cleverly-beta-plans
nohup $PY rows/X138/probes/p02_calibrate.py --task classification --out $OUT/classification.jsonl > /tmp/p02-classification.log 2>&1 &
nohup $PY rows/X138/probes/p02_calibrate.py --task regression --out $OUT/regression.jsonl > /tmp/p02-regression.log 2>&1 &
```

Run nothing else on the machine while they run. After any restart, rerun the setup's `cd`s and
the same two commands unchanged; each skips the fits already in its output.

## Keep the session alive

Cloud machines restart when a session sits idle, which kills background jobs. Keep the turn
going with foreground sleep-and-check polling every few minutes (an until-loop that sleeps
240 s and prints `wc -l $OUT/*.jsonl` and whether both processes are alive), and never end the
turn while a process runs.

## Checkpoints and results

At least hourly and when each process ends, commit `rows/X138/probes/p02-records/*.jsonl` to
`claude/x138-calibrate` and push it. When both processes have ended and both files hold every
cell (classification and regression: 3 members x (2 x 6 + 3 + 2 + 1) = 54 lines each), open
a plans PR from `claude/x138-calibrate` into main titled "X138 calibration records (p02)".
Report to the X138 thread with the PR link, the line counts, and any fit that raised.
