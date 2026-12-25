# Runner brief: the screen of the registered studies (X337)

PRIORITY: fix study. Mid-size model, medium effort. Mechanical work only: change no code, seed, count, test or artifact, and never rerun
anything to change a result.

- **Placement: four cloud runners, 4 cores each, one shard each.** Python only. Shard `i` fits the studies of `screen/shard<i>.txt` in this
  folder. Shard 1 is one long study.
- **Work, from trial fits:** about 62 CPU-hours for both trees, 16 to 20 per shard. That is 4 to 5 hours of fitting per runner, and 6 to the
  pushed result. The costs rest on 1 to 6 trial fits a study, so a shard can be off by half.
- It fits the first 5 to 25 committed draws of every cell with the library before the change (`base`) and after it (`head`). It is a screen and
  no evidence for a method.
- **Budget stop:** when a shard has fitted for more than 12 hours, stop it, push what it holds and report.

## Setup

The head tree is commit `12fe60a93a2c3062b1cc57c93a6aa219588af90a` of cleverly-tmle, on the row's branch `claude/project-thread-31bgud`.
The base tree is commit `1cc77dbac7d8075b1ac4386e1c419ca537dc165c`. Run the head tree on **your own session's development branch**, which
stays at that commit. Every push of results goes to `<your branch>-ckpt`. Both trees need the committed rows of every study, so both are full
checkouts of about 4 GB each.

```bash
cd /home/user/cleverly-tmle
BR=<your development branch>
SHARD=<i>   # your shard, 1 to 4
git fetch origin claude/project-thread-31bgud main
git checkout -B $BR 12fe60a93a2c3062b1cc57c93a6aa219588af90a
git push -u origin $BR
git sparse-checkout disable
git worktree add --detach $HOME/x337-base 1cc77dbac7d8075b1ac4386e1c419ca537dc165c
git -C $HOME/x337-base sparse-checkout disable
uv sync --locked --extra dev
uv pip install torch --index-url https://download.pytorch.org/whl/cpu
cat > $HOME/x337.env <<ENV
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export J=\$(nproc --all) BR=$BR SHARD=$SHARD H=/home/user/cleverly-tmle B=$HOME/x337-base O=$HOME/x337-screen$SHARD
export LIST=/home/user/cleverly-beta-plans/rows/X337/screen/shard$SHARD.txt
ENV
. $HOME/x337.env
git -C $H rev-parse HEAD; git -C $B rev-parse HEAD; git -C $H status -s; git -C $B status -s; wc -l < $LIST; echo $J
$H/.venv/bin/python -c "import torch; print(torch.__version__)"
```

If your branch exists on the remote with other commits, stop and report it. The hashes must equal the two commits above, and both `status -s`
must be empty. The list has 1, 78, 79 and 79 lines for shards 1 to 4. If the plans clone lacks it, fetch its `main`. If the PyTorch download is
refused, try `uv pip install torch`. If that fails too, go on without it and say so: one study, `deep-ltmle-stack`, needs it.

Write the two scripts, the run and the checkpoint push:

```bash
. $HOME/x337.env
cat > $HOME/x337-run.sh <<'SH'
#!/bin/bash
# Fit the shard in both trees, head first. Finished fits are kept, so a relaunch goes on.
set -e
. $HOME/x337.env
for ARM in head base; do
  if [ $ARM = head ]; then TREE=$H; else TREE=$B; fi
  cd $TREE
  PYTHONPATH=$TREE:$TREE/src $H/.venv/bin/python -W ignore $H/tests/diagnostics/x337_outcome_floor/screen.py \
    fit --arm $ARM --studies $(cat $LIST) --output $O/$ARM --jobs $J
done
echo "both arms done"
SH
cat > $HOME/x337-ckpt.sh <<'SH'
#!/bin/bash
# Push the shard's fits as one archive.
set -e
. $HOME/x337.env
tar -C $HOME --warning=no-file-changed -czf $HOME/x337-ckpt/x337-screen$SHARD.tar.gz x337-screen$SHARD || [ $? -eq 1 ]
cd $HOME/x337-ckpt
git add -f --sparse x337-screen$SHARD.tar.gz
git commit -q --amend -m "X337 screen shard $SHARD checkpoint"
timeout 600 git push -q -f origin $BR-ckpt
SH
chmod +x $HOME/x337-run.sh $HOME/x337-ckpt.sh
cd $H && git worktree add --no-checkout -b $BR-ckpt $HOME/x337-ckpt HEAD
cd $HOME/x337-ckpt && git read-tree --empty && git commit -q --allow-empty -m "X337 screen checkpoint"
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
- The log has one line for each study and tree. A study can take an hour, so a quiet log is no fault while the count of files grows.
- **Relaunch after a stop.** Run the same command: finished fits are kept. A new machine first does the setup and restores them:
  `git fetch origin $BR-ckpt && git show FETCH_HEAD:x337-screen$SHARD.tar.gz | tar -xz -C $HOME`. Keep the same commit: the tool refuses a folder
  that another commit wrote.
- A fit that fails is recorded in its file, and the run goes on. A traceback that ends the run is reported, not worked around.

## After the run

1. The log's last line must read `both arms done`, and both `status -s` must be empty.
2. Run `$HOME/x337-ckpt.sh` once more. If the push fails with "commit_refs", push through the REST git data API: `git/blobs`, `git/trees`,
   `git/commits`, then `-X PATCH git/refs/heads/<branch>-ckpt`.

## Report

Send the row thread ("Prepare wide-bounds studies [X337]") one message, after the final push or when the run cannot go on. Give the shard, the
branch and commit of the archive, the number of files, wall time, `nproc --all`, whether PyTorch was installed, and any restart. Compare nothing,
read no result, and open no pull request.

Scratch: $HOME/x337-screen*, $HOME/x337-base, $HOME/x337-ckpt, $HOME/x337.log, $HOME/x337.pid, $HOME/x337.env, $HOME/x337-run.sh, $HOME/x337-ckpt.sh

When the row thread confirms receipt, delete the scratch, remove both worktrees with `git worktree remove --force`, and stop.

## Afterwards, by the row thread

Unpack the four archives into one folder for each tree, then run `compare` over the whole list. The cells that it marks go to the probe, on the same
two commits, and then to `project`.
