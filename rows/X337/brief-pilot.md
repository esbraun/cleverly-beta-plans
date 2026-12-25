# Runner brief: the size pilot of `outcome-floor-targeting` (X337)

PRIORITY: fix study. Mid-size model, medium effort. Mechanical work only: change no code, seed, count, test or artifact, and never rerun
anything to change a result.

- **Placement: two cloud runners, 4 cores each, one shard each** (`--shard 1/2` and `2/2`). Python only.
- **Work, from trial fits:** about 18 CPU-hours, 9 per shard. `tree_onestep` is 13.6 of them, at 49 seconds a sample, and the slow control
  of `hazard` 1.7, at 200 seconds a fit. That is about 2.5 hours of fitting per runner, and 3.5 hours to the pushed result with setup.
- It sizes the study and is no part of its evidence. The study gets its own brief once this pilot is read.
- **Budget stop:** when a shard has fitted for more than 10 hours, stop it, push what it holds and report.

## Setup

The run uses commit `aa647644195f22a82286dc1ee28d5a7d5c118c53` of cleverly-tmle, on the row's branch `claude/project-thread-31bgud`.
Run it on **your own session's development branch**, which stays at that commit. Every push of results goes to `<your branch>-ckpt`.

```bash
cd /home/user/cleverly-tmle
BR=<your development branch>
SHARD=<i>   # your shard, 1 or 2
git fetch origin claude/project-thread-31bgud
git checkout -B $BR aa647644195f22a82286dc1ee28d5a7d5c118c53
git push -u origin $BR
uv sync --locked --extra dev
cat > $HOME/x337.env <<ENV
cd /home/user/cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export J=\$(nproc --all) PYTHONPATH=.:src BR=$BR SHARD=$SHARD O=$HOME/x337-pilot$SHARD
ENV
. $HOME/x337.env
git rev-parse HEAD; git status -s; echo $J $SHARD
```

If your branch exists on the remote with other commits, stop and report it. The hash must equal the commit above and `git status -s` must be
empty. No study's row data is needed, so a sparse checkout is enough.

Make the worktree that checkpoint pushes use:

```bash
. $HOME/x337.env
git worktree add --no-checkout -b $BR-ckpt $HOME/x337-ckpt HEAD
cat > $HOME/x337-ckpt.sh <<SH
#!/bin/bash
# Push the shard's samples as one archive.
set -e
tar -C \$HOME --warning=no-file-changed -czf \$HOME/x337-ckpt/x337-pilot$SHARD.tar.gz x337-pilot$SHARD || [ \$? -eq 1 ]
cd \$HOME/x337-ckpt
git add -f --sparse x337-pilot$SHARD.tar.gz
git commit -q --amend -m "X337 pilot shard $SHARD checkpoint"
timeout 600 git push -q -f origin $BR-ckpt
SH
chmod +x $HOME/x337-ckpt.sh
cd $HOME/x337-ckpt && git read-tree --empty && git commit -q --allow-empty -m "X337 pilot checkpoint"
```

## Run

```bash
. $HOME/x337.env
nohup .venv/bin/python -W ignore -m tests.studies.outcome_floor_targeting_pilot run --output $O --jobs $J --shard $SHARD/2 > $HOME/x337.log 2>&1 &
echo $! > $HOME/x337.pid
```

Wait with this call, Bash timeout `3300000`, and repeat it while it prints `running`:

```bash
. $HOME/x337.env
python3 /home/user/cleverly-beta-plans/tools/wait_run.py --pid $(cat $HOME/x337.pid) --log $HOME/x337.log \
  --checkpoint-cmd $HOME/x337-ckpt.sh --max-minutes 50 --progress-cmd "find $O -name '*.json' | wc -l"
```

- Never end your turn while the shard runs: an idle cloud machine restarts and kills it. If the long timeout is refused, use
  `--max-minutes 9` with timeout `600000`, and say so in the report.
- The cells differ in cost, so the count of files is no measure of the time left. The first files are the slow fits of `hazard`.
- **Relaunch after a stop.** Run the same command with the same `--output`: finished samples are kept. A new machine first restores them:
  `git fetch origin $BR-ckpt && git show FETCH_HEAD:x337-pilot$SHARD.tar.gz | tar -xz -C $HOME`.
- A traceback that stops the run is reported, not worked around. A fit that fails is recorded in its file.

## After the run

1. The log's last line must read `N of N`, with both numbers equal, and `git status -s` must be empty.
2. Run `$HOME/x337-ckpt.sh` once more. If the push fails with "commit_refs", push through the REST git data API: `git/blobs`, `git/trees`,
   `git/commits`, then `-X PATCH git/refs/heads/<branch>-ckpt`.

## Report

Send the row thread ("Prepare wide-bounds studies [X337]") one message, after the final push or when the run cannot go on. Give the shard, the
branch and commit of the archive, the number of files, wall time, `nproc --all`, and any restart. Do not merge the shards, read no result, and
open no pull request.

Scratch: $HOME/x337-pilot*, $HOME/x337-ckpt, $HOME/x337.log, $HOME/x337.pid, $HOME/x337.env, $HOME/x337-ckpt.sh

When the row thread confirms receipt, delete the scratch, remove the worktree with `git worktree remove --force $HOME/x337-ckpt`, and stop.

## The merge, by the row thread

Unpack both archives, run `python -m tests.studies.outcome_floor_targeting_pilot merge <folder 1> <folder 2>`, then `report`. Commit
`tests/studies/outcome_floor_targeting_pilot.csv.gz` with `git add -f`.
