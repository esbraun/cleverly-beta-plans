# Runner brief: X337 rerun of longitudinal-mtp

PRIORITY: fix study. Mid-size model, medium effort. Mechanical work only: change no code, threshold, seed, test or artifact, and never
rerun anything to change a result.

- **Reason (invalidated):** the probe projects a failed verdict for the control `crossfit_overfitting/in_sample_control`
  ([study phase](study-phase.md#what-the-probe-shows)). A red control is the expected result. It is not a problem of the run.
- **Placement: one cloud runner, 4 cores.** Python only: `--skip-reference` reuses the committed `lmtp` rows. The driver has no `--shard`.
- **Work, from the seconds a fit took in the screen:** 38 CPU-hours, about 10 hours of fitting and 11 to a pushed result.
- **Budget stop:** after 20 hours of fitting, stop the run, push its checkpoints and report.

| study | module | output |
| --- | --- | --- |
| `longitudinal-mtp` | `tests.canonical.longitudinal_mtp.regenerate` | `tests/canonical/longitudinal_mtp/` |

## Setup

The run uses commit `e699880e9ea570f0ddaad587eee4f6002ecff967` of cleverly-tmle, which is on the row's branch
`claude/project-thread-31bgud`. Run it on **your own session's development branch**, which stays at that commit until the run ends. In the
machine's one clone:

```bash
cd /home/user/cleverly-tmle
BR=<your development branch>
git fetch origin claude/project-thread-31bgud
git checkout -B $BR e699880e9ea570f0ddaad587eee4f6002ecff967
git push -u origin $BR
uv sync --locked --extra dev
cat > $HOME/x337.env <<ENV
cd /home/user/cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export J=\$(nproc --all) PYTHONPATH=src BR=$BR C=$HOME/x337-mtp
ENV
. $HOME/x337.env
mkdir -p $C
git rev-parse HEAD; git rev-parse @{u}; git status -s; echo $J
```

If your branch exists on the remote with other commits, stop and report it. Both hashes must equal the commit above and `git status -s`
must be empty. In a sparse checkout, first run `git sparse-checkout add "tests/canonical/longitudinal_mtp/**"`.

Make the worktree that checkpoint pushes use:

```bash
. $HOME/x337.env
git worktree add --no-checkout -b $BR-ckpt $HOME/x337-ckpt HEAD
cat > $HOME/x337-ckpt.sh <<SH
#!/bin/bash
# Push the run's cache as one archive.
set -e
tar -C \$HOME --warning=no-file-changed -czf \$HOME/x337-ckpt/x337-mtp.tar.gz x337-mtp || [ \$? -eq 1 ]
cd \$HOME/x337-ckpt
git add -f --sparse x337-mtp.tar.gz
git commit -q --amend -m "X337 longitudinal-mtp checkpoint"
timeout 600 git push -q -f origin $BR-ckpt
SH
chmod +x $HOME/x337-ckpt.sh
cd $HOME/x337-ckpt && git read-tree --empty && git commit -q --allow-empty -m "X337 longitudinal-mtp checkpoint"
```

## Run

```bash
. $HOME/x337.env
nohup .venv/bin/python -m tests.canonical.longitudinal_mtp.regenerate --skip-reference --jobs $J --cache $C --keep-cache > $HOME/x337.log 2>&1 &
echo $! > $HOME/x337.pid
```

Never pass `--fresh`, `--replicates` or `--skip-properties`. The log goes beside `$C`, never into it. If the driver refuses to start, fix
the environment only.

Wait with this call, Bash timeout `600000`, and repeat it while it prints `running`:

```bash
. $HOME/x337.env
python3 /home/user/cleverly-beta-plans/tools/wait_run.py --pid $(cat $HOME/x337.pid) --log $HOME/x337.log \
  --checkpoint-cmd $HOME/x337-ckpt.sh --max-minutes 9 \
  --progress-cmd "find $C -type f | wc -l"
```

- Never end your turn while the run is on: an idle cloud machine restarts and kills it.
- **Relaunch after a stop.** First `git checkout -- tests/canonical/longitudinal_mtp` and check that `git status -s` is empty, since the run
  key hashes the tree. Then run the same command with the same `--cache`: it reuses the finished replicates. A new machine first restores
  them: `git fetch origin $BR-ckpt && git show FETCH_HEAD:x337-mtp.tar.gz | tar -xz -C $HOME`.
- **Failures.** A fit that fails is recorded and never refilled. A traceback that stops the run is reported, not worked around.

## After the run

1. `git status -s` must list only files under `tests/canonical/longitudinal_mtp/`. If it lists others, stop and report them.
2. Commit those files with the message "Rerun longitudinal-mtp under the outcome floor" and push them to `$BR`. If the push fails with
   "commit_refs", push through the REST git data API: `git/blobs`, `git/trees`, `git/commits`, then `-X PATCH git/refs/heads/<branch>`.
3. Run `$HOME/x337-ckpt.sh` once more.

## Report

Send the row thread ("Prepare wide-bounds studies [X337]") one message, after the final push or when the run cannot go on. Give the branch
and commit of the results, the last three lines of the log, wall time, `nproc --all`, and any restart. Read no result and open no pull
request.

Scratch: $HOME/x337-mtp, $HOME/x337-ckpt, $HOME/x337.log, $HOME/x337.pid, $HOME/x337.env, $HOME/x337-ckpt.sh

When the row thread confirms receipt, delete the scratch, remove the worktree with `git worktree remove --force $HOME/x337-ckpt`, and stop.
