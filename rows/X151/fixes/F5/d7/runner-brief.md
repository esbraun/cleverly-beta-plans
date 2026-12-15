# Runner brief: X151-F5 D7 (ATT/ATC floor run), shard `<I>` of 2

PRIORITY: fix study.

**Placement.** Two cloud runner threads (Sonnet, medium effort), one per shard. Each thread only
runs its shard.

| shards | plans pin | each shard | wall on 4 cores | start when |
| --- | --- | --- | --- | --- |
| 2 | `RUN` | 62 units, 24,800 replicates, 1.47 CPU-hours budgeted | about 25-30 min, plus about 20 min setup and pushes | only once `RUN` below is a hash |

The whole run is 49,600 fits: 2.9 CPU-hours budgeted at 0.22 s a cross-fitted fit and 0.14 s an
in-sample one ([smoke.md](smoke.md)). The declaration is [declaration.md](declaration.md).

**What you may do.** Run exactly this brief. You may commit the files the run writes (unit files,
provenance JSON and your log) and push them.

**What you never do:**

- change code, thresholds, seeds, cells, tests, artifacts, replicate counts, or any file the run
  reads;
- pass `--reps`, `--smoke`, `--cells`, `--unit` or `--seed-name`;
- delete or edit a unit file, or rerun anything to change a result;
- open, print or summarize a unit file's contents;
- run `d7_select.py`. Nobody reads D7 results before the row thread runs the selection on the
  complete key.

If a step fails in a way this brief does not cover, push what you have (section 6) and report the
failure (section 8).

**Keepalive (mandatory).** The cloud machine restarts when a session sits idle, and a restart kills
background jobs.

- Keep the session active for the whole run with foreground sleep-and-check polling (section 5).
  Never end your turn while the run is going.
- After a restart, resume from the checkpoints (section 7).
- Push checkpoints about every 30 minutes and once at the end (section 6).
- Each check prints one short status line, not a log tail.

**Scratch.** `/tmp/x151-d7` holds the worktrees, the venv, the unit files and the log. It is deleted
at the end (section 8).

## 0. Values (set `I` from the thread's launch message)

`d7_select.py` reads the pin line below, so it stays in this exact form. It is unset until the
design review (see "For the row thread").

```text
RUN=3b952a27cfc02810f432c8163da6b4a3e7ccb47d
```

Put this block at the top of every command you run:

```bash
I=<shard number, 1-2>; K=2
CLEVERLY=17bbd63c2be637550b2496021972c181e866dbc5   # cleverly-tmle commit (A2, b = 0, F = 20, ATT_ARM_FLOOR provisional at 40)
PLANS=/home/user/cleverly-beta-plans   # plans clone (else: git clone https://github.com/esbraun/cleverly-beta-plans.git $PLANS)
CTMLE=/home/user/cleverly-tmle         # cleverly-tmle clone (else: git clone https://github.com/esbraun/cleverly-tmle.git $CTMLE)
BR=claude/project-thread-rnoq4v        # plans branch; results and checkpoints are pushed here
S=/tmp/x151-d7                         # scratch root
LIB=$S/wt                              # cleverly-tmle worktree at $CLEVERLY
V=$S/venv; PY=$V/bin/python
WT=$S/plans                            # plans worktree at RUN (the run reads it; never write into it)
P=$S/push                              # plans worktree for pushing, on origin's $BR
O=$S/out                               # unit files (the checkpoints)
LOG=$S/d7-shard$I.log
D=rows/X151/fixes/F5/d7
R=$(git -C $PLANS remote | head -n 1)
PIN=$(git -C $PLANS show $R/$BR:$D/runner-brief.md | grep -oP "^RUN=\K[0-9a-f]{40}")
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
```

Shell variables do not persist between commands. Before your first command, run
`git -C $PLANS fetch -q $R $BR` once. If `echo $PIN` prints nothing, the pin is not set: stop and
report.

## 1. Set up (also after every restart)

```bash
mkdir -p $S && nproc --all && echo "OMP_NUM_THREADS=$OMP_NUM_THREADS PIN=$PIN"
git -C $PLANS worktree prune; git -C $CTMLE worktree prune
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
cd $WT/$D && $PY d7.py key                                         # <PIN[:10]>_17bbd63c2b
```

- **The scikit-learn pin.** scikit-learn 1.10 deprecates `C` in `LogisticRegression`, and the
  `C=1` fits then error on every replicate (D4, 2026-12-09). The venv bounds it below 1.10. If the
  assert fails, run `rm -rf $V` and set up again.
- Write down `nproc --all`; it goes in your report.
- Do not switch `$CTMLE`'s branch, and do not commit in it.

## 2. Restore checkpoints (also after every restart)

```bash
KEY=$(cd $WT/$D && $PY d7.py key); mkdir -p $O/$KEY
[ -d $P ] || git -C $PLANS worktree add --detach $P $R/$BR
cd $P && git fetch -q $R $BR && git checkout -q --detach FETCH_HEAD
[ -d $P/$D/result/units/$KEY ] && (cd $P/$D/result/units/$KEY && find . -name '*.csv.gz' -exec cp -n --parents {} $O/$KEY/ \;)
cd $WT/$D && $PY d7.py status --out $O --shard $I/$K
```

- `cp -n` never overwrites a file already in `$O`.
- A unit is written under a temporary name and renamed when complete, so only complete units
  carry `.csv.gz`.
- The status line counts only this shard: 62 units and 24,800 replicates in all.

## 3. Launch

```bash
cd $WT/$D && nohup $PY d7.py run --out $O --shard $I/$K --jobs $(nproc --all) >> $LOG 2>&1 &
sleep 20; tail -n 2 $LOG | cut -c1-400
```

The first log line prints the provenance. It must show:

- `'plans_commit': '$PIN'`
- `'plans_dirty': False`
- `'cleverly_commit': '17bbd63c2b…'`
- `'cleverly_dirty': False`
- `'seed_name': 'x151-f5-d7'`

The run guard refuses to start otherwise, and it also refuses if the library's constants are not
the pinned rule (`d7._defaults_check`). If it refuses, stop and report.

Each finished unit logs one line: `<n>/<total> <cell> <a>-<b> cpu/rep <s> errors <k> violations <v>`.
Units already on disk are skipped.

## 4. Check at the first checkpoint

About 30 minutes after launch, compare the logged `cpu/rep` with the smoke's rates: 0.21-0.26 s for the
cross-fitted `_noid` and `SATT` cells, 0.14-0.16 s for `IS_` cells and `iid_equal100`. If they run more than 50% above these, note your rate
and `nproc --all` for the final report, and keep running.

`violations` above 0 on any line is a defect of the run, not a result. Keep running, and name the
affected lines in the final report. The selection refuses such rows.

## 5. Poll (foreground, the whole run)

Repeat until the log's last line reads `shard <I>/2 finished`:

```bash
sleep 270; cd $WT/$D; pgrep -f "d7.py run --out $O --shard $I/" >/dev/null && A=alive || A=DEAD; \
echo "$(date +%H:%M) $A $($PY d7.py status --out $O --shard $I/$K) | $(tail -n 1 $LOG | cut -c1-120)"
```

If `sleep 270` is refused or cut short, use the first alternative that works:

1. In the same command, replace it with `$PY -c "import time; time.sleep(270)"`.
2. Use `sleep 50`, and print a status line every fifth check.
3. Wait in a bounded loop: `end=$((SECONDS+270)); while [ $SECONDS -lt $end ]; do sleep 10; done`.

The aim is a foreground command at least every five minutes. Your turn never ends while the run is
going.

If the process is DEAD before `finished`, read the last 20 lines of `$LOG` once.

- **After a machine restart:** go to section 7.
- **After a Python exception:** push (section 6) and relaunch once (section 3). If it dies again
  with the same exception, push and report the failure (section 8) without changing anything.

A replicate whose fit raises is recorded in its unit file and counted in `errors`. It is not a
failure of the run.

## 6. Push checkpoints (about every 30 minutes, and at the end)

```bash
KEY=$(cd $WT/$D && $PY d7.py key)
mkdir -p $P/$D/result/units/$KEY && (cd $O/$KEY && find . \( -name '*.csv.gz' -o -name "provenance-${I}of${K}.json" \) -exec cp -n --parents {} $P/$D/result/units/$KEY/ \;) \
  && cp $LOG $P/$D/result/
cd $P && git add -f $D/result && git commit -q -m "X151-F5 D7 shard $I/$K: $(cd $WT/$D && $PY d7.py status --out $O --shard $I/$K)" ; \
for t in 1 2 3 4 5 6; do git push -q $R HEAD:$BR && break; sleep $((t * 10)); git fetch -q $R $BR && git rebase -q FETCH_HEAD; done; git log --oneline -1
```

When to push:

- once right after the launch;
- after the 6th poll, then after every 6th poll (about every 30 minutes);
- after a relaunch;
- once after the run finishes.

How the push behaves:

- `-f` adds the `.gz` files that the ignore rules would skip.
- Every shard and the row thread push to the same branch, so a push can be rejected. The loop
  then rebases your commit and retries. Network errors are retried the same way.
- Shards write disjoint files. If a rebase conflicts anyway, run `git rebase --abort`, push
  nothing more, and report.
- "nothing to commit" is harmless.
- Never write into `$WT`.

## 7. After a restart

The restart kills the run and may clear `/tmp`.

1. Run sections 0, 1, 2 and 3 again, in that order. Section 2 copies every pushed unit back into
   `$O`, and `d7.py run` skips every unit whose file exists. Only unpushed and in-flight units are
   fitted again, with the same seeds and the same results.
2. Return to section 5.

## 8. Finish, or a failure

When the log reads `shard <I>/2 finished`:

```bash
cd $WT/$D && $PY d7.py status --out $O --shard $I/$K   # units 62/62, replicates 24800/24800
grep -o "errors [0-9]*" $LOG | awk '{s+=$2} END {print "errored replicates:", s+0}'
grep -o "violations [0-9]*" $LOG | awk '{s+=$2} END {print "violations:", s+0}'
```

Push (section 6). Then send one message, once, to the row thread
`cmsg_01SGEzGjUnRawkmyRzYxJfL9KVJxEJRMa3Uicmqt1v8LnR` (with `message_thread`). It holds:

- the shard;
- the final commit hash on `$BR`;
- the status line;
- the errored-replicate and violation counts;
- the wall time and `nproc --all`;
- any rate note from section 4.

On a failure, send that one message instead, with what failed, the last 20 log lines and the last
pushed commit. Send no progress messages, and open no PR.

Then delete the scratch:

```bash
cd /; git -C $PLANS worktree remove --force $P; git -C $PLANS worktree remove --force $WT
git -C $CTMLE worktree remove --force $LIB; rm -rf $S
```

## For the row thread (not the runner)

- **Settled before launch.**
  1. The design review reads the declaration, in particular "Questions for the design review" and
     the forecast ([precheck-output.txt](precheck-output.txt)). It makes any amendment under `d7/` and commits
     it. Eric chose the pooled bar 0.945 (2026-12-10, 17:53Z): `d7_select.POOL_NULL` = 0.945, and
     `--pool-null` refuses another value outside `--smoke`.
  2. The row thread then sets `RUN=` above to that commit's full hash, in a following commit that
     changes only this file.
  3. Any later change under `d7/` needs a new pin before any shard starts.
  4. Never commit `d7/__pycache__`.
- **Results.** They land in `rows/X151/fixes/F5/d7/result/units/<key>/` on `$BR`, with one log per
  shard in `result/`. The run is complete when both shards report finished.
- **Selection.** Run `python d7_select.py select` on the complete key. "After the run" in the
  declaration says what follows each outcome.
