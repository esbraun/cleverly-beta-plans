# X310 runner brief 5: eleven repeats of the two-fold split for `TMLE` and `LTMLE`

Rev 1, 2026-12-23. Study `two-fold-single-split`, conditional stage, first part. The declaration runs it for an estimator whose two-fold
outcome is "K defect" or "not shown to cover": one fit with two folds and `repeats=11` on the first-look draws.

**Runner:** Sonnet 5.6 (`claude-sonnet-5-6`), medium effort, run-only.

**Rules.**
- Never change code, thresholds, seeds, cells, draw counts, tests or artifacts. Never rerun anything to
  change a result.
- You may commit the files this run writes and push them to the checkpoint branch, without a further
  OK. Nothing else is committed and no PR is opened.
- Do not read the verdicts. The row thread runs the `read` stage.
- Report to the thread "Build two-fold coverage study (X310)" once, when your shard finishes or stops
  for good. Send nothing about checkpoints.
- Both repos are public: put no credentials, account details or personal details in a commit or a log.

**PIN.** cleverly-tmle branch `claude/x310-run-2`, commit `feec0717c49d73530bb4b739d3d995f65c5f2300`.
Nobody pushes to that branch.

**Checkpoint branch.** plans `claude/x310-repeat-ckpt`. The first runner to push creates it from `main`.

**Shards.** Four runners, one shard each: `1/4`, `2/4`, `3/4`, `4/4`. Never start the same shard twice,
on any machine.

**Scratch:** `/home/user/x310-run` (output), the worktree `/home/user/x310-ckpt`, and the files
`/home/user/x310-env.sh`, `x310-ckpt.sh`, `x310-stage.sh`, `x310-shard.log*` and `x310-shard.pid` beside
them. Delete all of them at the end ("Finish").

## Placement

**Claude Cloud, four 4-core sessions** (guide/studies.md, "Where a study runs", option 1).

| cell | draws | CPU-h at eleven times the measured two-fold fit |
| --- | --- | --- |
| `tmle:cs`, `ltmle:cs` | 12,000 each | 3 |
| `tmle:ad` | 5,000 | 42 |
| `ltmle:ad` | 4,000 | 84 |
| **total** | | **about 128** |

Each shard is about 32 CPU-h. Earlier sessions did about 4 CPU-h an hour, so a shard takes about 8 hours, and **about 9 hours to a
pushed result**. All four run at once.

## Setup (and again after any restart)

```bash
i=1   # runner 2: i=2, runner 3: i=3, runner 4: i=4
cat > /home/user/x310-env.sh <<EOF
export i=$i
export REPO=/home/user/cleverly-tmle
export PLANS=/home/user/cleverly-beta-plans
export PY=/home/user/cleverly-tmle/.venv/bin/python
export RUN=/home/user/x310-run
export READING=/home/user/x310-ckpt/rows/X310/readings/stage-3-tmle.json
export PYTHONPATH=src:.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
EOF
source /home/user/x310-env.sh
cd $REPO && git fetch -q origin claude/x310-run-2:refs/remotes/origin/claude/x310-run-2
git checkout -q -B claude/x310-run-2 --track origin/claude/x310-run-2
uv sync --locked --python 3.13 --extra dev --extra study
git rev-parse HEAD '@{u}'
git status --short
nproc --all
mkdir -p $RUN
$PY -c "import catboost, cleverly, sklearn; print(cleverly.__version__, sklearn.__version__, catboost.__version__)"
```

Fetch branches of cleverly-tmle by name only: a bare `git fetch origin` hangs. Both hashes must be the
pinned commit, `git status` must print nothing, and the last line must be `0.2.11 1.9.1 1.2.10`. Anything
else is a **STOP**: report it and do not run.

```bash
source /home/user/x310-env.sh
git -C $PLANS fetch -q origin main:refs/remotes/origin/main
git -C $PLANS fetch -q origin claude/x310-repeat-ckpt:refs/remotes/origin/claude/x310-repeat-ckpt || true
B=origin/main
git -C $PLANS rev-parse -q --verify origin/claude/x310-repeat-ckpt && B=origin/claude/x310-repeat-ckpt
[ -d /home/user/x310-ckpt ] || git -C $PLANS worktree add -q --no-track -B x310-repeat-ckpt /home/user/x310-ckpt $B
```

An error from the second fetch only means that no runner has pushed yet. `ls -l $READING` must show the file.

```bash
cat > /home/user/x310-ckpt.sh <<'EOF'
set -e
source /home/user/x310-env.sh
cd /home/user/x310-ckpt
D=ckpt/x310-repeat/shard-$i
mkdir -p $D
for s in repeat; do
  if [ -d $RUN/$s ]; then mkdir -p $D/$s; cp -a $RUN/$s/. $D/$s/; fi
done
find $D -name "*.partial" -delete
git add -f --sparse $D
git diff --cached --quiet || git commit -qm "X310 repeat checkpoint: shard $i"
for try in 1 2 3 4; do
  if git ls-remote --exit-code origin refs/heads/claude/x310-repeat-ckpt > /dev/null; then
    git pull -q --no-rebase --no-edit origin claude/x310-repeat-ckpt
  fi
  if git push -q origin HEAD:refs/heads/claude/x310-repeat-ckpt; then exit 0; fi
  sleep $((try * 10))
done
exit 1
EOF
```

```bash
cat > /home/user/x310-stage.sh <<'EOF'
set -e
source /home/user/x310-env.sh
cd $REPO
J=$(nproc --all)
$PY -m tests.studies.two_fold_run draw --stream conditional --cells tmle:cs,ltmle:cs,tmle:ad,ltmle:ad \
  --reading $READING --shard $i/4 --output $RUN/repeat --jobs $J
touch $RUN/all-done
EOF
```

Commit messages end with the attribution lines your session gives: add them to the `-m` text. If
`git push` fails server-side ("commit_refs"), push through the REST git data API (plans
`guide/environment.md`, "Cloud sessions").

## Run

```bash
source /home/user/x310-env.sh
nohup bash /home/user/x310-stage.sh > /home/user/x310-shard.log 2>&1 & echo $! > /home/user/x310-shard.pid
```

The log stays outside the output directories, because the driver refuses an output that holds anything
it did not write.

**Keep the turn going.** A cloud machine restarts when its session sits idle, which kills background
jobs, so never end your turn while the shard runs. Each check is one call with the Bash timeout at
`3300000`:

```bash
source /home/user/x310-env.sh
python $PLANS/tools/wait_run.py --pid $(cat /home/user/x310-shard.pid) \
  --log /home/user/x310-shard.log --done-file $RUN/all-done \
  --progress-cmd "find $RUN -name '*.parquet' | wc -l" \
  --checkpoint-cmd "bash /home/user/x310-ckpt.sh" --checkpoint-every 45 --max-minutes 50
```

- `running`: call it again.
- `ckpt-failed`: run `bash /home/user/x310-ckpt.sh` by hand to see why, then go on.
- If the long timeout is refused, or the session paused during a check, use `--max-minutes 9` and
  `--checkpoint-every 8` with timeout `600000`, and say so in the report.
- A log line that starts with `UNEXPECTED` is an error that the driver recorded and went past. Do not stop.
  Send the row thread the first such line at once, and list the others in the final report.
- A shard has 249 chunks: 24 of 250 draws and 225 of 10 draws. Files appear in cell order within a stage.

**After a restart, or on `stopped`.**
1. Read `tail -30 /home/user/x310-shard.log`. A line that starts with `refused:`, or a Python traceback, is
   a **STOP**: report it with those lines and do not relaunch.
2. Otherwise run the setup again.
3. If `$RUN` lacks files that the checkpoint branch has, restore them:
   `cd /home/user/x310-ckpt && git pull -q --no-rebase --no-edit origin claude/x310-repeat-ckpt && cp -a ckpt/x310-repeat/shard-$i/. $RUN/`.
4. Launch again with the same command. A chunk that exists is never refitted, and a finished stage
   ends at once.

**Rate check.** One hour after launch, compare with 32 CPU-h a shard. The log prints CPU-seconds per
chunk: a `tmle:ad` chunk should take about 300 and an `ltmle:ad` chunk about 760. If the shard would end more than 50% later than 9
hours, tell the row thread and keep running.

## Finish

1. When `all-done` exists, run `bash /home/user/x310-ckpt.sh` once more. Check that the pushed branch holds
   `run.json` and `done.json` under `repeat` of your shard, and as many
   `.parquet` files as `$RUN`.
2. Report to the row thread: the shard, the file count, the checkpoint commit, the wall time, the
   CPU-hours (the sum of the log's CPU-seconds) and the last 5 log lines.
3. Then clean up: `git -C $PLANS worktree remove --force /home/user/x310-ckpt`,
   `git -C $PLANS branch -D x310-repeat-ckpt`, and `rm -rf` of each scratch path named at the top.

## What follows (row thread)

`read` on every run so far at the pinned commit, which reads the repeated fit against ten folds once, at level 0.01.
