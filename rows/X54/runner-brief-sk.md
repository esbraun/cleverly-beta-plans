# Brief: declared run of `few-cluster-arm-means` (S-k), X54 part (k)

Kind: **declared run, one cloud runner**. Run-only thread: change no code, threshold, seed, test
or artifact. The design passed the pre-queue design review after fixes (plans
`rows/X54/design-review.md`, `design-review-2.md`, `design-review-3.md`).

Placement (guide/studies.md "Where a study runs"): cloud. The pilot projects 44.6 CPU-h at R 6,000
for all five families. Scaled by S-a's measured 1.4 ratio of declared run to pilot projection, that
is about 62 CPU-h, about 16 h wall on 4 cores, plus about an hour to set up and push. The driver
does not shard. The share is under 24 h, so one runner is enough. The local queue holds X6 items,
so local would wait longer. S-k runs independently of S-j: S-j's results are needed only when the
X54 thread registers S-k.

## Setup

1. Check out **`claude/project-thread-9wjk78` at `fbe60eab3`** in esbraun/cleverly-tmle, on a local
   branch tracking `origin/claude/project-thread-9wjk78`, so `HEAD` equals its upstream: the run
   guard refuses otherwise. Another runner pushes S-j and S-k2 results to this branch. If origin
   has moved past `fbe60eab3`, use the newest origin head only if every commit after `fbe60eab3`
   touches nothing outside `tests/canonical/few_cluster_floor_stacked/` and
   `tests/canonical/few_cluster_arm_means_ltmle/`. Otherwise stop and report.
2. `python -m venv .venv && .venv/bin/pip install -e ".[dev]"`, then
   `.venv/bin/pip freeze > /tmp/freeze-x54-sk.txt`. Keep the tree clean and don't pull while the
   run is going.
3. `nproc --all` gives the job count (4 expected). Peak memory is small (under 1 GB per worker).

## Keepalive

Cloud runner machines restart when a session sits idle, which kills background jobs. Keep the
session active for the whole run: start the run in the background with its output to a log, then
poll in the foreground (`sleep 240; tail -3 /tmp/sk.log`) every few minutes. Never end your turn
mid-run. After a restart, rerun the same command with a **new empty** `--output`. Checkpoints under
`~/.cache/cleverly/runs/few-cluster-arm-means/` are reused if the cache survived, and `run.log` says
what was reused. Never pass `--fresh` on a restart.

## Run

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
.venv/bin/python -m tests.canonical.few_cluster_arm_means.regenerate \
    --output /tmp/sk-out-1 --jobs $(nproc --all) > /tmp/sk.log 2>&1
```

At the first checkpoint, compare the measured rate with this brief's: about 27 CPU-s per replicate
of the whole ladder, with DR-TMLE the slowest fit. If the run is on track to finish more than 50%
later than 16 h, tell the X54 thread.

When it ends, the driver copies the artifacts, `manifest.json` and `run.log` into
`tests/canonical/few_cluster_arm_means/`. The study is `reporting`, so red cells publish and the
run exits 0. Commit only the files it copied, with the message
`X54 (k): declared run of few-cluster-arm-means`. Then run
`git pull --no-rebase origin claude/project-thread-9wjk78` and
`git push origin claude/project-thread-9wjk78`. If the push fails server-side ("commit_refs"),
push the files with the GitHub `push_files` tool. Open no PR.

## Relaunch trap

A run copies primary artifacts into `tests/canonical/few_cluster_arm_means/` before it finishes, and
the run key hashes the tree. Before any relaunch, move those untracked or modified files out of the
tree, check `git status -s` is empty, and confirm the log reuses the cached phase.

## Outcomes

- **Run ends** (pass or red cells): commit and push the copied files as above, and report. Don't
  rerun, re-draw or change anything. The X54 thread reads every red.
- **A crash or refusal**: report the message and change nothing.

Commit trailers: put no model name in any commit message.

## Report to the X54 thread

The commit, wall time, cores, fits lost per cell, and the run's summary of gated cells (or "no red
cells"). Attach the freeze file's path.
