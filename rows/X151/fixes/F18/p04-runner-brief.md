# Runner brief: X151-F18 P04 mechanism probe (run-only, Sonnet medium)

Eric approved the development compute on 2026-12-19 06:40Z: on the D6 card he chose "P04 with the
default arm, D-F18-2". This is a development probe. It is not gated, and it registers nothing.
The plan is in `plan.md`, section 5, step 1.

- **Placement:** Claude Cloud, one runner with 4 cores and 16 GB.
- **Work:**
  - Eight arms (`a1` to `a8`) of 600 draws each, with D2's learners.
  - One default-library arm (`a10`) of 120 draws. Its known-g baseline is a variant on the same
    fit.
  - Every draw fits once and re-targets once for each of its variants.
- **Restart on 12-19:** the first runner finished `a8` and `a1` under scikit-learn 1.10.0, then
  stopped at `a2`, because 1.10 removed `penalty=None`. The probe now spells it `C=np.inf`, which
  fits the same coefficients, and the next runner resumes from the pushed output.
- **Probe scripts:** `p04_mechanism.py` and `p04_summary.py` at plans commit
  `220ffca814fb7ec5e1203a525226de57bb475133` (`PROBES_REV`).
- **Measured cost on 4 cores (12-19, at `RUN`):**

  | arm | cost |
  | --- | --- |
  | `a1` | about 4.3 core-s a draw (9 variants) |
  | `a2` to `a8` | about 1.5 to 3 core-s a draw |
  | `a10` | 274 core-s a draw |

- **Total:** about 3 to 4 core-h for the D2 arms plus 9.1 core-h for `a10`. That is about 3.5 h
  of wall time on 4 cores, inside D6's budget.
- **Model:** Sonnet 5.5, medium effort.
- **Report:** to the X151 row thread `cmsg_013CscbJrJhves7imeu355zqK4qysP7NHDfcEpbg2dn886`, once,
  at the finish or on a failure ([Report](#report)).

## Rules

- **Run only.**
  - Do not change the probe scripts, code, seeds, draw counts or tests.
  - Do not rerun a draw to change a result.
  - You may commit and push the files this run writes, to the plans branch named here, and
    nothing else.
- **Keep the session active for the whole run.**
  - Poll in the foreground with a sleep-and-check call every few minutes ([Poll](#poll)).
  - Never end the turn mid-run.
  - A cloud machine restarts when its session sits idle, and the restart kills every process.
- **Expect stops.** A background task ends at its 2-hour limit, and the machine can restart.
  After either, relaunch. The probe skips every draw already in its output, so it resumes
  ([Relaunch](#relaunch)).
- **Poll calls run long.** Every poll call sleeps 8 minutes, so call Bash with
  `timeout: 600000`.
- **Push the output at least every 30 minutes** to the plans branch `claude/x151-f18-p04`, with
  `x151-push.sh` (set-up step 4). The poll call does this itself.
- **Use the env file.** Shell variables do not carry from one Bash call to the next, so every
  block below starts with `. $ENVF`.
- **Stop only your own processes.** Stop processes you started, by PID. Never use `pkill -f`.

## Set-up (on the first start, and again after every restart)

1. Write the env file:

```bash
S=/tmp/claude-0; mkdir -p $S; ENVF=$S/x151-p04.env
cat > $ENVF <<EOF
S=$S; ENVF=$ENVF; NAME=f18-p04
RUN=5126151d7689e075fb710f35a1f8412e9c142115
PROBES_REV=220ffca814fb7ec5e1203a525226de57bb475133
CTMLE=/home/user/cleverly-tmle; PLANS=/home/user/cleverly-beta-plans
PBR=claude/x151-f18-p04; BASEREF=main
P=rows/X151/fixes/F18/probes
Q=rows/X151/fixes/F18/probes/p04_out
LQ=rows/X151/fixes/F18/probes/p04_out/run.log
R=$S/x151-p04-tmle; export R; STAGE=$S/x151-p04-stage; IDX=$S/x151-p04.index
OUT=$S/x151-p04-stage/rows/X151/fixes/F18/probes/p04_out
CK=
LOG=$S/x151-p04.log; PIDF=$S/x151-p04.pid; DONE=$S/x151-p04.rc
PY=/home/user/cleverly-tmle/.venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=$S/x151-p04-tmle/src:$S/x151-p04-tmle:$S/x151-p04-probes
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

3. Make the tmle worktree at `RUN`, and copy the probe scripts at `PROBES_REV`:

```bash
. $ENVF
git -C $CTMLE fetch -q origin main && git -C $CTMLE worktree prune
[ -d $R ] || git -C $CTMLE worktree add -q --detach $R $RUN
[ "$(git -C $R rev-parse HEAD)" = "$RUN" ] && [ -z "$(git -C $R status --porcelain)" ] || { echo "tmle worktree not clean at RUN: stop and report"; exit 1; }
git -C $PLANS fetch -q origin main 2>/dev/null; git -C $PLANS cat-file -e $PROBES_REV || { echo "PROBES_REV missing: stop and report"; exit 1; }
mkdir -p $S/x151-p04-probes
for f in p04_mechanism.py p04_summary.py; do git -C $PLANS show $PROBES_REV:$P/$f > $S/x151-p04-probes/$f || { echo "copy failed: stop and report"; exit 1; }; done
grep -q 'def calibrate' $S/x151-p04-probes/p04_mechanism.py && grep -q 'def summarize' $S/x151-p04-probes/p04_summary.py || { echo "probe scripts empty: stop and report"; exit 1; }
cd $R && $PY -c "import cleverly, os; assert cleverly.__file__.startswith(os.environ['R'] + '/src'), cleverly.__file__; print('imports from', cleverly.__file__)"
ls -la $S/x151-p04-probes
```

4. Write the push script. It commits `$STAGE/$Q` onto the plans branch `$PBR` through a private
   index, so the plans checkout is untouched. Its work tree is `$STAGE`, which holds no
   `.gitignore`, so the plans `.gitignore` (which drops `*.gz`) does not apply.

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
c=$(git commit-tree "$tree" -p "$base" -m "X151-F18 P04: checkpoint")
for t in 1 2 3; do git push -q origin "$c:refs/heads/$PBR" && { echo "pushed $c"; exit 0; }; sleep $((t * 5)); done
echo "push failed"; exit 1
EOF
chmod +x $S/x151-push.sh
```

5. Restore the output already pushed, if the plans branch exists. This is needed after a
   restart, because the draws already in `$OUT` are skipped. A local file that is at least as
   long as the pushed one is kept.

```bash
. $ENVF
mkdir -p $OUT
if git -C $PLANS fetch -q origin $PBR 2>/dev/null; then
  for f in $(git -C $PLANS ls-tree --name-only FETCH_HEAD $Q/); do
    case $f in *.jsonl)
      n_remote=$(git -C $PLANS show FETCH_HEAD:$f | wc -l); n_local=$(cat $STAGE/$f 2>/dev/null | wc -l)
      [ "$n_local" -ge "$n_remote" ] || git -C $PLANS show FETCH_HEAD:$f > $STAGE/$f;;
    esac
  done
fi
wc -l $OUT/*.jsonl 2>/dev/null || echo "no output yet"
```

## Launch

The driver runs the arms in order. `a8` comes first because every D2 arm is read against it,
and `a10` comes last. Each arm resumes from its own `.jsonl`.

```bash
. $ENVF
cat > $S/x151-p04-all.sh <<'EOF'
#!/bin/bash
. "$1"
cd $R
for spec in "a8 600" "a1 600" "a2 600" "a3 600" "a4 600" "a5 600" "a6 600" "a7 600" "a10 120"; do
  set -- $spec
  $PY $S/x151-p04-probes/p04_mechanism.py run $1 $2 4 $OUT || exit $?
done
EOF
chmod +x $S/x151-p04-all.sh
rm -f $DONE
nohup bash -c "$S/x151-p04-all.sh $ENVF >> $LOG 2>&1; echo \$? > $DONE" > /dev/null 2>&1 &
echo $! > $PIDF; sleep 5; tail -3 $LOG
```

## Poll

Run this in the foreground every 5 to 10 minutes until `$DONE` exists. It pushes when the last
push is more than 30 minutes old.

```bash
. $ENVF
sleep 480
tail -2 $LOG; wc -l $OUT/*.jsonl | tail -1
st=$S/x151-p04.pushstamp
if [ ! -f $st ] || [ $(( $(date +%s) - $(stat -c %Y $st) )) -gt 1800 ]; then $S/x151-push.sh $ENVF && touch $st; fi
[ -f $DONE ] && echo "finished rc=$(cat $DONE)"
kill -0 $(cat $PIDF) 2>/dev/null && echo running || echo "not running"
```

If the poll prints `not running` and `$DONE` does not exist, the machine or the task stopped:
relaunch.

## Relaunch

After a restart, run the set-up steps 1 to 5 again, then the launch block. If only the task
stopped and the machine did not restart, run the launch block alone. The probe skips every draw
already in `$OUT`.

## Finish

When `$DONE` holds 0:

```bash
. $ENVF
cd $R
$PY $S/x151-p04-probes/p04_mechanism.py summarize $OUT $OUT/../p04_mechanism.txt
cp $OUT/../p04_mechanism.txt $OUT/p04_mechanism.txt
for f in $OUT/*.jsonl; do gzip -kf $f; done; rm $OUT/*.jsonl
$S/x151-push.sh $ENVF
git -C $PLANS fetch -q origin $PBR && git -C $PLANS log --oneline -1 FETCH_HEAD
```

The summary step reads only what the run wrote. Do not interpret its PASS or FAIL lines. The row
thread reads them.

## Report

Send one message to the row thread with:

- the plans branch and its last commit, and `PROBES_REV`;
- the draw count of each arm, from the summary's first lines;
- `$DONE`'s exit code;
- the number of relaunches, and why each one happened;
- the summary's full text, pasted as written.

On a failure, report the last 40 lines of `$LOG` instead and stop. Keep the scratch under `$S`
until the row thread confirms receipt.
