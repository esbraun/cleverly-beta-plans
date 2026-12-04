# Runner brief: X94 S-d declared run (twelve shards)

This is a run-only task. Do not change code in cleverly-tmle. Do not change the declaration, its
seeds, tests or thresholds, and never rerun to change a result. Do not read or interpret the
results: the owner thread ("Fix joint learner interval width") merges the shards and reads them.

The declaration is `rows/X94/sd-declaration.md` (rev 2). Its design review and re-review, in
`rows/X94/sd-declaration-review.md`, cleared it.

## Placement

The whole run is about 950 CPU-h: 3,600 property draws and 1,000 table fits at about 741 CPU-s
each. It is split into twelve shards. Each shard is about 79 CPU-h on one 4-core cloud runner,
about 20 to 24 h of wall time. Each runner runs one shard `k` of 12.

## Setup

- **Code:** cleverly-tmle commit `336ce617d3` (branch `claude/project-thread-icanou`). Check out
  exactly that commit and leave the tree clean. The run guard refuses a dirty tree, or a `HEAD`
  that differs from its upstream.

  ```bash
  git fetch origin claude/project-thread-icanou
  git checkout -B claude/x94-sd-run-<k> 336ce617d3
  git push -u origin claude/x94-sd-run-<k>
  git status -s          # must print nothing
  ```

- **Environment:** exactly `uv sync --frozen --extra dev --extra torch`, and no other install. Do
  not install a torch wheel by hand, and do not upgrade anything.
  - The run's resume key holds the Python, NumPy, SciPy, pandas and scikit-learn versions. A shard
    built any other way cannot resume or merge.
  - If the disk is too small for the torch extra, stop and report. Do not substitute a wheel.
  - Record `.venv/bin/python -c "import sys,numpy,scipy,pandas,sklearn;print(sys.version,numpy.__version__,scipy.__version__,pandas.__version__,sklearn.__version__)"`.
- **Thread variables,** for every command (the guard refuses otherwise):

  ```bash
  export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
         VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONPATH=.
  ```

- **Paths:** keep the output under your home directory, outside the repository, so a restart
  keeps it: `OUT=$HOME/sd-shard-<k>`.
- **Scratch:** `$OUT` and the results worktree below. Delete both at the end, after the final push
  succeeds.

## The run

```bash
nohup .venv/bin/python tests/canonical/deep_ltmle_stack/regenerate.py --shard <k>/12 \
    --output $OUT --jobs $(nproc --all) > $HOME/sd-shard.log 2>&1 &
```

The shard prints `shard <k>/12: N keys into ...`. At the end it prints
`shard <k>/12 wrote ...; complete: True`. Its `$OUT/shard.json` then reads `"complete": true`.

## Keeping the session alive

Cloud runner machines restart when a session sits idle, and lately they have restarted about every
30 minutes. Keep your session active for the whole run:
- Poll in the foreground with sleep-and-check every few minutes.
- Never end your turn mid-run.
- Each check prints one short line: whether the process is alive, the checkpoints written
  (`find $OUT/checkpoints -name '*.pkl.gz' -path '*properties*' | wc -l`, plus the `primary` ones)
  out of N, and the last log line.

After a restart, relaunch the same command into the same `$OUT`. Every key already checkpointed is
read, not refitted. If `$OUT` was lost, restore it from your results branch (below) first, then
relaunch.

## Checkpoints and partial results

Push your checkpoints so that a lost machine loses at most about an hour. Use a separate worktree,
never the run's checkout: a commit there would move `HEAD` and the guard would refuse the resume.

```bash
git worktree add $HOME/sd-results-<k> -b claude/x94-sd-results-<k> 336ce617d3
# every hour, and at the end:
rsync -a $OUT/ $HOME/sd-results-<k>/sd-run/shard-<k>/
cd $HOME/sd-results-<k> && git add -f sd-run && \
  git commit -qm "X94 S-d shard <k>: checkpoints" && git push -u origin claude/x94-sd-results-<k>
```

If `git push` fails on the server side ("commit_refs"), push with the GitHub `push_files` tool.

## Budget

Check the rate after the first hour: about 19 draws per hour on 4 cores. If the shard is on track
to finish more than 50% later than 24 h, report it to the owner thread and keep running. If it
passes 48 h, stop and report.

## When it finishes

1. Make sure `shard.json` reads `"complete": true`. Do a final rsync, commit
   ("X94 S-d shard <k>: done") and push to `claude/x94-sd-results-<k>`.
2. Report back to the thread "Fix joint learner interval width" with:
   - the shard, the results branch and its final commit;
   - the wall time, the restarts, and the versions line above;
   - `shard.json`'s `complete` and `keys`, and the last 10 lines of `$HOME/sd-shard.log`.
3. Do not merge shards, open a PR or read any result. Delete `$OUT` and the worktree after the
   push.
