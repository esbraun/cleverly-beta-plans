# Runner brief: X151-F18 D-F18-2 k_min selection (run-only, Sonnet medium)

Eric approved the development compute on 2026-12-19 06:40Z: on the D6 card he chose "P04 with the
default arm, D-F18-2". This is a development run. It is not gated, and it registers nothing. The
plan is `../plan.md`, section 5, step 4 (D-F18-2) and section 4.2 (D7's witness rule).

- **Placement:** Claude Cloud, two runners (shard 0 and shard 1), each with 4 cores and 16 GB.
  The coordinator starts both with this brief; each runs only its own shard.
- **Output:** one file per unit of 50 draws, `out/<block>/<cell>.<a>-<b>.jsonl`, so no two
  workers append to one file; a torn last line from a kill is dropped on resume.
- **Work:** 37 cells (`d1_select.py cells`), 600 draws a cell in each of two blocks: `dev`
  (seeds `[18, 5, ...]`, which select k_min) and `held` (seeds `[18, 6, ...]`, the held-out
  forecast). Each draw fits once and re-runs targeting and the interval for each of its six
  variants (`raw`, `known`, `k1`, `k5`, `k10`, `k20`).
- **Script:** `d1_select.py` at plans commit `D1_REV` (set-up step 1).
- **Library:** cleverly-tmle `RUN` (set-up step 1), on the branch
  `claude/x151-f18-calibrated-g`.
- **Measured cost (12-19, a 4-core machine shared with a test run):** about 0.25 s a draw on the
  clustered three-estimand cells, about 2.3 s on the cells that carry the ATT, and 3.8 to 4.6 s on
  the n = 8,000 scale cells. About 10 to 12 core-h a block, so about 22 core-h in all, about 11 a
  shard: about 3 h of wall time on 4 cores per runner.
- **Model:** Sonnet 5.5, medium effort.
- **Report:** to the X151 row thread `cmsg_013CscbJrJhves7imeu355zqK4qysP7NHDfcEpbg2dn886`, once,
  at the finish or on a failure ([Report](#report)).

## Rules

- **Run only.**
  - Do not change the script, code, seeds, draw counts or tests.
  - Do not rerun a draw to change a result.
  - You may commit and push the files this run writes, to the plans branch named here, and
    nothing else.
- **Keep the session active for the whole run.**
  - Poll in the foreground with a sleep-and-check call every few minutes ([Poll](#poll)).
  - Never end the turn mid-run.
  - A cloud machine restarts when its session sits idle, and the restart kills every process.
- **Expect stops.** A background task ends at its 2-hour limit, and the machine can restart.
  After either, relaunch. The script skips every draw already in its output, so it resumes
  ([Relaunch](#relaunch)).
- **Poll calls run long.** Every poll call sleeps 8 minutes, so call Bash with
  `timeout: 600000`.
- **Push the output at least every 30 minutes** to the plans branch `claude/x151-f18-d1-out-<shard>`
  with `x151-push.sh` (set-up step 4). The poll call does this itself.
- **Use the env file.** Shell variables do not carry from one Bash call to the next, so every
  block below starts with `. $ENVF`.
- **Stop only your own processes.** Stop processes you started, by PID. Never use `pkill -f`.

## Set-up (on the first start, and again after every restart)

1. Write the env file. Set `SHARD` to 0 or 1, as the coordinator's message says.

```bash
SHARD=0   # or 1
S=/tmp/claude-0; mkdir -p $S; ENVF=$S/x151-d1.env
cat > $ENVF <<EOF
S=$S; ENVF=$ENVF; SHARD=$SHARD
RUN=26f467c0c7f3e8d9c40aa21945e555c56c4e7796
D1_REV=<the commit the coordinator names: the head of plans branch claude/x151-f18-d1>
CTMLE=/home/user/cleverly-tmle; PLANS=/home/user/cleverly-beta-plans
PBR=claude/x151-f18-d1-out-$SHARD; BASEREF=main
P=rows/X151/fixes/F18/d1
Q=rows/X151/fixes/F18/d1/out
LQ=rows/X151/fixes/F18/d1/out/run-$SHARD.log
R=$S/x151-d1-tmle; export R; STAGE=$S/x151-d1-stage; IDX=$S/x151-d1.index
OUT=$S/x151-d1-stage/rows/X151/fixes/F18/d1/out
LOG=$S/x151-d1.log; PIDF=$S/x151-d1.pid; DONE=$S/x151-d1.rc
PY=/home/user/cleverly-tmle/.venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=$S/x151-d1-tmle/src:$S/x151-d1-tmle:$S/x151-d1-script
EOF
```

2. Check the machine and the environment:

```bash
. $ENVF
[ "$(nproc --all)" -ge 4 ] && [ "$(free -g | awk '/Mem:/{print $2}')" -ge 15 ] || { echo "machine too small: stop and report"; exit 1; }
git config --global user.email >/dev/null || git config --global user.email noreply@anthropic.com
git config --global user.name >/dev/null || git config --global user.name Claude
[ -x $PY ] || (cd $CTMLE && uv venv -q && uv pip install -q -e ".[dev]")
$PY -c "import cleverly, sklearn, numpy; print('env ok', sklearn.__version__, numpy.__version__)"
```

3. Make the tmle worktree at `RUN`, and copy the script at `D1_REV`:

```bash
. $ENVF
git -C $CTMLE fetch -q origin claude/x151-f18-calibrated-g && git -C $CTMLE worktree prune
[ -d $R ] || git -C $CTMLE worktree add -q --detach $R $RUN
[ "$(git -C $R rev-parse HEAD)" = "$RUN" ] && [ -z "$(git -C $R status --porcelain)" ] || { echo "tmle worktree not clean at RUN: stop and report"; exit 1; }
git -C $PLANS fetch -q origin claude/x151-f18-d1 2>/dev/null; git -C $PLANS cat-file -e $D1_REV || { echo "D1_REV missing: stop and report"; exit 1; }
mkdir -p $S/x151-d1-script
git -C $PLANS show $D1_REV:$P/d1_select.py > $S/x151-d1-script/d1_select.py || { echo "copy failed: stop and report"; exit 1; }
grep -q 'def select' $S/x151-d1-script/d1_select.py || { echo "script empty: stop and report"; exit 1; }
cd $R && $PY -c "import cleverly, os; assert cleverly.__file__.startswith(os.environ['R'] + '/src'), cleverly.__file__; print('imports from', cleverly.__file__)"
cd $R && $PY $S/x151-d1-script/d1_select.py cells | wc -l
```

The last line must print 37.

4. Write the push script. It commits `$STAGE/$Q` onto the plans branch `$PBR` through a private
   index, so the plans checkout is untouched.

```bash
. $ENVF
cat > $S/x151-push.sh <<'EOF'
#!/bin/bash
set -eo pipefail
. "$1"
export GIT_DIR=$PLANS/.git GIT_WORK_TREE=$STAGE GIT_INDEX_FILE=$IDX
printf '%s\n' '*.tmp' > "$S/x151-push.ignore"
mkdir -p "$STAGE/$(dirname "$LQ")"; cp "$LOG" "$STAGE/$LQ"
if git fetch -q origin "$PBR" 2>/dev/null; then base=$(git rev-parse FETCH_HEAD)
else git fetch -q origin "$BASEREF"; base=$(git rev-parse FETCH_HEAD); fi
git read-tree "$base" && git -c core.excludesFile="$S/x151-push.ignore" add -A -- "$Q"
tree=$(git write-tree)
if [ "$tree" = "$(git rev-parse "$base^{tree}")" ]; then echo "nothing new"; exit 0; fi
c=$(git commit-tree "$tree" -p "$base" -m "X151-F18 D-F18-2: shard $SHARD checkpoint")
for t in 1 2 3; do git push -q origin "$c:refs/heads/$PBR" && { echo "pushed $c"; exit 0; }; sleep $((t * 5)); done
echo "push failed"; exit 1
EOF
chmod +x $S/x151-push.sh
```

5. Restore the output already pushed, if the plans branch exists. The draws already in `$OUT`
   are skipped. A local file that is at least as long as the pushed one is kept.

```bash
. $ENVF
mkdir -p $OUT/dev $OUT/held
if git -C $PLANS fetch -q origin $PBR 2>/dev/null; then
  for f in $(git -C $PLANS ls-tree -r --name-only FETCH_HEAD $Q/); do
    case $f in *.jsonl)
      n_remote=$(git -C $PLANS show FETCH_HEAD:$f | wc -l); n_local=$(cat $STAGE/$f 2>/dev/null | wc -l)
      [ "$n_local" -ge "$n_remote" ] || { mkdir -p $(dirname $STAGE/$f); git -C $PLANS show FETCH_HEAD:$f > $STAGE/$f; };;
    esac
  done
fi
wc -l $OUT/*/*.jsonl 2>/dev/null | tail -1 || echo "no output yet"
```

## Launch

The driver runs the `dev` block, then the `held` block, of this shard only.

```bash
. $ENVF
cat > $S/x151-d1-all.sh <<'EOF'
#!/bin/bash
. "$1"
cd $R
for block in dev held; do
  $PY $S/x151-d1-script/d1_select.py run $block $SHARD 2 4 $OUT || exit $?
done
EOF
chmod +x $S/x151-d1-all.sh
rm -f $DONE
nohup bash -c "$S/x151-d1-all.sh $ENVF >> $LOG 2>&1; echo \$? > $DONE" > /dev/null 2>&1 &
echo $! > $PIDF; sleep 5; tail -3 $LOG
```

## Poll

Run this in the foreground every 8 minutes until `$DONE` exists. It pushes when the last push is
more than 30 minutes old.

```bash
. $ENVF
sleep 480
tail -2 $LOG; cat $OUT/*/*.jsonl 2>/dev/null | wc -l
st=$S/x151-d1.pushstamp
if [ ! -f $st ] || [ $(( $(date +%s) - $(stat -c %Y $st) )) -gt 1800 ]; then $S/x151-push.sh $ENVF && touch $st; fi
[ -f $DONE ] && echo "finished rc=$(cat $DONE)"
kill -0 $(cat $PIDF) 2>/dev/null && echo running || echo "not running"
```

If the poll prints `not running` and `$DONE` does not exist, the machine or the task stopped:
relaunch.

## Relaunch

After a restart, run the set-up steps 1 to 5 again, then the launch block. If only the task
stopped and the machine did not restart, run the launch block alone. The script skips every draw
already in `$OUT`.

## Finish

When `$DONE` holds 0, compress and push the output:

```bash
. $ENVF
for f in $OUT/*/*.jsonl; do gzip -kf $f; done; rm $OUT/*/*.jsonl
$S/x151-push.sh $ENVF
git -C $PLANS fetch -q origin $PBR && git -C $PLANS log --oneline -1 FETCH_HEAD
```

Do not run `select`, `d7` or `forecast`: they read both shards, and the row thread runs them
under the rule fixed before the run.

## Report

Send one message to the row thread with:

- the shard, the plans branch and its last commit, `RUN` and `D1_REV`;
- the number of draws in each block (`zcat $OUT/dev/*.gz | wc -l`, and the same for `held`);
- `$DONE`'s exit code;
- the number of relaunches, and why each one happened.

On a failure, report the last 40 lines of `$LOG` instead and stop. Keep the scratch under `$S`
until the row thread confirms receipt.
