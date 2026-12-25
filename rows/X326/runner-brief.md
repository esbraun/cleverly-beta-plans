# X326 runner brief: the declared run of `ovb-limit-plain`

Rev 1, 2026-12-24. The design is [plan.md](plan.md) section 5, reviewed in [design-review.md](design-review.md), [design-review-2.md](design-review-2.md) and [design-review-3.md](design-review-3.md). A runner needs this page only.

**Runner:** Sonnet 5.6 (`claude-sonnet-5-6`), medium effort, run-only.

**Rules.**
- Never change code, thresholds, seeds, cells, draw counts, tests or artifacts. Never rerun anything to change a result.
- You may commit the files this run writes and push them to the checkpoint branch, without a further OK. Nothing else is committed and no PR is opened.
- Do not merge the shards and do not read any verdict. The row thread does both.
- Report to the thread "Check new omitted-variable limits in a study [X326]" once, when your last shard finishes or stops for good. Send nothing about checkpoints.
- Both repos are public: put no credentials, account details or personal details in a commit or a log.

**PIN.** cleverly-tmle branch `claude/project-thread-slk783`, commit `d533fa174ac80bd7b4d78de44154090edb96ab26`. Nobody pushes to that branch.

**Checkpoint branch.** plans `claude/x326-run-ckpt`. The first runner to push creates it from `main`.

**Shards.** Eight shards on three runners. Each runner fits its shards one after the other. Never start the same shard twice, on any machine.

| runner | shards | CPU-hours | wall time on 4 cores |
| --- | --- | ---: | ---: |
| 1 | 1, 2, 3 | 35 | 9 h |
| 2 | 4, 5, 6 | 35 | 9 h |
| 3 | 7, 8 (shard 8 also holds the primary phase) | 37 | 9.5 h |

**Scratch:** `/home/user/x326-run` (outputs), the worktree `/home/user/x326-ckpt`, and the files `/home/user/x326-env.sh`, `x326-ckpt.sh`, `x326-stage.sh`, `x326-run.log`, `x326-run.pid`, `x326-pushed`, `x326-new`, `x326-part.tar`, `x326-run.log.ckpt.log` and `x326-run.log.ckpt.stamp` beside them. Delete all of them at the end ("Finish").

## Placement

**Claude Cloud, three 4-core sessions** (guide/studies.md, "Where a study runs", option 1). A timing on the declared commit gives 89 CPU-hours for the property draws, and the primary phase takes about 14 more. That is 105 CPU-hours in all, or about 9.5 hours to the end of the slowest runner. Allow one hour more for setup and the last push. All three run at once.

## Setup (and again after any restart)

```bash
SHARDS="1 2 3"   # runner 2: "4 5 6", runner 3: "7 8"
cat > /home/user/x326-env.sh <<EOF
export SHARDS="$SHARDS"
export REPO=/home/user/cleverly-tmle
export PLANS=/home/user/cleverly-beta-plans
export PY=/home/user/cleverly-tmle/.venv/bin/python
export RUN=/home/user/x326-run
export PYTHONPATH=src:.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
EOF
source /home/user/x326-env.sh
cd $REPO && git fetch -q origin claude/project-thread-slk783:refs/remotes/origin/claude/project-thread-slk783
git checkout -q -B claude/project-thread-slk783 --track origin/claude/project-thread-slk783
git sparse-checkout list > /dev/null 2>&1 && git sparse-checkout add 'tests/canonical/ovb_limit_plain/**' 'tests/canonical/ovb_limit_default_level/**'
uv sync --locked --python 3.13 --extra dev
git rev-parse HEAD '@{u}'
git status --short
nproc --all
mkdir -p $RUN
$PY -c "import cleverly, sklearn; print(cleverly.__version__, sklearn.__version__)"
```

Fetch branches of cleverly-tmle by name only: a bare `git fetch origin` hangs. Both hashes must be the pinned commit, `git status` must print nothing, and the last line must be `0.2.12 1.9.1`. Anything else is a **STOP**: report it and do not run.

```bash
source /home/user/x326-env.sh
git -C $PLANS fetch -q origin main:refs/remotes/origin/main
git -C $PLANS fetch -q origin claude/x326-run-ckpt:refs/remotes/origin/claude/x326-run-ckpt || true
B=origin/main
git -C $PLANS rev-parse -q --verify origin/claude/x326-run-ckpt && B=origin/claude/x326-run-ckpt
[ -d /home/user/x326-ckpt ] || git -C $PLANS worktree add -q --no-track -B x326-run-ckpt /home/user/x326-ckpt $B
```

An error from the second fetch only means that no runner has pushed yet.

A shard writes one file of about 1.2 KB a draw, so the checkpoint script packs the files that it has not pushed yet into one new archive. Git then never holds tens of thousands of files.

```bash
cat > /home/user/x326-ckpt.sh <<'EOF'
set -e
source /home/user/x326-env.sh
touch /home/user/x326-pushed
for s in $SHARDS; do
  [ -d $RUN/shard-$s ] || continue
  D=/home/user/x326-ckpt/ckpt/x326-run/shard-$s
  mkdir -p $D
  cp $RUN/shard-$s/shard.json $D/
  [ -f $RUN/shard-$s/run.log ] && cp $RUN/shard-$s/run.log $D/
  (cd $RUN && find shard-$s/checkpoints -type f -name '*.pkl.gz' | sort) \
    | comm -23 - <(sort /home/user/x326-pushed) > /home/user/x326-new
  if [ -s /home/user/x326-new ]; then
    tar -cf /home/user/x326-part.tar -C $RUN -T /home/user/x326-new
    mv /home/user/x326-part.tar $D/part-$(date -u +%m%d%H%M%S).tar
    cat /home/user/x326-new >> /home/user/x326-pushed
  fi
done
cd /home/user/x326-ckpt
git add -f --sparse ckpt/x326-run
git diff --cached --quiet || git commit -qm "X326 run checkpoint: shards $SHARDS"
for try in 1 2 3 4; do
  if git ls-remote --exit-code origin refs/heads/claude/x326-run-ckpt > /dev/null; then
    git pull -q --no-rebase --no-edit origin claude/x326-run-ckpt
  fi
  if git push -q origin HEAD:refs/heads/claude/x326-run-ckpt; then exit 0; fi
  sleep $((try * 10))
done
exit 1
EOF
```

```bash
cat > /home/user/x326-stage.sh <<'EOF'
set -e
source /home/user/x326-env.sh
cd $REPO
for s in $SHARDS; do
  $PY -m tests.canonical.ovb_limit_plain.regenerate --shard $s/8 --jobs $(nproc --all) --output $RUN/shard-$s
done
touch $RUN/all-done
EOF
```

Commit messages end with the attribution lines your session gives: add them to the `-m` text. If `git push` fails server-side ("commit_refs"), push through the REST git data API (plans `guide/environment.md`, "Cloud sessions").

## Run

```bash
source /home/user/x326-env.sh
setsid nohup bash /home/user/x326-stage.sh >> /home/user/x326-run.log 2>&1 & echo $! > /home/user/x326-run.pid
```

The log stays outside the output folders, because the driver refuses an output that holds anything it did not write.

**First check.** After three minutes the log must hold a line `shard <s>/8: <keys> keys into ...` with **32500 keys** (shard 8: **72500**), and `python -c "import json; r=json.load(open('/home/user/x326-run/shard-<s>/shard.json')); print(r['declared'], r['head'])"` must print `True` and the pinned commit. Anything else is a **STOP**: end your own run with `kill -- -$(cat /home/user/x326-run.pid)`, and report it.

**Keep the turn going.** A cloud machine restarts when its session sits idle, which kills background jobs, so never end your turn while the run goes. Each check is one call with the Bash timeout at `3300000`:

```bash
source /home/user/x326-env.sh
python $PLANS/tools/wait_run.py --pid $(cat /home/user/x326-run.pid) \
  --log /home/user/x326-run.log --done-file $RUN/all-done \
  --progress-cmd "find $RUN -name '*.pkl.gz' | wc -l" \
  --checkpoint-cmd "bash /home/user/x326-ckpt.sh" --checkpoint-every 45 --max-minutes 50
```

- `running`: call it again.
- `ckpt-failed`: run `bash /home/user/x326-ckpt.sh` by hand to see why, then go on.
- If the long timeout is refused, or the session paused during a check, use `--max-minutes 9` and `--checkpoint-every 8` with timeout `600000`, and say so in the report.

**After a restart, or on `stopped`.**
1. Read `tail -30 /home/user/x326-run.log`. A line that starts with `refused:`, or a Python traceback, is a **STOP**: report it with those lines and do not relaunch.
2. Otherwise run the setup again.
3. If `$RUN` lacks files that the checkpoint branch has, restore them and rebuild the list of pushed files:

   ```bash
   source /home/user/x326-env.sh && : "${RUN:?}" && cd /home/user/x326-ckpt
   git pull -q --no-rebase --no-edit origin claude/x326-run-ckpt
   for s in $SHARDS; do
     [ -d ckpt/x326-run/shard-$s ] || continue
     mkdir -p $RUN/shard-$s && cp ckpt/x326-run/shard-$s/shard.json $RUN/shard-$s/
     for t in ckpt/x326-run/shard-$s/part-*.tar; do tar -xf $t -C $RUN; tar -tf $t; done
   done > /home/user/x326-pushed
   ```
4. Launch again with the same command. A draw that exists is never refitted, and a finished shard ends at once.

**Rate check.** One hour after launch, multiply the file count out: a shard should take about 3 (shard 8: 6.5) hours on 4 cores. The fits run in the order of the table below, so the count per hour falls at the large and adaptive fits. If your run would end more than 50% later than the table above says, tell the row thread and keep running.

| fit | C5 | C10 | B5 | B10 | B0 | LC10 | LB10 | LB0 | AC10 | AB10 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| draws a shard | 7,500 | 3,000 | 3,000 | 3,000 | 2,500 | 2,500 | 2,500 | 2,500 | 3,000 | 3,000 |
| CPU-seconds a draw | 0.4 | 0.3 | 0.4 | 0.4 | 0.6 | 0.6 | 0.8 | 0.9 | 3.6 | 5.2 |

## Finish

Start each command block with `source /home/user/x326-env.sh`.

1. When `all-done` exists, run `bash /home/user/x326-ckpt.sh` once more. Check that each `shard.json` of yours on the pushed branch says `"complete": true`, and that `tar -tf` over its archives lists (`| sort -u | wc -l`) as many files as `find $RUN/shard-<s> -name '*.pkl.gz'`.
2. Report to the row thread: the shards, the file counts, the checkpoint commit, the seconds in each `shard.json`, and the last 5 log lines.
3. Then clean up: `git -C $PLANS worktree remove --force /home/user/x326-ckpt`, `git -C $PLANS branch -D x326-run-ckpt`, and `rm -rf` of each scratch path named at the top.

## What follows (row thread)

Restore the eight shards from the branch, `--merge` them at the pinned commit, read the gates, and register the study (plan section 8, step 4). Delete the checkpoint branch once the merged artifacts are pushed. A red adaptive cell runs `ovb_limit_plain_properties.diagnose`.
