# X238 runner brief: the declared run of `clustered-site-composition`

**Runner:** Sonnet 5.6 (`claude-sonnet-5-6`), medium effort, run-only.

**Placement.** One 4-core Claude Cloud session, one runner, one shard (`guide/studies.md`, "Where a study
runs", option 1). 272,000 fits at the pilots' 65 to 90 fits a second: 1 to 1.5 hours of fits, about 15
minutes of summary, and **about 2.5 hours to a pushed result**. The parent process peaks near 2 GB.

**Rules.**
- Never change code, thresholds, seeds, cells, draw counts, tests or artifacts. Never rerun to change a
  result. The study declares red cells. The driver prints them under `reporting policy: published
  scientific failures` and exits 0.
- You may commit the files the declared run writes and push them to your branch. Open no PR.
- Do not judge the verdicts. The row thread reads them.
- Report once to the thread "Implement few-responding-sites limit [X238]", when the results are pushed or
  the run stops for good. Send nothing about checkpoints.
  One exception: if the fits are less than half done after 90 minutes, say so once and keep running.
- Both repos are public: put no credentials, account details or personal details in a commit or a log.

**PIN.** cleverly-tmle commit `c69b420217368495f7080a1fe5b30f0f2773964b`, on branch `claude/project-thread-kjbr9u`. Never push to
that branch. Your run branch is the one your session names, or `claude/x238-run-1` if it names none.

**Scratch:** `/home/user/x238-env.sh`, `/home/user/x238-ckpt.sh`, `/home/user/x238-run` (the output),
`/home/user/x238-run.log*`, `/home/user/x238-run.pid`, the worktree `/home/user/x238-ckpt`, and the
driver's own scratch `~/.cache/cleverly/runs`.

## Setup (and again after a restart)

Set `BRANCH` to your run branch first.

```bash
cat > /home/user/x238-env.sh <<'EOF'
export PIN=c69b420217368495f7080a1fe5b30f0f2773964b
export BRANCH=claude/x238-run-1
export REPO=/home/user/cleverly-tmle PLANS=/home/user/cleverly-beta-plans
export PY=$REPO/.venv/bin/python RUN=/home/user/x238-run
export PYTHONPATH=src:.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
EOF
source /home/user/x238-env.sh
cd $REPO
git fetch -q --no-tags origin claude/project-thread-kjbr9u
git checkout -q -B $BRANCH $PIN
git sparse-checkout list > /dev/null 2>&1 && git sparse-checkout add 'tests/canonical/clustered_site_composition/**'
git push -q -u origin $BRANCH
uv sync --locked --python 3.13 --extra dev
git rev-parse HEAD '@{u}'
git status --short
$PY -c "import cleverly; print(cleverly.__file__)"
```

Fetch branches by name only: a bare `git fetch origin` hangs. Both hashes must be the pinned commit,
`git status` must print nothing, and the last line must be under `$REPO/src`. Anything else is a **STOP**:
report it and do not run. After a restart that follows the push, skip the `checkout` and `push` lines.

```bash
cat > /home/user/x238-ckpt.sh <<'EOF'
set -e
source /home/user/x238-env.sh
W=/home/user/x238-ckpt
git -C $REPO worktree prune
[ -d $W ] || git -C $REPO branch -q -D x238-ckpt 2> /dev/null || true
if [ ! -d $W ]; then
  git -C $REPO worktree add -q --no-checkout --detach $W $PIN
  git -C $W checkout -q --orphan x238-ckpt
  git -C $W read-tree --empty
fi
mkdir -p $W/runs
cd ~/.cache/cleverly/runs
find . -type f ! -name '*.started' ! -name '*.tmp' -print0 | tar --null -T - -cf - | tar -xf - -C $W/runs
cd $W && git add -f --sparse runs
git diff --cached --quiet || git commit -qm "X238 run checkpoint"
git push -q -f origin HEAD:refs/heads/$BRANCH-ckpt
EOF
```

End the message of the results commit with the attribution lines your session gives. Checkpoint commits
need none: their branch is deleted later.

## Run

```bash
source /home/user/x238-env.sh; cd $REPO
nohup $PY -m tests.canonical.clustered_site_composition.regenerate --output $RUN --jobs $(nproc --all) \
  > /home/user/x238-run.log 2>&1 & echo $! > /home/user/x238-run.pid
```

The output directory must be empty or absent, so the log stays outside it.

**Keep the turn going.** A cloud machine restarts when its session sits idle, which kills the run. Never
end your turn while it runs. Each check is one call, with the Bash timeout at `3300000`:

```bash
source /home/user/x238-env.sh
python $PLANS/tools/wait_run.py --pid $(cat /home/user/x238-run.pid) --log /home/user/x238-run.log \
  --done-file $RUN/manifest.json --progress-cmd "du -sh ~/.cache/cleverly/runs | cut -f1" \
  --checkpoint-cmd "bash /home/user/x238-ckpt.sh" --checkpoint-every 40 --max-minutes 50
```

- `running`: call it again. If the long timeout is refused, use `--max-minutes 9` with timeout `600000`, leave
  out the two checkpoint options, and run the script by hand every 40 minutes.
- `ckpt-failed`: run the script by hand to see why. Do not stop the run for it.
- `stopped`: read `tail -30` of the log. A line that starts with `refused:`, or a traceback from a fit or from
  `_checked_inference`, is a **STOP**: report it with those lines. If the process was killed (a restart),
  run the setup again, delete the files the run wrote under `tests/canonical/clustered_site_composition/`
  if `git status` lists any, move `$RUN` aside, and launch the same command. It resumes from
  `~/.cache/cleverly/runs`. Launch with `>>` in place of `>`, to keep the first log.
- If that folder is gone, restore it before the launch and before any checkpoint, because the push is
  forced: `git -C $REPO fetch -q --no-tags origin $BRANCH-ckpt && mkdir -p ~/.cache/cleverly && git -C $REPO archive FETCH_HEAD runs | tar -x -C ~/.cache/cleverly`
- A resumed run prints `reusing N checkpointed replicates` in `/home/user/x238-run.log`. Compare N with the
  files restored. Never pass `--fresh`.

## Finish

1. `finished` means that the driver wrote its manifest. Read the end of the log. A traceback is a
   **STOP**. The log must say `copied N files`. If it does not, treat the run as `stopped` and relaunch.
2. `cd $REPO && git status --short` must list only files under
   `tests/canonical/clustered_site_composition/`. Commit those, with the message "Record the declared run
   of clustered-site-composition", and push to your run branch. If `git push` fails on "commit_refs", use
   the REST git data API (plans `guide/environment.md`, "Cloud sessions").
3. Report: the branch and commit, the file list with sizes, wall time, peak memory if known, whether the run
   resumed, and the last 15 lines of the log.
4. Then clean up: `git -C $REPO worktree remove --force /home/user/x238-ckpt`, and `rm -rf` the other paths
   of the Scratch line. Keep the `-ckpt` branch: the row thread deletes it after its PR merges.
