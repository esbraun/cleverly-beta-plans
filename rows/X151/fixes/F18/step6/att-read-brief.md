# Runner brief for X151-F18 step 6, the ATT input read (run-only, Sonnet medium)

Design review 1 (B-1) found that the ATT gates' low forecasts (rule 1′ 0.462, rule 3′ (a) on the
ATT 0.731) come from one 600-draw held block, not from a measured shortfall. The step 6
declaration (`declaration.md` section 5.1, committed at plans `f05e364c` before any draw) files a
fresh read of those inputs and the rule that decides what follows. This brief runs it. The read
selects nothing and registers nothing; it refiles two forecast inputs.

- **Placement:** Claude Cloud, two runners (shard 0 and shard 1), each with 4 cores, 16 GB and at
  least 4 GB of free disk. The coordinator starts both with this brief and tells each its shard.
- **Library:** cleverly-tmle `LIB` = `0a17f259e0d2a0a20c4463d41791393c83eb3261` (branch
  `claude/x151-f5-v0212`): the step 6 study with the pilot fill and the review 1 remediation.
  Every draw goes through the study's own `run_unit` and `one_rep`.
- **Script:** `probes/att_read.py` beside this brief, at plans commit `PREV` =
  `a0dc89cb7e19eb9f82f08fa7e7c88d20d2f91ea3` (branch `claude/x151-f18-step6`). Only its `run`
  and `status` commands are run here.
- **Seeds:** `SeedSequence([18, 8, root, rep])`, fixed in the script. Pass no seed flags.
- **Work:** replicates 0 to 2,399 of 11 cells (the eight E1 cells of `ATT_POOL` and the three
  rule 3′ cells), 26,400 draws in 264 units of 100. Each shard runs 132 units (13,200 draws): every
  other unit of each cell.
- **Environment:** a virtual environment built from the library's `uv.lock` at `LIB`. It must
  report scikit-learn 1.9.1.
- **Output:** `att-read/shard-<i>/<cell>/<a>-<b>.npz`, one file per unit, about 0.1 MB each,
  about 13 MB a shard. A unit is written atomically when its 100 draws are in, and skipped on
  resume.
- **Model:** Sonnet 5.5, medium effort.
- **Report:** to the X151 row thread `cmsg_013CscbJrJhves7imeu355zqK4qysP7NHDfcEpbg2dn886`, once,
  at the finish or on a failure.

## Cost and wall time

The step 6 smoke (24 draws of each cell, library `LIB`, a 4-core development container,
`OMP_NUM_THREADS=1`) measured 0.17 to 0.41 CPU seconds a draw, 0.31 on average.

| | per shard | both shards |
| --- | --- | --- |
| draws | 13,200 | 26,400 |
| measured basis | about 1.1 core-h | about 2.3 core-h |
| planning (× 1.5) | about 1.7 core-h | about 3.4 core-h |
| cap in the script (`CAP_H`) | 2.5 core-h | 5.0 core-h |
| stop limit (the poll) | 3.5 core-h | 7.0 core-h |

**Wall time:** about 20 to 30 minutes of compute a shard on 4 cores, plus about 20 minutes of
set-up (most of it the environment), so under an hour end to end.

## Rules

- **Run only.**
  - Do not change the script, the library, the seeds, the draw counts or the cap. Do not edit
    tests.
  - Do not rerun a draw to change a result. Never delete an output file.
  - Do not run `read`, `smoke` or anything that reads the draws. The row thread reads them.
  - You may commit and push the files this run writes, to the plans branch named here, and
    nothing else.
- **Keep the session active for the whole run.**
  - Poll in the foreground with a sleep-and-check call every 5 minutes ([Poll](#poll)).
  - Never end the turn mid-run. A cloud machine restarts when its session sits idle, and the
    restart kills every process.
  - Every poll call sleeps 5 minutes, so call Bash with `timeout: 600000`.
- **Expect stops.** A background task ends at its 2-hour limit, and the machine can restart.
  After either, relaunch ([Relaunch](#relaunch)). The script skips every unit already written.
- **Push the output** to the plans branch `claude/x151-f18-att-read-<shard>` at every poll and at
  the finish, with the push script (set-up step 5). The repository ignores `*.npz`, so the script
  adds the output with `git add -f`. Never force-push.
- **Use the env file.** Shell variables do not carry from one Bash call to the next, so every
  block below starts with `. $ENVF`.
- **Stop only your own processes,** by PID. Never use `pkill -f`.
- **Caps.** The script stops submitting units once the shard's recorded CPU reaches 2.5 core-h,
  and writes `att-read/shard-<i>/cap-stop-shard-<i>.json`. A cap stop is a normal outcome: report
  it, and do not relaunch to finish it. If the poll's shard total passes 3.5 core-h, stop the
  driver by its PID, push, and report.

## Set-up (on the first start, and again after every restart)

1. Write the env file. Set `SHARD` to 0 or 1, as the coordinator's message says.

```bash
SHARD=0   # or 1
S=/tmp/claude-0; mkdir -p $S; ENVF=$S/x151-att.env
cat > $ENVF <<EOF
S=$S; ENVF=$ENVF; SHARD=$SHARD; export S
LIB=0a17f259e0d2a0a20c4463d41791393c83eb3261
PREV=a0dc89cb7e19eb9f82f08fa7e7c88d20d2f91ea3
CTMLE=/home/user/cleverly-tmle; PLANS=/home/user/cleverly-beta-plans
PBR=claude/x151-f18-att-read-$SHARD; BASEREF=main; SRC=claude/x151-f18-step6
P=rows/X151/fixes/F18/step6
Q=rows/X151/fixes/F18/step6/att-read/shard-$SHARD
LQ=rows/X151/fixes/F18/step6/att-read/shard-$SHARD/run.log
R=$S/x151-att-tmle; export R; STAGE=$S/x151-att-stage; IDX=$S/x151-att.index
OUT=$S/x151-att-stage/rows/X151/fixes/F18/step6/att-read/shard-$SHARD
SCRIPT=$S/x151-att-script/att_read.py
VENV=$S/x151-att-venv; PY=$S/x151-att-venv/bin/python
LOG=$S/x151-att.log; PIDF=$S/x151-att.pid; DONE=$S/x151-att.rc
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=$S/x151-att-tmle/src:$S/x151-att-tmle
EOF
```

2. Check the machine:

```bash
. $ENVF
[ "$(nproc --all)" -ge 4 ] && [ "$(free -g | awk '/Mem:/{print $2}')" -ge 15 ] || { echo "machine too small: stop and report"; exit 1; }
[ "$(df -BG --output=avail /tmp | tail -1 | tr -dc 0-9)" -ge 4 ] || { echo "under 4 GB free disk: stop and report"; exit 1; }
command -v uv >/dev/null || { echo "uv missing: stop and report"; exit 1; }
git config --global user.email >/dev/null || git config --global user.email noreply@anthropic.com
git config --global user.name >/dev/null || git config --global user.name Claude
```

3. Make the tmle worktree at `LIB`, and the environment from its `uv.lock`:

```bash
. $ENVF
git -C $CTMLE fetch -q origin claude/x151-f5-v0212 && git -C $CTMLE worktree prune
[ -d $R ] || git -C $CTMLE worktree add -q --detach $R $LIB
[ "$(git -C $R rev-parse HEAD)" = "$LIB" ] && [ -z "$(git -C $R status --porcelain --untracked-files=no)" ] || { echo "tmle worktree not clean at LIB: stop and report"; exit 1; }
[ -x $PY ] || (cd $R && UV_PROJECT_ENVIRONMENT=$VENV uv sync -q --frozen --extra dev)
cd $R && $PY -c "import cleverly, os, sklearn, numpy; assert cleverly.__file__.startswith(os.environ['R'] + '/src'), cleverly.__file__; assert sklearn.__version__ == '1.9.1', sklearn.__version__; print('env ok', sklearn.__version__, numpy.__version__, cleverly.__file__)"
```

It must print `env ok 1.9.1`. Any other scikit-learn version, or a `cleverly` imported from
anywhere but `$R/src`: stop and report.

4. Copy the script at `PREV`, and check it:

```bash
. $ENVF
git -C $PLANS fetch -q origin $SRC 2>/dev/null; git -C $PLANS fetch -q origin main
git -C $PLANS cat-file -e $PREV || { echo "PREV missing: stop and report"; exit 1; }
mkdir -p $(dirname $SCRIPT)
git -C $PLANS show $PREV:$P/probes/att_read.py > $SCRIPT || { echo "copy failed: stop and report"; exit 1; }
grep -q '^CAP_H = 2.5$' $SCRIPT && grep -q '^STREAM = 8$' $SCRIPT && grep -q '^FRESH_R = 2400$' $SCRIPT || { echo "script differs from this brief: stop and report"; exit 1; }
cd $R && $PY -W ignore $SCRIPT status $SHARD 2 $OUT
```

The last line must print `shard <SHARD>/2: units <done>/132, replicates <done>/13200, ...`.

5. Write the push script. It commits `$STAGE/$Q` onto the plans branch `$PBR` through a private
   index, so the plans checkout is untouched. It never adds a `.tmp` file, which is a unit being
   written.

```bash
. $ENVF
cat > $S/x151-att-push.sh <<'EOF'
#!/bin/bash
set -eo pipefail
. "$1"
export GIT_DIR=$PLANS/.git GIT_WORK_TREE=$STAGE GIT_INDEX_FILE=$IDX
mkdir -p "$STAGE/$(dirname "$LQ")"; [ -f "$LOG" ] && cp "$LOG" "$STAGE/$LQ"
if git fetch -q origin "$PBR" 2>/dev/null; then base=$(git rev-parse FETCH_HEAD)
else git fetch -q origin "$BASEREF"; base=$(git rev-parse FETCH_HEAD); fi
git read-tree "$base"
(cd "$STAGE" && find "$Q" -type f \( -name '*.npz' -o -name '*.json' -o -name '*.log' \) -print0 \
  | xargs -0 -r -n 500 git add -f --)
tree=$(git write-tree)
if [ "$tree" = "$(git rev-parse "$base^{tree}")" ]; then echo "nothing new"; exit 0; fi
c=$(git commit-tree "$tree" -p "$base" -m "X151-F18 step 6 ATT input read: shard $SHARD checkpoint")
for t in 1 2 3 4 5; do git push -q origin "$c:refs/heads/$PBR" && { echo "pushed $c"; exit 0; }; sleep $((t * 10)); done
echo "push failed"; exit 1
EOF
chmod +x $S/x151-att-push.sh
```

6. Restore the output already pushed, if the plans branch exists. Units missing locally are taken
   from the branch.

```bash
. $ENVF
mkdir -p $OUT
if git -C $PLANS fetch -q origin $PBR 2>/dev/null; then
  git -C $PLANS ls-tree -r --name-only FETCH_HEAD $Q/ | while read -r f; do
    case $f in
      *.npz|*.json) mkdir -p "$(dirname $STAGE/$f)"; [ -f "$STAGE/$f" ] || git -C $PLANS show "FETCH_HEAD:$f" > "$STAGE/$f";;
    esac
  done
fi
cd $R && $PY -W ignore $SCRIPT status $SHARD 2 $OUT
```

## Launch

```bash
. $ENVF
rm -f $DONE
nohup bash -c "cd $R && $PY -W ignore $SCRIPT run $SHARD 2 4 $OUT >> $LOG 2>&1; echo \$? > $DONE" > /dev/null 2>&1 &
echo $! > $PIDF; sleep 10; tail -3 $LOG
```

The first log line prints the units to run, the core-hours already spent, the cap and the
provenance. It must show `"head": "0a17f259e0d2a0a20c4463d41791393c83eb3261"`, `"dirty": false`,
`"sklearn": "1.9.1"` and `"stream": "[18, 8, root, rep]"`. If it prints `refused`, stop and
report.

## Poll

Run this in the foreground every 5 minutes until `$DONE` exists. It pushes at every call and
prints the shard's core-hours, which must stay at or under 3.5.

```bash
. $ENVF
sleep 300
tail -2 $LOG
cd $R && $PY -W ignore $SCRIPT status $SHARD 2 $OUT
$S/x151-att-push.sh $ENVF || echo "push failed (retry at the next poll)"
ls $OUT/cap-stop-*.json 2>/dev/null && echo "cap stop recorded (normal; report it)"
[ -f $DONE ] && echo "finished rc=$(cat $DONE)"
kill -0 $(cat $PIDF) 2>/dev/null && echo running || echo "not running"
```

If `status` prints more than 3.5 core-h, stop the driver (`kill $(cat $PIDF)`, then any worker it
leaves, by PID from `ps -o pid,ppid,cmd --ppid $(cat $PIDF)`), push, and report. If the poll
prints `not running` and `$DONE` does not exist, the machine or the task stopped: relaunch.

## Relaunch

After a restart, run the set-up steps 1 to 6 again, then the launch block. If only the task
stopped and the machine did not restart, run the launch block alone. The script skips every unit
already written. The core-seconds already spent count against the cap, so a relaunch never buys a
shard more than its cap.

## Finish and report

When `$DONE` holds 0, push the output and check the branch:

```bash
. $ENVF
$S/x151-att-push.sh $ENVF
git -C $PLANS fetch -q origin $PBR && git -C $PLANS log --oneline -1 FETCH_HEAD
git -C $PLANS ls-tree -r --name-only FETCH_HEAD $Q/ | grep -c '\.npz$'
cd $R && $PY -W ignore $SCRIPT status $SHARD 2 $OUT
```

The `.npz` count must be 132 unless a cap stop was recorded.

Send one message to the row thread with:

- the shard, the plans branch `claude/x151-f18-att-read-<shard>` and its last commit, `LIB` and
  `PREV`;
- the `status` line: units and replicates done, and the shard's core-hours;
- the number of units whose log line reports `errors` above 0, and the cells they belong to (from
  `grep -v 'errors 0' $LOG | grep ' done '`);
- any `cap-stop-*.json` file and the number of units it lists;
- `$DONE`'s exit code;
- every relaunch, with its reason;
- the scikit-learn version the environment printed.

On a failure, send the last 40 lines of `$LOG` instead, and stop. Keep the scratch under `$S`
until the row thread confirms receipt.

## The read (row thread)

After both shards are in. From a scratch folder, with the library worktree at `LIB` and its
environment (set-up steps 1 to 4 on the row thread's machine; `SHARD` does not matter there).
Never check out a whole plans branch: take the output by `git archive`.

```bash
. $ENVF
A=$S/x151-att-read; mkdir -p $A
for i in 0 1; do
  git -C $PLANS fetch -q origin claude/x151-f18-att-read-$i
  git -C $PLANS archive FETCH_HEAD rows/X151/fixes/F18/step6/att-read/shard-$i | tar -x -C $A
done
git -C $PLANS show $PREV:$P/probes/review1/devatt.json > $A/devatt.json
cd $R && $PY -W ignore $SCRIPT read $A/att-read.json \
  $A/rows/X151/fixes/F18/step6/att-read/shard-0 $A/rows/X151/fixes/F18/step6/att-read/shard-1 \
  --dev $A/devatt.json
```

`read` refuses missing or duplicate units, units from another stream, from more than one
commit or at other pins, and inputs that are not the held block alone. It prints the decision, then the forecasts on held
and on held + fresh; `att-read.json` also holds the fresh counts, rule 1′'s Holm verdict on held +
fresh band by band, `L0.01_noid`'s `[F_att, 2F_att)` point and 99% interval, rule 3′ (a)'s law
share on every estimand, the family, and the dev + held + fresh sensitivity.

Then, per the decision rule filed in `declaration.md` 5.1:

1. Commit `att-read.json` to this folder on the step 6 plans branch.
2. **Refile** in a worktree of the library branch `claude/x151-f5-v0212` (`$W`, at `LIB` or a
   later commit that leaves the inputs held), whatever the route: the rule refiles both gates
   from held + fresh. Rerun the read with
   `--write-inputs $W/tests/studies/sparse_arm_support_inputs.json`, then in the same commit:
   - in `tests/unit/test_sparse_arm_support.py`, restate `STATED` (every forecast still under
     0.95, with its new value and the decision it rests on), `STATED_FAMILY`, and the held sums
     in `test_att_pool_mirrors_d7s_gated_cells` (now held + fresh);
   - restate the family in the module docstring's **Family** paragraph, and drop its sentence on
     the pending read.
3. **Route.**
   - `decision.route` is "run at E1's R with both forecasts stated": empty `PENDING` and replace
     `test_run_guard_refuses_a_registered_run_while_inputs_are_pending` by a test that
     `PENDING` is empty. State both forecasts, held + fresh and the dev sensitivity, in
     `declaration.md` section 5 and on Eric's go/no-go card (section 7).
   - `decision.route` is "card to Eric": keep `PENDING`, with its reason changed to Eric's card,
     and bring Eric the card with `decision.reasons`, the reading and its 99% interval, both
     forecasts and the dev sensitivity. Nothing else changes until he decides.
4. Run `tests/unit/test_sparse_arm_support.py` and ruff, and push.
