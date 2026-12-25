# Runner brief: X332 declared run of learned-rule-fold-covariance

PRIORITY: fix study. Mid-size model, medium effort. Mechanical work only: change no code, threshold, seed, test or artifact, and never
rerun anything to change a result.

- **Placement: six cloud runners, 4 cores each, one shard each** (`--shard 1/6` to `6/6`). Python only, no comparator.
- **Work, from the pilot's measured rate:** 432,000 fits, about 246 CPU-hours, 41 per shard. That is about 10 to 11 hours of fitting per
  runner. The slowest pilot machine ran at two thirds of that rate, which gives 16 hours. With four runners the slow case would reach 24
  hours, which `guide/studies.md` calls too long, so the row asks for six.
- **Budget stop:** when a shard has fitted for more than 22 hours, stop it, push its checkpoints and report.

| study | module |
| --- | --- |
| `learned-rule-fold-covariance` | `tests.canonical.learned_rule_fold_covariance.regenerate` |

## Setup

The run uses commit `98b6dd882d8f035b68dde04232805d2d0658c1a8` of cleverly-tmle, which is on the row's branch
`claude/project-thread-pzqu72`. Run it on **your own session's development branch**, which stays at that commit: every push of results goes
to the branch `<your branch>-ckpt`. In the machine's one clone:

```bash
cd /home/user/cleverly-tmle
BR=<your development branch>
SHARD=<i>   # your shard, 1 to 6
git fetch origin claude/project-thread-pzqu72
git checkout -B $BR 98b6dd882d8f035b68dde04232805d2d0658c1a8
git push -u origin $BR
uv sync --locked --extra dev
cat > $HOME/x332.env <<ENV
cd /home/user/cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export J=\$(nproc --all) PYTHONPATH=src BR=$BR SHARD=$SHARD O=$HOME/x332-shard$SHARD
ENV
. $HOME/x332.env
git rev-parse HEAD; git rev-parse @{u}; git status -s; echo $J $SHARD
```

If your branch exists on the remote with other commits, stop and report it. Both hashes must equal the commit above and `git status -s`
must be empty. In a sparse checkout, first run `git sparse-checkout add "tests/canonical/learned_rule_fold_covariance/**"`.

Make the worktree that checkpoint pushes use:

```bash
. $HOME/x332.env
git worktree add --no-checkout -b $BR-ckpt $HOME/x332-ckpt HEAD
cat > $HOME/x332-ckpt.sh <<SH
#!/bin/bash
# Push the shard's output (checkpoints, shard.json, run.log) as one archive.
set -e
tar -C \$HOME --warning=no-file-changed -czf \$HOME/x332-ckpt/x332-shard$SHARD.tar.gz x332-shard$SHARD || [ \$? -eq 1 ]
cd \$HOME/x332-ckpt
git add -f --sparse x332-shard$SHARD.tar.gz
git commit -q --amend -m "X332 shard $SHARD checkpoint"
timeout 600 git push -q -f origin $BR-ckpt
SH
chmod +x $HOME/x332-ckpt.sh
cd $HOME/x332-ckpt && git read-tree --empty && git commit -q --allow-empty -m "X332 shard checkpoint"
```

The archive ends near 40 MB: about 72,000 files of 0.5 KB.

## Run

```bash
. $HOME/x332.env
nohup .venv/bin/python -m tests.canonical.learned_rule_fold_covariance.regenerate --output $O --jobs $J --shard $SHARD/6 > $HOME/x332.log 2>&1 &
echo $! > $HOME/x332.pid
```

The driver refuses to start unless the tree is clean, HEAD equals its pushed upstream and each thread variable is 1. On a refusal fix the
environment only. Never pass `--fresh`. The log goes beside `$O`, never into it.

Wait with this call, Bash timeout `3300000`, and repeat it while it prints `running`:

```bash
. $HOME/x332.env
python3 /home/user/cleverly-beta-plans/tools/wait_run.py --pid $(cat $HOME/x332.pid) --log $HOME/x332.log \
  --checkpoint-cmd $HOME/x332-ckpt.sh --max-minutes 50 \
  --progress-cmd "find $O/checkpoints -type f | wc -l"
```

- Never end your turn while the shard runs: an idle cloud machine restarts and kills it. If the long timeout is refused, use
  `--max-minutes 9` with timeout `600000`, and say so in the report.
- **At the first checkpoint** compare the rate with this brief: about 41 CPU-hours for about 72,000 files. The settings differ in cost: one EP
  fit takes 26 seconds, 16,000 of the 432,000 fits, and most others about 1 second. When the shard is on track to pass 16 hours, tell the row
  thread once and go on.
- **Relaunch after a stop.** Run the same command with the same `--output`: a shard resumes from its own checkpoints. A new machine first
  restores them: `git fetch origin $BR-ckpt && git show FETCH_HEAD:x332-shard$SHARD.tar.gz | tar -xz -C $HOME`.
- **Failures.** A fit that fails is recorded and never refilled. A traceback that stops the run is reported, not worked around.

## After the run

1. The log's last line must read `complete: True`, and `git status -s` must be empty: a shard writes nothing into the repository.
2. Run `$HOME/x332-ckpt.sh` once more. If the push fails with "commit_refs", push through the REST git data API: `git/blobs`,
   `git/trees`, `git/commits`, then `-X PATCH git/refs/heads/<branch>-ckpt`.

## Report

Send the row thread ("Build learned-rule interval repair [X332]") one message, after the final push or when the run cannot go on. Give the
shard, the branch and commit of the archive, the `complete` value and `keys` of `shard.json`, wall time, `nproc --all`, and any restart.
Do not merge the shards, read no result, and open no pull request.

Scratch: $HOME/x332-shard*, $HOME/x332-ckpt, $HOME/x332.log, $HOME/x332.pid, $HOME/x332.env, $HOME/x332-ckpt.sh

When the row thread confirms receipt, delete the scratch, remove the worktree with `git worktree remove --force $HOME/x332-ckpt`, and stop.

## The merge, by the row thread

Check out the run's commit in a worktree on a local branch whose upstream is a runner's branch (still at that commit), unpack the six
archives, and run the same module with `--output <new folder> --jobs 4 --merge <six folders>`. It refuses unless every shard is complete, at
this commit, and the shards hold every key once.
