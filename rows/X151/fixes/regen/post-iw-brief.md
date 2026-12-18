# Runner brief: X151 post-release `inverse_weight_calibration` in 4 shards (run-only, Sonnet medium)

Eric approved on 2026-12-18 15:04Z ("Run both in the cloud now"). Four runners, IW-1 to IW-4, each
run one shard. IW-1 also runs the merge, after the other three shards are pushed.

- **Placement:** Claude Cloud, 4 runners of 4 cores and 16 GB each.
- **Work left:** 43,418 property keys: 3,438 of `large` and 39,980 of `L1_large`. The cheap
  groups are already checkpointed.
- **Measured rate:** about 11 keys a minute on 4 cores in `large` (the Q1 runner, 12-17, at
  this `RUN`).
- **Estimate:** each shard has 9,980 to 11,250 keys left, about 15 to 17 h plus relaunches. The
  merge fits nothing and takes under an hour.
- **Model:** Sonnet 5.5, medium effort, one run-only thread per shard.
- **Report:** to the X151 row thread `cmsg_013CscbJrJhves7imeu355zqK4qysP7NHDfcEpbg2dn886`, once,
  at the finish or on failure (see [Report](#report)).

## Rules

- **Run only.** Do not change code, thresholds, seeds, tests or artifacts. Do not rerun, reseed
  or use `--fresh` to change a result. You may commit the files the declared run writes and push
  them to the branches named here. Nothing else.
- **Keep the session active for the whole run.** Poll in the foreground with sleep-and-check
  calls every few minutes ([Poll](#poll)), and never end the turn while the run is going. A cloud
  machine restarts when its session sits idle, and the restart kills every process.
- **Expect stops.** A background task ends at its 2-hour limit, and the machine can restart. After
  either, relaunch from the checkpoints ([Relaunch](#relaunch)). A relaunch loses only the keys in
  flight.
- **Push checkpoints at least hourly** to this shard's plans branch, with `x151-push.sh` (set-up
  step 4). Its work tree is the stage, which holds no `.gitignore`, so the plans `.gitignore`
  (which drops `*.gz`) does not apply. The poll call pushes them itself (`--checkpoint-every 8`
  with `--max-minutes 9`).
- **Write the env file and source it.** Shell variables do not carry from one Bash call to the
  next, so every block below starts with `. $ENVF`. Write `ENVF` once (set-up step 1) and again
  after a restart.
- **Disk is small.** The push uses no worktree: it commits through a private index over the plans
  clone. Do not check out the plans branches. If you ever add a worktree, remove it right after
  you use it.
- Never `pkill -f`. Stop only processes you started, by PID.

## How the shards reuse the 67,082 checkpoints

The unsharded attempt at this `RUN` (Q1 runner, 12-17) left checkpoints on the plans branch
`claude/x151-post-inverse_weight_calibration`. Its head is `5586522c`, and the commit before it,
`bd693467`, has the same checkpoints, because `5586522c` only adds 4 log lines. The files are
under `rows/X151/fixes/regen/post/inverse_weight_calibration/runs/6a4ff3530a85/checkpoints/`:
66,082 property keys and all 1,000 primary replicates. Groups `L0_oracle` through `L0_flex` are
complete, plus 1,562 of `large` and 20 of `L1_large`.

This is how the code at `RUN` handles them (`tests/canonical/sharded_run.py`,
`tests/studies/evidence/replication.py`, `tests/studies/inverse_weight_calibration_properties.py`):

- A checkpoint's file name is a hash of the implementation, the label (`properties` or
  `primary`), the cell and the replicate (`replication.checkpoint_file`). It has no run key, no
  shard and no root. So the unsharded run and a shard name a key's checkpoint by the same relative
  path. The unsharded run puts it under `~/.cache/cleverly/runs/inverse-weight-calibration/<key>/checkpoints/`.
  A shard puts it under `<--output>/checkpoints/`.
- A worker loads a key's checkpoint when it reaches the key (`replication._work`), so any key whose
  file is already there is reused, not refitted.
- `--shard i/4` takes the `i`-th contiguous replicate block of every group (`shard_payloads`:
  replicate `r` of a group of `k` keys is in shard `r * 4 // k + 1`). Shard 4 also fits the
  primary. Every shard therefore holds 27,375 property keys, and shard 4 also holds the 1,000
  primary replicates. Each shard gets its share of the finished cheap groups:

  | shard | property keys | seeded from the checkpoint | left to fit |
  | --- | --- | --- | --- |
  | 1 | 27,375 | 17,395 | 9,980 |
  | 2 | 27,375 | 16,437 | 10,938 |
  | 3 | 27,375 | 16,125 | 11,250 |
  | 4 | 27,375, plus 1,000 primary | 16,125, plus 1,000 primary | 11,250 |

- The files are valid for a shard only under the same resume key. The checkpoint's key (its
  `_key.json`, digest `6a4ff3530a85…`) is the commit `RUN` with a clean tree, `n` 2000, 1,000
  replicates, and these versions: Python 3.13.14, numpy 2.5.5, pandas 3.1.2, scipy 1.18.1 and
  scikit-learn 1.9.1. A shard computes its key the same way (`ShardedRun.run_key`). With those
  versions, it is the same digest; this was checked against the code at `RUN`. The set-up pins the
  versions and refuses to start unless the digest is `6a4ff3530a85`. A different digest means the
  checkpoints describe another environment. Then stop and report: never seed under another key.
- A shard resumes only from an `--output` that already holds its `shard.json` (the shard, its key
  and its commit). It refuses an `--output` that holds anything other than `shard.json`,
  `checkpoints/` and `run.log`. So each shard first **primes** its empty `--output`. It starts the
  shard, waits for `shard.json`, then kills the shard. Next it checks `shard.json`, copies in
  only its own seeded files (the table above), and launches the shard for real. The prime fits at
  most a few keys, and they are the same keys the full run fits.

**How the shards come together.** Each shard's `--output` lives at
`rows/X151/fixes/regen/post/inverse_weight_calibration/shard-<i>/` inside a staging folder.
Each shard pushes that folder to its own plans branch,
`claude/x151-post-inverse_weight_calibration-s<i>`, which starts at `5586522c`. No two runners
write the same branch, so the pushes never collide. The merge
([Merge](#merge-iw-1-only)) takes the four `shard-<i>/` folders and runs `--merge`. The merge refuses
unless:

- every shard is complete;
- every shard ran at `RUN` under the same key;
- the shards hold every key exactly once.

It then copies the checkpoints into the run's scratch and runs the declared run, which fits
nothing. Only the merge writes the cleverly-tmle branch `claude/x151-post-inverse_weight_calibration`.
Until then the branch stays at `RUN`, and every shard pins its library there.

## Set-up (every runner; again after every restart)

1. Write the env file. Replace `<i>` with your shard number, 1 to 4.

```bash
I=<i>; S=/tmp/claude-0; mkdir -p $S; ENVF=$S/x151-iw-s$I.env
cat > $ENVF <<EOF
I=$I; S=$S; ENVF=$ENVF; NAME=inverse_weight_calibration-s$I
RUN=08a5e5acfd881c0c0b6c08a80c859da3f2d8a831
DIR=inverse_weight_calibration; KEY12=6a4ff3530a85
CTMLE=/home/user/cleverly-tmle; PLANS=/home/user/cleverly-beta-plans
BR=claude/x151-post-inverse_weight_calibration          # tmle branch at RUN; only the merge writes it
SEEDC=5586522ce97a8325ecad0716ec7740cc2473a7ec          # plans commit holding the 67,082 checkpoints
SEEDQ=rows/X151/fixes/regen/post/inverse_weight_calibration/runs/6a4ff3530a85/checkpoints
PBR=claude/x151-post-inverse_weight_calibration-s$I     # this shard's plans branch
BASEREF=claude/x151-post-inverse_weight_calibration     # where PBR starts (5586522c)
Q=rows/X151/fixes/regen/post/inverse_weight_calibration/shard-$I
LQ=rows/X151/fixes/regen/post/inverse_weight_calibration/shard-$I.stdout.log
R=$S/x151-iw-tmle-s$I                                   # own tmle worktree, clean until the merge
STAGE=$S/x151-iw-stage-s$I                              # the push stage; the shard --output is inside it
O=$S/x151-iw-stage-s$I/rows/X151/fixes/regen/post/inverse_weight_calibration/shard-$I
SEED=$S/x151-iw-seed; CK=
LOG=$S/x151-iw-s$I.log; PIDF=$S/x151-iw-s$I.pid; DONE=$S/x151-iw-s$I.rc; IDX=$S/x151-iw-s$I.index
PY=/home/user/cleverly-tmle/.venv/bin/python; J=$(nproc --all)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=$S/x151-iw-tmle-s$I/src:$S/x151-iw-tmle-s$I I O SEED
EOF
```

2. Check the machine and pin the environment of the checkpoint's key:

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

3. Make the tmle worktree at `RUN`. Check its resume key, and fetch the seed:

```bash
. $ENVF
git -C $CTMLE fetch -q origin $BR && git -C $CTMLE worktree prune
[ -d $R ] || git -C $CTMLE worktree add -q -B x151-iw-s$I --track $R origin/$BR
[ "$(git -C $R rev-parse HEAD)" = "$RUN" ] && [ "$(git -C $R rev-parse @{u})" = "$RUN" ] && [ -z "$(git -C $R status --porcelain)" ] \
  || { echo "tmle worktree not clean at RUN: stop and report"; exit 1; }
cd $R && $PY -c "from tests.canonical.inverse_weight_calibration.regenerate import RUN as W; from tests.canonical import regenerate as d; k=d.digest(W.run_key(1000))[:12]; assert k=='$KEY12', k; print('key', k)"
if [ ! -d $SEED ]; then
  git -C $PLANS fetch -q origin $BASEREF && [ "$(git -C $PLANS rev-parse FETCH_HEAD)" = "$SEEDC" ] || echo "note: $BASEREF moved; the seed is read from $SEEDC"
  rm -rf $SEED.tmp && mkdir -p $SEED.tmp && git -C $PLANS archive $SEEDC $SEEDQ | tar -x -C $SEED.tmp --strip-components=9 && mv $SEED.tmp $SEED
fi
find $SEED -name '*.pkl.gz' | wc -l    # must print 67082
```

If `key` is not `6a4ff3530a85`, a version or the tree differs: stop and report the printed key.

4. Write the push script (identical in every X151 post-release brief):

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

## Prime and seed (once per shard, while `$O/shard.json` does not exist)

Skip this section when `$O/shard.json` exists: after a restart you restore it instead
([Relaunch](#relaunch)). Run the first block with the Bash timeout at 600,000 ms.

A background job of a non-interactive shell ignores SIGINT, so the prime kills the driver instead.
That is safe: a checkpoint is written to a `.tmp` file and renamed, so a killed worker leaves no
half-written `.pkl.gz`, and the next run clears its `.tmp` and `.started` files.

```bash
. $ENVF; cd $R
if [ ! -f $O/shard.json ]; then
  rm -rf $O && mkdir -p $O
  $PY -u -m tests.canonical.$DIR.regenerate --shard $I/4 --output $O --jobs 1 >> $LOG 2>&1 &
  p=$!
  for t in $(seq 300); do [ -s $O/shard.json ] && break; kill -0 $p 2>/dev/null || break; sleep 1; done
  c=$(pgrep -P $p | tr '\n' ' '); kill -KILL $p 2>/dev/null; [ -n "$c" ] && kill -KILL $c 2>/dev/null; sleep 2
fi
pgrep -f "tests.canonical.$DIR.regenerate" && echo "a driver is still alive: stop and report"
ls -A $O        # only shard.json, run.log and checkpoints may be listed
$PY -c "import json; r=json.load(open('$O/shard.json')); assert r['shard']=='$I/4' and r['head']=='$RUN' and r['key'].startswith('$KEY12'), r; print('primed', r['shard'], r['keys'], 'keys')"
```

`keys` must be 27,375, or 28,375 for shard 4. Then copy in this shard's seeded files, and nothing
else:

```bash
. $ENVF; cd $R && $PY - <<'EOF'
import os, shutil
from pathlib import Path
from tests.canonical.inverse_weight_calibration.regenerate import RUN as W
seed, root, shard = Path(os.environ["SEED"]), Path(os.environ["O"]) / "checkpoints", int(os.environ["I"])
copied = held = 0
for rel in W.checkpoint_files(1000, (shard, 4)):
    if (root / rel).exists():
        held += 1
    elif (seed / rel).exists():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(seed / rel, root / rel)
        copied += 1
print(f"seeded {copied}; already held {held}")
EOF
```

`seeded` plus `already held` must be at least the table's seeded count: 17,395 for shard 1,
16,437 for shard 2, 16,125 for shard 3, and 17,125 for shard 4, which includes the primary. Then
push once by hand (`. $ENVF; $S/x151-push.sh $ENVF`, Bash timeout 600,000 ms), so that the
primed and seeded shard is on `$PBR` before the long run. It must print `pushed <commit>`; on
`nothing new` or a failure, stop and report.

## Launch

Write the launcher once:

```bash
. $ENVF
cat > $S/x151-iw-s$I.run.sh <<EOF
#!/bin/bash
. $ENVF; cd \$R; echo \$\$ > \$PIDF; rm -f \$DONE
\$PY -u -m tests.canonical.\$DIR.regenerate --shard \$I/4 --output \$O --jobs \$J >> \$LOG 2>&1
echo \$? > \$DONE
EOF
chmod +x $S/x151-iw-s$I.run.sh
```

Start it as a tracked background Bash task (`run_in_background`, timeout 7,200,000 ms):
`/tmp/claude-0/x151-iw-s<i>.run.sh`. The log must show
`cleverly-inverse-weight-calibration/properties: reusing N checkpointed replicates` with `N` at
least the table's property seed: 17,395, 16,437, 16,125 and 16,125 for shards 1 to 4. Shard 4
logs the primary's 1,000 on its own `…/primary: reusing` line, after its property phase. If `N`
is far lower, the seed did not land: stop the launcher by its PID and report.

## Poll

Each check is one foreground call, with the Bash timeout at 600,000 ms:

```bash
. $ENVF; $PY $PLANS/tools/wait_run.py --pid "$(cat $PIDF)" --log $LOG --done-file $DONE \
  --progress-cmd "find $O/checkpoints -path '*/properties/*.pkl.gz' | wc -l" \
  --checkpoint-cmd "$S/x151-push.sh $ENVF" --checkpoint-every 8 --max-minutes 9
```

The call prints one line and returns within about 9 minutes, pushing the checkpoints itself. The
progress number counts this shard's finished property keys, up to 27,375.

- `running`: call again at once.
- `finished`: go to [Finish](#finish-every-shard).
- `stopped`: the 2-hour limit or a kill ended the launcher. Go to [Relaunch](#relaunch).
- `ckpt-failed`: run `. $ENVF; $S/x151-push.sh $ENVF` by hand to see the error, fix what is
  local (for example the git identity), and keep polling. If pushes still fail an hour later,
  message the X151 thread once with the error and keep the run going.

**Rate check.** One hour after launch, compare the progress gain with 660 keys, which is the Q1
rate of 11 keys a minute. If the gain is below 440, the shard is on track to finish more than 50%
late. Tell the X151 thread once, and keep running.

## Relaunch

**After the 2-hour limit** (the machine did not restart, and `$O` is intact):

```bash
. $ENVF
pgrep -f "tests.canonical.$DIR.regenerate" && echo "a driver is still alive: wait for it, never start a second"
[ -z "$(git -C $R status --porcelain)" ] || echo "tree not clean: stop and report"
```

If neither line printed, start the launcher again as a background task, then poll.

**After a machine restart** (`/tmp/claude-0` is empty), redo set-up steps 1 to 4, then restore
this shard's `--output` from its plans branch to the same path. Write the launcher again
([Launch](#launch)) and start it:

```bash
. $ENVF
rm -rf $STAGE $IDX && mkdir -p $STAGE
git -C $PLANS fetch -q origin $PBR && git -C $PLANS archive FETCH_HEAD $Q $LQ | tar -x -C $STAGE && cp $STAGE/$LQ $LOG
ls -A $O; find $O/checkpoints -path '*/properties/*.pkl.gz' | wc -l
```

If `$PBR` does not exist yet, or holds no `shard.json`, run [Prime and seed](#prime-and-seed-once-per-shard-while-oshardjson-does-not-exist) instead.
Never point a shard at a new `--output` path, never pass `--fresh`, and never edit `shard.json`.

## Finish (every shard)

The shard is finished when `$DONE` exists. Then:

```bash
. $ENVF; echo "rc=$(cat $DONE)"; tail -n 5 $LOG
$PY -c "import json; r=json.load(open('$O/shard.json')); print(r['shard'], 'complete', r['complete'], 'keys', r['keys'], 'seconds', r['seconds'], 'invocations', len(r['runs']))"
$S/x151-push.sh $ENVF; git -C $PLANS ls-remote origin $PBR
```

- **`rc=0` and `complete True`:** the final push carries the complete shard. IW-2, IW-3 and IW-4
  report ([Report](#report)) and stop. IW-1 goes on to the merge.
- **`rc` other than 0, or `complete False`:** push what exists, then report the traceback (the
  last 40 log lines). Do not rerun.

## Merge (IW-1 only)

1. **Wait for the other shards.** Check every few minutes, in foreground calls of at most 9
   minutes (Bash timeout 600,000 ms), until shards 2, 3 and 4 each show `complete True`:

```bash
. $ENVF; for k in 1 2 3; do
  for i in 2 3 4; do b=claude/x151-post-inverse_weight_calibration-s$i
    git -C $PLANS fetch -q origin $b 2>/dev/null && git -C $PLANS show FETCH_HEAD:rows/X151/fixes/regen/post/inverse_weight_calibration/shard-$i/shard.json \
      | $PY -c "import json,sys; r=json.load(sys.stdin); print($i, 'complete', r['complete'])" || echo "$i not pushed yet"
  done; sleep 150; done
```

   If the X151 thread tells you that a shard failed, stop waiting and do what it says.

2. **Set up the merge.** The merge runs in IW-1's tmle worktree `$R`. Check that the tree is still
   clean at `RUN` (set-up step 3), then fetch the four complete shards:

```bash
. $ENVF; M=$S/x151-iw-merge; OM=$S/x151-iw-merge-out
rm -rf $M $OM && mkdir -p $M $OM
for i in 1 2 3 4; do
  git -C $PLANS fetch -q origin claude/x151-post-inverse_weight_calibration-s$i
  git -C $PLANS archive FETCH_HEAD rows/X151/fixes/regen/post/inverse_weight_calibration/shard-$i | tar -x -C $M --strip-components=6
done
for i in 1 2 3 4; do $PY -c "import json; r=json.load(open('$M/shard-$i/shard.json')); assert r['complete'] and r['key'].startswith('$KEY12') and r['head']=='$RUN', r['shard']; print(r['shard'], 'ok')"; done
rm -rf $HOME/.cache/cleverly/runs/inverse-weight-calibration/$KEY12   # the merge refuses a non-empty run scratch
```

3. **Run the merge.** Write the launcher and start it as a background task (timeout 7,200,000 ms):

```bash
. $ENVF
cat > $S/x151-iw-merge.run.sh <<EOF
#!/bin/bash
. $ENVF; cd \$R; echo \$\$ > $S/x151-iw-merge.pid; rm -f $S/x151-iw-merge.rc
\$PY -u -m tests.canonical.\$DIR.regenerate --merge $S/x151-iw-merge/shard-1 $S/x151-iw-merge/shard-2 $S/x151-iw-merge/shard-3 $S/x151-iw-merge/shard-4 --output $S/x151-iw-merge-out --jobs \$J >> $S/x151-iw-merge.log 2>&1
echo \$? > $S/x151-iw-merge.rc
EOF
chmod +x $S/x151-iw-merge.run.sh
```

   Poll it with the same `wait_run.py` call, using `--pid "$(cat $S/x151-iw-merge.pid)"`,
   `--log $S/x151-iw-merge.log` and `--done-file $S/x151-iw-merge.rc`. Leave out
   `--checkpoint-cmd` and `--progress-cmd`.

   If the merge stops before `x151-iw-merge.rc` exists, restore the tree to `RUN` with
   `git -C $R checkout -- tests/canonical/$DIR && git -C $R clean -fdq tests/canonical/$DIR`.
   Then check that `git -C $R status --porcelain` is empty, and redo steps 2 and 3. The merge
   fits nothing, so a repeat gives the same files.

4. **Commit and push the record**, as produced, red or green:

```bash
. $ENVF; echo "rc=$(cat $S/x151-iw-merge.rc)"; tail -n 30 $S/x151-iw-merge.log
git -C $R status --short | head
git -C $R add -A tests/canonical/$DIR && git -C $R commit -q -m "Regenerate inverse_weight_calibration at $RUN (X151 post-release, 4 shards)" \
  && git -C $R push -q origin HEAD:$BR && git -C $R log --oneline -1
```

   A red verdict or a failed gate is committed and pushed the same way, and then reported. If
   the merge exits non-zero and writes no artifacts, commit nothing. Report the refusal or the
   traceback.

## Report

Send one message to the X151 thread `cmsg_013CscbJrJhves7imeu355zqK4qysP7NHDfcEpbg2dn886`:

- **IW-2, IW-3 and IW-4,** when the shard finishes or fails:
  - the shard and its plans branch, with the last pushed commit;
  - `rc`, and `shard.json`'s `complete`, `keys`, `seconds` and invocations;
  - the seeded count;
  - `nproc --all`, the wall time and the number of relaunches;
  - the last 5 log lines, or the traceback.
- **IW-1,** once, after the merge:
  - shard 1's figures, as above;
  - the merge's `rc`;
  - the tmle branch `claude/x151-post-inverse_weight_calibration` and its commit;
  - the verdict and any failed gate, as `run.log` states them;
  - the last 30 lines of the merge log.

  If shard 1 fails, report that and do not merge.

Do not interpret the results; the row thread reads them.

## Scratch

Scratch: `/tmp/claude-0/x151-iw-*` (env, logs, stage, seed, index, merge folders) and
`$HOME/.cache/cleverly/runs/inverse-weight-calibration/` (merge only). After the X151 thread
confirms receipt, or 24 hours after your report (everything is pushed by then), delete them:

```bash
. $ENVF; git -C $CTMLE worktree remove --force $R; git -C $CTMLE worktree prune
rm -rf $S/x151-iw-* $HOME/.cache/cleverly/runs/inverse-weight-calibration
```

Keep the plans branches `claude/x151-post-inverse_weight_calibration-s1` to `-s4`. The row thread
deletes them after the records PR merges.
