# X239 runner brief: the `composite-tmle-targets` study

Rev 1, 2026-12-22. One declared run of one study. No R phase, no container.

**Runner:** Sonnet 5.6 (`claude-sonnet-5-6`), medium effort, run-only.

**Rules.**
- Never change code, thresholds, seeds, cells, sizes, tests or artifacts. Never rerun to change a result.
- You may commit the files that the run writes and push them to the run branch, without a further OK. Open no pull
  request: the row thread merges the run branch into its own.
- Do not interpret the verdicts. Red cells are possible, and the row thread reads them.
- Report once to the thread "Implement measured-target limits for composite TMLE [X239]", when the run has finished or
  has stopped for good. Send nothing about checkpoints.
- Both repos are public: put no credentials, account details or personal details in a commit or a log.

**PIN.** cleverly-tmle commit `e92cafce608290847d9dcf526984ea0382d7adef`, on `claude/project-thread-mj4wt2`. Never push to that branch.
**Run branch.** cleverly-tmle `claude/x239-run`, which you create from the pin.
**Checkpoint branch.** plans `claude/x239-run-ckpt`, which you create from `main`.

**Scratch:** `/home/user/x239-run` (output), the worktree `/home/user/x239-ckpt`, the files `/home/user/x239-env.sh`,
`x239-ckpt.sh`, `x239-run.sh`, `x239-run.log`, `x239-run.pid` and `x239-run.done`, and the driver's own
`~/.cache/cleverly/runs/composite-tmle-targets`.

## Placement

**Claude Cloud, one 4-core session** (guide/studies.md, "Where a study runs", option 1). The fits take 6.5 to 7.5 CPU-hours
by the sizing pilot's rate (2,400 draws a setting took about 27 minutes on 4 shared cores), so **about 2 hours of wall time and
2.5 hours to a pushed result**.

## Setup (and again after any restart)

```bash
cat > /home/user/x239-env.sh <<'EOF'
export REPO=/home/user/cleverly-tmle
export PLANS=/home/user/cleverly-beta-plans
export PY=$REPO/.venv/bin/python
export PIN=e92cafce608290847d9dcf526984ea0382d7adef
export O=/home/user/x239-run
export CACHE=$HOME/.cache/cleverly/runs/composite-tmle-targets
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
EOF
source /home/user/x239-env.sh
cd $REPO
git fetch -q origin claude/project-thread-mj4wt2
git fetch -q origin claude/x239-run:refs/remotes/origin/claude/x239-run || true
git checkout -q -B claude/x239-run $PIN
git push -u origin claude/x239-run
[ "$(git config core.sparseCheckout)" = true ] && git sparse-checkout add 'tests/canonical/composite_tmle_targets/**'
uv sync --locked --python 3.13 --extra dev --extra study
git rev-parse HEAD '@{u}'
git status --short
nproc --all
$PY -c "import sys,cleverly,numpy,sklearn,scipy,pandas; print(sys.version.split()[0],cleverly.__version__,numpy.__version__,sklearn.__version__,scipy.__version__,pandas.__version__)"
```

An error from the second fetch only means that the branch does not exist yet. Both hashes must be the pin, and
`git status` must print nothing. The last line should be `3.13.x 0.2.12 2.5.4 1.9.1 1.18.1 3.1.1`. A different hash, a dirty
tree or a different cleverly or scikit-learn version is a **STOP**: report it and do not run.

```bash
source /home/user/x239-env.sh
git -C $PLANS fetch -q origin main:refs/remotes/origin/main
git -C $PLANS fetch -q origin claude/x239-run-ckpt:refs/remotes/origin/claude/x239-run-ckpt || true
B=origin/main
git -C $PLANS rev-parse -q --verify origin/claude/x239-run-ckpt && B=origin/claude/x239-run-ckpt
[ -d /home/user/x239-ckpt ] || git -C $PLANS worktree add -q --no-track -B x239-run-ckpt /home/user/x239-ckpt $B

cat > /home/user/x239-ckpt.sh <<'EOF'
set -e
source /home/user/x239-env.sh
cd /home/user/x239-ckpt
mkdir -p ckpt/x239
rm -f ckpt/x239/cache.tgz*
tar -C $CACHE --warning=no-file-changed -czf /home/user/x239-ckpt/ckpt/x239/cache.tgz . || [ $? -eq 1 ]
split -b 40M -d ckpt/x239/cache.tgz ckpt/x239/cache.tgz.part-
rm ckpt/x239/cache.tgz
git add -A -f --sparse ckpt/x239
git diff --cached --quiet || git commit -qm "X239 run checkpoint"
for try in 1 2 3 4; do
  if git push -q origin HEAD:refs/heads/claude/x239-run-ckpt; then exit 0; fi
  sleep $((try * 10))
done
exit 1
EOF

cat > /home/user/x239-run.sh <<'EOF'
set -e
source /home/user/x239-env.sh
cd $REPO
$PY -m tests.canonical.composite_tmle_targets.regenerate --output $O --jobs $(nproc --all)
touch /home/user/x239-run.done
EOF
```

Commit messages end with the attribution lines that your session gives: add them to the `-m` text. If `git push` fails
server-side ("commit_refs"), push through the REST git data API (plans `guide/environment.md`, "Cloud sessions").

## Run

```bash
source /home/user/x239-env.sh
nohup bash /home/user/x239-run.sh > /home/user/x239-run.log 2>&1 & echo $! > /home/user/x239-run.pid
```

The driver refuses an `--output` that is not empty, so the log stays beside it. It also refuses a dirty tree and a HEAD
that is not its pushed upstream. The log holds many `ConvergenceWarning` lines from the wrong-nuisance fits: they are
expected.

**Keep the turn going.** A cloud machine restarts when its session sits idle, which kills background jobs, so never end
your turn while the run lasts. Each check is one call with the Bash timeout at `3300000`:

```bash
source /home/user/x239-env.sh
python $PLANS/tools/wait_run.py --pid $(cat /home/user/x239-run.pid) \
  --log /home/user/x239-run.log --done-file /home/user/x239-run.done \
  --progress-cmd "find $CACHE -type f | wc -l" \
  --checkpoint-cmd "bash /home/user/x239-ckpt.sh" --checkpoint-every 45 --max-minutes 50
```

- `running`: call it again.
- `ckpt-failed`: run `bash /home/user/x239-ckpt.sh` by hand to see why, then go on.
- If the long timeout is refused, or the session paused during a check, use `--max-minutes 9` with timeout `600000`, and
  say so in the report.

**After a restart, or on `stopped`.**
1. Read the last 40 lines of the log without the warnings:
   `grep -v "Warning\|submodel" /home/user/x239-run.log | tail -40`. A line that starts with `refused`, or a Python
   traceback, is a **STOP**: report it with those lines and do not relaunch. If the log ends with a line
   `copied ... files`, the run has finished: go to "Finish".
2. Move what the driver had already written into the tree out of it, because the run key reads the tree:
   `cd $REPO && git status --short`. Move each untracked file under `tests/canonical/composite_tmle_targets/` to
   `/home/user/x239-ckpt-moved/`, until the status is empty.
3. Run the setup again. If `$CACHE` is empty and the checkpoint branch has parts, restore them:
   `mkdir -p $CACHE && cat /home/user/x239-ckpt/ckpt/x239/cache.tgz.part-* | tar -C $CACHE -xzf -`.
4. Empty `$O` (`rm -rf $O`) and launch again with the same command, never with `--fresh`. Finished fits are read from
   the cache.

**Rate check.** If the run has not finished 4 hours after launch, tell the row thread and keep running.

## Finish

1. The run is good when `/home/user/x239-run.done` exists. The study is `reporting`, so a red cell does not stop it. If the
   driver failed after it wrote `manifest.json`, commit what it copied, and say so in the report.
2. Commit the files that it copied into `tests/canonical/composite_tmle_targets/` (artifacts, `manifest.json`, `run.log`) and
   nothing else, with the message `Record the composite TMLE targets run (X239)`, and push `claude/x239-run`. Use
   `git add -f` if a file is ignored.
3. Report to the row thread: the commit, the wall time, the number of files, the last 5 log lines without warnings, and
   the count of failed fits if a failure file exists. Do not read the verdicts into the report.
4. Then clean up: `git -C $PLANS worktree remove --force /home/user/x239-ckpt`,
   `git -C $PLANS branch -D x239-run-ckpt`, and `rm -rf` of each scratch path named at the top. Run
   `bash /home/user/x239-ckpt.sh` once more before that, so that the checkpoint branch keeps the driver's cache.

## What follows (row thread)

Read the study by the declared reading in `tests/canonical/composite_tmle_targets/regenerate.py`, declare each passed
target on its D10 row, register the study and write its evidence page. Then delete both branches.
