# X310 runner brief 1: controls, correctly specified cells and reported cells

Rev 2, 2026-12-22. Study `two-fold-single-split`, stage 1 of 3. Rev 1 (`claude/x310-run-1`) stopped on a sample that the
library refuses. The driver now records it as a failed fit. Nothing drawn under rev 1 is reused.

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

**Checkpoint branch.** plans `claude/x310-run-2-ckpt`. The first runner to push creates it from `main`.

**Shards.** Four runners, one shard each: `1/4`, `2/4`, `3/4`, `4/4`. Never start the same shard twice,
on any machine.

**Scratch:** `/home/user/x310-run` (output), the worktree `/home/user/x310-ckpt`, and the files
`/home/user/x310-env.sh`, `x310-ckpt.sh`, `x310-stage.sh`, `x310-shard.log*` and `x310-shard.pid` beside
them. Delete all of them at the end ("Finish").

## Placement

**Claude Cloud, four 4-core sessions** (guide/studies.md, "Where a study runs", option 1).

| part | draws | CPU-h at the measured rate |
| --- | --- | --- |
| controls, `tmle:ad` | 6,000 | 70 |
| controls, five `cs` cells and `sdr:present` | 14,000 each | 9 |
| gated `cs` cells, first look | 12,000 each | 10 |
| reported cells | 12,000 each | 9 |
| **total** | | **about 98** |

The rate is from smokes on a 4-core Claude Cloud session with 4 jobs on 2026-12-22. Each shard is about
25 CPU-h: 6 to 7 hours of run on 4 cores, and **about 8 hours to a pushed result** with setup. All four
run at once.

## Only if you ran rev 1

Check that no process of your rev 1 run is left. Then remove your own rev 1 files, and nothing else:

```bash
rm -rf /home/user/x310-run /home/user/x310-shard.log* /home/user/x310-shard.pid
git -C /home/user/cleverly-beta-plans worktree remove --force /home/user/x310-ckpt
git -C /home/user/cleverly-beta-plans branch -D x310-run-1-ckpt
```

## Setup (and again after any restart)

```bash
i=1   # runner 2: i=2, runner 3: i=3, runner 4: i=4
cat > /home/user/x310-env.sh <<EOF
export i=$i
export REPO=/home/user/cleverly-tmle
export PLANS=/home/user/cleverly-beta-plans
export PY=/home/user/cleverly-tmle/.venv/bin/python
export RUN=/home/user/x310-run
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
git -C $PLANS fetch -q origin claude/x310-run-2-ckpt:refs/remotes/origin/claude/x310-run-2-ckpt || true
B=origin/main
git -C $PLANS rev-parse -q --verify origin/claude/x310-run-2-ckpt && B=origin/claude/x310-run-2-ckpt
[ -d /home/user/x310-ckpt ] || git -C $PLANS worktree add -q --no-track -B x310-run-2-ckpt /home/user/x310-ckpt $B
```

An error from the second fetch only means that no runner has pushed yet.

```bash
cat > /home/user/x310-ckpt.sh <<'EOF'
set -e
source /home/user/x310-env.sh
cd /home/user/x310-ckpt
D=ckpt/x310-run-2/shard-$i
mkdir -p $D
for s in control cs-1 reported; do
  if [ -d $RUN/$s ]; then mkdir -p $D/$s; cp -a $RUN/$s/. $D/$s/; fi
done
find $D -name "*.partial" -delete
git add -f --sparse $D
git diff --cached --quiet || git commit -qm "X310 run 2 checkpoint: shard $i"
for try in 1 2 3 4; do
  if git ls-remote --exit-code origin refs/heads/claude/x310-run-2-ckpt > /dev/null; then
    git pull -q --no-rebase --no-edit origin claude/x310-run-2-ckpt
  fi
  if git push -q origin HEAD:refs/heads/claude/x310-run-2-ckpt; then exit 0; fi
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
$PY -m tests.studies.two_fold_run draw --stream control --shard $i/4 --output $RUN/control --jobs $J
$PY -m tests.studies.two_fold_run draw --cells cs --look 1 --shard $i/4 --output $RUN/cs-1 --jobs $J
$PY -m tests.studies.two_fold_run draw --stream reported --shard $i/4 --output $RUN/reported --jobs $J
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
- A chunk is 10 draws of `tmle:ad` or 250 draws of another cell. Files appear in cell order within a stage.

**After a restart, or on `stopped`.**
1. Read `tail -30 /home/user/x310-shard.log`. A line that starts with `refused:`, or a Python traceback, is
   a **STOP**: report it with those lines and do not relaunch.
2. Otherwise run the setup again.
3. If `$RUN` lacks files that the checkpoint branch has, restore them:
   `cd /home/user/x310-ckpt && git pull -q --no-rebase --no-edit origin claude/x310-run-2-ckpt && cp -a ckpt/x310-run-2/shard-$i/. $RUN/`.
4. Launch again with the same command. A chunk that exists is never refitted, and a finished stage
   ends at once.

**Rate check.** One hour after launch, compare with 25 CPU-h a shard. The log prints CPU-seconds per
chunk: a `tmle:ad` control chunk should take about 420. If the shard would end more than 50% later than 8
hours, tell the row thread and keep running.

## Finish

1. When `all-done` exists, run `bash /home/user/x310-ckpt.sh` once more. Check that the pushed branch holds
   `run.json` and `done.json` under each of `control`, `cs-1` and `reported` of your shard, and as many
   `.parquet` files as `$RUN`.
2. Report to the row thread: the shard, the file count, the checkpoint commit, the wall time, the
   CPU-hours (the sum of the log's CPU-seconds) and the last 5 log lines.
3. Then clean up: `git -C $PLANS worktree remove --force /home/user/x310-ckpt`,
   `git -C $PLANS branch -D x310-run-2-ckpt`, and `rm -rf` of each scratch path named at the top.

## What follows (row thread)

`read` on the four shards at the pinned commit. Then stage 2: the adaptive cells' first looks, with the
second look of any `cs` cell that needs one. Then stage 3: the adaptive second looks. Each gets its own brief.

| later part | CPU-h |
| --- | --- |
| second looks of the `cs` cells | at most 30 |
| adaptive first looks: `tmle` 67, `ltmle` 142, `sdr` 242, `ipsi` 219, `blip` 272 | about 940 |
| adaptive second looks, if two folds stop for `ltmle`, `sdr` and `ipsi`, as the pilot suggests | about 1,950 more |
| adaptive second looks, if nothing stops | about 2,500 more |

The plan's figures (580 for the first looks, 1,930 to 2,310 in all) used the pilot's rate, about two thirds
of today's CPU-seconds a draw, and `ipsi:ad`'s first look has grown from 2,500 to 4,000 draws. Four cloud
runners would take about 59 hours each on the adaptive first looks, over the 24-hour limit, so stage 2
goes to the local queue or to Google. Stage 1 gives the row thread the rate to choose with.
