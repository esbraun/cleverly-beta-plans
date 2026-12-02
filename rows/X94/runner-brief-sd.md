# Runner brief: X94 S-d `deep-ltmle-stack` pilot (400 draws, four shards)

This is a run-only task. Do not change code in cleverly-tmle, and do not change the declaration,
its readings, seeds, tests or the plan. Do not read the gates or rerun to change a result; the
owner thread ("Fix joint learner interval width") reads the pilot. The design review
(`rows/X94/design-review-sd.md`) and its re-review cleared the pilot at the commit below.

## Placement

- Work: 400 draws at n = 2,000, measured at 778 CPU-s per draw single-threaded (J 141 s, JI
  640 s, every stack arm under 1 s), so about 87 CPU-h.
- Cloud estimate: four runners on 4 cores each, 120 / 120 / 80 / 80 draws, about 6.5 h of fitting
  for the larger shards plus about an hour to set up and push: about 7.5 h to a pushed result.
- Local estimate: a local CPU-h does about a third of a cloud vCPU-h, so about 260 local CPU-h on
  16 threads, about 16 h, plus the queue wait. Cloud is chosen.
- An extension to 1,600 draws (about 260 CPU-h more) is likely; the owner thread sends its own brief.

## Shards

| shard | draws | flags | branch to push |
| --- | --- | --- | --- |
| 1 | 0 to 119 | `--start 0 --draws 120` | `claude/x94-sd-pilot-1` |
| 2 | 120 to 239 | `--start 120 --draws 120` | `claude/x94-sd-pilot-2` |
| 3 | 240 to 319 | `--start 240 --draws 80` | `claude/x94-sd-pilot-3` |
| 4 | 320 to 399 | `--start 320 --draws 80` | `claude/x94-sd-pilot-4` |

Each runner runs one shard.

## Setup

- Code: cleverly-tmle commit `d829a8d90` (branch `claude/project-thread-icanou`). Work on the shard's
  branch, created at exactly that commit and pushed:

  ```bash
  git fetch origin claude/project-thread-icanou
  git checkout -B claude/x94-sd-pilot-<k> d829a8d90
  git push -u origin claude/x94-sd-pilot-<k>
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

At the end, shards 2 to 4 raise `RuntimeError: the pilot rows do not hold replicates 0 to ...`
from the reading step, because they hold a span that does not start at 0. That is expected and
does not touch the parts. Shard 1 prints a JSON report or a `RuntimeError`; either is expected.

## Keeping the session alive

Cloud runner machines restart when a session sits idle, and a restart kills background jobs.
Keep your session active for the whole run with foreground sleep-and-check polling every few
minutes, and never end your turn mid-run. Each check prints one short status line: whether the
process is alive, parts written out of the shard's total (`ls .../n2000/part-r*.csv.gz | wc -l`),
and the last log line. Do not print a log tail.

## Checkpoints, partial results and relaunch

- Each 40-draw part is a checkpoint. After each new part, commit it on your shard branch
  ("X94 S-d pilot shard <k>: part r<first>") and push, so a restart loses at most one part.
  Commit only the part files; leave `provenance.json` for the end. Use `git add -f` if a part is
  ignored.
- After a restart, relaunch with the same command: parts on disk are read and checked, not refit.
- If `git push` fails server-side ("commit_refs"), push the files with the GitHub `push_files` tool.

## Budget

Shards 1 and 2: about 26 CPU-h each, about 6.5 h on 4 cores. Shards 3 and 4: about 17 CPU-h each,
about 4.5 h. Check the rate at the first part (40 draws should take about 2.2 h on 4 cores for
any shard); if the run is on track to finish more than 50% later than this, report it to the owner
thread and keep running. Stop and report if a shard passes twice its estimate.

## When it finishes

1. Commit `provenance.json` and any part not yet committed, message
   "X94 S-d pilot shard <k>: done", and push.
2. Report back to the thread "Fix joint learner interval width":
   - the shard, branch and final commit;
   - wall time, CPU time and any restarts;
   - the exit status and the last 20 lines of `/tmp/sd-pilot.log` (shard 1: the JSON report's
     `status` and `sizing.rule` only).
3. Do not merge shards, open a PR or read the gates. The owner thread merges the four branches.
