# Runner brief: X157-F7 guard measurement (cold parallel IPSI and SDR)

Plan: [`../fix-F7-plan.md`](../fix-F7-plan.md) rev 3 (reviews 1 and 2). Run only: do not change
code, cells, thresholds or seeds, and do not rerun a finished cell to change a result.

- **Model and effort:** Sonnet 5.5, medium.
- **Box:** a 4-core, about 15 GB cloud session; nothing else running.
- **cleverly-tmle:** main at `530661c9` (detached checkout). Build a venv with `pip install -e .[all] "scikit-learn<1.10"`
  and `pip install psutil`. Record the commit in the report. Every record stamps it too.
- **plans:** branch `claude/x157-guard-run`, created from `claude/project-thread-5qwg4g` at the
  commit that holds this brief.
- **Script:** `rows/X157/guard/measure.py`, with `cases.py` and `tfix.py` beside it. These are byte
  copies of the X106 rev 9 builders.

## Command

From `rows/X157/guard/`, with the venv's python:

    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python measure.py records

- 95 cells. Each cell runs in its own fresh process; most take 1 to 6 minutes at 100k.
- Expect 4 to 6 h in all.
- The driver appends one JSON line per cell to `records/records.jsonl`. A cell that dies or passes
  the 13.5 GB watchdog is recorded as `died` or `oom`, and the run moves on.
- Never set `X157_SMOKE_N`. It is for smoke runs only.

## Keep the session alive

Cloud runner machines restart when a session sits idle, and a restart kills background jobs.

- Start the command in the background with its output in `records/run.log`.
- Stay in the foreground the whole time: poll every 3 to 5 minutes with a sleep-and-check of
  `wc -l records/records.jsonl` and `tail -3 records/run.log`.
- Never end the turn while the run is going.

## Checkpoints, restarts, results

- **Push** `records/` to `claude/x157-guard-run` every hour and at the end. Use
  `git add rows/X157/guard/records`, commit, then push.
- **Restart:** after any restart, run the same command again. The driver skips every cell already
  in `records.jsonl`.
- **When it finishes:**
  - Write `records/table.md`: one row per record with tag, est, P, folds, n, jobs, status,
    adjusted GiB, PSS-rise GiB, predicted GiB, respawns and seconds.
  - Push, and open a plans PR from `claude/x157-guard-run` into main titled
    "X157-F7 guard measurement records".
  - Report back to the thread "Audit incremental interventions (X157)" with the PR link, the
    counts of `ok`, `error`, `oom` and `died`, the wall time, and the first error text if there
    is one.
- **Do not interpret.** The row's thread reads the records.
