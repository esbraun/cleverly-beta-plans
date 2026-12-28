# Runner brief: probe of the registered studies (X337), five shards

PRIORITY: fix study. Mid-size model, medium effort. Mechanical work only: change no code, seed, count, test or artifact, and never rerun
anything to change a result.

Run-only threads, one shard each. Shards 1 to 3 come from the first three shards of the screen and shards 4 and 5 from its fourth. A shard refits up to 300 committed draws of the cells that the screen marked, with the library before the
change and after it. It writes scratch files only: no results PR, no cleverly-tmle commit but the checkpoint branch.

Expected on 4 cores: shards 1 to 3 about 1 to 2 hours (shard 1 took 55 minutes), shard 4 about 5 hours, shard 5 about 4 hours. Budget 12 hours. The costs that the
screen measured overstate the time, by four times in shard 1.

- Your development branch: `BR` below. The checkpoint branch is `$BR-ckpt`.
- Library after the change: cleverly-tmle `12fe60a93a2c3062b1cc57c93a6aa219588af90a`.
- Library before the change: cleverly-tmle `1cc77dbac7d8075b1ac4386e1c419ca537dc165c`.
- The cells: `rows/X337/probe/shard<i>.csv` of the plans repo, `main`.

## Setup

Both trees need the committed rows of every study, so both are full checkouts of about 4 GB each.

```bash
cd /home/user/cleverly-tmle
BR=<your development branch>
SHARD=<i>   # your shard, 1 to 5
git fetch origin claude/project-thread-31bgud main
git checkout -B $BR 12fe60a93a2c3062b1cc57c93a6aa219588af90a
git push -u origin $BR
git sparse-checkout disable
git worktree add --detach $HOME/x337-base 1cc77dbac7d8075b1ac4386e1c419ca537dc165c
git -C $HOME/x337-base sparse-checkout disable
uv sync --locked --extra dev
cat > $HOME/x337.env <<ENV
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export J=\$(nproc --all) BR=$BR SHARD=$SHARD H=/home/user/cleverly-tmle B=$HOME/x337-base O=$HOME/x337-probe$SHARD
export CELLS=/home/user/cleverly-beta-plans/rows/X337/probe/shard$SHARD.csv
ENV
. $HOME/x337.env
git -C $H rev-parse HEAD; git -C $B rev-parse HEAD; git -C $H status -s; git -C $B status -s; wc -l < $CELLS; echo $J
```

If your branch exists on the remote with other commits, stop and report it. The hashes must equal the two commits above, and both `status -s`
must be empty. Shard 5 has studies with networks: if `$H/.venv/bin/python -c "import torch"` fails there, run
`uv pip install torch --index-url https://download.pytorch.org/whl/cpu` in `$H`. If the plans clone lacks the cells file, fetch its `main`.

Write the two scripts, the run and the checkpoint push:

```bash
. $HOME/x337.env
cat > $HOME/x337-run.sh <<'SH'
#!/bin/bash
# Fit the shard's cells in both trees, head first. Finished fits are kept, so a relaunch goes on.
set -e
. $HOME/x337.env
for ARM in head base; do
  if [ $ARM = head ]; then TREE=$H; else TREE=$B; fi
  cd $TREE
  PYTHONPATH=$TREE:$TREE/src $H/.venv/bin/python -W ignore $H/tests/diagnostics/x337_outcome_floor/screen.py \
    fit --arm $ARM --cells $CELLS --output $O/$ARM --jobs $J
done
echo "both arms done"
SH
cat > $HOME/x337-ckpt.sh <<'SH'
#!/bin/bash
# Push the shard's fits as one archive.
set -e
. $HOME/x337.env
tar -C $HOME --warning=no-file-changed -czf $HOME/x337-ckpt/x337-probe$SHARD.tar.gz x337-probe$SHARD || [ $? -eq 1 ]
cd $HOME/x337-ckpt
git add -f --sparse x337-probe$SHARD.tar.gz
git commit -q --amend -m "X337 probe shard $SHARD checkpoint"
timeout 600 git push -q -f origin $BR-ckpt
SH
chmod +x $HOME/x337-run.sh $HOME/x337-ckpt.sh
cd $H && git worktree add --no-checkout -b $BR-ckpt $HOME/x337-ckpt HEAD
cd $HOME/x337-ckpt && git read-tree --empty && git commit -q --allow-empty -m "X337 probe checkpoint"
```

## Run

```bash
. $HOME/x337.env
nohup $HOME/x337-run.sh > $HOME/x337.log 2>&1 &
echo $! > $HOME/x337.pid
```

Wait with this call, Bash timeout `600000`, and repeat it while it prints `running`:

```bash
. $HOME/x337.env
python3 /home/user/cleverly-beta-plans/tools/wait_run.py --pid $(cat $HOME/x337.pid) --log $HOME/x337.log \
  --checkpoint-cmd $HOME/x337-ckpt.sh --max-minutes 9 --progress-cmd "find $O -name '*.json' | wc -l"
```

- Never end your turn while the shard runs: an idle cloud machine restarts and kills it.
- The log has one line for each study and tree. A study can take an hour or more, so a quiet log is no fault while the count of files grows.
- If the count does not grow for 45 minutes, report the study to the row thread and leave the run as it is.
- **Relaunch after a stop.** Run the same command: finished fits are kept. A new machine first does the setup and restores them:
  `git fetch origin $BR-ckpt && git show FETCH_HEAD:x337-probe$SHARD.tar.gz | tar -xz -C $HOME`. Keep the same commit: the tool refuses a folder
  that another commit wrote.
- A fit that fails is recorded in its file, and the run goes on. A traceback that ends the run is reported, not worked around.

## After the run

1. The log's last line must read `both arms done`, and both `status -s` must be empty.
2. Run `$HOME/x337-ckpt.sh` once more. If the push fails with "commit_refs", push through the REST git data API: `git/blobs`, `git/trees`,
   `git/commits`, then `-X PATCH git/refs/heads/<branch>-ckpt`.

## Report

Send the row thread ("Prepare wide-bounds studies [X337]") one message, after the final push or when the run cannot go on. Give the shard, the
branch and commit of the archive, the number of files in each tree, wall time, `nproc --all`, and any restart. Compare nothing, read no result,
and open no pull request.

Scratch: $HOME/x337-probe*, $HOME/x337-base, $HOME/x337-ckpt, $HOME/x337.log, $HOME/x337.pid, $HOME/x337.env, $HOME/x337-run.sh, $HOME/x337-ckpt.sh

When the row thread confirms receipt, delete the scratch, remove both worktrees with `git worktree remove --force`, and stop.
