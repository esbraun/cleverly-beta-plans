# X310 runner brief: `five-fold-cvtmle`, the whole study

Rev 1, 2026-12-24. One declared run of plain `TMLE` at five folds. X310's library PR waits for it.

**Placement:** Claude Cloud, one 4-core session. The pilot fitted 17,000 samples in 8.5 minutes on such a machine; this run fits 68,000. Allow 45 to 75 minutes for the run and
15 for setup and push: **about 1.5 hours to a pushed result**. No shards. Not Google.

**Runner:** Sonnet 5.6 (`claude-sonnet-5-6`), medium effort, run-only.

**Rules.**
- Never change code, thresholds, seeds, tests or artifacts. Never rerun anything to change a result.
- You may commit the files this run writes and push them to the run branch, without a further OK. Open no PR.
- Do not interpret the verdicts. A red cell is a result: commit it like any other.
- Report to the thread "Study plain TMLE at five folds [X310]" once, when the run finishes or stops for good.
- Both repos are public: put no credentials, account details or personal details in a commit or a log.

**PIN.** cleverly-tmle branch `claude/project-thread-nlzuqf`, commit `668ac528516339fe6ff9c4efdfc7bc825dadc7b1`. Nobody else pushes to it during the run.

**Checkpoint branch.** plans `claude/x310-five-fold-ckpt`.

**Scratch:** `/home/user/ff-run` (output), `/home/user/ff-ckpt` (worktree), `/home/user/ff-env.sh`, `ff-ckpt.sh`, `ff.log` and `ff.pid` beside them, and `~/.cache/cleverly/runs/five-fold-cvtmle`.

## Setup (and again after any restart)

```bash
cat > /home/user/ff-env.sh <<'EOF'
export REPO=/home/user/cleverly-tmle
export PLANS=/home/user/cleverly-beta-plans
export PY=$REPO/.venv/bin/python
export RUN=/home/user/ff-run
export CACHE=$HOME/.cache/cleverly/runs
export PYTHONPATH=src:.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
EOF
source /home/user/ff-env.sh
cd $REPO && git fetch -q origin claude/project-thread-nlzuqf:refs/remotes/origin/claude/project-thread-nlzuqf
git checkout -q -B claude/project-thread-nlzuqf --track origin/claude/project-thread-nlzuqf
uv sync --locked --python 3.13 --extra dev --extra study
git rev-parse HEAD '@{u}'
git status --short
nproc --all
$PY -c "import cleverly, sklearn; print(cleverly.__file__, sklearn.__version__)"
```

Fetch by branch name only: a bare `git fetch origin` hangs. In a sparse checkout, first run `git sparse-checkout add 'tests/canonical/five_fold_cvtmle/**'`.
Both hashes must be the pinned commit, `git status` must print nothing, `cleverly` must come from this repo's `src`, and scikit-learn must be `1.9.1`.
Anything else is a **STOP**: report it and do not run.

```bash
source /home/user/ff-env.sh
git -C $PLANS fetch -q origin main:refs/remotes/origin/main
git -C $PLANS fetch -q origin claude/x310-five-fold-ckpt:refs/remotes/origin/claude/x310-five-fold-ckpt || true
B=origin/main
git -C $PLANS rev-parse -q --verify origin/claude/x310-five-fold-ckpt && B=origin/claude/x310-five-fold-ckpt
[ -d /home/user/ff-ckpt ] || git -C $PLANS worktree add -q --no-track -B x310-five-fold-ckpt /home/user/ff-ckpt $B
cat > /home/user/ff-ckpt.sh <<'EOF'
source /home/user/ff-env.sh
cd /home/user/ff-ckpt && mkdir -p ckpt/x310-five-fold
# A file written during the copy only warns: a relaunch refits it.
tar -C $CACHE --warning=no-file-changed --ignore-failed-read -czf ckpt/x310-five-fold/cache.tar.gz five-fold-cvtmle || [ $? -eq 1 ] || exit 1
git add -f --sparse ckpt/x310-five-fold
git diff --cached --quiet || git commit -qm "X310 five-fold checkpoint" || exit 1
for try in 1 2 3 4; do
  git push -q origin HEAD:refs/heads/claude/x310-five-fold-ckpt && exit 0
  sleep $((try * 10))
done
exit 1
EOF
```

Commit messages end with the attribution lines your session gives: add them to the `-m` text.

## Run

```bash
source /home/user/ff-env.sh && cd $REPO
nohup $PY -m tests.canonical.five_fold_cvtmle.regenerate --output $RUN --jobs $(nproc --all) > /home/user/ff.log 2>&1 & echo $! > /home/user/ff.pid
```

Never end your turn while it runs: an idle machine restarts and kills it. Each check is one call with the Bash timeout at `3300000`:

```bash
source /home/user/ff-env.sh
python $PLANS/tools/wait_run.py --pid $(cat /home/user/ff.pid) --log /home/user/ff.log \
  --done-file $REPO/tests/canonical/five_fold_cvtmle/manifest.json \
  --progress-cmd "find $CACHE/five-fold-cvtmle -type f | wc -l" \
  --checkpoint-cmd "bash /home/user/ff-ckpt.sh" --checkpoint-every 30 --max-minutes 50
```

- `running`: call it again. If the long timeout is refused, use `--max-minutes 9` and `--checkpoint-every 8` with timeout `600000`, and say so in the report.
- `ckpt-failed`: run `bash /home/user/ff-ckpt.sh` by hand to see why, then go on.
- If the run is not finished 2 hours after launch, tell the row thread and keep running.
- The manifest is copied into the repo last but one file, so after `done` wait until the process has ended before you commit.

**After a restart, or on `stopped`.** Read `tail -30 /home/user/ff.log`.
1. A line that starts with `refused:`, or a Python traceback, is a **STOP** if `tests/canonical/five_fold_cvtmle/manifest.json` does not exist: report those lines and do not relaunch.
2. Otherwise, if the process was killed: run the setup again, check that `git status --short` is empty, and if `$CACHE/five-fold-cvtmle` is gone restore it with
   `mkdir -p $CACHE && tar -C $CACHE -xzf /home/user/ff-ckpt/ckpt/x310-five-fold/cache.tar.gz`. Remove `$RUN` (it must be empty) and launch again with the same command. Finished fits are reused.

## Finish

1. `git -C $REPO status --short` must list only files under `tests/canonical/five_fold_cvtmle/`: `manifest.json`, `run.log`, `summary.csv`, `performance-tests.csv`, `equivalence.csv`,
   `properties.csv`, `replicates.parquet`, `property-replicates.parquet`, and `failures.csv`, `failure-accounting.csv` or `property-failure*` files if a fit failed. Anything else is a **STOP**.
2. Commit them on `claude/project-thread-nlzuqf` with the message `five-fold-cvtmle: declared run at 668ac528 (X310)` and push. If `git push` fails server-side ("commit_refs"), use the REST git data API
   (plans `guide/environment.md`, "Cloud sessions").
3. Report: the commit, the wall time, the number of failed fits, whether the run was relaunched, and the last 5 log lines.
4. After the row thread confirms receipt, remove the worktree (`git -C $PLANS worktree remove --force /home/user/ff-ckpt`), its local branch, and every scratch path named at the top.
