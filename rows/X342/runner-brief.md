# Runner brief: X342 declared runs of S1 and S2

Mid-size model, medium effort. Mechanical work only: change no code, threshold, seed, test or
artifact, and never rerun anything to change a result.

- **Placement: one cloud runner, 4 cores.** Python only, no comparator, no sharding.
- **Work, from the pilots' rate:** S1 has 8,400 fits, about 1 CPU-hour. S2 has 150,800 fits, about 3.5 CPU-hours. That is about
  75 minutes of fitting on 4 cores, plus setup and verdicts. Expect a pushed result within about 3 hours.
- **Budget stop:** when one study has fitted for more than 4 hours, stop it and report.

| | study | module |
| --- | --- | --- |
| S1 | `band-t-reference-stochastic` | `tests.canonical.band_t_reference_stochastic.regenerate` |
| S2 | `in-sample-design-width-clusters` | `tests.canonical.in_sample_design_width_clusters.regenerate` |

## Setup

Branch `claude/project-thread-2mor0p` of cleverly-tmle, commit `2a4b6a21752c36c1647d40a3623974231f780ec4` exactly. The row thread does not push to
this branch until you report. In the machine's one clone:

```bash
cd /home/user/cleverly-tmle
git fetch origin claude/project-thread-2mor0p
git checkout -B claude/project-thread-2mor0p --track origin/claude/project-thread-2mor0p
uv sync --locked --extra dev
cat > $HOME/x342.env <<'ENV'
cd /home/user/cleverly-tmle
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export J=$(nproc --all) PYTHONPATH=src
S1=band_t_reference_stochastic
S2=in_sample_design_width_clusters
ENV
. $HOME/x342.env
git rev-parse HEAD; git rev-parse @{u}; git status -s; echo $J
```

Both hashes must equal the commit above and `git status -s` must be empty. In a sparse checkout, first run
`git sparse-checkout add "tests/canonical/band_t_reference_stochastic/**" "tests/canonical/in_sample_design_width_clusters/**"`.

Make the worktree that checkpoint pushes use:

```bash
. $HOME/x342.env
git worktree add --no-checkout -b claude/project-thread-2mor0p-ckpt $HOME/x342-ckpt HEAD
cat > $HOME/x342-ckpt.sh <<'SH'
#!/bin/bash
# Push the driver's scratch (cached phases and checkpoints) as one archive.
set -e
tar -C $HOME/.cache/cleverly --warning=no-file-changed -czf $HOME/x342-ckpt/x342-runs.tar.gz runs || [ $? -eq 1 ]
cd $HOME/x342-ckpt
git add -f --sparse x342-runs.tar.gz
git commit -q --amend -m "X342 checkpoint" || git commit -q -m "X342 checkpoint"
timeout 600 git push -q -f origin claude/project-thread-2mor0p-ckpt
SH
chmod +x $HOME/x342-ckpt.sh
cd $HOME/x342-ckpt && git read-tree --empty && git commit -q --allow-empty -m "X342 checkpoint"
```

## Run S1, then S2

Run one study at a time. For each, with `S=$S1` and later `S=$S2`:

```bash
. $HOME/x342.env; S=$S1
nohup .venv/bin/python -m tests.canonical.$S.regenerate --output $HOME/x342-out-$S --jobs $J > $HOME/x342-$S.log 2>&1 &
echo $! > $HOME/x342-$S.pid
```

The driver refuses to start unless the tree is clean, HEAD equals its pushed upstream and each thread variable is 1. On a refusal
fix the environment only. Never pass `--fresh`. `--output` must not exist or must be empty.

Wait with this call, Bash timeout `3300000`, and repeat it while it prints `running`:

```bash
. $HOME/x342.env; S=$S1
python3 /home/user/cleverly-beta-plans/tools/wait_run.py --pid $(cat $HOME/x342-$S.pid) --log $HOME/x342-$S.log \
  --done-file $HOME/x342-out-$S/manifest.json --checkpoint-cmd $HOME/x342-ckpt.sh --max-minutes 50 \
  --progress-cmd "find $HOME/.cache/cleverly/runs -type f | wc -l"
```

- Never end your turn while a study runs: an idle cloud machine restarts and kills it. If the long timeout is refused, use
  `--max-minutes 9` with timeout `600000`, and say so in the report.
- **Relaunch after a stop.** Move untracked files under `tests/canonical/$S/` out of the tree, check that `git status -s` is empty,
  and run the same command with a new `--output` (`...-2`) and log. Check that the log says it reused cached work. A new
  machine first restores the archive: `git fetch origin claude/project-thread-2mor0p-ckpt && git show FETCH_HEAD:x342-runs.tar.gz | tar -xz -C $HOME/.cache/cleverly`.
- **Failures.** A fit that fails is recorded and never refilled. A traceback that stops the run is reported, not worked around.
  A red verdict still copies its artifacts and then exits with an error: commit them as below and go on to S2.

## After each study

1. `git status -s` must list files under `tests/canonical/$S/` only.
2. Commit them all: `git add -f tests/canonical/$S && git commit -m "X342: $S declared run"`, with your session's trailers. Then
   `git push origin claude/project-thread-2mor0p`. S2 starts from this pushed commit. If the push fails with "commit_refs",
   push through the REST git data API: `git/blobs`, `git/trees`, `git/commits`, then `-X PATCH git/refs/heads/<branch>`.

## Report

Send the row thread ("Build over-wide support label fix [X342]") one message, after both studies are pushed or when a run cannot go
on. Give for each study: the commit, every red cell with its reading or "none", the failure count, wall time, `nproc --all`, and
any restart. Do not interpret a red cell. Open no pull request.

Scratch: $HOME/x342-out-*, $HOME/x342-ckpt, $HOME/x342*.log, $HOME/x342*.pid, $HOME/x342.env, $HOME/x342-ckpt.sh, $HOME/.cache/cleverly/runs

When the row thread confirms receipt, delete the scratch, remove the worktree with `git worktree remove --force $HOME/x342-ckpt`, and
stop. The row thread deletes the checkpoint branch.
