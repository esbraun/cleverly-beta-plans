# X138 runner brief: whole-fit witnesses of the stated cost (p04)

Run-only. Do not change code, the probe, its fits or its settings; do not rerun a finished
witness to change its number. Report back to the X138 thread ("Finish X138 part A").

## What runs

`rows/X138/probes/p04_witnesses.py` (read its docstring): three fits with the default learner
library, each measured once, one after another in one process: `point` (ATE, 20k x 30),
`ltmle` (10k x 20, 3 nodes, 4 threads per fit) and `survival` (10k x 20, 5 intervals,
`n_jobs=4`). Each prints one JSON line. Expected wall: 30 to 90 minutes in all (the stated wall
bounds sum to about 30 minutes at best and 2 hours at worst).

## Setup

```bash
cd /home/user/cleverly-tmle && git fetch origin claude/x138-cost && git checkout d29ebad039c1d1983735b8efa512212460c136fe
uv venv --python 3.13 && uv sync --locked --extra dev && uv pip install psutil
PY=/home/user/cleverly-tmle/.venv/bin/python
cd /home/user/cleverly-beta-plans && git fetch origin claude/x138-plan \
  && git checkout -B claude/x138-witnesses FETCH_HEAD
OUT=rows/X138/probes/p04-results.jsonl
```

PIN: cleverly-tmle commit `d29ebad039c1d1983735b8efa512212460c136fe` (branch `claude/x138-cost`).
Scratch: none (the probe writes only `$OUT`).

## Command

Run each witness on its own so a restart loses at most one:

```bash
cd /home/user/cleverly-beta-plans
for w in point ltmle survival; do
  grep -q "\"witness\": \"$w\"" $OUT 2>/dev/null || \
    $PY rows/X138/probes/p04_witnesses.py --only $w >> $OUT 2> /tmp/p04-$w.log
done
```

Run nothing else on the machine while it runs: the probe measures wall time. After any restart,
rerun the setup's `cd`s and the same loop unchanged; it skips the witnesses already in `$OUT`. A
witness cut off by a restart is rerun from its start (that is not a rerun to change a number).

## Keep the session alive

Cloud machines restart when a session sits idle, which kills background jobs. Run the loop in the
background with `nohup` and keep the turn going with foreground sleep-and-check polling every few
minutes (an until-loop that sleeps 240 s and prints `cat $OUT` and whether the process is alive),
and never end the turn while it runs.

## Checkpoints and results

After each witness finishes, commit `rows/X138/probes/p04-results.jsonl` to
`claude/x138-witnesses` and push it. When all three lines are in, report to the X138 thread with
the three lines and any error in the logs. Do not open a PR; the X138 thread folds the results
into its plans PR.
