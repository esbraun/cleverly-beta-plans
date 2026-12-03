# Runner brief: X94 D2 screen, stage A (50 draws, one runner)

This is a run-only task. Do not change code in cleverly-tmle, and do not change the plan, its rules,
seeds or tests. Do not read or interpret the results; the owner thread ("Fix joint learner
interval width") reads them. The plan is `rows/X94/plan-d2-draft.md` (rev 2.1); its reviews,
in `rows/X94/plan-d2-review.md`, cleared it for the screen.

## Placement

About 9 CPU-h (50 draws at about 11 CPU-min each, dominated by the network ensemble; the replay
takes minutes). One cloud runner on 4 cores: about 2.5 h of fitting, about 3.5 h to a pushed result.

## Setup

- Code: cleverly-tmle commit `2a0cedeca` (branch `claude/project-thread-icanou`). Work on your
  own branch at exactly that commit, pushed:

  ```bash
  git fetch origin claude/project-thread-icanou
  git checkout -B claude/x94-sd2-stageA 2a0cedeca
  git push -u origin claude/x94-sd2-stageA
  ```

- Environment: `uv sync --extra dev --extra torch` (or the CPU wheel:
  `uv pip install torch --index-url https://download.pytorch.org/whl/cpu`).
- Thread variables, for every command (the guard refuses otherwise):

  ```bash
  export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
         VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
  ```

- Keep the cache under your home directory, outside the repository, so a restart keeps it:
  `CACHE=$HOME/sd2-cache`, `OUT=$HOME/sd2-rows/stageA`.

## The run (three steps, in order)

```bash
nohup .venv/bin/python -m tests.studies.deep_ltmle_stack_screen cache --start 0 --draws 50 \
    --jobs $(nproc --all) --cache $CACHE > $HOME/sd2-cache.log 2>&1 &
# when the cache step has exited with 50 files draw-r*.npz in $CACHE:
.venv/bin/python -m tests.studies.deep_ltmle_stack_screen replay --stage A --start 0 --draws 50 \
    --jobs $(nproc --all) --cache $CACHE --out $OUT > $HOME/sd2-replay.log 2>&1
.venv/bin/python -m tests.studies.deep_ltmle_stack_screen read --stage A --out $OUT \
    > $HOME/stageA-reading.json
```

The cache step skips draws whose file exists, so after a restart relaunch the same command. If the
replay step stops, rerun it whole (minutes).

## Keeping the session alive

Cloud runner machines restart when a session sits idle, and they have restarted about every
30 minutes lately. Keep your session active for the whole run with foreground sleep-and-check
polling every few minutes, and never end your turn mid-run. Each check prints one short line: the
process alive or not, cache files done out of 50, and the last log line. After a restart, relaunch
the step that was running.

## Partial results

Every 10 new cache files, push a progress note (count and time) as a commit on your branch, e.g.
an empty-content file `screen-progress.txt` updated with the count. Do not commit the `.npz`
files.

## When it finishes

1. Copy `$OUT` (the rows) and `stageA-reading.json` into the plans repo under
   `rows/X94/screen-d2/stageA/` on a branch `claude/x94-sd2-stageA`, `git add -f` anything
   ignored, commit "X94 D2 screen stage A: rows and reading", push. Do not open a PR.
2. Report back to the thread "Fix joint learner interval width": the plans branch and commit,
   wall time, restarts, exit statuses, the replay controls' printed residuals, and any traceback.
   Do not read the gates.
