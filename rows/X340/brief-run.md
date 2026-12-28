# Runner brief: X340 declared run of cumulative-bound-omission

PRIORITY: fix study. Mid-size model, medium effort. Mechanical work only: change no code, threshold, seed, test or artifact, and never
rerun anything to change a result.

- **Placement: three cloud runners, 4 cores each, one shard each** (`--shard 1/3` to `3/3`). Python only, no comparator.
- **Work, from the pilot's measured rate:** 202,400 keys, about 29 CPU-hours, 10 per shard. That is about 3 hours of fitting per runner.
  A process takes at most 330 MB.
- **Budget stop:** when a shard has fitted for more than 8 hours, stop it, push its checkpoints and report.

| study | module |
| --- | --- |
| `cumulative-bound-omission` | `tests.canonical.cumulative_bound_omission.regenerate` |

## Setup

The run uses commit `1af7b0dfa8749c54bbfa5babbca99edc15667cc5` of cleverly-tmle, which is on the row's branch
`claude/project-thread-qairtg`. Run it on **your own session's development branch**, which stays at that commit: every push of results goes
to the branch `<your branch>-ckpt`. In the machine's one clone:

```bash
cd /home/user/cleverly-tmle
BR=<your development branch>
SHARD=<i>   # your shard, 1 to 3
git fetch origin claude/project-thread-qairtg
git checkout -B $BR 1af7b0dfa8749c54bbfa5babbca99edc15667cc5
git push -u origin $BR
uv sync --locked --extra dev
cat > $HOME/x340.env <<ENV
cd /home/user/cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export J=\$(nproc --all) PYTHONPATH=src BR=$BR SHARD=$SHARD O=$HOME/x340-shard$SHARD
ENV
. $HOME/x340.env
git rev-parse HEAD; git rev-parse @{u}; git status -s; echo $J $SHARD
```

If your branch exists on the remote with other commits, stop and report it. Both hashes must equal the commit above and `git status -s`
must be empty. In a sparse checkout, first run `git sparse-checkout add "tests/canonical/cumulative_bound_omission/**"`.

Make the worktree that checkpoint pushes use:

```bash
. $HOME/x340.env
git worktree add --no-checkout -b $BR-ckpt $HOME/x340-ckpt HEAD
cat > $HOME/x340-ckpt.sh <<SH
#!/bin/bash
# Push the shard's output (checkpoints, shard.json, run.log) as one archive.
set -e
tar -C \$HOME --warning=no-file-changed -czf \$HOME/x340-ckpt/x340-shard$SHARD.tar.gz x340-shard$SHARD || [ \$? -eq 1 ]
cd \$HOME/x340-ckpt
git add -f --sparse x340-shard$SHARD.tar.gz
git commit -q --amend -m "X340 shard $SHARD checkpoint"
timeout 600 git push -q -f origin $BR-ckpt
SH
chmod +x $HOME/x340-ckpt.sh
cd $HOME/x340-ckpt && git read-tree --empty && git commit -q --allow-empty -m "X340 shard checkpoint"
```

The archive holds about 68,000 small files at the end, about 45 MB.

## Run

```bash
. $HOME/x340.env
nohup .venv/bin/python -W ignore -m tests.canonical.cumulative_bound_omission.regenerate --output $O --jobs $J --shard $SHARD/3 > $HOME/x340.log 2>&1 &
echo $! > $HOME/x340.pid
```

The driver refuses to start unless the tree is clean, HEAD equals its pushed upstream and each thread variable is 1. On a refusal fix the
environment only. Never pass `--fresh`. The log goes beside `$O`, never into it.

Wait with this call, Bash timeout `600000`, and repeat it while it prints `running`:

```bash
. $HOME/x340.env
python3 /home/user/cleverly-beta-plans/tools/wait_run.py --pid $(cat $HOME/x340.pid) --log $HOME/x340.log \
  --checkpoint-cmd $HOME/x340-ckpt.sh --max-minutes 9 \
  --progress-cmd "find $O/checkpoints -type f | wc -l"
```

- Never end your turn while the shard runs: an idle cloud machine restarts and kills it.
- Shards 1 and 2 have 67,336 keys, and shard 3 has 67,728. The first 12,000 are the slow cells C1 to C6 (up to 3.5 seconds a key), and most later ones take under a
  quarter of a second, so the count of files is no measure of the time left. When a shard has fitted for 6 hours, tell the row thread once and go on.
- **Relaunch after a stop.** Run the same command with the same `--output`: a shard resumes from its own checkpoints. A new machine first
  restores them: `git fetch origin $BR-ckpt && git show FETCH_HEAD:x340-shard$SHARD.tar.gz | tar -xz -C $HOME`.
- **Failures.** A fit that fails is recorded and never refilled. A traceback that stops the run is reported, not worked around.

## After the run

1. The log's last line must read `complete: True`, and `git status -s` must be empty: a shard writes nothing into the repository.
2. Run `$HOME/x340-ckpt.sh` once more. If the push fails with "commit_refs", push through the REST git data API: `git/blobs`,
   `git/trees`, `git/commits`, then `-X PATCH git/refs/heads/<branch>-ckpt`.

## Report

Send the row thread ("Build clipping rule for plan contrasts [X340]") one message, after the final push or when the run cannot go on. Give the
shard, the branch and commit of the archive, the `complete` value and `keys` of `shard.json`, wall time, `nproc --all`, and any restart.
Do not merge the shards, read no result, and open no pull request.

Scratch: $HOME/x340-shard*, $HOME/x340-ckpt, $HOME/x340.log, $HOME/x340.pid, $HOME/x340.env, $HOME/x340-ckpt.sh

When the row thread confirms receipt, delete the scratch, remove the worktree with `git worktree remove --force $HOME/x340-ckpt`, and stop.

## The merge, by the row thread

Check out the run's commit in a worktree on a local branch whose upstream is a runner's branch (still at that commit), unpack the three
archives, and run the same module with `--output <new folder> --jobs 4 --merge <three folders>`. It refuses unless every shard is complete, at
this commit, and the shards hold every key once.
