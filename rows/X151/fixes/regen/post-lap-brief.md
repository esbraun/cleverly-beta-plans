# Runner brief: X151 post-release `learner_assessment_point` (run-only, Sonnet medium, relay)

Eric approved on 2026-12-18 15:04Z ("Run both in the cloud now"). The card said LAP resumes from
its checkpoints across relay runners, at about 50 h.

- **Placement:** Claude Cloud, one 4-core, 16 GB runner at a time (LAP-1, then LAP-2 and so on
  if a relay is needed). The driver has no `--shard`. The run is too long for one session, so it
  is relayed through pushed checkpoints.
- **Work:** 5,350 property keys after the primary phase. The checkpoints from the Q1 attempt are
  not on origin: the Q1 runner reported a push to the plans branch
  `claude/x151-post-learner_assessment_point` (12-18 03:02Z), but no such branch existed on
  2026-12-18 at 15:30Z. So LAP-1 starts from zero. The loss is about 250 keys, about 2.5 h.
- **Measured rate:** about 1.7 property keys a minute on 4 cores (Q1 runner, 12-18, at this
  `RUN`).
- **Estimate:** about 52 h of property work plus the primary phase. Expect 2 or 3 relays.
- **Model:** Sonnet 5.5, medium effort.
- **Report:** to the X151 row thread `cmsg_013CscbJrJhves7imeu355zqK4qysP7NHDfcEpbg2dn886`,
  once, at the finish, on failure, or at a relay handoff ([Report](#report)).

## Rules

- **Run only.** Do not change code, thresholds, seeds, tests or artifacts. Do not rerun, reseed
  or pass `--fresh` to change a result. You may commit the files the declared run writes and
  push them to the branches named here. Nothing else.
- **Keep the session active for the whole run.** Poll in the foreground with sleep-and-check
  calls every few minutes ([Poll](#poll)), and never end the turn mid-run. A cloud machine
  restarts when its session sits idle, and the restart kills every process.
- **Expect stops.** A background task ends at its 2-hour limit, and the machine can restart.
  After either, relaunch: the driver resumes from its checkpoints ([Relaunch](#relaunch)).
- **Push checkpoints at least hourly** to the plans branch `claude/x151-post-learner_assessment_point`
  with `x151-push.sh` (set-up step 4). Its work tree is the stage, which holds no `.gitignore`, so
  the plans `.gitignore` (which drops `*.gz`) does not apply. The poll call pushes them itself
  (`--checkpoint-every 8` with `--max-minutes 9`).
- **Write the env file and source it.** Shell variables do not carry from one Bash call to the
  next, so every block below starts with `. $ENVF`.
- **Disk is small.** The push uses no worktree: it commits through a private index over the plans
  clone. Do not check out the plans branch. If you ever add a worktree, remove it right after
  you use it.
- Never `pkill -f`. Stop only processes you started, by PID.

## How the checkpoints work

The declared run (`tests.canonical.learner_assessment_point.regenerate`, through
`tests.canonical.declared_run`) keeps one checkpoint per finished replicate. The checkpoints live
in the shared driver's run scratch, `~/.cache/cleverly/runs/learner-assessment-point/<key>/`.
`<key>` is the first 12 hex digits of the resume key, which holds:

- the declaration;
- the commit and a clean tree;
- `n` and the replicates;
- the Python, numpy, pandas, scipy and scikit-learn versions.

The log names the folder in its line `run scratch: …`. A relaunch with the same key reuses every
checkpoint, and the log says `reusing N checkpointed replicates`.

A relay or a restarted machine has the same key only with the same versions, so the set-up pins
them. They are the versions of every other post-release record at this `RUN`. If a resumed run
logs a `run scratch` folder other than the one on the plans branch, the key moved. Then stop and
report; do not let it start over.

The declared run refuses an `--output` that is not empty. `--output` holds only this
invocation's output, so the launcher empties it every time. The checkpoints stay in the run
scratch.

## Set-up (every runner; again after every restart)

1. Write the env file:

```bash
S=/tmp/claude-0; mkdir -p $S; ENVF=$S/x151-lap.env
cat > $ENVF <<EOF
S=$S; ENVF=$ENVF; NAME=learner_assessment_point
RUN=08a5e5acfd881c0c0b6c08a80c859da3f2d8a831
DIR=learner_assessment_point
CTMLE=/home/user/cleverly-tmle; PLANS=/home/user/cleverly-beta-plans
BR=claude/x151-post-learner_assessment_point          # tmle results branch, at RUN until the finish commit
PBR=claude/x151-post-learner_assessment_point         # plans checkpoint branch
BASEREF=main                                          # where PBR starts if it does not exist yet
Q=rows/X151/fixes/regen/post/learner_assessment_point
LQ=rows/X151/fixes/regen/post/learner_assessment_point/x151-post-learner_assessment_point.log
R=$S/x151-lap-tmle; O=$S/x151-lap-out; STAGE=$S/x151-lap-stage; IDX=$S/x151-lap.index
CK=\$HOME/.cache/cleverly/runs/learner-assessment-point
LOG=$S/x151-lap.log; PIDF=$S/x151-lap.pid; DONE=$S/x151-lap.rc
PY=/home/user/cleverly-tmle/.venv/bin/python; J=$(nproc --all)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=$S/x151-lap-tmle/src:$S/x151-lap-tmle
EOF
```

2. Check the machine and pin the versions:

```bash
. $ENVF
[ "$(nproc --all)" -ge 4 ] && [ "$(free -g | awk '/Mem:/{print $2}')" -ge 15 ] || { echo "machine too small: stop and report"; exit 1; }
git config --global user.email >/dev/null || git config --global user.email noreply@anthropic.com
git config --global user.name >/dev/null || git config --global user.name Claude
$PY -c "import platform,sys; sys.exit(platform.python_version()!='3.13.14')" 2>/dev/null \
  || (cd $CTMLE && rm -rf .venv && uv venv -q --python 3.13.14 && uv pip install -q -e ".[dev]" psutil)
uv pip install -q --python $PY numpy==2.5.5 pandas==3.1.2 scipy==1.18.1 scikit-learn==1.9.1
$PY -c "import platform,numpy,pandas,scipy,sklearn; v=(platform.python_version(),numpy.__version__,pandas.__version__,scipy.__version__,sklearn.__version__); assert v==('3.13.14','2.5.5','3.1.2','1.18.1','1.9.1'), v; print('versions ok')"
```

3. Make the tmle worktree at `RUN`:

```bash
. $ENVF
git -C $CTMLE fetch -q origin $BR && git -C $CTMLE worktree prune
[ -d $R ] || git -C $CTMLE worktree add -q -B x151-lap --track $R origin/$BR
[ "$(git -C $R rev-parse HEAD)" = "$RUN" ] && [ "$(git -C $R rev-parse @{u})" = "$RUN" ] && [ -z "$(git -C $R status --porcelain)" ] \
  || { echo "tmle worktree not clean at RUN: stop and report"; exit 1; }
```

4. Write the push script. It is the same in every X151 post-release brief:

```bash
. $ENVF
cat > $S/x151-push.sh <<'EOF'
#!/bin/bash
# Usage: x151-push.sh ENVFILE. Commits $STAGE/$Q and $STAGE/$LQ onto the plans branch $PBR and
# pushes it. No worktree: a private index over $PLANS/.git, so the plans checkout is untouched.
# The work tree is $STAGE, which holds no .gitignore; x151-push.ignore leaves out the files a
# live run writes and removes. Not an ':(exclude)' pathspec: with one, git 2.43's `add -A`
# adds nothing below a directory this deep, and the script would report "nothing new".
set -eo pipefail
. "$1"
export GIT_DIR=$PLANS/.git GIT_WORK_TREE=$STAGE GIT_INDEX_FILE=$IDX
printf '%s\n' '*.tmp' '*_lock' > "$S/x151-push.ignore"
mkdir -p "$STAGE/$(dirname "$LQ")"; cp "$LOG" "$STAGE/$LQ"
if git fetch -q origin "$PBR" 2>/dev/null; then base=$(git rev-parse FETCH_HEAD)
else git fetch -q origin "$BASEREF"; base=$(git rev-parse FETCH_HEAD); fi
added=
for t in 1 2 3; do  # a file the run removes while it is read fails one attempt
  if [ -n "$CK" ] && [ -d "$CK" ]; then mkdir -p "$STAGE/$Q/runs" && cp -ru "$CK/." "$STAGE/$Q/runs/" || { sleep 2; continue; }; fi
  git read-tree "$base" && git -c core.excludesFile="$S/x151-push.ignore" add -A -- "$Q" "$LQ" && { added=1; break; }
  sleep 2
done
[ -n "$added" ] || { echo "add failed"; exit 1; }
tree=$(git write-tree)
if [ "$tree" = "$(git rev-parse "$base^{tree}")" ]; then echo "nothing new"; exit 0; fi
c=$(git commit-tree "$tree" -p "$base" -m "X151 post-release $NAME: checkpoint")
for t in 1 2 3; do git push -q origin "$c:refs/heads/$PBR" && { echo "pushed $c"; exit 0; }; sleep $((t * 5)); done
echo "push failed"; exit 1
EOF
chmod +x $S/x151-push.sh
```

5. Restore the checkpoints, if the plans branch has any (always for LAP-2 and later, and after a
   restart):

```bash
. $ENVF
rm -rf $STAGE $IDX && mkdir -p $STAGE
if git -C $PLANS fetch -q origin $PBR 2>/dev/null; then
  git -C $PLANS archive FETCH_HEAD $Q | tar -x -C $STAGE && cp $STAGE/$LQ $LOG
  mkdir -p $CK && cp -rn $STAGE/$Q/runs/. $CK/ && rm -f $CK/*/_lock    # a lock from a dead machine refuses
  ls $CK; find $CK -path '*/properties/*.pkl.gz' | wc -l
else echo "no checkpoints yet: a fresh start (LAP-1 only)"; fi
```

The checkpoint folder name under `$CK` is the key. Note it, because the resumed run must log the
same one.

## Launch

Write the launcher once:

```bash
. $ENVF
cat > $S/x151-lap.run.sh <<EOF
#!/bin/bash
. $ENVF; cd \$R; echo \$\$ > \$PIDF; rm -f \$DONE
rm -rf \$O && mkdir -p \$O
\$PY -u -m tests.canonical.\$DIR.regenerate --output \$O --jobs \$J >> \$LOG 2>&1
echo \$? > \$DONE
EOF
chmod +x $S/x151-lap.run.sh
```

Start it as a tracked background Bash task (`run_in_background`, timeout 7,200,000 ms):
`/tmp/claude-0/x151-lap.run.sh`. Within a few minutes the log shows `run scratch: …/<key>`.
On a resume it also shows `reusing N checkpointed replicates`. On a resume, if `<key>` differs
from the folder restored in set-up step 5, stop the launcher by its PID and report.

## Poll

Each check is one foreground call, with the Bash timeout at 600,000 ms:

```bash
. $ENVF; $PY $PLANS/tools/wait_run.py --pid "$(cat $PIDF)" --log $LOG --done-file $DONE \
  --progress-cmd "find $CK -path '*/properties/*.pkl.gz' | wc -l" \
  --checkpoint-cmd "$S/x151-push.sh $ENVF" --checkpoint-every 8 --max-minutes 9
```

The progress number counts the finished property keys, up to 5,350. The primary phase runs
first, and it shows 0 until the primary is done.

- `running`: call again at once.
- `finished`: go to [Finish](#finish).
- `stopped`: the 2-hour limit or a kill ended the launcher. Go to [Relaunch](#relaunch).
- `ckpt-failed`: run `. $ENVF; $S/x151-push.sh $ENVF` by hand to see the error, fix what is
  local (for example the git identity), and keep polling. If pushes still fail an hour later,
  message the X151 thread once with the error and keep the run going.

**Rate check.** Two hours into the property phase, compare the progress gain with 204 keys. That
is the Q1 rate of 1.7 keys a minute. If the gain is below 136, the run is on track to finish
more than 50% late. Tell the X151 thread once, and keep running.

**Stall rule.** If the progress number does not grow for 60 minutes while the driver is alive,
capture `py-spy dump --pid <driver pid>` (if `py-spy` is installed) and the last 40 log lines,
then report. Do not restart it more than once for a stall.

## Relaunch

**After the 2-hour limit** (the machine did not restart):

```bash
. $ENVF
pgrep -f "tests.canonical.$DIR.regenerate" && echo "a driver is still alive: wait for it, never start a second"
[ -z "$(git -C $R status --porcelain)" ] || echo "tree not clean: stop and report"
```

If neither line printed, start the launcher again as a background task, then poll.

**After a machine restart** (`/tmp/claude-0` and `~/.cache` are empty): redo set-up steps 1 to 5,
then the launcher, then poll. At most the work since the last push is lost.

## Relay

A runner whose session must end before the run finishes hands over. This applies when the session
is about to stop, or after about 20 hours of its own. The handover:

1. Wait for the next `running` line with `ckpt=ok`, or push by hand.
2. Stop the launcher, then the driver. Read the driver's PID first: once the launcher is gone,
   the driver is no longer its child, and `pgrep -P` finds nothing.
   `. $ENVF; L=$(cat $PIDF); D=$(pgrep -P $L); kill $L; kill $D`
3. Push once more.
4. Report a relay ([Report](#report)).

The next runner (LAP-2 and so on) follows this brief from set-up step 1. Step 5 restores the
checkpoints.

## Finish

The run is finished when `$DONE` exists. The declared run has then copied its artifacts into
`$R/tests/canonical/learner_assessment_point/`. Commit and push them as produced, red or green:

```bash
. $ENVF; echo "rc=$(cat $DONE)"; tail -n 30 $LOG
$S/x151-push.sh $ENVF
git -C $R status --short | head
git -C $R add -A tests/canonical/$DIR && git -C $R commit -q -m "Regenerate learner_assessment_point at $RUN (X151 post-release)" \
  && git -C $R push -q origin HEAD:$BR && git -C $R log --oneline -1
```

A red verdict or a failed gate is committed and pushed the same way, then reported. If the
driver exits non-zero and writes no artifacts, commit nothing. Report the traceback (the last 40
log lines). Do not rerun.

## Report

Send one message to the X151 thread `cmsg_013CscbJrJhves7imeu355zqK4qysP7NHDfcEpbg2dn886`.

- **At the finish or on failure:**
  - `rc`;
  - the tmle branch `claude/x151-post-learner_assessment_point` and its commit;
  - the verdict and any failed gate, as `run.log` states them;
  - the last 30 log lines;
  - the plans branch's last commit;
  - `nproc --all`, the wall time, the relaunches and the relays.
- **At a relay:**
  - "LAP relay needed";
  - the finished property keys (the progress number) out of 5,350;
  - the plans branch's last commit;
  - the run scratch key;
  - this runner's wall time.

  The row thread then asks the coordinator for the next runner on this brief.

Do not interpret the results; the row thread reads them.

## Scratch

Scratch: `/tmp/claude-0/x151-lap*` (env, logs, stage, index, output, tmle worktree) and
`$HOME/.cache/cleverly/runs/learner-assessment-point/`. After the X151 thread confirms receipt,
or 24 hours after your report (everything is pushed by then), delete them:

```bash
. $ENVF; git -C $CTMLE worktree remove --force $R; git -C $CTMLE worktree prune
rm -rf $S/x151-lap* $HOME/.cache/cleverly/runs/learner-assessment-point
```

A relaying runner deletes its scratch once the next runner has restored the checkpoints. Keep the
plans branch `claude/x151-post-learner_assessment_point`. The row thread deletes it after the
records PR merges.
