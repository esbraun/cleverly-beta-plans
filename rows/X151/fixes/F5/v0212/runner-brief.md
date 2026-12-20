# DRAFT: Runner brief for X151-F5 0.2.12 step 5c, the multiplier re-selection run (run-only, Sonnet medium)

> **DRAFT: do not start a runner from this file.** It is pending two things.
>
> - **Eric's card on block C's cap.** The timing smoke projects C at 73.8 core-h at full size, over
>   the plan's 70 (`impl-notes.md`, "Timing smoke"). This draft assumes the card raises C's cap to
>   76 core-h and keeps full size.
> - **The implementation review** of the library branch (`impl-review-1.md` on this branch).
>
> **At finalization:**
>
> - Set `CAPS["C"] = 76.0` in `d2_select.py`; this commit still holds 70.
> - Fill `RUN` and `D2_REV` in set-up step 1 with the reviewed library commit and the plans commit
>   that holds the final harness.
> - Remove this box.

Eric approved the development compute on 2026-12-20: on card O-1 he chose "Go at full size, about
113 core-h". This is a development run. It is not gated, and it registers nothing. The plan is
`plan.md` in this folder: section 5.3 gives the blocks, 5.6 the rule, 5.8 the cost, and section 9
the decided cards.

- **Placement:** Claude Cloud, two runners (shard 0 and shard 1), each with 4 cores, 16 GB and at
  least 4 GB of free disk. The coordinator starts both with this brief, and each runs only its own
  shard.
- **Work:** 165 cells (`d2_select.py cells`) in four blocks, each cell 600 `dev` draws (seeds
  `[5, ...]`, which select) and 600 `held` draws (seeds `[6, ...]`, the held-out forecast). The
  script splits every block into units of 25 draws and gives each shard half of each block by
  cost.

  | block | cells | shard 0 units | shard 1 units | projected core-h (both shards) | cap (both shards) |
  | --- | --- | --- | --- | --- | --- |
  | S (S′) | 37 | 888 | 888 | 12.2 | 26 |
  | W | 10 | 240 | 240 | 2.8 | 11 |
  | H | 4 | 96 | 96 | 1.0 | 8 |
  | C | 114 | 2,736 | 2,736 | 73.8 | **76** (this draft) |

  Each shard runs every block in the order S, W, H, C. The list of units a shard runs is fixed by
  `shard()` from the cell list, so the two shards never share a unit.
- **Each draw** fits once per family and re-runs targeting, the calibration and the interval for
  each variant: `raw`, `known`, `k1`, `k5`, `k10` and `k20` on S and W; `k20`, then `raw`, `k1`,
  `k5` and `k10` on the estimated-g families of C and H. Known-g families fit once. Every candidate
  of plan 5.6 is read inside each fit.
- **Script:** `d2_select.py` at plans commit `D2_REV`, with `../../F18/d1/d1_select.py` from the
  same commit (set-up step 3).
- **Library:** cleverly-tmle `RUN`, on the branch `claude/x151-f5-v0212`.
- **Measured cost (12-20, this harness, a 4-core machine):** about 45 core-h a shard, about
  11-12 hours of wall time on 4 cores. The smoke figures are in `impl-notes.md`.
- **Output:** one file per unit, `out/<sub>/<cell>.<a>-<b>.jsonl`, with `:` in the cell name
  written as `~`. The script gzips a unit to `.jsonl.gz` when its 25 draws are in. A `.gz` file is
  a complete unit and is skipped on resume. A `.jsonl` file is an unfinished unit: it resumes from
  its last whole line, and a torn last line from a kill is dropped.
- **Storage:** about 600 MB of gzip a shard (S 73, W 13, H 4, C 512), in about 3,960 files of at
  most 0.35 MB each. A single hourly push adds about 40-50 MB. The in-progress `.jsonl` files never
  hold more than about 8 units at once (under 50 MB). See [Storage](#storage).
- **Model:** Sonnet 5.5, medium effort.
- **Report:** to the X151 row thread `cmsg_013CscbJrJhves7imeu355zqK4qysP7NHDfcEpbg2dn886`, once,
  at the finish or on a failure ([Report](#report)).

## Rules

- **Run only.**
  - Do not change the script, the library, the code, the seeds, the draw counts, the caps or any
    threshold. Do not edit tests.
  - Do not rerun a draw to change a result. Never delete an output file.
  - You may commit and push the files this run writes, to the plans branch named here, and
    nothing else.
- **Keep the session active for the whole run.**
  - Poll in the foreground with a sleep-and-check call every 8 minutes ([Poll](#poll)).
  - Never end the turn mid-run.
  - A cloud machine restarts when its session sits idle, and the restart kills every process.
- **Expect stops.** A background task ends at its 2-hour limit, and the machine can restart.
  After either, relaunch. The script skips every unit already gzipped and resumes every partial
  one ([Relaunch](#relaunch)).
- **Poll calls run long.** Every poll call sleeps 8 minutes, so call Bash with
  `timeout: 600000`.
- **Push the output at least every hour** to the plans branch `claude/x151-f5-v0212-out-<shard>`
  with `x151-f5-push.sh` (set-up step 4). The poll call does this itself, every 50 minutes. The
  repository ignores `*.gz`, so the push script adds the output with `git add -f`.
- **Use the env file.** Shell variables do not carry from one Bash call to the next, so every
  block below starts with `. $ENVF`.
- **Stop only your own processes.** Stop processes you started, by PID. Never use `pkill -f`.

## The caps and the stop rule

- **Block caps (both shards together):** S 26, W 11, H 8 and C 76 core-h. Each shard gets half of
  each cap. The script counts the core-seconds already in the shard's output. It stops the block
  when its half is spent, writes the units left over to `out/cap-stop-<block>-<shard>.json`, and
  goes on to the next block. A cap stop is a normal outcome: report it. Do not relaunch a block to
  finish it.
- **Step cap:** step 5 may spend 130 core-h in all, including the smoke (0.6, spent) and the fresh
  pilots the row thread runs afterwards (up to 13). Each shard may therefore spend at most
  **58 core-h** over its four blocks. The poll prints the shard's total. If it passes 58, stop the
  driver by its PID, push, and report.
- **No descoping.** This draft runs block C at full size, under card O-1 and the cap card. The
  script's `--descope` option is not used.

## Set-up (on the first start, and again after every restart)

1. Write the env file. Set `SHARD` to 0 or 1, as the coordinator's message says.

```bash
SHARD=0   # or 1
S=/tmp/claude-0; mkdir -p $S; ENVF=$S/x151-f5.env
cat > $ENVF <<EOF
S=$S; ENVF=$ENVF; SHARD=$SHARD; export S
RUN=<reviewed library commit on claude/x151-f5-v0212>
D2_REV=<plans commit holding the final d2_select.py>
CTMLE=/home/user/cleverly-tmle; PLANS=/home/user/cleverly-beta-plans
PBR=claude/x151-f5-v0212-out-$SHARD; BASEREF=main
P=rows/X151/fixes/F5/v0212; P1=rows/X151/fixes/F18/d1
Q=rows/X151/fixes/F5/v0212/out
LQ=rows/X151/fixes/F5/v0212/out/run-$SHARD.log
R=$S/x151-f5-tmle; export R; STAGE=$S/x151-f5-stage; IDX=$S/x151-f5.index
OUT=$S/x151-f5-stage/rows/X151/fixes/F5/v0212/out
SCRIPT=$S/x151-f5-script/rows/X151/fixes/F5/v0212/d2_select.py
LOG=$S/x151-f5.log; PIDF=$S/x151-f5.pid; DONE=$S/x151-f5.rc
PY=/home/user/cleverly-tmle/.venv/bin/python
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=$S/x151-f5-tmle/src:$S/x151-f5-tmle
EOF
```

2. Check the machine and the environment:

```bash
. $ENVF
[ "$(nproc --all)" -ge 4 ] && [ "$(free -g | awk '/Mem:/{print $2}')" -ge 15 ] || { echo "machine too small: stop and report"; exit 1; }
[ "$(df -BG --output=avail /tmp | tail -1 | tr -dc 0-9)" -ge 4 ] || { echo "under 4 GB free disk: stop and report"; exit 1; }
git config --global user.email >/dev/null || git config --global user.email noreply@anthropic.com
git config --global user.name >/dev/null || git config --global user.name Claude
[ -x $PY ] || (cd $CTMLE && uv venv -q && uv pip install -q -e ".[dev]")
$PY -c "import cleverly, sklearn, numpy; print('env ok', sklearn.__version__, numpy.__version__)"
```

3. Make the tmle worktree at `RUN`, and copy the two scripts at `D2_REV` into one tree. The harness
   finds `d1_select.py` from its own path, so the folder layout must be kept.

```bash
. $ENVF
git -C $CTMLE fetch -q origin claude/x151-f5-v0212 && git -C $CTMLE worktree prune
[ -d $R ] || git -C $CTMLE worktree add -q --detach $R $RUN
[ "$(git -C $R rev-parse HEAD)" = "$RUN" ] && [ -z "$(git -C $R status --porcelain)" ] || { echo "tmle worktree not clean at RUN: stop and report"; exit 1; }
git -C $PLANS fetch -q origin claude/x151-f5-v0212-harness 2>/dev/null; git -C $PLANS cat-file -e $D2_REV || { echo "D2_REV missing: stop and report"; exit 1; }
mkdir -p $S/x151-f5-script/$P $S/x151-f5-script/$P1
git -C $PLANS show $D2_REV:$P/d2_select.py > $SCRIPT || { echo "copy failed: stop and report"; exit 1; }
git -C $PLANS show $D2_REV:$P1/d1_select.py > $S/x151-f5-script/$P1/d1_select.py || { echo "copy failed: stop and report"; exit 1; }
grep -q 'CAPS: dict\[str, float\] = {"S": 26.0, "W": 11.0, "C": 76.0, "H": 8.0}' $SCRIPT || { echo "caps differ from this brief: stop and report"; exit 1; }
cd $R && $PY -c "import cleverly, os; assert cleverly.__file__.startswith(os.environ['R'] + '/src'), cleverly.__file__; print('imports from', cleverly.__file__)"
cd $R && $PY -W ignore $SCRIPT cells | wc -l
```

The last line must print 165.

4. Write the push script. It commits `$STAGE/$Q` onto the plans branch `$PBR` through a private
   index, so the plans checkout is untouched. It adds the output by name with `git add -f`,
   because the repository ignores `*.gz`. It never adds a `.tmp` file, which is a gzip being
   written.

```bash
. $ENVF
cat > $S/x151-f5-push.sh <<'EOF'
#!/bin/bash
set -eo pipefail
. "$1"
export GIT_DIR=$PLANS/.git GIT_WORK_TREE=$STAGE GIT_INDEX_FILE=$IDX
mkdir -p "$STAGE/$(dirname "$LQ")"; cp "$LOG" "$STAGE/$LQ"
if git fetch -q origin "$PBR" 2>/dev/null; then base=$(git rev-parse FETCH_HEAD)
else git fetch -q origin "$BASEREF"; base=$(git rev-parse FETCH_HEAD); fi
git read-tree "$base"
(cd "$STAGE" && find "$Q" -type f \( -name '*.jsonl.gz' -o -name '*.jsonl' -o -name '*.json' -o -name '*.log' \) -print0 \
  | xargs -0 -r -n 500 git add -f --)
# A unit gzipped since the last push leaves its .jsonl in the index: drop the stale copy.
git ls-files -- "$Q" | { grep '\.jsonl$' || true; } | while read -r f; do [ -f "$STAGE/$f" ] || git rm -q --cached -- "$f"; done
tree=$(git write-tree)
if [ "$tree" = "$(git rev-parse "$base^{tree}")" ]; then echo "nothing new"; exit 0; fi
c=$(git commit-tree "$tree" -p "$base" -m "X151-F5 0.2.12 step 5c: shard $SHARD checkpoint")
for t in 1 2 3 4 5; do git push -q origin "$c:refs/heads/$PBR" && { echo "pushed $c"; exit 0; }; sleep $((t * 10)); done
echo "push failed"; exit 1
EOF
chmod +x $S/x151-f5-push.sh
```

5. Restore the output already pushed, if the plans branch exists. Gzipped units are taken from the
   branch when they are missing locally. A pushed `.jsonl` file is taken only when there is no
   local `.gz` file for it and the local `.jsonl` file is shorter.

```bash
. $ENVF
mkdir -p $OUT
if git -C $PLANS fetch -q origin $PBR 2>/dev/null; then
  git -C $PLANS ls-tree -r --name-only FETCH_HEAD $Q/ | while read -r f; do
    mkdir -p "$(dirname $STAGE/$f)"
    case $f in
      *.jsonl.gz) [ -f "$STAGE/$f" ] || git -C $PLANS show "FETCH_HEAD:$f" > "$STAGE/$f";;
      *.jsonl)
        [ -f "$STAGE/$f.gz" ] && continue
        n_remote=$(git -C $PLANS show "FETCH_HEAD:$f" | wc -l); n_local=$(cat "$STAGE/$f" 2>/dev/null | wc -l)
        [ "$n_local" -ge "$n_remote" ] || git -C $PLANS show "FETCH_HEAD:$f" > "$STAGE/$f";;
      *.json) [ -f "$STAGE/$f" ] || git -C $PLANS show "FETCH_HEAD:$f" > "$STAGE/$f";;
    esac
  done
fi
echo "units done: $(find $OUT -name '*.jsonl.gz' | wc -l); partial: $(find $OUT -name '*.jsonl' | wc -l)"
```

## Launch

The driver runs blocks S, W, H and C, in that order, for this shard only. Each `run` call stops at
its block's cap share.

```bash
. $ENVF
cat > $S/x151-f5-all.sh <<'EOF'
#!/bin/bash
. "$1"
cd $R
for block in S W H C; do
  $PY -W ignore $SCRIPT run $block $SHARD 2 4 $OUT || exit $?
done
EOF
chmod +x $S/x151-f5-all.sh
rm -f $DONE
nohup bash -c "$S/x151-f5-all.sh $ENVF >> $LOG 2>&1; echo \$? > $DONE" > /dev/null 2>&1 &
echo $! > $PIDF; sleep 5; tail -3 $LOG
```

## Poll

Run this in the foreground every 8 minutes until `$DONE` exists. It pushes when the last push is
more than 50 minutes old. It prints the shard's core-hours so far, which must stay at or under 58.

```bash
. $ENVF
sleep 480
tail -2 $LOG
echo "units done: $(find $OUT -name '*.jsonl.gz' | wc -l); partial: $(find $OUT -name '*.jsonl' | wc -l); size $(du -sh $OUT | cut -f1)"
$PY - <<'PY'
import gzip, json, os, pathlib
total = 0.0
for p in pathlib.Path(os.environ["S"], "x151-f5-stage/rows/X151/fixes/F5/v0212/out").rglob("*.jsonl*"):
    if p.suffix == ".tmp":
        continue
    opener = gzip.open if p.suffix == ".gz" else open
    for line in opener(p, "rt"):
        try:
            total += float(json.loads(line).get("seconds", 0.0))
        except json.JSONDecodeError:
            pass
print(f"shard core-h so far {total / 3600:.2f} (step cap share 58)")
PY
st=$S/x151-f5.pushstamp
if [ ! -f $st ] || [ $(( $(date +%s) - $(stat -c %Y $st) )) -gt 3000 ]; then $S/x151-f5-push.sh $ENVF && touch $st; fi
ls $OUT/cap-stop-*.json 2>/dev/null && echo "cap stop recorded (normal; report it)"
[ -f $DONE ] && echo "finished rc=$(cat $DONE)"
kill -0 $(cat $PIDF) 2>/dev/null && echo running || echo "not running"
```

If the poll prints `not running` and `$DONE` does not exist, the machine or the task stopped:
relaunch.

## Relaunch

After a restart, run the set-up steps 1 to 5 again, then the launch block. If only the task
stopped and the machine did not restart, run the launch block alone. The script skips every
gzipped unit and resumes every partial one. The core-seconds already spent count against the
caps, so a relaunch never buys a block more than its cap.

## Finish

When `$DONE` holds 0, push the output:

```bash
. $ENVF
$S/x151-f5-push.sh $ENVF
git -C $PLANS fetch -q origin $PBR && git -C $PLANS log --oneline -1 FETCH_HEAD
```

Units a cap stop left unfinished stay as `.jsonl` files and are pushed as they are. Do not gzip
them: a `.gz` file reads as a complete unit.

Do not run `select` or `forecast`. They read both shards, and the row thread runs them under the
rule fixed before the run (plan 5.6).

## Storage

The output is about 1.2 GB of gzip over both shard branches: S 146 MB, W 25, H 8 and C 1,024. It
is measured on the smoke's records, 7.5 KB a draw on block C.

- Each file is at most 0.35 MB, and a single push is about 40-50 MB, both well within GitHub's
  limits.
- The total is about sixteen times the F18 D-F18-2 output (74 MB) and adds about 14% to the plans
  repository's pack (8.35 GiB).

**If that total is too large for the plans repository**, the row thread can slim block C's record
before the run, keeping every field `d2_select` reads:

- `select`, `forecast` and the smoke checks read, on block C, only:
  - psi on the k20 record;
  - each record's `sup`, `cp`, `i` and `u` rows `[SE, covered, labelled, concentrated]`;
  - `lab`;
  - each draw's and each family's `seconds` and `error`.
- Plan 5.1 also asks for `se_ic`, `c_fac`, `c_lab` and the final `df`. Keep those on k20.
- The k20 record also stores `lo`, `hi`, `label`, `ref_df`, and `c` (a copy of `c_lab`). Nothing
  reads them: the shipped interval is psi ± t(df)·SE from the shipped `u` row.
  - Dropping them gives 5.6 KB a draw: C about 760 MB, about 0.75 of the size.
  - Also rounding the `u` SE to 4 significant digits, enough for an SE ratio read against 1.20 and
    0.97, gives 4.6 KB a draw: C about 630 MB, about 0.62 of the size.

That is a change to `compact()` in `d2_select.py`, made before `D2_REV` is fixed, never by a
runner.

## Report

Send one message to the row thread with:

- the shard, the plans branch and its last commit, `RUN` and `D2_REV`;
- per block and sub-block, the number of units done and the draws in them;
- each `cap-stop-*.json` file, and how many units it lists;
- the shard's core-hours (the poll's figure);
- `$DONE`'s exit code;
- the number of relaunches, and why each one happened.

On a failure, report the last 40 lines of `$LOG` instead and stop. Keep the scratch under `$S`
until the row thread confirms receipt.
