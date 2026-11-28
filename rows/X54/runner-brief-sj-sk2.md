# Brief: declared runs of `few-cluster-floor-stacked` (S-j) then `few-cluster-arm-means-cross-fitted-ltmle` (S-k2), X54 parts (j) and (k)

Kind: **two declared runs, one cloud runner, one after the other**. Run-only thread: change no
code, threshold, seed, test or artifact. Both designs passed the pre-queue design review (plans
`rows/X54/design-review.md`: S-j and S-k2 "queue as is").

Placement (guide/studies.md "Where a study runs"): cloud. Projected work, scaled by S-a's measured
1.4 ratio of declared run to pilot projection: S-j about 15 CPU-h, about 4 to 4.5 h wall on 4 cores;
S-k2 about 4 CPU-h, about 1 h. With setup and push, about 6.5 h on one runner. The local queue
holds X6 items, so local would wait longer. Neither driver shards.

## Setup

1. Check out **`claude/project-thread-9wjk78` at `a0e5c0479`** in esbraun/cleverly-tmle, on a local
   branch tracking `origin/claude/project-thread-9wjk78`, so `HEAD` equals its upstream: the run
   guard refuses otherwise. If origin has moved past `a0e5c0479`, reset your local branch to
   `a0e5c0479` only if `git merge-base --is-ancestor a0e5c0479 origin/claude/project-thread-9wjk78`
   holds and the commits after it touch none of `tests/studies/few_cluster_floor*.py`,
   `tests/studies/few_cluster_arm_means_ltmle*.py`, `tests/studies/clustered_unequal_laws.py`,
   `tests/canonical/few_cluster_floor_stacked/` or `tests/canonical/few_cluster_arm_means_ltmle/`;
   otherwise stop and report. The guard needs HEAD equal to upstream, so run from the newest
   origin commit in that case.
2. `python -m venv .venv && .venv/bin/pip install -e ".[dev]"`, then
   `.venv/bin/pip freeze > /tmp/freeze-x54-runner1.txt`. Keep the tree clean and don't pull while a
   run is going.
3. `nproc --all` gives the job count (4 expected). Peak memory is small (under 1 GB per worker).

## Keepalive

Cloud runner machines restart when a session sits idle, which kills background jobs. Keep the
session active for the whole run: start each run in the background with its output to a log, then
poll in the foreground (`sleep 240; tail -3 <log>`) every few minutes. Never end your turn mid-run.
After a restart, rerun the same command with a **new empty** `--output`: checkpoints under
`~/.cache/cleverly/runs/<slug>/` are reused if the cache survived, and `run.log` says what was
reused. Never pass `--fresh` on a restart.

## Run 1: S-j

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
.venv/bin/python -m tests.canonical.few_cluster_floor_stacked.regenerate \
    --output /tmp/sj-out-1 --jobs $(nproc --all) > /tmp/sj.log 2>&1
```

At the first checkpoint, compare the measured rate with this brief's (about 17 CPU-s per
replicate of the whole ladder). If the run is on track to finish more than 50% later than 4.5 h,
tell the X54 thread.

When it ends, the driver copies the artifacts, `manifest.json` and `run.log` into
`tests/canonical/few_cluster_floor_stacked/`. The study is `reporting`, so red cells publish and
the run exits 0. Commit only the files it copied, with the message
`X54 (j): declared run of few-cluster-floor-stacked`, then
`git pull --no-rebase origin claude/project-thread-9wjk78` (another runner may push S-k to the same
branch) and `git push origin claude/project-thread-9wjk78`. If the push fails server-side
("commit_refs"), push the files with the GitHub `push_files` tool. Open no PR.

## Run 2: S-k2

After run 1 is pushed, return to the clean tree with HEAD equal to upstream (the pull above moves
both; check `git status -s` is empty and `git rev-parse HEAD @{u}` match). Then:

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
.venv/bin/python -m tests.canonical.few_cluster_arm_means_ltmle.regenerate \
    --output /tmp/sk2-out-1 --jobs $(nproc --all) > /tmp/sk2.log 2>&1
```

Commit the copied files in `tests/canonical/few_cluster_arm_means_ltmle/` as
`X54 (k): declared run of few-cluster-arm-means-cross-fitted-ltmle`, pull and push as above.

## Relaunch trap

A run copies primary artifacts into `tests/canonical/<study>/` before it finishes, and the run key
hashes the tree. Before any relaunch, move those untracked or modified files out of the tree,
check `git status -s` is empty, and confirm the log reuses the cached phase.

## Outcomes

- **Run ends** (pass or red cells): commit and push the copied files as above, and report. Don't
  rerun, re-draw or change anything. The X54 thread reads every red.
- **A crash or refusal**: report the message and change nothing.

Commit trailers: put no model name in any commit message.

## Report to the X54 thread

For each run: the commit, wall time, cores, fits lost per cell, and the run's summary of gated
cells (or "no red cells"). Attach the freeze file's path.
