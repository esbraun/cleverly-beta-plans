# Runner brief: X151-F5 D3 (development study), phase `<PH>`, shard `<I>` of `<K>`

PRIORITY: fix study.

**Placement.** Cloud, run-only runner threads (Sonnet, medium effort), one thread per shard:

| phase | shards (`K`) | plans pin | each shard | wall on 4 cores | start when |
| --- | --- | --- | --- | --- | --- |
| A | 4 | `RUN` | 113 units, 22,400 replicates, 5.6 CPU-hours | about 1.4 h, plus about 20 min setup and pushes | now |
| A-SL | 2 | `RUN_SL` | 17 units, 170 replicates, 7.3 CPU-hours | about 2.2 h | only once `RUN_SL` below is a hash (E2 funded) |
| B | 3 | `RUN_B` | 20 units, 200 replicates, about 8.6 CPU-hours | about 2.2 h | only once `RUN_B` below is a hash |

Declaration: [declaration.md](declaration.md). Plan: [../plan.md](../plan.md), rev 4.1, section 6.

You run exactly this brief. You never change code, thresholds, seeds, cells, tests, artifacts, the
replicate counts or any file the run reads. You never pass `--reps`, `--smoke`, `--cells`,
`--unit` or `--seed-name`. You never delete or edit a unit file, and you never rerun anything to
change a result. You do not open, print or summarize the contents of a unit file, and you do not
run `d3_select.py`: nobody reads D3 results before the row thread runs the selection on the
complete phase. You may commit the files the run writes (unit files, provenance JSON, your log)
and push them. If a step fails in a way this brief does not cover, push what you have (section 6)
and report the failure (section 8).

**Keepalive (mandatory).** The cloud machine restarts when a session sits idle, and the restart
kills background jobs. Keep your session active for the whole run with foreground
sleep-and-check polling every few minutes (section 5), and never end your turn while the run is
going. After any restart, resume from the checkpoints (section 7). Push checkpoints and partial
results to the plans branch about every 30 minutes, and once at the end (section 6). Each check
prints one short status line, not a log tail.

Scratch: `/tmp/x151-d3` (worktrees, venv, unit files, log); deleted at the end (section 8).

## 0. Values (set `PH`, `I` and `K` from the thread's launch message)

The three pins. `d3_select.py` reads these lines, so they stay in this exact form:

```text
RUN=9c733212db63bcc9aaf71992b59404b010375ec0
RUN_SL=unset (the row thread sets it to the commit that records E2 = fund)
RUN_B=unset (the row thread sets it to the commit that adds detector.json)
```

```bash
PH=<A, A-SL or B>; I=<shard number>; K=<4 for A, 2 for A-SL, 3 for B>
CLEVERLY=a8e33bfe54560aaab0459c1cd89ac5bfeda4e109   # cleverly-tmle commit, no library change
PLANS=/home/user/cleverly-beta-plans   # plans clone (else: git clone https://github.com/esbraun/cleverly-beta-plans.git $PLANS)
CTMLE=/home/user/cleverly-tmle         # cleverly-tmle clone (else: git clone https://github.com/esbraun/cleverly-tmle.git $CTMLE)
BR=claude/project-thread-rnoq4v        # the plans branch; results and checkpoints are pushed here
S=/tmp/x151-d3                         # scratch root
LIB=$S/wt                              # cleverly-tmle worktree at $CLEVERLY
V=$S/venv; PY=$V/bin/python            # the venv
WT=$S/plans                            # plans worktree at the phase's pin (the run reads it; never write into it)
P=$S/push                              # plans worktree for pushing, on origin's $BR
O=$S/out                               # unit files (the checkpoints)
LOG=$S/d3-$PH-shard$I.log              # run log
D=rows/X151/fixes/F5/d3
R=$(git -C $PLANS remote | head -n 1)  # the plans remote name
case $PH in A) N=RUN;; A-SL) N=RUN_SL;; B) N=RUN_B;; esac
PIN=$(git -C $PLANS show $R/$BR:$D/runner-brief.md | grep -oP "^$N=\K[0-9a-f]{40}")   # the phase's pin, from this file on $BR
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
```

Shell variables do not persist between your commands: put this block at the top of every command
you run. `PIN` is read from this file as it stands on `$BR` at the last fetch, so run
`git -C $PLANS fetch -q $R $BR` once before your first command. If `echo $PIN` prints nothing,
the phase's pin is not set: stop and report.

## 1. Set up (also after every restart)

```bash
mkdir -p $S && nproc --all && echo "OMP_NUM_THREADS=$OMP_NUM_THREADS PIN=$PIN"
git -C $PLANS worktree prune; git -C $CTMLE worktree prune      # forget worktrees a restart deleted
git -C $CTMLE fetch --all -q && git -C $CTMLE cat-file -e $CLEVERLY^{commit}
[ -d $LIB ] || git -C $CTMLE worktree add --detach $LIB $CLEVERLY
git -C $LIB rev-parse HEAD                                         # must print $CLEVERLY
[ -x $PY ] || (uv venv --python 3.13 $V && uv pip install -p $V -e "$LIB[pandas]")
$PY -c "import cleverly, sklearn, scipy, pandas; print(cleverly.__file__)"   # must print $LIB/src/cleverly/__init__.py
git -C $PLANS fetch -q $R $BR
[ -d $WT ] || git -C $PLANS worktree add --detach $WT $PIN
git -C $WT rev-parse HEAD                                          # must print $PIN
git -C $WT status --porcelain                                      # must print nothing
cd $WT/$D && $PY d3.py key                                         # the checkpoint key: <PIN[:10]>_<CLEVERLY[:10]>
```

Write down `nproc --all` (it goes in your report). Do not switch the branch of `$CTMLE` and do
not commit in it.

## 2. Restore checkpoints (also after every restart)

```bash
KEY=$(cd $WT/$D && $PY d3.py key); mkdir -p $O/$KEY
[ -d $P ] || git -C $PLANS worktree add --detach $P $R/$BR
cd $P && git fetch -q $R $BR && git checkout -q --detach FETCH_HEAD
[ -d $P/$D/result/units/$KEY ] && (cd $P/$D/result/units/$KEY && find . -name '*.csv.gz' -exec cp -n --parents {} $O/$KEY/ \;)
cd $WT/$D && $PY d3.py status --out $O --phase $PH --shard $I/$K
```

`cp -n` never overwrites a unit file already in `$O`. A unit in flight is written under a name
without the `.gz` suffix and renamed when complete, so only complete units carry `.csv.gz`. The
status line gives the units and replicates done out of this shard's total (A: 113 units, 22,400
replicates; A-SL: 17, 170; B: 20, 200). Other shards' units in the same key are present too; the
status counts only yours.

## 3. Launch

```bash
cd $WT/$D && nohup $PY d3.py run --out $O --phase $PH --shard $I/$K --jobs $(nproc --all) >> $LOG 2>&1 &
sleep 20; tail -n 2 $LOG | cut -c1-400
```

The first log line prints the provenance. It must show `'plans_commit': '$PIN'`, `'plans_dirty':
False`, `'cleverly_commit': 'a8e33bfe54…'`, `'cleverly_dirty': False` and `'seed_name':
'x151-f5-d3'`. The run guard refuses to start otherwise. If it refuses, stop and report. Each
finished unit logs one line (`<n>/<total> <cell> <a>-<b> cpu/rep <s> errors <k>`), and units
already on disk are skipped.

## 4. Check at the first checkpoint

About 30 minutes after launch, compare the logged `cpu/rep` with the smoke's rates: cross-fitted
bootstrap cells (`BOOTcf_…`, run first) 25-35 s, in-sample bootstrap (`BOOTis_…`) 4-5 s, `C=1`
cells 0.12-0.28 s, SuperLearner cells (`SL…`) about 155 s. If they run more than 50% above these,
note your measured rate and `nproc --all` for the final report, and keep running.

## 5. Poll (foreground, the whole run)

Repeat until the log's last line reads `phase <PH> shard <I>/<K> finished`:

```bash
sleep 270; cd $WT/$D; pgrep -f "d3.py run --out $O --phase $PH" >/dev/null && A=alive || A=DEAD; \
echo "$(date +%H:%M) $A $($PY d3.py status --out $O --phase $PH --shard $I/$K) | $(tail -n 1 $LOG | cut -c1-120)"
```

If `sleep 270` is refused or cut short, replace it in the same command with
`$PY -c "import time; time.sleep(270)"`; if that is refused too, use `sleep 50` and print a
status line every fifth check, or wait in a bounded loop:
`end=$((SECONDS+270)); while [ $SECONDS -lt $end ]; do sleep 10; done`. The aim is a foreground
command at least every five minutes, and your turn never ends while the run is going.

If the process is DEAD before `finished`, read the last 20 lines of `$LOG` once. After a machine
restart, go to section 7. After a Python exception, push (section 6) and relaunch once (section
3). If it dies again with the same exception, push and report the failure (section 8) without
changing anything. A replicate whose fit raises is not a failure of the run: it is recorded in
the unit file and counted in the log line's `errors`.

## 6. Push checkpoints (about every 30 minutes, and at the end)

```bash
KEY=$(cd $WT/$D && $PY d3.py key)
mkdir -p $P/$D/result/units/$KEY && (cd $O/$KEY && find . \( -name '*.csv.gz' -o -name 'provenance-*.json' \) -exec cp -n --parents {} $P/$D/result/units/$KEY/ \;) \
  && cp $LOG $P/$D/result/
cd $P && git add -f $D/result && git commit -q -m "X151-F5 D3 phase $PH shard $I/$K: $(cd $WT/$D && $PY d3.py status --out $O --phase $PH --shard $I/$K)" ; \
for t in 1 2 3 4 5 6; do git push -q $R HEAD:$BR && break; sleep $((t * 10)); git fetch -q $R $BR && git rebase -q FETCH_HEAD; done; git log --oneline -1
```

Run this after the 6th poll of section 5, then after every 6th poll (about every 30 minutes),
after a relaunch, and once after the run finishes. `-f` adds the `.gz` files that the repo's
ignore rules would skip. Every shard and the row thread push to the same branch, so a push can be
rejected. The loop then fetches, rebases your commit on top and retries, and network errors are
retried the same way. Shards write disjoint files, so the rebase never conflicts. If it does,
run `git rebase --abort`, push nothing more, and report. When no unit finished since the last
push, `git commit` prints "nothing to commit": that is harmless. Never write into `$WT`, whose
state the run guard reads.

## 7. After a restart

The restart kills the run and may clear `/tmp`. Run sections 0, 1, 2 and 3 again in that order.
Section 2 copies every pushed unit file back into `$O`, and `d3.py run` skips every unit whose
file exists, so only unpushed and in-flight units are fitted again, with the same seeds and the
same results. Then return to section 5.

## 8. Finish, or a failure

When the log reads `phase <PH> shard <I>/<K> finished`:

```bash
cd $WT/$D && $PY d3.py status --out $O --phase $PH --shard $I/$K   # A: units 113/113, replicates 22400/22400; A-SL: 17/17, 170/170; B: 20/20, 200/200
grep -o "errors [0-9]*" $LOG | awk '{s+=$2} END {print "errored replicates:", s+0}'
```

Push (section 6). Then send one message, once, to the row thread `cmsg_01SGEzGjUnRawkmyRzYxJfL9KVJxEJRMa3Uicmqt1v8LnR`
(with `message_thread`): phase and shard, the final commit hash on `$BR`, the status line, the
errored-replicate count, the wall time, `nproc --all`, and any rate note from section 4. On a
failure, send that one message instead, with what failed, the last 20 log lines and the last
pushed commit. Do not send progress messages. Open no PR.

Then delete the scratch:

```bash
cd /; git -C $PLANS worktree remove --force $P; git -C $PLANS worktree remove --force $WT
git -C $CTMLE worktree remove --force $LIB; rm -rf $S
```

## For the row thread (not the runner)

- Results land in `rows/X151/fixes/F5/d3/result/units/<key>/` on `$BR`, with one log per shard in
  `result/`. A phase is complete when every shard has reported finished.
- Phase A-SL: commit `decisions.json` = `{"E2": "fund"}`, then set `RUN_SL=` above to that
  commit's full hash in a following commit, and launch the two A-SL shards.
- Phase B: after `python d3_select.py select` gives a regular floor, run `python d3_select.py
  detector`, commit `detector.json`, set `RUN_B=` above to that commit's hash, and launch the
  three B shards.
- The selection and its follow-ups are in [declaration.md](declaration.md), "After the run".
