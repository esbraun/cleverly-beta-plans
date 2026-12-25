# Runner brief: the pilot of `cumulative-bound-omission` (X340)

PRIORITY: fix study. Mid-size model, medium effort. Mechanical work only: change no code, seed, count, test or artifact, and never rerun
anything to change a result.

- **Placement: one cloud runner with 4 cores.** Python only.
- **Work, from trial fits on 4 busy cores:** about 18 CPU-hours, so 4.5 to 5 hours of fitting and about 6 hours to the pushed result.
  C2 is 5.2 of them, C6 4.7, C1 2.5 and C3 2.3. A process takes at most 330 MB.
- It decides which cells the study declares, and is no part of its evidence.
- **Budget stop:** when the run has fitted for more than 10 hours, stop it, push what it holds and report.

## Setup

The run uses commit `ff82e245feada43d04ecdfa6b1954190fe888f28` of cleverly-tmle, on the row's branch `claude/project-thread-qairtg`.
Run it on **your own session's development branch**, which stays at that commit. Every push of results goes to `<your branch>-ckpt`.

```bash
cd /home/user/cleverly-tmle
BR=<your development branch>
git fetch origin claude/project-thread-qairtg
git checkout -B $BR ff82e245feada43d04ecdfa6b1954190fe888f28
git push -u origin $BR
uv sync --locked --extra dev
cat > $HOME/x340.env <<ENV
cd /home/user/cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export J=\$(nproc --all) PYTHONPATH=.:src BR=$BR O=$HOME/x340-pilot
ENV
. $HOME/x340.env
git rev-parse HEAD; git status -s; echo $J
```

If your branch exists on the remote with other commits, stop and report it. The hash must equal the commit above and `git status -s` must be
empty. No study's row data is needed, so a sparse checkout is enough.

Make the worktree that checkpoint pushes use:

```bash
. $HOME/x340.env
git worktree add --no-checkout -b $BR-ckpt $HOME/x340-ckpt HEAD
cat > $HOME/x340-ckpt.sh <<SH
#!/bin/bash
# Push the pilot's blocks as one archive.
set -e
tar -C $HOME --warning=no-file-changed -czf $HOME/x340-ckpt/x340-pilot.tar.gz x340-pilot || [ \$? -eq 1 ]
cd $HOME/x340-ckpt
git add -f --sparse x340-pilot.tar.gz
git commit -q --amend -m "X340 pilot checkpoint"
timeout 600 git push -q -f origin $BR-ckpt
SH
chmod +x $HOME/x340-ckpt.sh
cd $HOME/x340-ckpt && git read-tree --empty && git commit -q --allow-empty -m "X340 pilot checkpoint"
```

## Run

```bash
. $HOME/x340.env
nohup .venv/bin/python -W ignore -m tests.studies.cumulative_bound_omission_pilot --output $O --jobs $J > $HOME/x340.log 2>&1 &
echo $! > $HOME/x340.pid
```

Wait with this call, Bash timeout `3300000`, and repeat it while it prints `running`:

```bash
. $HOME/x340.env
python3 /home/user/cleverly-beta-plans/tools/wait_run.py --pid $(cat $HOME/x340.pid) --log $HOME/x340.log \
  --checkpoint-cmd $HOME/x340-ckpt.sh --max-minutes 50 --progress-cmd "find $O/blocks -name '*.parquet' | wc -l"
```

- Never end your turn while the run goes on: an idle cloud machine restarts and kills it. If the long timeout is refused, use
  `--max-minutes 9` with timeout `600000`, and say so in the report.
- The run has 2,232 blocks. The first ones are the slow cells, so their count is no measure of the time left.
- **Relaunch after a stop.** Run the same command with the same `--output`: finished blocks are kept. A new machine first restores them:
  `git fetch origin $BR-ckpt && git show FETCH_HEAD:x340-pilot.tar.gz | tar -xz -C $HOME`. Keep the commit and the installed code as they
  are: a block's name holds a digest of the source, and another source starts from nothing.
- A traceback that stops the run is reported, not worked around. A fit that fails is recorded beside its block and the run goes on.

## After the run

1. The log holds `2,232 of 2,232 blocks` and ends with the tables of gates, readings, failures and decisions. `git status -s` must be empty.
2. Run `$HOME/x340-ckpt.sh` once more. If the push fails with "commit_refs", push through the REST git data API: `git/blobs`, `git/trees`,
   `git/commits`, then `-X PATCH git/refs/heads/<branch>-ckpt`.

## Report

Send the row thread ("Build clipping rule for plan contrasts [X340]") one message, after the final push or when the run cannot go on. Give the
branch and commit of the archive, the number of blocks and failures, wall time, `nproc --all`, and any restart. Interpret no result, and open no
pull request.

Scratch: $HOME/x340-pilot, $HOME/x340-ckpt, $HOME/x340.log, $HOME/x340.pid, $HOME/x340.env, $HOME/x340-ckpt.sh

When the row thread confirms receipt, delete the scratch, remove the worktree with `git worktree remove --force $HOME/x340-ckpt`, and stop.
