# Runner brief: X151-F1 D1 (development study), shard `<I>` of 2

PRIORITY: fix study.

**Placement.** Cloud, two runner threads: shard 1 and shard 2, one thread each, started together.
Each shard is 84,000 replicates, about 3.6 core-hours: under an hour of work on 4 cores, plus
about an hour to set up and push. Expected: results pushed about 2 hours after launch.
Declaration: [declaration.md](declaration.md). Plan: [../plan.md](../plan.md), section 4.

You run exactly this brief. You never change code, thresholds, seeds, cells, the replicate
counts or any file the run reads, never pass `--reps`, `--smoke`, `--cells` or `--unit`, never
delete or edit a unit file, and never rerun anything to change a result. If a step fails in a way
this brief does not cover, stop and report to the row thread.

**Keepalive (mandatory).** Cloud runner machines restart when a session sits idle, killing
background jobs. So keep your session active for the whole run with foreground sleep-and-check
polling every few minutes (section 5), and never end your turn while the run is going. After any
restart, resume from the checkpoints (section 7). Push checkpoints and partial results at least
hourly (section 6). Each check prints one short status line, not a log tail. If the shell refuses
a foreground `sleep 300` (some sessions block long foreground sleeps), use the fallback in
section 5 instead; never end your turn to wait.

## 0. Values (set `I` to your shard number, 1 or 2)

```bash
I=<1 or 2>
RUN=ea367704527cbf36d0b92c4fdce073a3947f3914             # plans commit holding the driver, cells, candidates and rule
                                     # (set when plan rev 4.1 and its d1 code are committed; 13c4b3ea
                                     # holds rev 3.2's 111 candidates and is no longer the run commit)
                                     # (this brief is on plans branch claude/project-thread-04a0pn)
CLEVERLY=7fec4e78                    # cleverly-tmle commit (main), no library change
PLANS=/home/user/cleverly-beta-plans # the plans clone (clone github.com/esbraun/cleverly-beta-plans if absent)
CTMLE=/home/user/cleverly-tmle       # the cleverly-tmle clone (clone github.com/esbraun/cleverly-tmle if absent)
S=/tmp/claude-0                      # scratch root
WT=$S/x151-d1-run                    # plans worktree the run reads (never write into it)
LIB=$S/cleverly-main                 # cleverly-tmle worktree at $CLEVERLY
O=$S/x151-d1-out                     # unit files (the checkpoints)
LOG=$S/x151-d1-shard$I.log           # run log, outside $O
P=$S/x151-d1-push-$I                 # second worktree, on the results branch
BR=claude/x151-f1-d1-results-shard$I # results and checkpoint branch of this shard
D=rows/X151/fixes/F1/d1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=$LIB/src
PY=$CTMLE/.venv/bin/python
```

Scratch: `/tmp/claude-0/x151-d1-out`, `/tmp/claude-0/x151-d1-shard<I>.log`,
`/tmp/claude-0/x151-d1-run`, `/tmp/claude-0/x151-d1-push-<I>`, and `/tmp/claude-0/cleverly-main`
if you created it.

Shell variables do not persist between your commands: put section 0's block at the top of every
command you run.

## 1. Set up (also after every restart)

```bash
mkdir -p $S
git -C $PLANS worktree prune; git -C $CTMLE worktree prune   # forget worktrees a restart deleted
git -C $PLANS fetch origin
[ -d $WT ] || git -C $PLANS worktree add --detach $WT $RUN
git -C $WT rev-parse HEAD                     # must start with $RUN
git -C $WT status --porcelain                 # must print nothing
git -C $CTMLE fetch origin
[ -d $LIB ] || git -C $CTMLE worktree add --detach $LIB $CLEVERLY
git -C $LIB rev-parse HEAD                    # must start with 7fec4e78
# the venv: use $CTMLE/.venv if it exists; otherwise create it once:
[ -x $PY ] || (cd $CTMLE && uv venv && uv pip install -e ".[dev]" "scikit-learn<1.10")
$PY -c "import cleverly, sklearn, scipy, pandas; print(cleverly.__file__)"   # must print $LIB/src/cleverly/__init__.py
```

Do not switch the branch of `$CTMLE` (other jobs use it); the worktree `$LIB` is yours. If
another job already holds `$LIB` at `7fec4e78`, use it as is.

## 2. Restore checkpoints (also after every restart)

```bash
mkdir -p $O
if git -C $PLANS ls-remote --exit-code --heads origin $BR >/dev/null; then
  git -C $PLANS fetch origin $BR
  [ -d $P ] || git -C $PLANS worktree add -B $BR $P origin/$BR
  git -C $P pull --ff-only origin $BR
  [ -d $P/$D/results ] && (cd $P/$D/results && find . -name '*.npz' -exec cp -n --parents {} $O/ \;)
else
  [ -d $P ] || git -C $PLANS worktree add -B $BR $P $RUN
fi
cd $WT/$D && $PY d1.py status --out $O --shard $I/2
```

`cp -n` never overwrites a unit file already in `$O` (its "non-portable" warning is harmless). A unit in flight is written to a file
without the `.npz` suffix and renamed when complete, so only complete units carry `.npz`. The status line gives units and replicates
done out of this shard's total (336 units, 84,000 replicates).

## 3. Launch

```bash
cd $WT/$D && nohup $PY d1.py run --out $O --shard $I/2 --jobs $(nproc --all) >> $LOG 2>&1 &
sleep 20; tail -n 2 $LOG
```

The first log line prints the provenance; it must show `'plans_dirty': False`, the plans commit
`$RUN` and the cleverly commit `7fec4e78...`. The run guard refuses to start otherwise; if
it refuses, stop and report. Each finished unit logs one line (`<n>/<total> <cell> <a>-<b> cpu/rep
<s> errors <k>`); a unit is written atomically when all its 250 replicates are done, so a restart
loses at most the units in flight.

## 4. Check at the first checkpoint

About 15 minutes after launch, compare with the brief's rate: on 4 cores a shard does about 1,500
replicates a minute (0.155 core-seconds a replicate), so about 20,000 replicates at 15 minutes. If
the status shows under 14,000 (the run would finish more than 50% late), tell the row thread with
your measured rate, and keep running.

## 5. Poll (foreground, the whole run)

Repeat until the log's last line reads `shard <I>/2 finished`:

```bash
sleep 300; cd $WT/$D; pgrep -f "d1.py run --out $O" >/dev/null && A=alive || A=DEAD; \
echo "$(date +%H:%M) $A $($PY d1.py status --out $O --shard $I/2) | $(tail -n 1 $LOG)"
```

If `sleep 300` is refused or cut short, replace it in the same command with
`$PY -c "import time; time.sleep(290)"`; if that is refused too, use `sleep 50` (or
`$PY -c "import time; time.sleep(50)"`) and print a status line every sixth check, or call the
status command in a loop that ends after a bounded time:
`end=$((SECONDS+290)); while [ $SECONDS -lt $end ]; do $PY -c "import time; time.sleep(10)"; done`.
The aim is the same: a foreground command at least every five minutes.

One line per check. If the process is DEAD before `finished`, read the last 20 lines of `$LOG`
once: after a machine restart go to section 7; after a Python exception, relaunch once (section
3); if it dies again with the same exception, push (section 6) and report to the row thread
without changing anything. A replicate whose fit raises is not an error of the run: it is
recorded in the unit file and counted in the log line's `errors`.

## 6. Push checkpoints (at least hourly, and after the run finishes)

```bash
mkdir -p $P/$D/results && (cd $O && find . -name '*.npz' -exec cp -n --parents {} $P/$D/results/ \;) \
  && cp $LOG $P/$D/results/shard$I.log
cd $P && git add -f $D/results && git commit -q -m "X151-F1 D1 shard $I/2: $(cd $WT/$D && $PY d1.py status --out $O --shard $I/2)" \
  && git push -q origin $BR && git log --oneline -1
```

`-f` is needed because the plans repo ignores `*.npz`. When no unit finished since the last push,
`git commit` prints "nothing to commit" and exits non-zero, so the `&&` chain stops before
`git push`: that is harmless, nothing was lost, and the next check pushes as usual. Post each pushed commit's hash to the row
thread. Never write into `$WT`, whose state the run guard reads. If `git push` fails server-side
("commit_refs"), push the files through the REST git data API (environment.md, "Cloud sessions").

## 7. After a restart

The machine restart kills the run and may clear `/tmp`. Run sections 0, 1, 2 and 3 again in that
order: section 2 copies every pushed unit file back into `$O`, and `d1.py run` skips every unit
whose file exists, so only unpushed and in-flight units are fitted again (same seeds, same
results). Then return to section 5.

## 8. Finish

When the log reads `shard <I>/2 finished`:

```bash
cd $WT/$D && $PY d1.py status --out $O --shard $I/2          # must read units 336/336, replicates 84000/84000
grep -o "errors [0-9]*" $LOG | awk '{s+=$2} END {print "errored replicates:", s+0}'
```

Push (section 6), then report to the row thread: the branch `$BR`, the final commit hash, the
status line, the errored-replicate count and the wall time. Do not run `d1_select.py`; the row
thread runs it on both shards. Open no PR.

After the row thread confirms receipt, delete the scratch:

```bash
cd /; git -C $PLANS worktree remove --force $P; git -C $PLANS worktree remove --force $WT
rm -rf $O $LOG
# only if you created it in section 1:
git -C $CTMLE worktree remove --force $LIB
```
