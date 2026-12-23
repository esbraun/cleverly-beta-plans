# X290 runner brief 1: the declared run of `dose-response-near-floor`

Rev 1, 2026-12-23.

**Runner:** Sonnet 5.6 (`claude-sonnet-5-6`), medium effort, run-only.

**Rules.**
- Never change code, thresholds, seeds, draw counts, tests or artifacts. Never rerun anything to change a
  result. A red gate is a result.
- You may commit the files the declared run writes and push them to your own branch, without a further OK.
  Open no PR: the row thread merges your branch.
- Do not interpret the verdicts beyond the report below.
- Report to the thread "Implement dose-response interval fix [X290]" once, when the run finishes or stops
  for good. Send nothing about checkpoints.
- Both repos are public: put no credentials, account details or personal details in a commit or a log.

**PIN.** cleverly-tmle commit `0a17389588df4ab2871adcdacee58c94114efb63`, pushed on branch
`claude/project-thread-khkd7t`. That branch moves on, so run from your own branch, reset to the pin.

**Scratch:** `/home/user/x290-out*` (outputs), `/home/user/x290-env.sh`, `x290-ckpt.sh`, `x290-run.log*`,
`x290-run.pid`, the worktree `/home/user/x290-ckpt`, and
`~/.cache/cleverly/runs/dose-response-near-floor` (the driver's checkpoints). Delete all of them at the end.

## Placement

**One Claude Cloud session with 4 cores** (guide/studies.md, "Where a study runs", option 1). The driver has
no shard option. The rate is from a smoke on a 4-core Claude Cloud session on 2026-12-23.

| part, in run order | fits | core-hours |
| --- | --- | --- |
| primary | 4,000 | 1.1 |
| binary | 32,000 | 8.9 |
| Gaussian | 8,000 | 2.2 |
| sieve | 4,000 | 5.2 |
| strata | 4,000 | 38.9 |
| heavy | 8,000 | 2.4 |
| **total** | 60,000 | **about 59** |

That is about **15 hours on four free cores**, and 16 to a pushed result. Memory is about 3.5 GB in all.
Run nothing else on the machine: a fit that finds too little free memory is recorded as lost and is
never drawn again.

## Setup (and again after any restart)

`BR` is the branch your session was given for cleverly-tmle, and `CK` the one for cleverly-beta-plans.

```bash
cat > /home/user/x290-env.sh <<'EOF'
export BR=claude/FILL-IN-your-cleverly-tmle-branch
export CK=claude/FILL-IN-your-plans-branch
export PIN=0a17389588df4ab2871adcdacee58c94114efb63
export REPO=/home/user/cleverly-tmle
export PLANS=/home/user/cleverly-beta-plans
export PY=$REPO/.venv/bin/python
export RUNS=$HOME/.cache/cleverly/runs/dose-response-near-floor
export PYTHONPATH=$REPO/src:$REPO
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
EOF
source /home/user/x290-env.sh
cd $REPO
git fetch -q origin claude/project-thread-khkd7t:refs/remotes/origin/claude/project-thread-khkd7t
git checkout -q -B $BR $PIN
git push -q -u origin $BR
uv sync --locked --python 3.13 --extra dev --extra study
git rev-parse HEAD '@{u}'; git status --short; nproc --all
$PY -c "import cleverly, numpy, scipy, pandas, sklearn; print(cleverly.__file__, numpy.__version__, scipy.__version__, pandas.__version__, sklearn.__version__)"
```

Fetch branches of cleverly-tmle by name only: a bare `git fetch origin` hangs. Both hashes must be the
pin, `git status` must print nothing, and `cleverly` must come from `$REPO/src`. Anything else is a
**STOP**: report it and do not run. Commit nothing in `$REPO` until the run is done: a commit or a dirty
file gives a new run key, and every checkpoint is lost.

The checkpoints are one small file a fit (about 42 MB at the end), so they travel as one archive:

```bash
source /home/user/x290-env.sh
git -C $PLANS fetch -q origin main:refs/remotes/origin/main
[ -d /home/user/x290-ckpt ] || git -C $PLANS worktree add -q --no-track -B $CK /home/user/x290-ckpt origin/main
cat > /home/user/x290-ckpt.sh <<'EOF'
set -e
source /home/user/x290-env.sh
cd /home/user/x290-ckpt
mkdir -p ckpt/x290-run-1
rm -f ckpt/x290-run-1/runs.tgz.*
tar -C "$RUNS" --exclude=_lock --warning=no-file-changed -cz . | split -b 45M - ckpt/x290-run-1/runs.tgz. || [ $? -eq 1 ]
git add -A -f --sparse ckpt/x290-run-1
# One commit, amended, so the branch holds one archive and not sixteen.
if [ "$(git log -1 --format=%s)" = "X290 run 1 checkpoint" ]; then
  git commit -q --amend --no-edit --allow-empty
else
  git commit -qm "X290 run 1 checkpoint"
fi
for try in 1 2 3 4; do
  git push -q --force origin HEAD:refs/heads/$CK && exit 0
  sleep $((try * 10))
done
exit 1
EOF
```

The force push rewrites only this checkpoint commit, on your own plans branch. Do not use it on any other
branch. Commit messages end with the attribution lines your session gives. If a push fails server-side
("commit_refs"), push through the REST git data API (plans `guide/environment.md`, "Cloud sessions").

## Run

```bash
source /home/user/x290-env.sh; cd $REPO
N=1   # 2, 3, ... on each relaunch: the output directory must be new
nohup $PY tests/canonical/dose_response_near_floor/regenerate.py --output /home/user/x290-out$N --jobs 4 \
  > /home/user/x290-run.log$N 2>&1 & echo $! > /home/user/x290-run.pid
```

**Keep the turn going.** A cloud machine restarts when its session sits idle, which kills background jobs,
so never end your turn while the run goes. Each check is one call with the Bash timeout at `3300000`:

```bash
source /home/user/x290-env.sh; N=1
$PY $PLANS/tools/wait_run.py --pid $(cat /home/user/x290-run.pid) --log /home/user/x290-run.log$N \
  --progress-cmd "find $RUNS -type f | wc -l; pgrep -c -f loky" \
  --checkpoint-cmd "bash /home/user/x290-ckpt.sh" --checkpoint-every 45 --max-minutes 50
```

- `running`: call it again.
- `ckpt-failed`: run `bash /home/user/x290-ckpt.sh` by hand to see why, then go on.
- If the long timeout is refused, or the session paused during a check, use `--max-minutes 9` and
  `--checkpoint-every 8` with timeout `600000`, and say so in the report.
- Low-support and few-rows warnings in the log are expected.
- **Rate check.** Binary should end near hour 2.5, and strata runs from about hour 4.4 to 14.1. If the
  run would take more than 22 hours, tell the row thread and keep running.
- **Worker check.** If the workers drop from four to two, stop the driver (its pid only) and relaunch.

**After a restart, or when the process is gone.**
1. Read `tail -40` of the log. If it holds `copied` and a file count, the run is done, red or green: go to
   "Finish". A `refused` line means a start condition: fix the environment as it says, never the code.
2. Run the setup again. `git status --short` must be empty: move any untracked file under
   `tests/canonical/dose_response_near_floor/` out of the tree first.
3. If `$RUNS` is empty, restore it:
   `git -C $PLANS fetch -q origin $CK && mkdir -p $RUNS && git -C $PLANS archive FETCH_HEAD ckpt/x290-run-1 | tar -x -C /tmp && cat /tmp/ckpt/x290-run-1/runs.tgz.* | tar -xz -C $RUNS && rm -r /tmp/ckpt`.
4. Launch again with a new `N`, without `--fresh`. The log must say that it reuses checkpoints. If it
   starts from zero although `$RUNS` holds files, stop it and report the library versions.
5. The same Python traceback twice is a **STOP**: report it.

## Finish

1. The driver copies its files into `tests/canonical/dose_response_near_floor/`. On a red gate it does so
   and then exits nonzero. Commit only that directory and push:
   `cd $REPO && git add tests/canonical/dose_response_near_floor && git commit -m "X290: declared run of dose-response-near-floor" && git push origin $BR`.
2. Report: the commit and branch, the wall time, the lost fits, every row of `properties.csv` and of the
   primary performance table with `passed` false, and from `near-floor-intervals.csv` the columns
   `arm, bandwidth, dose, coverage, coverage_ci_lower, coverage_ci_upper, lost, reading`.
3. Then clean up: `git -C $PLANS worktree remove --force /home/user/x290-ckpt` and `rm -rf` of each scratch
   path named at the top. Leave the checkpoint branch for the row thread.
