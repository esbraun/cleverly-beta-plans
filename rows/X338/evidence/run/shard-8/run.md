# X338 declared run, shard 8 of 8

Run only. No code, seed, size or test was changed, no result was read, and nothing was refitted.

## Commit and environment

- cleverly-tmle `ba043e627006ed15107854b74f3cadec5e528454`, local branch `x338-run` tracking
  `claude/project-thread-v9m2dt`, a new lean worktree with `tests/canonical/msm_cumulative_bound/**` added,
  `uv sync --locked --extra dev`, a new output folder. Nothing was taken from the pilot.
- Python 3.13.14, numpy 2.5.4, scipy 1.18.1, pandas 3.1.1, scikit-learn 1.9.1. Linux, 4 CPUs
  (Intel Xeon 2.80 GHz), 15 GiB.

## Calls (2026-12-31, UTC)

1. `run_shard.py 8/8 <out>`: 08:15:29 to 13:15:53, exit 3, `stopped: 19.91 CPU hours`, 5.01 hours.
   It ran the script of plans main at the time of the run's start.
2. `run_shard.py 8/8 <out> --limits 9 24.9 11.5` (the second allowance of the brief), with the script of
   plans main at 96062121: started about 13:17, ended 14:29:21, exit 0, `complete: True`.

## Totals

- CPU-hours 21.94, hours 6.21, peak memory of all processes 2.11 GB, over both calls.
- 52,400 of 52,400 keys. Failed draws: none. Separated draws of Rare: none.

## Archives

`ckpt-00.tar.gz` to `ckpt-12.tar.gz`, unpacked in order into `<out>`. Each holds the draw files that were new
since the one before, `shard-8.limits.json` and `shard-8.log`. `shard.json` and `run.log` are also here as
plain files.

## Unusual

- The session's worker process was restarted during the run; the run went on.
- One checkpoint attempt at about 11:50 failed on a `.started` file that vanished while it was packed. Nothing
  was pushed from it; the script then left `.started` files out.
- At 14:05 only one worker was still busy, and the last draws came in at about 27 a minute.
- `run_shard.py` on this branch was updated twice from plans main, as this row's thread asked and the brief
  says.
