# Runner brief: X151-F1 D2 (development study), shard `<I>` of 2

PRIORITY: fix study.

**Placement.** Cloud, two run-only runner threads (Sonnet, medium effort): shard 1 and shard 2,
one thread each, started together. Shard 1 is 416 units and 103,850 replicates, shard 2 is 415
units and 103,750; each is about 4.5 core-hours, about 70 minutes of work on 4 cores, plus about
30 minutes to set up and push. Expected: results pushed about 2 hours after launch.
Declaration: [declaration.md](declaration.md). Plan: [../plan.md](../plan.md), rev 5.1, section 4.

You run exactly this brief. You never change code, thresholds, seeds, cells, tests, artifacts, the
replicate counts or any file the run reads; you never pass `--reps`, `--smoke`, `--cells`,
`--unit` or `--seed-prefix`; you never delete or edit a unit file; and you never rerun anything to
change a result. You may commit the files the run writes (unit files and your log) and push them.
If a step fails in a way this brief does not cover, stop and report to the row thread.

**Keepalive (mandatory).** The cloud machine restarts when a session sits idle, and the restart
kills background jobs. So keep your session active for the whole run with foreground
sleep-and-check polling every few minutes (section 5), and never end your turn while the run is
going. After any restart, resume from the checkpoints (section 7). Push checkpoints and partial
results to your branch at least hourly, and once at the end (section 6). Each check prints one
short status line, not a log tail. If the shell refuses a foreground `sleep 300`, use the
fallback in section 5; never end your turn to wait.

## 0. Values (set `I` to your shard number, 1 or 2)

```bash
I=<1 or 2>
RUN=f66e5f82870c2e741aad21d314944d464a3e9c1c   # plans commit holding d2/ (driver, cells, candidates, rule)
CLEVERLY=7fec4e78                    # cleverly-tmle commit, no library change (D1's commit)
PLANS=/home/user/cleverly-beta-plans # the plans clone (clone github.com/esbraun/cleverly-beta-plans if absent)
CTMLE=/home/user/cleverly-tmle       # the cleverly-tmle clone (clone github.com/esbraun/cleverly-tmle if absent)
S=/tmp/claude-0                      # scratch root
WT=$S/x151-d2-run                    # plans worktree the run reads (never write into it)
LIB=$S/cleverly-main                 # cleverly-tmle worktree at $CLEVERLY
O=$S/x151-d2-out                     # unit files (the checkpoints)
LOG=$S/x151-d2-shard$I.log           # run log, outside $O
P=$S/x151-d2-push-$I                 # second worktree, on the results branch
BR=claude/x151-f1-d2-results-shard$I # results and checkpoint branch of this shard
D=rows/X151/fixes/F1/d2
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=$LIB/src
PY=$CTMLE/.venv/bin/python
```

Results go to your own branch `$BR` (not the row thread's branch), under `$D/result/units/`: two
runners and the row thread pushing to one branch would collide.

Shell variables do not persist between your commands: put section 0's block at the top of every
command you run.

## 1. Set up (also after every restart)

```bash
mkdir -p $S
git -C $PLANS worktree prune; git -C $CTMLE worktree prune   # forget worktrees a restart deleted
git -C $PLANS fetch origin
[ -d $WT ] || git -C $PLANS worktree add --detach $WT $RUN
git -C $WT rev-parse HEAD                     # must print $RUN
git -C $WT status --porcelain                 # must print nothing
git -C $CTMLE fetch origin
[ -d $LIB ] || git -C $CTMLE worktree add --detach $LIB $CLEVERLY
git -C $LIB rev-parse HEAD                    # must start with 7fec4e78
# the venv: use $CTMLE/.venv if it exists; otherwise create it once:
[ -x $PY ] || (cd $CTMLE && uv venv && uv pip install -e ".[dev]" "scikit-learn<1.10")
$PY -c "import cleverly, sklearn, scipy, pandas; print(cleverly.__file__)"   # must print $LIB/src/cleverly/__init__.py
```

Do not switch the branch of `$CTMLE` (other jobs use it); the worktree `$LIB` is shared and
read-only for you. If another job already holds `$LIB` at `7fec4e78`, use it as is.

## 2. Restore checkpoints (also after every restart)

```bash
mkdir -p $O
if git -C $PLANS ls-remote --exit-code --heads origin $BR >/dev/null; then
  git -C $PLANS fetch origin $BR
  [ -d $P ] || git -C $PLANS worktree add -B $BR $P origin/$BR
  git -C $P pull --ff-only origin $BR
  [ -d $P/$D/result/units ] && (cd $P/$D/result/units && find . -name '*.npz' -exec cp -n --parents {} $O/ \;)
else
  [ -d $P ] || git -C $PLANS worktree add -B $BR $P $RUN
fi
cd $WT/$D && $PY d2.py status --out $O --shard $I/2
```

`cp -n` never overwrites a unit file already in `$O` (its "non-portable" warning is harmless). A
unit in flight is written to a file without the `.npz` suffix and renamed when complete, so only
complete units carry `.npz`. The status line gives units and replicates done out of this shard's
total (shard 1: 416 units, 103,850 replicates; shard 2: 415 units, 103,750).

## 3. Launch

```bash
cd $WT/$D && nohup $PY d2.py run --out $O --shard $I/2 --jobs $(nproc --all) >> $LOG 2>&1 &
sleep 20; tail -n 2 $LOG
```

The first log line prints the provenance; it must show `'plans_dirty': False`, the plans commit
`$RUN`, the cleverly commit `7fec4e78...` and `'seed_prefix': 'd2:'`. The run guard refuses to
start otherwise; if it refuses, stop and report. Each finished unit logs one line
(`<n>/<total> <cell> <a>-<b> cpu/rep <s> errors <k>`); a unit is written atomically when all its
250 replicates are done, so a restart loses at most the units in flight.

## 4. Check at the first checkpoint

About 15 minutes after launch, compare with the smoke's rate: on 4 cores a shard does about 1,700
replicates a minute (0.138 core-seconds a replicate), so about 25,000 replicates at 15 minutes
(the status counts finished units only, so expect a little less). If the status shows under
17,000 (the run would finish more than 50% late), tell the row thread with your measured rate and
`nproc --all`, and keep running.

## 5. Poll (foreground, the whole run)

Repeat until the log's last line reads `shard <I>/2 finished`:

```bash
sleep 300; cd $WT/$D; pgrep -f "d2.py run --out $O" >/dev/null && A=alive || A=DEAD; \
echo "$(date +%H:%M) $A $($PY d2.py status --out $O --shard $I/2) | $(tail -n 1 $LOG | cut -c1-120)"
```

If `sleep 300` is refused or cut short, replace it in the same command with
`$PY -c "import time; time.sleep(290)"`; if that is refused too, use `sleep 50` (or
`$PY -c "import time; time.sleep(50)"`) and print a status line every sixth check, or wait in a
bounded loop: `end=$((SECONDS+290)); while [ $SECONDS -lt $end ]; do $PY -c "import time; time.sleep(10)"; done`.
The aim is the same: a foreground command at least every five minutes, and your turn never ends
while the run is going.

One line per check. If the process is DEAD before `finished`, read the last 20 lines of `$LOG`
once: after a machine restart go to section 7; after a Python exception, relaunch once (section
3); if it dies again with the same exception, push (section 6) and report to the row thread
without changing anything. A replicate whose fit raises is not an error of the run: it is recorded
in the unit file and counted in the log line's `errors`.

## 6. Push checkpoints (at least hourly, and after the run finishes)

```bash
mkdir -p $P/$D/result/units && (cd $O && find . -name '*.npz' -exec cp -n --parents {} $P/$D/result/units/ \;) \
  && cp $LOG $P/$D/result/shard$I.log
cd $P && git add -f $D/result && git commit -q -m "X151-F1 D2 shard $I/2: $(cd $WT/$D && $PY d2.py status --out $O --shard $I/2)" \
  && git push -q origin $BR && git log --oneline -1
```

When to push: run this section after the 6th poll of section 5 (about 30 minutes after launch),
then after every 12th poll after that (every 60 minutes at most), and once after the run
finishes. Each push carries every checkpoint (finished unit file) and the partial log so far, so
no more than an hour of results is ever unpushed. `-f` adds files the repo's
ignore rules would skip. When no unit finished since the last push, `git commit` prints "nothing to
commit" and exits non-zero, so the chain stops before `git push`: that is harmless. If the push
is rejected (non-fast-forward), run `git -C $P fetch origin $BR && git -C $P merge --no-edit FETCH_HEAD`
and push again. Post each pushed commit's hash to the row thread. Never write into `$WT`, whose
state the run guard reads. If `git push` fails server-side ("commit_refs"), push the files through
the REST git data API (guide/environment.md, "Cloud sessions").

## 7. After a restart

The restart kills the run and may clear `/tmp`. Run sections 0, 1, 2 and 3 again in that order:
section 2 copies every pushed unit file back into `$O`, and `d2.py run` skips every unit whose
file exists, so only unpushed and in-flight units are fitted again (same seeds, same results).
Then return to section 5.

## 8. Finish

When the log reads `shard <I>/2 finished`:

```bash
cd $WT/$D && $PY d2.py status --out $O --shard $I/2   # shard 1: units 416/416, replicates 103850/103850; shard 2: 415/415, 103750/103750
grep -o "errors [0-9]*" $LOG | awk '{s+=$2} END {print "errored replicates:", s+0}'
```

Push (section 6), then report to the row thread: the branch `$BR`, the final commit hash, the
status line, the errored-replicate count and the wall time. Do not run `d2_select.py` and do not
read the unit files' contents; the row thread runs the selection on both shards after Eric's
decisions are committed. Open no PR.

After the row thread confirms receipt, delete the scratch:

```bash
cd /; git -C $PLANS worktree remove --force $P; git -C $PLANS worktree remove --force $WT
rm -rf $O $LOG
# only if you created it in section 1 and no other job uses it:
git -C $CTMLE worktree remove --force $LIB
```
