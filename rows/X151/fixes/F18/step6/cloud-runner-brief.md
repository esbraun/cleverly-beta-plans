# Runner brief: sparse-arm-support revision F18, the registered run on Claude Cloud (step 7; run-only, Sonnet medium)

> **Launch gate.** This is the fallback route for step 7. `gcp-runner-brief.md` is the first route.
> Launch this brief only when the coordinator says GCP is not used (the monthly VM-hour allowance
> is not raised) and starts the two runner threads with it. Eric approved step 7 as declared
> ("Run as declared, forecast stated", `declaration.md` section 7.5). Both routes run the same
> units on the same seeds at the same commit, so either one gives the registered record
> ([The split](#the-split)).

This is F18 plan step 7, the one registered run, at the sized R of `declaration.md` (section 5).
`guide/studies.md` ("Where a study runs") puts Claude Cloud first when its estimate is under 24
hours; each runner's share here is about 14 to 17 hours on the declaration's basis, and up to
about 24 hours at this brief's smoke rate ([Cost](#cost-wall-time-and-the-caps)).

- **Placement:** Claude Cloud, two runners, **runner 0** and **runner 1**, each with 4 cores,
  16 GB and at least 8 GB of free disk. The coordinator starts both with this brief and tells each
  its runner number. Each runs only its own two shards.
- **Library:** cleverly-tmle (`https://github.com/esbraun/cleverly-tmle`), branch
  `claude/x151-f5-v0212`, commit
  `RUN` = **`0d99f0708cb29cd344fc5cd0d58c24dec888008a`**, the run commit of the GCP brief. The
  driver refuses a dirty tree, another commit, other pins and anything left in `PENDING`.
- **Driver:** `python -m tests.studies.sparse_arm_support`, blocks `core` and `sl`, each with
  `--shard i/4`: the GCP brief's four shards, unchanged. **Runner 0 runs shards 1 and 2; runner 1
  runs shards 3 and 4.** Each runner runs core shard a, core shard b, then sl shard a, sl shard b,
  one after another, each with `--jobs 4`.
- **Cells:** every cell of `CELLS` at its registered R, 194,000 replicates. `core` is every cell
  but the default-learner ones; `sl` is `SL_L0.02_noid` (2,000) and `SL_scale` (400).

  | runner | shard | core units / replicates | core-h (`COST`) | sl units / replicates | sl core-h (`COST`) | out branch |
  | --- | --- | --- | --- | --- | --- | --- |
  | 0 | 1/4 | 261 / 47,800 | 2.9 | 60 / 600 | 28.5 | `claude/x151-f18-step7-out-1` |
  | 0 | 2/4 | 261 / 47,800 | 2.9 | 60 / 600 | 28.5 | `claude/x151-f18-step7-out-2` |
  | 1 | 3/4 | 264 / 48,000 | 2.9 | 60 / 600 | 28.5 | `claude/x151-f18-step7-out-3` |
  | 1 | 4/4 | 264 / 48,000 | 2.9 | 60 / 600 | 28.5 | `claude/x151-f18-step7-out-4` |

  The units per shard are `plan --shards 4 --sl-shards 4` at `RUN`. A complete shard holds 321
  (shards 1 and 2) or 324 (shards 3 and 4) unit files.
- **Seeds:** the study's registered streams, fixed in the code. Pass no seed flags.
- **Output:** shard `i` writes to `$STAGE/rows/X151/fixes/F18/step7/out/shard-<i>`, which the
  driver fills as `<head12>/<cell>/<a>-<b>.npz`, `<head12>` = `0d99f0708cb2`. Each unit is written
  atomically (a temporary file renamed into place) and skipped on a rerun when present. The logs
  go beside it, in `.../step7/out/logs/`, never inside a shard's output.
- **Model:** Sonnet 5.5, medium effort, run-only.
- **Report:** to the X151 row thread `cmsg_013CscbJrJhves7imeu355zqK4qysP7NHDfcEpbg2dn886`, once,
  at the finish or on a failure ([Report](#report)), plus at most one `LATE` note.
- **Scratch:** `/tmp/claude-0/x151-f18*` (the env file, the library worktree and its `.venv`, the
  stage, the gate smoke, the merge, the private indexes). Nothing else is written outside the
  clones.

## The split

The split keeps the GCP route's four shards and gives each runner two of them, so this route and
the GCP route run the same units, on the same draws, into the same branches. The driver code at
`RUN` (`tests/studies/sparse_arm_support.py`) fixes this:

- `units()` cuts each cell into units of `UNITS[kind]` replicates, `[a, b)`, from the cell list
  alone. The shard count does not enter it.
- `shard(units, i, k)` only assigns whole units to a shard (greedy by `COST`, deterministic). With
  `k = 4` both routes get the same four unit lists.
- Replicate `rep` of a cell draws from `SeedSequence([crc32(SEED_PREFIX|cell), rep])`
  (`replicate_seeds`), and its fit `random_state` comes from the same sequence. Neither depends on
  the shard, the runner or the job count.
- `summarize` reads `<head12>/<cell>/*.npz` from one merged folder and refuses mixed HEADs, other
  seed prefixes, other pins and incomplete cells. It does not record a machine or a shard.

So a unit file has the same name and the same draws on either route, and both routes push shard
`i` to `claude/x151-f18-step7-out-<i>`. `--shard i/2` would give the same draws too, but other
unit lists per branch, so it is not used.

## Cost, wall time and the caps

| block | core-h, both runners (`COST` basis) | measured or planning basis | a runner, measured to planning | wall time a runner on 4 cores |
| --- | --- | --- | --- | --- |
| core | 11.4 | 11.4 to 17 (× 1.5) | 5.7 to 8.5 | 1.4 to 2.1 h |
| sl | 114 (SL_scale scaled at 456 s a fit) | 96 at P04 a10's measured 296 s a fit, 114 on `COST` | 48 to 57 | 12 to 14.3 h |

- **A runner, on the declaration's basis:** about 54 to 66 core-h, so **13.4 to 16.4 hours** of
  compute on 4 cores, plus about 0.5 h of set-up and the timing gate, the idle tail at each
  shard's end (under 0.3 h) and the pushes: **about 14 to 17 hours** to a pushed result. Both
  runners run at once, so the run takes about 14 to 17 hours, plus about 0.5 h for the merge.
  The ATT read ran at 0.78 times `COST` on Claude Cloud.
- **The slower case.** This brief's smoke (2026-12-21, a 4-core Claude Cloud container, one job
  at a time) ran `cf` units at 0.22-0.26 s a replicate (`COST` 0.17) and one `SL_L0.02_noid` fit at
  174 s (`COST` 114), about 1.3 to 1.5 times `COST`. At that rate a runner needs about 7.4 to 8.5
  core-h of core, 48 of `SL_L0.02_noid` and 16 to 39 of `SL_scale` (296 to 700 s a fit): 72 to
  96 core-h, **about 18 to 24 hours**. The timing gate's `SL_scale` figure tells which case holds.
- **Total:** about 107 to 131 core-h over both runners on the declaration's basis, up to about 190
  in the slower case, plus 2 × about 0.3 core-h for the timing gate.
- **Timing gate** (before any shard, on each runner): the GCP brief's smoke of the unmeasured
  kinds. If `SL_scale`'s `cpu/rep` is over **700 s**, stop before any shard and report. At 700 s a
  runner needs at most about 96 core-h, under the runner cap.
- **Core cap: 11.4 core-h a runner** (twice its `COST` share of 5.7). The poll prints the core-h of
  the finished core units. If it passes 11.4, stop the run and report.
- **Runner cap: 100 core-h a runner**: the core cap, plus the sl block with `SL_scale` at the
  gate's 700 s and `SL_L0.02_noid` slowed by the same factor (700 / 456). If the poll's total
  passes 100, stop the run and report.
- **Wall cap: 30 hours** from the runner's first launch. If the poll's elapsed passes 30 h, stop
  the run and report.
- **Late check:** from 3 hours after the first launch, if the poll prints `LATE` (projected finish
  over 25.5 h, 1.5 times the 17-hour estimate), message the row thread once with the poll's lines
  and keep running (`guide/studies.md`, "Check at the first checkpoint").

A cap stop is a failure report: push, then report. Do not relaunch after a cap stop.

## Rules

- **Run only.**
  - Do not change the library, the code, the seeds, R, the cells, the shard count, the caps or
    any threshold. Do not edit tests.
  - Do not rerun a unit to change a result. Never delete a unit file. Never pass `--smoke`,
    `--cells`, `--reps` or `--allow-partial` to the run (the timing gate alone uses `--smoke`).
  - You may commit and push the files this run writes to the plans branches named here, and
    nothing else. Never force-push.
- **Keep the session active for the whole run.**
  - Poll in the foreground: one call of the poll script every 5 minutes, with the Bash timeout at
    `600000` ([Poll](#poll)). The script sleeps 5 minutes itself.
  - Never end the turn mid-run, from the first set-up step to the report.
  - A cloud machine restarts when its session sits idle, and the restart kills every process and
    empties `/tmp/claude-0`.
- **Expect stops.** A background job can end at the 2-hour background limit, and the machine can
  restart. After either, relaunch. The driver skips every unit already written, so a shard resumes
  where it stopped and refits only the units that were in flight ([Relaunch](#relaunch)).
- **Push at every poll.** The poll script pushes each of your shards to its plans branch
  `claude/x151-f18-step7-out-<i>` with the push script (set-up step 3). The plans `.gitignore`
  drops `*.npz`, `*.gz` and `*.parquet`, so the push script adds the files with `git add -f`.
- **Use the env file.** Shell variables do not carry from one Bash call to the next, so every block
  below starts with `. $ENVF`. After a restart write it again (set-up step 1).
- **Disk is small.** The push commits through a private index over the plans clone. Never check
  out a plans branch.
- **Stop only your own processes,** by PID, with the stop script. Never `pkill -f`.

## Set-up (on the first start, and again after every restart)

1. Write the env file. Set `RUNNER` to 0 or 1, as the coordinator's message says.

```bash
RUNNER=0   # or 1
S=/tmp/claude-0; mkdir -p $S; ENVF=$S/x151-f18.env
case $RUNNER in 0) SHARDS="1 2";; 1) SHARDS="3 4";; *) echo "RUNNER must be 0 or 1: stop and report"; exit 1;; esac
cat > $ENVF <<EOF
S=$S; ENVF=$ENVF; RUNNER=$RUNNER; SHARDS="$SHARDS"; J=4
RUN=0d99f0708cb29cd344fc5cd0d58c24dec888008a; H12=0d99f0708cb2
CTMLE=/home/user/cleverly-tmle; PLANS=/home/user/cleverly-beta-plans
R=$S/x151-f18-tmle; PY=$S/x151-f18-tmle/.venv/bin/python
STAGE=$S/x151-f18-stage; Q=rows/X151/fixes/F18/step7/out; QL=rows/X151/fixes/F18/step7/out/logs
RES=rows/X151/fixes/F18/step7; RBR=claude/x151-f18-step7-results
PIDF=$S/x151-f18.pid; DPIDF=$S/x151-f18.dpid; DONE=$S/x151-f18.rc
GATE=$S/x151-f18-gate; MERGE=$S/x151-f18-merge
export S R PY STAGE Q QL H12 SHARDS RUNNER
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
EOF
cat $ENVF
```

2. Check the machine, then make the library worktree at `RUN` and its locked environment
   (scikit-learn 1.9.1 from `uv.lock`, Python 3.13; `guide/environment.md`, "Cloud sessions").
   Bash timeout `600000`.

```bash
. $ENVF
[ "$(nproc --all)" -ge 4 ] && [ "$(free -g | awk '/Mem:/{print $2}')" -ge 15 ] || { echo "machine too small: stop and report"; exit 1; }
[ "$(df -BG --output=avail $S | tail -1 | tr -dc 0-9)" -ge 8 ] || [ -d $R ] || { echo "under 8 GB free disk: stop and report"; exit 1; }
git config --global user.email >/dev/null || git config --global user.email noreply@anthropic.com
git config --global user.name >/dev/null || git config --global user.name Claude
git -C $CTMLE fetch -q origin claude/x151-f5-v0212 && git -C $CTMLE worktree prune
[ -d $R ] || git -C $CTMLE worktree add -q --detach $R $RUN
[ "$(git -C $R rev-parse HEAD)" = "$RUN" ] && [ -z "$(git -C $R status --porcelain)" ] || { echo "tmle worktree not clean at RUN: stop and report"; exit 1; }
(cd $R && uv sync -q --frozen --extra dev --python 3.13) || { echo "uv sync failed: stop and report"; exit 1; }
cd $R && $PY -c "import os, sys, sklearn, cleverly; assert sys.version_info[:2] == (3, 13), sys.version; assert sklearn.__version__ == '1.9.1', sklearn.__version__; assert cleverly.__file__.startswith(os.environ['R'] + '/src'), cleverly.__file__; print('env ok', sys.version.split()[0], sklearn.__version__, cleverly.__file__)"
git -C $PLANS fetch -q origin main && echo "plans ok"
```

It must print `env ok 3.13.<x> 1.9.1 .../x151-f18-tmle/src/cleverly/__init__.py` and `plans ok`.

3. Write the scripts: the push script (one shard onto its out branch, through a private index, so
   the plans checkout is untouched), the launcher, the poll and the stop script.

```bash
. $ENVF
cat > $S/x151-f18-push.sh <<'EOF'
#!/bin/bash
# x151-f18-push.sh ENVF SHARD: commit shard SHARD's units and logs onto claude/x151-f18-step7-out-SHARD.
set -eo pipefail
. "$1"; i=$2; PBR=claude/x151-f18-step7-out-$i
export GIT_DIR=$PLANS/.git GIT_WORK_TREE=$STAGE GIT_INDEX_FILE=$S/x151-f18.index-$i
if git fetch -q origin "$PBR" 2>/dev/null; then base=$(git rev-parse FETCH_HEAD)
else git fetch -q origin main; base=$(git rev-parse FETCH_HEAD); fi
git read-tree "$base"
# Only finished units (*.npz; a unit being written is a .tmp<pid> file) and this shard's logs.
(cd "$STAGE" && { find "$Q/shard-$i" -type f -name '*.npz' 2>/dev/null || true; find "$QL" -type f -name "shard-$i-*" 2>/dev/null || true; } \
  | tr '\n' '\0' | xargs -0 -r -n 500 git add -f --)
tree=$(git write-tree)
if [ "$tree" = "$(git rev-parse "$base^{tree}")" ]; then echo "shard $i: nothing new"; exit 0; fi
c=$(git commit-tree "$tree" -p "$base" -m "X151-F18 step 7: shard $i checkpoint (Claude Cloud runner $RUNNER)")
for t in 1 2 3 4 5; do git push -q origin "$c:refs/heads/$PBR" && { echo "shard $i: pushed $c"; exit 0; }; sleep $((t * 10)); done
echo "shard $i: push failed"; exit 1
EOF
cat > $S/x151-f18-run.sh <<'EOF'
#!/bin/bash
# x151-f18-run.sh ENVF: core shard a, core shard b, sl shard a, sl shard b. Skips written units.
. "$1"; cd "$R"; echo $$ > "$PIDF"; rm -f "$DONE"; mkdir -p "$STAGE/$QL"
for i in $SHARDS; do [ -f "$STAGE/$QL/shard-$i-start.txt" ] || date -u +%s > "$STAGE/$QL/shard-$i-start.txt"; done
for blk in core sl; do
  for i in $SHARDS; do
    "$PY" -u -m tests.studies.sparse_arm_support run --output "$STAGE/$Q/shard-$i" --block $blk --shard $i/4 --jobs $J >> "$STAGE/$QL/shard-$i-$blk.log" 2>&1 &
    echo $! > "$DPIDF"; wait $!; rc=$?
    [ $rc -eq 0 ] || { echo $rc > "$DONE"; exit $rc; }
  done
done
echo 0 > "$DONE"
EOF
cat > $S/x151-f18-poll.sh <<'EOF'
#!/bin/bash
# x151-f18-poll.sh ENVF [SECONDS]: sleep, print status and the caps, push every shard, print STATE.
. "$1"; sleep "${2:-300}"; cd "$R"
for i in $SHARDS; do
  for blk in core sl; do "$PY" -m tests.studies.sparse_arm_support status --output "$STAGE/$Q/shard-$i" --block $blk --shard $i/4 2>&1 | tail -1; done
  for f in "$STAGE/$QL/shard-$i-core.log" "$STAGE/$QL/shard-$i-sl.log"; do [ -f "$f" ] && echo "$(basename $f): $(tail -n 1 $f | cut -c1-150)"; done
done
grep -h 'errors [1-9]' "$STAGE/$QL"/shard-*.log 2>/dev/null | cut -c1-150 | sed 's/^/ERRORS: /'
"$PY" - <<'PY'
import math, os, time
from pathlib import Path
import numpy as np
from tests.studies.sparse_arm_support import select, shard, unit_cost, unit_path, units
stage, q, ql = Path(os.environ["STAGE"]), os.environ["Q"], os.environ["QL"]
cpu, done, total, starts = {"core": 0.0, "sl": 0.0}, 0.0, 0.0, []
for i in map(int, os.environ["SHARDS"].split()):
    root = stage / q / f"shard-{i}" / os.environ["H12"]
    for blk in ("core", "sl"):
        for u in shard(units(select(None, blk)), i, 4)[0]:
            total += unit_cost(u)
            p = unit_path(root, *u)
            if p.exists():
                done += unit_cost(u)
                cpu[blk] += float(np.load(p)["cpu"].sum())
    f = stage / ql / f"shard-{i}-start.txt"
    if f.exists():
        starts.append(int(f.read_text()))
core, all_ = cpu["core"] / 3600, (cpu["core"] + cpu["sl"]) / 3600
frac = done / total
elapsed = (time.time() - min(starts)) / 3600 if starts else 0.0
proj = elapsed / frac if frac > 0.02 else math.nan
print(f"runner {os.environ['RUNNER']}: core {core:.2f} core-h (cap 11.4), total {all_:.2f} core-h (cap 100), "
      f"done {frac:.1%} of COST, elapsed {elapsed:.1f} h (cap 30), projected {proj:.1f} h")
if core > 11.4:
    print("CAP core: the core block passed 11.4 core-h")
if all_ > 100:
    print("CAP runner: the runner passed 100 core-h")
if elapsed > 30:
    print("CAP wall: 30 hours since the first launch")
if elapsed >= 3 and proj > 25.5:
    print("LATE: projected finish over 25.5 h")
PY
for i in $SHARDS; do "$S/x151-f18-push.sh" "$1" $i || echo "PUSH FAILED: shard $i"; done
if [ -f "$DONE" ]; then echo "STATE finished rc=$(cat $DONE)"
elif kill -0 "$(cat $PIDF 2>/dev/null)" 2>/dev/null || kill -0 "$(cat $DPIDF 2>/dev/null)" 2>/dev/null; then echo "STATE running"
else echo "STATE stopped"; fi
EOF
cat > $S/x151-f18-stop.sh <<'EOF'
#!/bin/bash
# x151-f18-stop.sh ENVF: stop this runner's launcher, driver and workers, by PID.
. "$1"; L=$(cat "$PIDF" 2>/dev/null); D=$(cat "$DPIDF" 2>/dev/null); K=$(pgrep -P "${D:-1}" | tr '\n' ' ')
kill $L $D $K 2>/dev/null; sleep 5
for p in $L $D $K; do kill -0 $p 2>/dev/null && echo "still alive: $p"; done; echo "stopped: launcher ${L:-none}, driver ${D:-none}, workers ${K:-none}"
EOF
chmod +x $S/x151-f18-push.sh $S/x151-f18-run.sh $S/x151-f18-poll.sh $S/x151-f18-stop.sh; ls $S
```

4. Restore what is already pushed, when a shard's out branch exists (after a restart, or when
   another runner started the shard). Units missing locally are taken from the branch; files
   already on disk are kept.

```bash
. $ENVF; mkdir -p $STAGE/$QL
for i in $SHARDS; do
  if git -C $PLANS fetch -q origin claude/x151-f18-step7-out-$i 2>/dev/null; then
    git -C $PLANS archive FETCH_HEAD $Q | tar -x --skip-old-files -C $STAGE || { echo "restore failed: stop and report"; exit 1; }
  fi
  echo "shard $i: units on disk $(find $STAGE/$Q/shard-$i -name '*.npz' 2>/dev/null | wc -l)"
done
```

## Timing gate (once, before the first launch)

Run it on the first start only. After a relaunch or a restart, do not run it again: its result
stands. It writes to `$GATE`, which is never pushed. Start it:

```bash
. $ENVF; cd $R; rm -rf $GATE; mkdir -p $GATE
nohup bash -c "$PY -u -m tests.studies.sparse_arm_support run --smoke --output $GATE/out --cells SL_scale,scale_n32000,DRTMLE_scale,A3_ATT --reps 2 --jobs $J > $GATE/gate.log 2>&1; echo \$? > $GATE/rc" > /dev/null 2>&1 &
sleep 20; tail -2 $GATE/gate.log
```

Then, with the Bash timeout at `600000`, repeat until it prints `rc=`:

```bash
. $ENVF; sleep 300; tail -3 $GATE/gate.log | cut -c1-150; [ -f $GATE/rc ] && echo "rc=$(cat $GATE/rc)"
```

It takes about 10 to 25 minutes (two `SL_scale` fits in one unit). Then read the gate:

```bash
. $ENVF; grep 'cpu/rep' $GATE/gate.log
v=$(awk '$3 == "SL_scale" && $5 == "cpu/rep" {sub(/s$/, "", $6); print $6}' $GATE/gate.log)
if [ "$(cat $GATE/rc)" = 0 ] && [ -n "$v" ] && awk -v v="$v" 'BEGIN {exit !(v <= 700)}'; then echo "GATE PASSED: SL_scale cpu/rep ${v}s"; else echo "GATE FAILED: SL_scale cpu/rep ${v:-missing}s, rc $(cat $GATE/rc)"; fi
```

- `GATE PASSED`: go to [Launch](#launch).
- `GATE FAILED`: start no shard. Report the four `cpu/rep` lines and stop. Do not change k or the
  job count.

## Launch

```bash
. $ENVF
nohup bash $S/x151-f18-run.sh $ENVF > $S/x151-f18-launch.out 2>&1 &
sleep 45; a=${SHARDS%% *}; head -c 600 $STAGE/$QL/shard-$a-core.log; echo
grep -m1 "'head': '$RUN', 'dirty': False" $STAGE/$QL/shard-$a-core.log | grep -q "'sklearn': '1.9.1'" && echo "provenance ok" || echo "PROVENANCE WRONG: stop and report"
```

The first log line must show `'head': '0d99f0708cb29cd344fc5cd0d58c24dec888008a'`,
`'dirty': False` and `'sklearn': '1.9.1'`, and the check must print `provenance ok`. A
`run guard` line, or `PROVENANCE WRONG`, means stop ([Stop](#stop)) and report.

## Poll

Each check is one foreground call, with the Bash timeout at `600000`:

```bash
. $ENVF; $S/x151-f18-poll.sh $ENVF
```

It sleeps 5 minutes, then prints each shard's `status` line for both blocks (`units n/N`), each
log's last line, any unit with `errors` above 0, the runner's core-hours against the caps, the
push of each shard, and one `STATE` line. Act on what it prints, in this order:

1. `CAP ...`: go to [Stop](#stop), then report.
2. `STATE finished rc=0`: go to [Finish](#finish).
3. `STATE finished rc=<other>`: the driver refused or failed. Push what exists
   (`$S/x151-f18-push.sh $ENVF <i>` for each of your shards), then report the last 40 lines of each
   log. Do not relaunch.
4. `STATE stopped`: go to [Relaunch](#relaunch).
5. `STATE running`: if a `LATE` line is printed for the first time, message the row thread once
   with the poll's output. Then call the poll again at once.

`ERRORS` lines are failed fits inside a unit. The driver counts them as replicates and the gates
read them; they are not a reason to stop. List them in the report.

`PUSH FAILED`: run `. $ENVF; $S/x151-f18-push.sh $ENVF <i>` by hand to see the error, fix what is
local (the git identity, a stale index lock of your own), and keep polling. If the error is
server-side (`commit_refs`), keep polling: the next poll retries. If pushes still fail an hour
later, message the row thread once with the error and keep the run going.

## Relaunch

`STATE stopped` means no launcher or driver of yours is alive and `$DONE` is missing: the
background limit or a kill ended the run.

- **The machine did not restart** (`$ENVF` and `$R` exist): run [Launch](#launch) again.
- **The machine restarted** (`/tmp/claude-0` is empty or `$ENVF` is gone): run set-up steps 1 to 4
  (step 4 restores the pushed units), then [Launch](#launch). Do not rerun the timing gate.

The driver skips every unit already on disk; the log of each block gets a new first line, which
must again show `provenance ok`. Count the relaunches and the reason for each one. Never start a
second launcher while the poll prints `STATE running`.

## Stop

On a cap, a `run guard` line or `PROVENANCE WRONG`:

```bash
. $ENVF; $S/x151-f18-stop.sh $ENVF
for i in $SHARDS; do $S/x151-f18-push.sh $ENVF $i; done
```

It must print `stopped: ...` and no `still alive` line. Then report. Do not relaunch.

## Finish

When the poll prints `STATE finished rc=0`:

```bash
. $ENVF; cd $R
for i in $SHARDS; do for blk in core sl; do $PY -m tests.studies.sparse_arm_support status --output $STAGE/$Q/shard-$i --block $blk --shard $i/4 | tail -1; done; done
for i in $SHARDS; do $S/x151-f18-push.sh $ENVF $i; git -C $PLANS ls-remote origin claude/x151-f18-step7-out-$i; done
```

Every `status` line must read `units N/N` with both numbers equal. If one does not, report it and
stop. Then check whether all four shards are pushed in full and whether the results exist:

```bash
. $ENVF; ready=1
for i in 1 2 3 4; do
  case $i in 1|2) want=321;; 3|4) want=324;; esac
  if git -C $PLANS fetch -q origin claude/x151-f18-step7-out-$i 2>/dev/null; then
    n=$(git -C $PLANS ls-tree -r --name-only FETCH_HEAD $Q/shard-$i/$H12 | grep -c '\.npz$')
  else n=0; fi
  echo "shard $i: $n of $want units pushed"; [ "$n" = "$want" ] || ready=0
done
git -C $PLANS ls-remote --exit-code origin refs/heads/$RBR >/dev/null && { echo "RESULTS EXIST"; ready=0; }
echo "ready=$ready"
```

- `ready=1`: you finished second. Run [Merge](#merge), then report.
- `ready=0` with `RESULTS EXIST`: the other runner merged. Report.
- `ready=0` otherwise: the other runner is still going and merges when it finishes. Report.

## Merge

Only the runner that prints `ready=1` merges. It needs about 1 GB of disk and a few minutes. Bash
timeout `600000`.

```bash
. $ENVF; rm -rf $MERGE && mkdir -p $MERGE/a $MERGE/m/$H12 $MERGE/stage/$RES
for i in 1 2 3 4; do
  git -C $PLANS fetch -q origin claude/x151-f18-step7-out-$i && git -C $PLANS archive FETCH_HEAD $Q/shard-$i/$H12 | tar -x -C $MERGE/a || { echo "archive failed: stop and report"; exit 1; }
  cp -r $MERGE/a/$Q/shard-$i/$H12/. $MERGE/m/$H12/
done
echo "merged units $(find $MERGE/m -name '*.npz' | wc -l) (must be 1290)"
cd $R && $PY -m tests.studies.sparse_arm_support summarize --output $MERGE/m --json $MERGE/stage/$RES/summary.json > $MERGE/stage/$RES/report.txt; echo "summarize rc=$?"
grep '^gates:' $MERGE/stage/$RES/report.txt
```

`merged units` must be 1290 and `summarize rc` 0. `summarize` refuses mixed HEADs, other seeds,
other pins and incomplete cells, so a refusal means a shard is missing or wrong: report the
message and stop. Never use `--allow-partial`. Then push the two files to the results branch,
which must not exist yet:

```bash
. $ENVF
( export GIT_DIR=$PLANS/.git GIT_WORK_TREE=$MERGE/stage GIT_INDEX_FILE=$S/x151-f18.index-results
  git ls-remote --exit-code origin refs/heads/$RBR >/dev/null && { echo "RESULTS EXIST: do not push; report"; exit 0; }
  git fetch -q origin main && base=$(git rev-parse FETCH_HEAD) && git read-tree $base && git add -f -- $RES/summary.json $RES/report.txt
  c=$(git commit-tree $(git write-tree) -p $base -m "X151-F18 step 7: summary.json and report.txt (merged by Claude Cloud runner $RUNNER)")
  git push -q origin $c:refs/heads/$RBR && echo "results pushed $c" )
```

The row thread reviews the results and commits the record to the library branch
`claude/x151-f5-v0212` (`tests/canonical/sparse_arm_support/`). Do not open a PR for it.

## Report

One message to the X151 row thread `cmsg_013CscbJrJhves7imeu355zqK4qysP7NHDfcEpbg2dn886`, at the
finish or on a failure, with:

- the runner, its shards, `RUN`, and each out branch with its last commit (`git ls-remote`);
- the timing gate's four `cpu/rep` lines, with `SL_scale`'s against 700 s;
- each shard's `status` lines for both blocks;
- the units whose log line reports `errors` above 0, with their cells;
- the last poll's `runner ...` line (core-h, total, elapsed);
- the number of relaunches and why each one happened, and whether a `LATE` message went out;
- `ready=` and, if you merged, `merged units`, `summarize`'s `gates:` and `verdict:` line, and the
  results branch's commit.

On a failure, add the last 40 lines of the failing log. Keep the scratch under `/tmp/claude-0`
until the row thread confirms receipt; then
`git -C /home/user/cleverly-tmle worktree remove --force /tmp/claude-0/x151-f18-tmle && rm -rf /tmp/claude-0/x151-f18*`.
