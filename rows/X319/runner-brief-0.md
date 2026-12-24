# X319 runner brief 0: the sizing pilot of `projection-thin-cells`

Rev 1, 2026-12-24. This is a pilot that sets the study's sizes. It is not evidence, and it draws from a seed root of its own.

**Runner:** Sonnet 5.6 (`claude-sonnet-5-6`), medium effort, run-only.

**Rules.**
- Never change code, seeds, cells, counts, tests or artifacts. Never rerun anything to change a result.
- You may commit the files this run writes and push them to the checkpoint branch, without a further OK. Commit nothing else and open no PR.
- Do not interpret the numbers. The row thread reads them.
- Report to the thread "Implement few-row interval correction [X319]" once, when your shard finishes or stops for good. Send nothing about checkpoints.
- Both repos are public: put no credentials, account details or personal details in a commit or a log.

**PIN.** cleverly-tmle commit `d36fd988253b916a255d815c005e8786d17f7cae`, on the branch `claude/project-thread-95tudv`. The branch can move on. The commit cannot, so check out the commit itself.

**Program.** `rows/X319/sizing/sizing.py` of plans `main`.

**Checkpoint branch.** plans `claude/x319-sizing-ckpt`. The first runner to push creates it from `main`.

**Shards.** Two runners, one shard each: `0/2` and `1/2`. Never start the same shard twice, on any machine.

**Scratch:** `/home/user/x319-run` (output), the worktrees `/home/user/x319-pilot` and `/home/user/x319-ckpt`, and the files `/home/user/x319-env.sh`, `x319-ckpt.sh`, `x319-shard.log` and `x319-shard.pid` beside them. Delete all of them at the end ("Finish").

## Placement

Claude Cloud, two 4-core sessions (guide/studies.md, "Where a study runs", option 1). The pilot keeps 20,000 fits in each of the 25 gated cells: about 33 CPU-hours at the rates measured on one core, so about 17 a shard, and 4.5 to 6 hours to a pushed result. Both shards run at once.

## Setup (and again after any restart)

```bash
s=0   # runner 2: s=1
cat > /home/user/x319-env.sh <<EOF
export s=$s
export REPO=/home/user/cleverly-tmle
export PLANS=/home/user/cleverly-beta-plans
export TREE=/home/user/x319-pilot
export PY=/home/user/cleverly-tmle/.venv/bin/python
export RUN=/home/user/x319-run
export PIN=d36fd988253b916a255d815c005e8786d17f7cae
export PYTHONPATH=/home/user/x319-pilot/src:/home/user/x319-pilot
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
EOF
source /home/user/x319-env.sh
cd $REPO && git fetch -q origin claude/project-thread-95tudv
[ -d $TREE ] || git worktree add -q --detach $TREE $PIN
[ -x $PY ] || uv sync --locked --python 3.13 --extra dev --extra study
mkdir -p $RUN
cd $TREE && git rev-parse HEAD && git status --short && nproc --all
$PY -c "import cleverly, tests.studies.projection_thin_cells as s; print(cleverly.__file__, s.PILOT_SEED, len(s.CELLS))"
```

`git status` must print nothing. The hash must be the pinned commit, and the last line must be `/home/user/x319-pilot/src/cleverly/__init__.py 2026122435 42`. Anything else is a **STOP**: report it and do not run. If the commit is not found after the fetch, run `git fetch origin d36fd988253b916a255d815c005e8786d17f7cae`.

```bash
source /home/user/x319-env.sh
git -C $PLANS fetch -q origin main:refs/remotes/origin/main
git -C $PLANS fetch -q origin claude/x319-sizing-ckpt:refs/remotes/origin/claude/x319-sizing-ckpt || true
B=origin/main
git -C $PLANS rev-parse -q --verify origin/claude/x319-sizing-ckpt && B=origin/claude/x319-sizing-ckpt
[ -d /home/user/x319-ckpt ] || git -C $PLANS worktree add -q --no-track -B x319-sizing-ckpt /home/user/x319-ckpt $B
ls -l /home/user/x319-ckpt/rows/X319/sizing/sizing.py
cat > /home/user/x319-ckpt.sh <<'EOF'
set -e
source /home/user/x319-env.sh
cd /home/user/x319-ckpt
D=ckpt/x319-sizing/shard-$s
mkdir -p $D
find $RUN -name '*.parquet' -exec cp -n {} $D/ \;
git add -f --sparse $D
git diff --cached --quiet || git commit -qm "X319 sizing pilot checkpoint: shard $s"
for try in 1 2 3 4; do
  if git ls-remote --exit-code origin refs/heads/claude/x319-sizing-ckpt > /dev/null; then
    git pull -q --no-rebase --no-edit origin claude/x319-sizing-ckpt
  fi
  if git push -q origin HEAD:refs/heads/claude/x319-sizing-ckpt; then exit 0; fi
  sleep $((try * 10))
done
exit 1
EOF
```

An error from the second fetch only means that no runner has pushed yet. Commit messages end with the attribution lines your session gives: add them to the `-m` text. If `git push` fails server-side ("commit_refs"), push through the REST git data API (plans `guide/environment.md`, "Cloud sessions").

## Run

```bash
source /home/user/x319-env.sh
cd $TREE
nohup bash -c "$PY -W ignore /home/user/x319-ckpt/rows/X319/sizing/sizing.py run $RUN --shard $s/2 --jobs $(nproc --all) && touch $RUN/all-done" \
  > /home/user/x319-shard.log 2>&1 & echo $! > /home/user/x319-shard.pid
```

The log starts with the count of blocks: `500 blocks to run` on a fresh start. A block is 500 kept fits of one cell and one parquet file. The blocks of one cell follow each other, and the hazard cells and the joint-test cells take far longer than the rest, so the rate is not even.

**Keep the turn going.** A cloud machine restarts when its session sits idle, which kills background jobs, so never end your turn while the shard runs. Each check is one call with the Bash timeout at `3300000`:

```bash
source /home/user/x319-env.sh
python $PLANS/tools/wait_run.py --pid $(cat /home/user/x319-shard.pid) \
  --log /home/user/x319-shard.log --done-file $RUN/all-done \
  --progress-cmd "find $RUN -name '*.parquet' | wc -l" \
  --checkpoint-cmd "bash /home/user/x319-ckpt.sh" --checkpoint-every 45 --max-minutes 50
```

- `running`: call it again.
- `ckpt-failed`: run `bash /home/user/x319-ckpt.sh` by hand to see why, then go on.
- If the long timeout is refused, or the session paused during a check, use `--max-minutes 9` and `--checkpoint-every 8` with timeout `600000`, and say so in the report.

**After a restart, or on `stopped`.**
1. Read `tail -30 /home/user/x319-shard.log`. A Python traceback is a **STOP**: report it with those lines and do not relaunch.
2. Otherwise run the setup again.
3. If `$RUN` lacks files that the checkpoint branch has, restore them: `cd /home/user/x319-ckpt && git pull -q --no-rebase --no-edit origin claude/x319-sizing-ckpt && cp -n ckpt/x319-sizing/shard-$s/*.parquet $RUN/`.
4. Launch again with the same command. A block that has its file is not run again.

**Time.** If the shard is not done 9 hours after launch, tell the row thread the file count and keep running.

## Finish

1. When `all-done` exists, run `bash /home/user/x319-ckpt.sh` once more. The pushed branch must hold 500 `.parquet` files under `ckpt/x319-sizing/shard-$s`, as `$RUN` does.
2. Report to the row thread: the shard, the file count, the checkpoint commit, the wall time and the last 5 log lines.
3. Then clean up: `git -C $PLANS worktree remove --force /home/user/x319-ckpt`, `git -C $PLANS branch -D x319-sizing-ckpt`, `git -C $REPO worktree remove --force /home/user/x319-pilot`, and `rm -rf` of each other scratch path named at the top.

## What follows (row thread)

`sizing.py read` over both shards. The predictive misses of all gates must sum to at most 0.10. A size can grow to at most 200,000. A law, a gate or the rule does not change.
