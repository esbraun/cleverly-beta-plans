# X338 declared run: record of shard 3 of 8

Run only. No code, seed, size or limit was changed, and no result was read.

- Commit: cleverly-tmle ba043e627006ed15107854b74f3cadec5e528454, fresh lean worktree on a local branch
  that tracks claude/project-thread-v9m2dt, clean. New environment and new output folder; nothing from
  the pilot was used.
- Command: `.venv/bin/python <plans>/rows/X338/run_shard.py 3/8 <out>`, four jobs, no `--limits`.
- Two calls:
  - 2026-12-31 08:13:48 to 12:12:45 UTC, `run_shard.py` as at plans 27f03de0. Exit 4 on Rare draw 1195
    (singular information matrix, a named separated draw).
  - 12:13:22 to 12:15:49 UTC, `run_shard.py` from plans main edd4e551, same folder. It reused 51,727
    draws and returned 0, `complete: True`.
- 52,000 of 52,000 keys. 4.02 hours, 15.91 CPU-hours, peak 2.10 GB of all processes.
- Failed draws: 2, both of stream Rare and both among the 21 named: 1195 and 1323. No other failure.
- Cloud container, Linux, 4 cores, 16 GB, Intel Xeon 2.10 GHz. Python 3.13.14, numpy 2.5.4,
  scipy 1.18.1, pandas 3.1.1, scikit-learn 1.9.1, pyarrow 26.0.1, joblib 1.6.0
  (`uv sync --locked --extra dev`).
- The thread's worker process was restarted during the first call. The run was detached and went on.

## Archives

Unpack every `files-*.tar.gz` here into one folder, in name order. An early archive or two repeat files
of an earlier one, with the same content.
The early archives also hold a few `.started` markers of draws that were in flight. Every one of the
52,000 keys has its `.pkl.gz`, so they carry nothing. All 52,000 unpacked draws match the run's own
files byte for byte.
