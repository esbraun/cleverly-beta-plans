# Runner brief: X94 S-d `deep-ltmle-stack` pilot extension (draws 400 to 1,599, six shards)

This is a run-only task. Do not change code in cleverly-tmle, and do not change the declaration,
its readings, seeds, tests or the plan. Do not read the gates or rerun to change a result; the
owner thread ("Fix joint learner interval width") reads the pilot. The 400-draw pilot read
`extend` under its declared rule (`rows/X94/sd-pilot-reading.md`); this run adds draws 400 to
1,599. The code differs from the first 400 draws' commit only in the study GLM's opt-in step
halving, which changes only fits that would have raised.

## Placement

- Work: 1,200 draws at n = 2,000. The first 400 took about 2.65 h per 40-draw part on 4 cores
  (about 10.6 CPU-h per part), so 30 parts are about 320 CPU-h.
- Cloud estimate: six runners on 4 cores each, five parts (200 draws) each, about 13.5 h of
  fitting plus about an hour to set up and push: about 14.5 h to a pushed result. Four runners
  would take about 21 h each, too close to the 24 h limit.
- Local estimate: about 960 local CPU-h on 16 threads, about 60 h plus the queue wait. Cloud is
  chosen.

## Shards

| shard | draws | flags | branch to push |
| --- | --- | --- | --- |
| 1 | 400 to 599 | `--start 400 --draws 200` | `claude/x94-sd-ext-1` |
| 2 | 600 to 799 | `--start 600 --draws 200` | `claude/x94-sd-ext-2` |
| 3 | 800 to 999 | `--start 800 --draws 200` | `claude/x94-sd-ext-3` |
| 4 | 1,000 to 1,199 | `--start 1000 --draws 200` | `claude/x94-sd-ext-4` |
| 5 | 1,200 to 1,399 | `--start 1200 --draws 200` | `claude/x94-sd-ext-5` |
| 6 | 1,400 to 1,599 | `--start 1400 --draws 200` | `claude/x94-sd-ext-6` |

Each runner runs one shard.

## Setup

- Code: cleverly-tmle commit `18a683841` (branch `claude/project-thread-icanou`). Work on the shard's
  branch, created at exactly that commit and pushed:

  ```bash
  git fetch origin claude/project-thread-icanou
  git checkout -B claude/x94-sd-ext-<k> 18a683841
  git push -u origin claude/x94-sd-ext-<k>
  git status -s          # must print nothing
  ```

- Environment: `uv sync --extra dev --extra torch` (the study needs the `torch` extra). If the CUDA
  wheel is too large for the disk, install the CPU wheel instead:
  `uv pip install torch --index-url https://download.pytorch.org/whl/cpu`.
- Set the thread variables to 1 for every command (the run guard refuses otherwise):

  ```bash
  export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
         VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
  ```

- Smoke first (about 5 minutes on 4 cores), outside the repository:

  ```bash
  .venv/bin/python -m tests.studies.deep_ltmle_stack_pilot --n 600 --start 0 --draws 40 \
      --jobs $(nproc --all) --parts /tmp/sd-smoke
  ```

  Stop it once the first part file appears under `/tmp/sd-smoke/n600/` or after 10 minutes,
  whichever is first, and check the log for tracebacks. A smoke that reaches the end may raise at
  the reading step; that is expected at 40 draws. Delete `/tmp/sd-smoke` afterwards.

## The run

```bash
nohup .venv/bin/python -m tests.studies.deep_ltmle_stack_pilot --start <first> --draws <count> \
    --jobs $(nproc --all) > /tmp/sd-pilot.log 2>&1 &
```

It writes `tests/canonical/deep_ltmle_stack/pilot/n2000/part-r<first>.csv.gz`, one part per 40
draws, and appends to `provenance.json` beside them. (If the artifact directory differs, use the
one the log or `git status` shows; do not move files.)

At the end, every shard raises `RuntimeError: the pilot rows do not hold replicates 0 to ...`
from the reading step, because it holds a span that does not start at 0. That is expected and
does not touch the parts.

## Keeping the session alive

Cloud runner machines restart when a session sits idle, and a restart kills background jobs.
Keep your session active for the whole run with foreground sleep-and-check polling every few
minutes, and never end your turn mid-run. Each check prints one short status line: whether the
process is alive, parts written out of the shard's total (`ls .../n2000/part-r*.csv.gz | wc -l`),
and the last log line. Do not print a log tail.

## Checkpoints, partial results and relaunch

- Each 40-draw part is a checkpoint. After each new part, commit it on your shard branch
  ("X94 S-d extension shard <k>: part r<first>") and push, so a restart loses at most one part.
  Commit only the part files; leave `provenance.json` for the end. Use `git add -f` if a part is
  ignored.
- After a restart, relaunch with the same command: parts on disk are read and checked, not refit.
- If `git push` fails server-side ("commit_refs"), push the files with the GitHub `push_files` tool.

## Budget

About 53 CPU-h per shard, about 13.5 h on 4 cores. Check the rate at the first part (about 2.7 h
for 40 draws); if the run is on track to finish more than 50% later than this, report it to the
owner thread and keep running. Stop and report if a shard passes twice its estimate.

## When it finishes

1. Commit `provenance.json` and any part not yet committed, message
   "X94 S-d extension shard <k>: done", and push.
2. Report back to the thread "Fix joint learner interval width":
   - the shard, branch and final commit;
   - wall time, CPU time and any restarts;
   - the exit status and the last 20 lines of `/tmp/sd-pilot.log`.
3. Do not merge shards, open a PR or read the gates. The owner thread merges the six branches.
