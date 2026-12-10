# Runner brief: X151-F5 D5 (fresh selection and validation run), phase `<PH>`, shard `<I>` of `<K>`

PRIORITY: fix study.

**Placement.** Cloud, run-only runner threads (Sonnet, medium effort), one thread per shard:

| phase | shards (`K`) | plans pin | each shard | wall on 4 cores | start when |
| --- | --- | --- | --- | --- | --- |
| A | 2 | `RUN` | routing pre-step (about 100 s), then 240 units, 60,000 replicates, 3.4 CPU-hours | about 0.9 h, plus about 20 min setup and pushes | when the row thread launches it (see "For the row thread") |
| SL | 3 | `RUN` | 21, 21 and 20 units; 210, 210 and 200 replicates; 9.2, 9.2 and 8.8 CPU-hours | about 2.3 h | with phase A |
| B | 3 | `RUN_B` | 20 units, 200 replicates, about 8.8 CPU-hours | about 2.2 h | only once `RUN_B` below is a hash |

Costs are D4's, measured on D4's smoke ([../d4/smoke.md](../d4/smoke.md)); D5 runs the same fits:
6.8 CPU-hours for phase A, 27.2 for SL and 26.3 for B, 60.3 in all.

Declaration: [declaration.md](declaration.md). Plan: [../plan.md](../plan.md), rev 5.2 with the rev
5.3 addendum, section 6b.5 (and 6b.6 for the SuperLearner cells). D5 repeats D4 with the ATT and ATC
label count changed; D4's results are not read.

You run exactly this brief. You never change code, thresholds, seeds, cells, tests, artifacts, the
replicate counts or any file the run reads. You never pass `--reps`, `--smoke`, `--cells`,
`--unit` or `--seed-name`. You never delete or edit a unit file, and you never rerun anything to
change a result. You do not open, print or summarize the contents of a unit file or of
`routing.json`, and you do not run `d5_select.py`: nobody reads D5 results before the row thread
runs the selection on the complete phases. You may commit the files the run writes (unit files,
`routing.json`, provenance JSON, your log) and push them. If a step fails in a way this brief does
not cover, push what you have (section 6) and report the failure (section 8).

**Keepalive (mandatory).** The cloud machine restarts when a session sits idle, and the restart
kills background jobs. Keep your session active for the whole run with foreground
sleep-and-check polling every few minutes (section 5), and never end your turn while the run is
going. After any restart, resume from the checkpoints (section 7). Push checkpoints and partial
results to the plans branch about every 30 minutes, and once at the end (section 6). Each check
prints one short status line, not a log tail.

Scratch: `/tmp/x151-d5` (worktrees, venv, unit files, log); deleted at the end (section 8).

## 0. Values (set `PH`, `I` and `K` from the thread's launch message)

The two pins. `d5_select.py` reads these lines, so they stay in this exact form:

```text
RUN=9daf50e2236e299102083cba9758112bd57aad85
RUN_B=unset (the row thread sets it to the commit that adds calibration.json)
```

```bash
PH=<A, SL or B>; I=<shard number>; K=<2 for A, 3 for SL, 3 for B>
CLEVERLY=a8e33bfe54560aaab0459c1cd89ac5bfeda4e109   # cleverly-tmle commit, no library change
PLANS=/home/user/cleverly-beta-plans   # plans clone (else: git clone https://github.com/esbraun/cleverly-beta-plans.git $PLANS)
CTMLE=/home/user/cleverly-tmle         # cleverly-tmle clone (else: git clone https://github.com/esbraun/cleverly-tmle.git $CTMLE)
BR=claude/project-thread-rnoq4v        # the plans branch; results and checkpoints are pushed here
S=/tmp/x151-d5                         # scratch root
LIB=$S/wt                              # cleverly-tmle worktree at $CLEVERLY
V=$S/venv; PY=$V/bin/python            # the venv
WT=$S/plans                            # plans worktree at the phase's pin (the run reads it; never write into it)
P=$S/push                              # plans worktree for pushing, on origin's $BR
O=$S/out                               # unit files (the checkpoints) and routing.json
LOG=$S/d5-$PH-shard$I.log              # run log
D=rows/X151/fixes/F5/d5
R=$(git -C $PLANS remote | head -n 1)  # the plans remote name
case $PH in A|SL) N=RUN;; B) N=RUN_B;; esac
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
[ -x $PY ] || (uv venv --python 3.13 $V && uv pip install -p $V -e "$LIB[pandas]" "scikit-learn<1.10")
$PY -c "import sklearn; v=tuple(map(int, sklearn.__version__.split('.')[:2])); assert v < (1, 10), v"   # must pass
$PY -c "import cleverly, sklearn, scipy, pandas; print(cleverly.__file__)"   # must print $LIB/src/cleverly/__init__.py
git -C $PLANS fetch -q $R $BR
[ -d $WT ] || git -C $PLANS worktree add --detach $WT $PIN
git -C $WT rev-parse HEAD                                          # must print $PIN
git -C $WT status --porcelain                                      # must print nothing
cd $WT/$D && $PY d5.py key                                         # the checkpoint key: <PIN[:10]>_<CLEVERLY[:10]>
```

scikit-learn 1.10 deprecates `C` in `LogisticRegression`, and the `C=1` cells then error on every
replicate (D4 phase A, 2026-12-09). cleverly main bounds `scikit-learn<1.10` (tmle #1120); the pin
`a8e33bfe` predates that bound, so the venv applies it here, for every phase including SL and B.
If the assert fails, remove the venv (`rm -rf $V`) and remake it.

Write down `nproc --all` (it goes in your report). Do not switch the branch of `$CTMLE` and do
not commit in it.

## 2. Restore checkpoints (also after every restart)

```bash
KEY=$(cd $WT/$D && $PY d5.py key); mkdir -p $O/$KEY
[ -d $P ] || git -C $PLANS worktree add --detach $P $R/$BR
cd $P && git fetch -q $R $BR && git checkout -q --detach FETCH_HEAD
[ -d $P/$D/result/units/$KEY ] && (cd $P/$D/result/units/$KEY && find . \( -name '*.csv.gz' -o -name routing.json \) -exec cp -n --parents {} $O/$KEY/ \;)
cd $WT/$D && $PY d5.py status --out $O --phase $PH --shard $I/$K
```

`cp -n` never overwrites a file already in `$O`. A unit in flight is written under a temporary
name and renamed when complete, so only complete units carry `.csv.gz`. The status line gives the
units and replicates done out of this shard's total (A: 240 units, 60,000 replicates; SL shards 1
and 2: 21, 210, shard 3: 20, 200; B: 20, 200). Other shards' units in the same key are present
too; the status counts only yours.

## 2a. Routing (phase A only, before the launch; also after every restart)

Phase A refuses to start until `routing.json` exists under the key: the routed readings are
computed from draws of the data, before any fit. Every phase A shard computes it; it is the same
on every shard (fixed seeds, no fit). Skip this section for SL and B.

```bash
cd $WT/$D && ([ -f $O/$KEY/routing.json ] || $PY d5.py routing --out $O --jobs $(nproc --all) >> $LOG 2>&1); tail -n 1 $LOG | cut -c1-200
```

The last line must read `routing: 173 cross-fitted readings, <n> routed, ... wrote .../routing.json`
(about 100 s on 4 cores). Report the line as it stands, not the file's contents. If it does not
appear, push (section 6) and report the failure (section 8).

## 3. Launch

```bash
cd $WT/$D && nohup $PY d5.py run --out $O --phase $PH --shard $I/$K --jobs $(nproc --all) >> $LOG 2>&1 &
sleep 20; tail -n 2 $LOG | cut -c1-400
```

The first log line of the run prints the provenance. It must show `'plans_commit': '$PIN'`,
`'plans_dirty': False`, `'cleverly_commit': 'a8e33bfe54…'`, `'cleverly_dirty': False` and
`'seed_name': 'x151-f5-d5'`. The run guard refuses to start otherwise, and phase A also refuses
without `routing.json` (section 2a). If it refuses, stop and report. Each finished unit logs one
line (`<n>/<total> <cell> <a>-<b> cpu/rep <s> errors <k>`), and units already on disk are skipped.

## 4. Check at the first checkpoint

About 30 minutes after launch, compare the logged `cpu/rep` with the smoke's rates: cross-fitted
`C=1` cells 0.14-0.29 s, in-sample `C=1` cells (`IS_…`, `W…`) 0.13-0.17 s, SuperLearner cells
(`SL…`, all of phases SL and B) about 158 s. If they run more than 50% above these, note your
measured rate and `nproc --all` for the final report, and keep running.

## 5. Poll (foreground, the whole run)

Repeat until the log's last line reads `phase <PH> shard <I>/<K> finished`:

```bash
sleep 270; cd $WT/$D; pgrep -f "d5.py run --out $O --phase $PH" >/dev/null && A=alive || A=DEAD; \
echo "$(date +%H:%M) $A $($PY d5.py status --out $O --phase $PH --shard $I/$K) | $(tail -n 1 $LOG | cut -c1-120)"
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
KEY=$(cd $WT/$D && $PY d5.py key)
mkdir -p $P/$D/result/units/$KEY && (cd $O/$KEY && find . \( -name '*.csv.gz' -o -name 'provenance-*.json' \) -exec cp -n --parents {} $P/$D/result/units/$KEY/ \;) \
  && cp $LOG $P/$D/result/
[ "$PH$I" = A1 ] && [ -f $O/$KEY/routing.json ] && cp -n $O/$KEY/routing.json $P/$D/result/units/$KEY/
cd $P && git add -f $D/result && git commit -q -m "X151-F5 D5 phase $PH shard $I/$K: $(cd $WT/$D && $PY d5.py status --out $O --phase $PH --shard $I/$K)" ; \
for t in 1 2 3 4 5 6; do git push -q $R HEAD:$BR && break; sleep $((t * 10)); git fetch -q $R $BR && git rebase -q FETCH_HEAD; done; git log --oneline -1
```

Run this once right after the launch of section 3 (phase A shard 1 then pushes `routing.json`
before any unit), after the 6th poll of section 5, then after every 6th poll (about every 30
minutes), after a relaunch, and once after the run finishes. Only phase A shard 1 pushes
`routing.json`, so no two shards add the same file. `-f` adds the `.gz` files that the repo's
ignore rules would skip. Every shard and the row thread push to the same branch, so a push can be
rejected. The loop then fetches, rebases your commit on top and retries, and network errors are
retried the same way. Shards write disjoint files, so the rebase never conflicts. If it does,
run `git rebase --abort`, push nothing more, and report. When no unit finished since the last
push, `git commit` prints "nothing to commit": that is harmless. Never write into `$WT`, whose
state the run guard reads.

## 7. After a restart

The restart kills the run and may clear `/tmp`. Run sections 0, 1, 2, 2a (phase A) and 3 again in
that order. Section 2 copies every pushed unit file, and `routing.json` once shard 1 has pushed it,
back into `$O`, and `d5.py run` skips every unit whose file exists, so only unpushed and in-flight
units are fitted again, with the same seeds and the same results. Then return to section 5.

## 8. Finish, or a failure

When the log reads `phase <PH> shard <I>/<K> finished`:

```bash
cd $WT/$D && $PY d5.py status --out $O --phase $PH --shard $I/$K   # A: units 240/240, replicates 60000/60000; SL: 21/21, 210/210 (shard 3: 20/20, 200/200); B: 20/20, 200/200
grep -o "errors [0-9]*" $LOG | awk '{s+=$2} END {print "errored replicates:", s+0}'
```

Push (section 6). Then send one message, once, to the row thread `cmsg_01SGEzGjUnRawkmyRzYxJfL9KVJxEJRMa3Uicmqt1v8LnR`
(with `message_thread`): phase and shard, the final commit hash on `$BR`, the status line, the
errored-replicate count, for phase A the routing line of section 2a, the wall time,
`nproc --all`, and any rate note from section 4. On a failure, send that one message instead,
with what failed, the last 20 log lines and the last pushed commit. Do not send progress
messages. Open no PR.

Then delete the scratch:

```bash
cd /; git -C $PLANS worktree remove --force $P; git -C $PLANS worktree remove --force $WT
git -C $CTMLE worktree remove --force $LIB; rm -rf $S
```

## For the row thread (not the runner)

- **Settled before launch.** `RUN=` above is set (9daf50e2, after the design review at f9705ed2 and its fixes). The pre-run design review reads the declaration
  (in particular "What changed from D4", item 3, the clustered ATT label, and the precheck), makes
  any amendment under `d5/` and commits it; the row thread then sets `RUN=` to that commit's full
  hash in a following commit that changes only this file. Any later change under `d5/` needs a new
  `RUN` pin before any shard starts. Never commit `d5/__pycache__`.
- Results land in `rows/X151/fixes/F5/d5/result/units/<key>/` on `$BR`, with one log per shard in
  `result/` and `routing.json` beside the phase A units. A phase is complete when every shard has
  reported finished.
- Phases A and SL run at `RUN` and can be launched together (five threads).
- Phase B: after `python d5_select.py select` gives a regular selection, run `python d5_select.py
  calibration`, commit `calibration.json` (its only change under `d5/`), set `RUN_B=` above to
  that commit's full hash in a following commit, and launch the three B shards.
- The selection and its follow-ups are in [declaration.md](declaration.md), "After the run".
