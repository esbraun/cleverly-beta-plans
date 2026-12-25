# X140 acceptance runs: runner brief

Run-only. Placement: one Claude Cloud machine with 4 cores, one run at a time, because the cells measure time
and memory. No study is registered here: the numbers decide the limits of [plan](../plan.md) section 5.
Estimate: 6 to 15 hours of one core, at most 30 core-hours. The five B cells of about 5 to 40 min a baseline run are the largest part.

| item | value |
| --- | --- |
| candidate | cleverly-tmle `6ec8c3c83797e672fa936488397d01fde646975e`, branch `claude/project-thread-96g4e3` |
| baseline | cleverly-tmle `394c8a57`, an ancestor of the candidate |
| scripts | `rows/X140/acceptance/run.py` and `cell.py` in plans main, unchanged |
| cells | every default cell of `run.py`: 14 paired cells, 3 pairs each; 4 slope cells, one pair; B-wide-trials, one process |
| results go to | `rows/X140/acceptance/results/` in plans, on your own plans branch, then one plans PR |

You may commit the result files, push them and open the plans PR. You do not change code, limits, seeds, fixtures or
scripts, and never repeat a run to change its result. Do nothing else on the machine while a cell runs: no
test, no build, no second job.

## Set up

```bash
cat > /tmp/x140.env <<'EOF'
export T=/home/user/cleverly-tmle P=/home/user/cleverly-beta-plans
export CAND=/tmp/x140-cand BASE=/tmp/x140-base OUT=/tmp/x140-results LOG=/tmp/x140-run.log
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PY=$T/.venv/bin/python
EOF
. /tmp/x140.env
cd $T && git fetch origin claude/project-thread-96g4e3
git worktree add --detach $CAND 6ec8c3c83797e672fa936488397d01fde646975e
git worktree add --detach $BASE 394c8a57
git -C $CAND status -s; git -C $BASE status -s     # both empty
uv sync --locked --extra dev                        # makes $T/.venv
cd $P && git fetch origin main && git merge --ff-only origin/main
```

Smoke, about 1 min. It must print `"equal": true` in both cells (the other cells read "not run"):

```bash
. /tmp/x140.env; cd $P/rows/X140/acceptance
$PY run.py --baseline $BASE --candidate $CAND --results /tmp/x140-smoke --scale 0.05 --pairs 1 --cells A-small-ordered,B-small
$PY run.py --report --results /tmp/x140-smoke; rm -r /tmp/x140-smoke
```

## Run

```bash
. /tmp/x140.env; cd $P/rows/X140/acceptance
nohup $PY run.py --baseline $BASE --candidate $CAND --results $OUT > $LOG 2>&1 &
echo $! > /tmp/x140.pid
```

Wait with one call an hour (Bash timeout 3300000; if it is refused, `--max-minutes 9` and timeout 600000), and never
end your turn while the run is alive:

```bash
. /tmp/x140.env; python $P/tools/wait_run.py --pid $(cat /tmp/x140.pid) --log $LOG --done-file $OUT/DONE \
  --progress-cmd "ls $OUT/*.json | wc -l" --max-minutes 50
```

There are 93 JSON files at the end, before the report. After each check, copy `$OUT/*.json` (and any `*.failed`) to `$P/rows/X140/acceptance/results/`,
commit and push them to your plans branch. The copy takes no measurable time, but do not run anything heavier.

**After a restart** copy the files back from `results/` to `$OUT`, set up again and start the same command: a finished run is not repeated.
If the machine type differs from before the restart (`nproc`, `lscpu` model), delete the files of the unfinished cell
and let its pairs start again, so that no pair mixes machines. Say so in the report.

**A run past 60 min or out of memory** leaves a `.failed` file and the driver goes on. When the main run is done,
run each cell with a failed *baseline* run again at half its n, all pairs, into another folder:
`$PY run.py ... --results /tmp/x140-half --scale 0.5 --cells <those cells>`; its files go to `results-half/`.
Do nothing about a failed candidate run except report it.

## Finish

1. `$PY run.py --report --results $OUT > $P/rows/X140/acceptance/results/report.txt` (exit 1 means that a limit failed; report it, change nothing). Copy `summary.json` too. The same for `x140-half`, if made.
2. Write `results/machine.txt`: `nproc`, the `lscpu` model line, `free -g`, and the Python, NumPy, SciPy and scikit-learn versions.
3. Run `python tools/plans_check.py`, commit, push and open the plans PR; its title starts with "X140 acceptance runs". The row thread reads and merges it.
4. Send the row thread one message: the PR, the line "ALL PASS" or "NOT ALL PASS", and each cell that failed with its median and limit. No earlier message.
5. After the push, delete the scratch below and run `git worktree remove` for both worktrees.

Scratch: `/tmp/x140-cand`, `/tmp/x140-base`, `/tmp/x140-results`, `/tmp/x140-half`, `/tmp/x140-smoke`, `/tmp/x140-run.log`, `/tmp/x140.env`, `/tmp/x140.pid`.
