# Runner brief: X327 declared run of snmm-few-rows

Mid-size model, medium effort. Mechanical work only: change no code, threshold, seed, test or artifact, and never rerun anything to
change a result.

- **Placement: one cloud runner, 4 cores.** Python only, no comparator. The driver has no shards.
- **Work, from the pilot's rate:** 350,000 kept fits and 12,000 primary estimates, about 22 CPU-hours. That is about 5.5 hours of
  fitting on 4 cores, plus setup and verdicts. Expect a pushed result within about 7 hours.
- **Budget stop:** when it has fitted for more than 11 hours, stop it and report.

| study | module |
| --- | --- |
| `snmm-few-rows` | `tests.canonical.snmm_few_rows.regenerate` |

## Setup

The run uses commit `de96b5af6be148ae81308321bb338dda470a9a60` of cleverly-tmle, which is on the row's branch `claude/project-thread-b4vxmq`. Run it on **your own
session's development branch** and push only there: the row thread keeps working on its own branch. In the machine's one clone:

```bash
cd /home/user/cleverly-tmle
BR=<your development branch>
git fetch origin claude/project-thread-b4vxmq
git checkout -B $BR de96b5af6be148ae81308321bb338dda470a9a60
git push -u origin $BR
uv sync --locked --extra dev
cat > $HOME/x327.env <<ENV
cd /home/user/cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export J=\$(nproc --all) PYTHONPATH=src BR=$BR
S=snmm_few_rows
ENV
. $HOME/x327.env
git rev-parse HEAD; git rev-parse @{u}; git status -s; echo $J
```

If your branch exists on the remote with other commits, stop and report it. Both hashes must equal the commit above and
`git status -s` must be empty. In a sparse checkout, first run
`git sparse-checkout add "tests/canonical/snmm_few_rows/**" "tests/canonical/snmm_near_floor/**" "tests/canonical/snmm_cell_floor/**"`.

Make the worktree that checkpoint pushes use:

```bash
. $HOME/x327.env
git worktree add --no-checkout -b $BR-ckpt $HOME/x327-ckpt HEAD
cat > $HOME/x327-ckpt.sh <<SH
#!/bin/bash
# Push the driver's scratch (cached phases and checkpoints) as one archive.
set -e
tar -C \$HOME/.cache/cleverly --warning=no-file-changed -czf \$HOME/x327-ckpt/x327-runs.tar.gz runs || [ \$? -eq 1 ]
cd \$HOME/x327-ckpt
git add -f --sparse x327-runs.tar.gz
git commit -q --amend -m "X327 checkpoint" || git commit -q -m "X327 checkpoint"
timeout 600 git push -q -f origin $BR-ckpt
SH
chmod +x $HOME/x327-ckpt.sh
cd $HOME/x327-ckpt && git read-tree --empty && git commit -q --allow-empty -m "X327 checkpoint"
```

## Run

```bash
. $HOME/x327.env
nohup .venv/bin/python -m tests.canonical.$S.regenerate --output $HOME/x327-out --jobs $J > $HOME/x327.log 2>&1 &
echo $! > $HOME/x327.pid
```

The driver refuses to start unless the tree is clean, HEAD equals its pushed upstream and each thread variable is 1. On a refusal fix
the environment only. Never pass `--fresh`. `--output` must not exist or must be empty.

Wait with this call, Bash timeout `3300000`, and repeat it while it prints `running`:

```bash
. $HOME/x327.env
python3 /home/user/cleverly-beta-plans/tools/wait_run.py --pid $(cat $HOME/x327.pid) --log $HOME/x327.log \
  --done-file $HOME/x327-out/manifest.json --checkpoint-cmd $HOME/x327-ckpt.sh --max-minutes 50 \
  --progress-cmd "find $HOME/.cache/cleverly/runs -type f | wc -l"
```

- Never end your turn while the study runs: an idle cloud machine restarts and kills it. If the long timeout is refused, use
  `--max-minutes 9` with timeout `600000`, and say so in the report.
- **At the first checkpoint** compare the rate with this brief. When the run is on track to take more than 50% longer, tell the row
  thread once and go on.
- **Relaunch after a stop.** Move untracked files under `tests/canonical/snmm_few_rows/` out of the tree, check that `git status -s` is
  empty, and run the same command with a new `--output` (`$HOME/x327-out-2`) and log. Check that the log says it reused cached work. A new
  machine first restores the archive:
  `git fetch origin $BR-ckpt && git show FETCH_HEAD:x327-runs.tar.gz | tar -xz -C $HOME/.cache/cleverly`.
- **Failures.** A fit that fails is recorded and never refilled. A traceback that stops the run is reported, not worked around. A red
  verdict still copies its artifacts and then exits with an error: commit them as below.

## After the run

1. `git status -s` must list files under `tests/canonical/snmm_few_rows/` only.
2. Commit them all: `git add -f tests/canonical/snmm_few_rows && git commit -m "X327: snmm-few-rows declared run"`, with your session's
   trailers. Then `git push origin $BR`. If the push fails with "commit_refs", push through the REST git data API: `git/blobs`,
   `git/trees`, `git/commits`, then `-X PATCH git/refs/heads/<branch>`.

## Report

Send the row thread ("Build few-row nested mean fix [X327]") one message, after the results are pushed or when the run cannot go on. Give the
branch and commit, every red cell or red row of `gates.csv` with its reading or "none", the failure count, wall time,
`nproc --all`, and any restart. Do not interpret a red cell. Open no pull request.

Scratch: $HOME/x327-out*, $HOME/x327-ckpt, $HOME/x327*.log, $HOME/x327.pid, $HOME/x327.env, $HOME/x327-ckpt.sh, $HOME/.cache/cleverly/runs

When the row thread confirms receipt, delete the scratch, remove the worktree with `git worktree remove --force $HOME/x327-ckpt`, and
stop. The row thread takes the results from your branch.
