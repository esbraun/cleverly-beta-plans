# X344 runner brief: `calibration-columns`, three cloud shards

Not to be started while `hold:` is in [row.md](row.md) on `main`. The commit below is final only when the hold is gone.

- Placement: cloud sessions of 4 cores, one shard each. The study needs about 45 core-hours, timed on a 4-core cloud machine, so each shard takes about 4 hours and shard 3, which also fits the primary phase, about 20 minutes more. Allow one hour more for setup and pushes.
- Disk: under 2 GB beside the checkout and its environment. Memory: under 4 GB. No R, no container, no Google machine.
- Budget: 90 core-hours in all. If a shard is on track for more than 8 hours, report it and keep running.

A runner changes no code, threshold, seed, test or artifact, never reruns a finished fit, and does not read or report rejection rates. It reports once, when its shard is complete or has failed.

## Setup

```bash
cat > /tmp/x344.env <<'EOF'
export I=1                        # the shard of this runner: 1, 2 or 3
export PIN=009bf1f92468f09a3477853ea8580dce89b787fb
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export LIB=/home/user/cleverly-tmle PLANS=/home/user/cleverly-beta-plans
export O=/tmp/x344-s$I LOG=/tmp/x344-s$I.stdout.log
export CK=/tmp/x344-ckpt DIR=rows/X344/shards/s$I
EOF
source /tmp/x344.env
cd $LIB && git fetch origin claude/project-thread-57b0wa && git checkout -B claude/x344-s$I $PIN
git push -u origin claude/x344-s$I
git sparse-checkout list 2>/dev/null && git sparse-checkout add 'tests/canonical/calibration_columns/**'
uv venv --python 3.13 && uv sync --locked --extra dev
git status --short                # must print nothing
nproc --all                       # goes in the report
cd $PLANS && git fetch origin main && git worktree add -B claude/x344-s$I-ckpt $CK origin/main
```

The driver refuses a run whose commit is not that of the pushed upstream branch. That branch holds the pinned commit and nothing else.

## Run

```bash
source /tmp/x344.env && cd $LIB
nohup .venv/bin/python -m tests.canonical.calibration_columns.regenerate \
  --jobs 4 --shard $I/3 --output $O > $LOG 2>&1 &
echo $! > /tmp/x344.pid
```

The same command into the same `$O` resumes a stopped shard. It passes no other flag.

## Checks and checkpoints

Never end the turn while the shard runs: an idle session loses its machine. One check is one call, with the tool's timeout at 3300000. If that is refused, use `--max-minutes 9` with 600000.

```bash
source /tmp/x344.env
cat > /tmp/x344-push.sh <<'EOF'
# The shard writes one small file for each key. A push packs only the files since the last one.
source /tmp/x344.env && mkdir -p $CK/$DIR && cd $O || exit 1
N=$(ls $CK/$DIR/part-*.tgz 2>/dev/null | wc -l); NOW=$(mktemp)
FIND="find checkpoints -type f ! -name *.tmp"
[ -f /tmp/x344.last ] && FIND="$FIND -newer /tmp/x344.last"
$FIND > /tmp/x344.files
if [ -s /tmp/x344.files ]; then
  tar -czf $CK/$DIR/part-$(printf %03d $N).tgz -T /tmp/x344.files || exit 1
fi
cp shard.json run.log $CK/$DIR/ 2>/dev/null; cp $LOG $CK/$DIR/stdout.log
cd $CK && git add -f --sparse $DIR && { git diff --cached --quiet || git commit -qm "X344 shard $I checkpoint"; }
timeout 600 git push -q -u origin claude/x344-s$I-ckpt && mv $NOW /tmp/x344.last
EOF
$LIB/.venv/bin/python $PLANS/tools/wait_run.py --pid $(cat /tmp/x344.pid) --log $LOG \
  --done-file $O/shard.json --progress-cmd "find $O/checkpoints -type f | wc -l" \
  --checkpoint-cmd "bash /tmp/x344-push.sh" --checkpoint-every 60 --max-minutes 50
```

The driver writes `shard.json` when it starts, so `finished` only means that the process ended. The shard is done when that file holds `"complete": true`. Its field `keys` is the number of files to expect. At the first check compare the rate with 4 hours for the shard, and report if it will take more than 50% longer.

After a machine restart: repeat the setup, but add the worktree from `origin/claude/x344-s$I-ckpt`. Then `mkdir -p $O`, extract every `part-*.tgz` of `$CK/$DIR` into `$O` in order, copy `shard.json` and `run.log` there too, check that `git status --short` prints nothing in `$LIB`, and give the run command again. A Python error is not retried: push, and report the last 30 lines of the log.

## End

Run `/tmp/x344-push.sh` once more. Report to the thread of the row: the checkpoint branch and its commit, `nproc --all`, the wall time, and whether `shard.json` says complete, with its number of keys and that of the pushed files. Open no pull request. Then remove what `Scratch` names.

The row's thread merges the shards at the pinned commit (`--merge`, in an environment from the same lock file), reads the gates and opens the pull request.

Scratch: `/tmp/x344-s$I`, `/tmp/x344-s$I.stdout.log`, `/tmp/x344-ckpt` (`git worktree remove`), `/tmp/x344.env`, `/tmp/x344.pid`, `/tmp/x344.last`, `/tmp/x344.files`, `/tmp/x344-push.sh`.
