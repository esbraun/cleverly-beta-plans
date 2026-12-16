# Runner brief: X151-F5 registered study `sparse-arm-support`, `<BLOCK>` shard `<I>` of `<K>`

PRIORITY: fix study.

**Placement.** Seven cloud runner threads (Sonnet, medium effort), one per shard, started together.
Each thread runs only its shard.

| block | shards `K` | each shard | wall on 4 cores | start when |
| --- | --- | --- | --- | --- |
| `core` | 4 | 218 units, 42,600 replicates, about 2.0 core-hours | about 25-35 min, plus about 20 min setup and pushes | only once `RUN` below is a hash |
| `sl` | 3 | 66-67 units, 660-670 SuperLearner fits, about 21 core-hours | about 5.5-6 h, plus pushes | only once `RUN` below is a hash |

The whole study is 172,400 replicates (re-pin at `F_att` = 24, scope E1, review 2): about 8.0 core-hours for the core block (0.17 CPU-seconds
a cross-fitted fit, 0.14 in-sample, 0.45 at n = 8000) and about 63 for the 2,000 SuperLearner fits
(114 CPU-seconds each), measured in the 2026-12-10 smoke on a 4-core container, one thread a
process. The declaration is the module docstring of `tests/studies/sparse_arm_support.py` at `RUN`,
with `sparse_arm_support_laws.py` and `sparse_arm_support_inputs.json`. The plan is
[plan.md](../plan.md), section 7 (rev 5/5.1 and the rev 5.2 additions), with sections 6b.3 and
6b.5.

**What you may do.** Run exactly this brief. You may commit the files the run writes (unit files
and your log) and push them.

**What you never do:**

- change code, thresholds, seeds, cells, tests, artifacts, replicate counts, or any file the run
  reads;
- pass `--reps`, `--smoke`, `--cells`, `--head` or `--allow-partial`;
- delete or edit a unit file, or rerun anything to change a result;
- open, print or summarize a unit file's contents;
- run `summarize`. Nobody reads results before the row thread runs it on the complete key.

If a step fails in a way this brief does not cover, push what you have (section 6) and report the
failure (section 8).

**Keepalive (mandatory).** The cloud machine restarts when a session sits idle, and a restart kills
background jobs.

- Keep the session active for the whole run with foreground sleep-and-check polling (section 5).
  Never end your turn while the run is going.
- After a restart, resume from the checkpoints (section 7).
- Push checkpoints about every 30 minutes and once at the end (section 6).
- Each check prints one short status line, not a log tail.

**Scratch.** `/tmp/x151-sas` holds the worktrees, the venv, the unit files and the log. Never put
scratch under `/mnt/project-files`. The scratch is deleted at the end (section 8).

## 0. Values (set `BLOCK`, `I` and `K` from the thread's launch message)

`RUN` is the cleverly-tmle commit that holds the study. The commands read the pin line below from
the pushed branch, so it stays in this exact form. It is set after the design review confirmed
the declaration (see "For the row thread").

```text
RUN=c3eaa04e3ad9671adc14b79b5d5ef6f8949ef955
```

Put this block at the top of every command you run:

```bash
BLOCK=<core or sl>; I=<shard number>; K=<4 for core, 3 for sl>
PLANS=/home/user/cleverly-beta-plans   # plans clone (else: git clone https://github.com/esbraun/cleverly-beta-plans.git $PLANS)
CTMLE=/home/user/cleverly-tmle         # cleverly-tmle clone (else: git clone https://github.com/esbraun/cleverly-tmle.git $CTMLE)
BR=claude/x151-sas-run                 # plans branch; results and checkpoints are pushed here
S=/tmp/x151-sas                        # scratch root
LIB=$S/wt                              # cleverly-tmle worktree at $RUN (never write into it)
V=$S/venv; PY=$V/bin/python
P=$S/push                              # plans worktree for pushing, on origin's $BR
O=$S/out                               # unit files (the checkpoints), under $O/<RUN[:12]>/<cell>/
LOG=$S/sas-$BLOCK-shard$I.log
D=rows/X151/fixes/F5/registered
R=$(git -C $PLANS remote | head -n 1)
RUN=$(git -C $PLANS show $R/$BR:$D/runner-brief.md | grep -oP "^RUN=\K[0-9a-f]{40}")
SAS="$PY -m tests.studies.sparse_arm_support"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
```

Shell variables do not persist between commands. Before your first command, run
`git -C $PLANS fetch -q $R $BR` once. If `echo $RUN` prints nothing, the pin is not set: stop and
report.

## 1. Set up (also after every restart)

```bash
mkdir -p $S && nproc --all && echo "OMP_NUM_THREADS=$OMP_NUM_THREADS RUN=$RUN"
git -C $PLANS worktree prune; git -C $CTMLE worktree prune
git -C $CTMLE fetch --all -q && git -C $CTMLE cat-file -e $RUN^{commit}
[ -d $LIB ] || git -C $CTMLE worktree add --detach $LIB $RUN
git -C $LIB rev-parse HEAD                                          # must print $RUN
git -C $LIB status --porcelain --untracked-files=no                 # must print nothing
[ -x $PY ] || (uv venv --python 3.13 $V && uv pip install -p $V -e "$LIB[all]" "scikit-learn<1.10")
$PY -c "import sklearn; v=tuple(map(int, sklearn.__version__.split('.')[:2])); assert v < (1, 10), v"   # must pass
cd $LIB && $PY -c "import cleverly, sklearn, scipy, pandas; print(cleverly.__file__)"   # must print $LIB/src/cleverly/__init__.py
cd $LIB && $SAS plan | tail -n 9                                    # core 8.0 and sl 63.3 core-hours
```

- **The scikit-learn pin.** scikit-learn 1.10 deprecates `C` in `LogisticRegression`, and the
  `C=1` fits then error on every replicate (D4, 2026-12-09). The venv bounds it below 1.10. If the
  assert fails, run `rm -rf $V` and set up again.
- `[all]` brings pandas, which the laws need. If the install fails, stop and report; do not drop
  the extra.
- Write down `nproc --all`; it goes in your report.
- Do not switch `$CTMLE`'s branch, and do not commit in it.

## 2. Restore checkpoints (also after every restart)

```bash
KEY=${RUN:0:12}; mkdir -p $O/$KEY
[ -d $P ] || git -C $PLANS worktree add --detach $P $R/$BR
cd $P && git fetch -q $R $BR && git checkout -q --detach FETCH_HEAD
[ -d $P/$D/result/units/$KEY ] && (cd $P/$D/result/units/$KEY && find . -name '*.npz' -exec cp -n --parents {} $O/$KEY/ \;)
cd $LIB && $SAS status --output $O --block $BLOCK --shard $I/$K
```

- `cp -n` never overwrites a file already in `$O`; its "non-portable" warning is harmless.
- A unit is written under a temporary name and renamed when complete, so only complete units
  carry `.npz`.
- The status line reads `<BLOCK> shard <I>/<K> at <KEY>: units <done>/<n>, replicates <done>/<m>`.
  `<KEY>` must be `$RUN`'s first 12 characters. It counts only this shard.

## 3. Launch

```bash
cd $LIB && nohup $SAS run --output $O --block $BLOCK --shard $I/$K --jobs $(nproc --all) >> $LOG 2>&1 &
sleep 30; tail -n 2 $LOG | cut -c1-600
```

The first log line prints the provenance. It must show:

- `'head': '$RUN'` (the full hash)
- `'dirty': False`
- `'cleverly_path': '$LIB/src/cleverly/__init__.py'`
- `'sklearn': '1.9…'` or lower (never `1.10` or later)
- `'seed_prefix': 'sparse-arm-support'`
- `'pins': {'ARM_LEVERAGE_ALLOWANCE': 0.0, 'ARM_SUPPORT_FLOOR': 20.0, 'ARM_SUPPORT_FLOOR_IN_SAMPLE': 160.0, 'ATT_ARM_FLOOR': 24.0, 'CLUSTER_ARM_ALLOWANCE': 2.4207294103470627, 'CLUSTER_ARM_TRANSFER': False, 'CLUSTER_ARM_LABEL': False}`

The run guard refuses to start on a dirty tree, without a commit, or when the library's constants
are not the pins. If it refuses, stop and report.

Each finished unit logs one line: `<time> <n>/<total> <cell> <a>-<b> cpu/rep <s>s errors <k>`.
Units already on disk are skipped. The most expensive units run first.

## 4. Check at the first checkpoint

About 30 minutes after launch (`sl`: after the first unit lines), compare the logged `cpu/rep` with
the study's cost table (`COST` in the module, probe and replays included), which is what `plan`
budgets from:

- core: about 0.17 s for a cross-fitted cell, 0.14 s for an in-sample (`IS_*`) cell and 0.45 s for
  a `scale_*` cell;
- sl: about 114 s a fit.

Also compare progress with the shard's budget. Run `cd $LIB && $SAS plan --shards 4` once; it
prints each shard's units and core-hours (about 1.6 core-h a core shard, about 21 an `sl` shard).
Wall time is that budget divided by the cores in use (`nproc --all`, the `--jobs` value), so on 4
cores a core shard takes about 25 minutes and an `sl` shard about 5.3 hours. On fewer than 4 cores
the run is slower in proportion; note it and keep running.

If `cpu/rep` runs more than 50% above these, note your rate and `nproc --all` for the final
report, and keep running.

## 5. Poll (foreground, the whole run)

Repeat until the log's last line reads `<BLOCK> shard <I>/<K> finished`:

```bash
sleep 270; cd $LIB; pgrep -f "sparse_arm_support run --output $O --block $BLOCK --shard $I/" >/dev/null && A=alive || A=DEAD; \
echo "$(date +%H:%M) $A $($SAS status --output $O --block $BLOCK --shard $I/$K) | $(tail -n 1 $LOG | cut -c1-120)"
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
KEY=${RUN:0:12}
mkdir -p $P/$D/result/units/$KEY && (cd $O/$KEY && find . -name '*.npz' -exec cp -n --parents {} $P/$D/result/units/$KEY/ \;) \
  && cp $LOG $P/$D/result/
cd $P && git add -f $D/result && git commit -q -m "X151-F5 sparse-arm-support $BLOCK shard $I/$K: $(cd $LIB && $SAS status --output $O --block $BLOCK --shard $I/$K)" ; \
for t in 1 2 3 4 5 6; do git push -q $R HEAD:$BR && break; sleep $((t * 10)); git fetch -q $R $BR && git rebase -q FETCH_HEAD; done; git log --oneline -1
```

When to push:

- once right after the launch;
- after the 6th poll, then after every 6th poll (about every 30 minutes);
- after a relaunch;
- once after the run finishes.

How the push behaves:

- `-f` adds the `.npz` files that the ignore rules would skip.
- Every shard and the row thread push to the same branch, so a push can be rejected. The loop
  then rebases your commit and retries. Network errors are retried the same way.
- Shards write disjoint files (each unit belongs to one shard; each shard has its own log). If a
  rebase conflicts anyway, run `git rebase --abort`, push nothing more, and report.
- "nothing to commit" is harmless.
- Never write into `$LIB`, whose state the run guard reads.

## 7. After a restart

The restart kills the run and may clear `/tmp`.

1. Run sections 0, 1, 2 and 3 again, in that order. Section 2 copies every pushed unit back into
   `$O`, and the run skips every unit whose file exists. Only unpushed and in-flight units are
   fitted again, with the same seeds and the same results. A core unit is at most 200 replicates;
   an `sl` unit is 10 fits, about 20 minutes of one core.
2. Return to section 5.

## 8. Finish, or a failure

When the log reads `<BLOCK> shard <I>/<K> finished`:

```bash
cd $LIB && $SAS status --output $O --block $BLOCK --shard $I/$K   # every unit and replicate done
grep -o "errors [0-9]*" $LOG | awk '{s+=$2} END {print "errored replicates:", s+0}'
```

Push (section 6). Then send one message, once, to the row thread
`cmsg_01SGEzGjUnRawkmyRzYxJfL9KVJxEJRMa3Uicmqt1v8LnR` (with `message_thread`). It holds:

- the block and shard;
- the final commit hash on `$BR`;
- the status line;
- the errored-replicate count;
- the wall time and `nproc --all`;
- any rate note from section 4.

On a failure, send that one message instead, with what failed, the last 20 log lines and the last
pushed commit. Send no progress messages, and open no PR.

Then delete the scratch:

```bash
cd /; git -C $PLANS worktree remove --force $P; git -C $CTMLE worktree remove --force $LIB; rm -rf $S
```

## For the row thread (not the runner)

- **Settled before launch.**
  1. The design review reads the declaration (the module docstring at the cleverly-tmle commit
     that holds it), the cell and `R` choices, the predictive family forecast
     (`python -m tests.studies.sparse_arm_support plan`) and the open questions in
     `rows/X151/progress.md`. Any amendment lands in cleverly-tmle, with its design tests.
  2. The row thread then sets `RUN=` above to that cleverly-tmle commit's full hash, in a
     following plans commit that changes only this file.
  3. Any later change to the study module, its laws, its inputs or the library needs a new pin
     before any shard starts. The run key is `RUN[:12]`, so units from two pins never mix, and
     `summarize` refuses more than one HEAD.
- **Results.** They land in `rows/X151/fixes/F5/registered/result/units/<RUN[:12]>/<cell>/` on
  `$BR` (about 150 MB of unit files in all), with one log per shard in `result/`. The run is
  complete when all seven shards report finished.
- **Summary.** At `RUN`, run
  `python -m tests.studies.sparse_arm_support summarize --output rows/X151/fixes/F5/registered/result/units --json rows/X151/fixes/F5/registered/result/summary.json`
  on the complete key, and commit the JSON and the printed report with the units. The summary is
  the input to the shipped method's validation-grid rows; landing it in cleverly-tmle is a
  separate step.
