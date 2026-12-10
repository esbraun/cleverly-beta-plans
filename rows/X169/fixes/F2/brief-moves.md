# X169-F2 runner brief: old-vs-new SurvivalCTMLE selection-move comparison

PRIORITY: fix study (audit row X169, gates release 0.2.11).

Run-only. Do not change code, the script, thresholds, seeds or cells, and do not rerun a
finished chunk to change a result. Report once, at the end or on a failure you cannot recover
from, to the thread "Implement X169 survival C-TMLE fixes"
(cmsg_01SGEzGjUnRawkmyRzYxJfL95Pn4k4gDb1qLEMZAaDHnsW).

## What runs

[`probes/compare_moves.py`](probes/compare_moves.py) refits the `survival-ctmle` study's
`SurvivalCTMLE` arm on every replicate (7 gated cells x 1,600 and 10 reported cells x 400 =
15,200 fits) in two cleverly-tmle trees, and records each fit's selection. Its docstring
declares the verdict. Opus-medium design review done; its findings are applied.

| run | tree | out | fits |
| --- | --- | --- | --- |
| old | `4b50873de94cbe4dd3f7d6e39c4c5cadf49bfef4` (main before F2) | `$O/old` | 15,200 |
| new | `4934a8ef2a1286320db09316615f233b08ea8e3d` (F2 branch) | `$O/new` | 15,200 |
| null control | old, `--cap 25` | `$O/null` | 425 |
| multi-block witness | new, `--cap 25 --block-rows 512` | `$O/blocks` | 425 |

About 7 s per fit per core, so about 60 core-hours in all; wall is about 60 / `nproc --all`
hours. Old and new run on the same machine and the same virtual environment: do not split them
across runners.

Scratch: `/tmp/x169-moves` (both worktrees, the venv, outputs and logs; deleted at the end).

## Setup

```bash
OLD=4b50873de94cbe4dd3f7d6e39c4c5cadf49bfef4
NEW=4934a8ef2a1286320db09316615f233b08ea8e3d
SCRATCH=/tmp/x169-moves && O=$SCRATCH/out && mkdir -p $SCRATCH $O
cd /home/user/cleverly-tmle && git fetch origin main claude/project-thread-67n30p
git worktree add -f $SCRATCH/old $OLD && git worktree add -f $SCRATCH/new $NEW
cd $SCRATCH/old && uv venv --python 3.13 && uv sync --locked --extra dev
PY=$SCRATCH/old/.venv/bin/python
cd /home/user/cleverly-beta-plans && git fetch origin claude/project-thread-67n30p
git checkout -B claude/x169-f2-moves origin/claude/project-thread-67n30p
S=/home/user/cleverly-beta-plans/rows/X169/fixes/F2/probes/compare_moves.py
# checkpoint worktree (never the running trees)
git worktree add -f -B claude/x169-f2-moves-ckpt $SCRATCH/ckpt origin/claude/project-thread-67n30p
```

`uv sync` in the old worktree leaves it clean (`.venv` is ignored); the script refuses a dirty
tree. Both trees use that one venv: the script binds each run's imports to its `--tree` and
checks it did.

## Command (resumable)

```bash
J=$(nproc --all)
cat > $SCRATCH/run.sh <<EOS
set -e
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
cd /tmp
$PY $S run --tree $SCRATCH/old --out $O/old --jobs $J
$PY $S run --tree $SCRATCH/new --out $O/new --jobs $J
$PY $S run --tree $SCRATCH/old --out $O/null --jobs $J --cap 25
$PY $S run --tree $SCRATCH/new --out $O/blocks --jobs $J --cap 25 --block-rows 512
set +e
$PY $S compare $O/old $O/new --tree $SCRATCH/new --report $O/comparison.md; echo "comparison exit \$?" >> $O/exits.txt
$PY $S compare $O/old $O/null --tree $SCRATCH/new --cap 25 --report $O/null.md; echo "null exit \$?" >> $O/exits.txt
$PY $S compare $O/old $O/blocks --tree $SCRATCH/new --cap 25 --report $O/blocks.md; echo "blocks exit \$?" >> $O/exits.txt
$PY $S selftest $O/old --tree $SCRATCH/new --report $O/selftest.md; echo "selftest exit \$?" >> $O/exits.txt
touch $SCRATCH/DONE
EOS
nohup bash $SCRATCH/run.sh > $SCRATCH/run.log 2>&1 &
echo $! > $SCRATCH/pid
```

Each run writes one CSV per chunk of 25 replicates and skips chunks already written. The
expected chunk counts are 608 for old and new, 17 for null and blocks (1,250 in all).

## Keep the session active; checkpoints

Never end the turn mid-run: cloud runner machines restart when a session sits idle. Each check is
one foreground call, with the Bash timeout at `3300000`:

```bash
python /home/user/cleverly-beta-plans/tools/wait_run.py --pid $(cat $SCRATCH/pid) \
  --log $SCRATCH/run.log --done-file $SCRATCH/DONE --max-minutes 50 --checkpoint-every 60 \
  --progress-cmd "ls $O/*/*.csv 2>/dev/null | wc -l" \
  --checkpoint-cmd "mkdir -p $SCRATCH/ckpt/rows/X169/fixes/F2/compare/ckpt && cp -r $O/. $SCRATCH/ckpt/rows/X169/fixes/F2/compare/ckpt/ && cd $SCRATCH/ckpt && git add -A rows/X169/fixes/F2/compare/ckpt && (git diff --cached --quiet || git commit -qm 'X169-F2 moves: checkpoint') && git push -q -u origin claude/x169-f2-moves-ckpt"
```

If the long timeout is refused, or the session paused during a check, use `--max-minutes 9`
with timeout `600000` and say so in the report. If a push fails server-side ("commit_refs"),
push the files through the REST git data API (plans `guide/environment.md`).

After a restart: redo Setup (the worktrees and venv may be gone), restore finished chunks with
`git -C /home/user/cleverly-beta-plans fetch origin claude/x169-f2-moves-ckpt` and copy
`rows/X169/fixes/F2/compare/ckpt/` of that branch into `$O/` (keep each run's `tree.json`), then
relaunch the same Command. The script refuses a directory whose recorded tree, commit or
environment differs: if it refuses, report it rather than deleting chunks.

## At the end

`$O/exits.txt` should read `comparison exit 0|1|2`, `null exit 0`, `blocks exit 0|1|2`,
`selftest exit 0`. Then, on `claude/x169-f2-moves`:

```bash
D=/home/user/cleverly-beta-plans/rows/X169/fixes/F2/compare && mkdir -p $D
cp $O/comparison.md $O/null.md $O/blocks.md $O/selftest.md $O/exits.txt $D/
tar -C $O -czf $D/records.tar.gz old new null blocks
cd /home/user/cleverly-beta-plans && git add -f rows/X169/fixes/F2/compare
git commit -m "X169-F2: selection-move comparison results" && git push -u origin claude/x169-f2-moves
```

Open a plans PR "X169-F2 selection-move comparison results" from `claude/x169-f2-moves` (if PR
creation fails, report the branch). Report once to the X169 implementation thread: the four
exit codes, the verdict line of each report, the "Identity columns" and "Estimates" sections of
`comparison.md`, the cores used and the wall time. Then delete `$SCRATCH` (remove the worktrees
with `git worktree remove --force` first) and the `claude/x169-f2-moves-ckpt` branch.
