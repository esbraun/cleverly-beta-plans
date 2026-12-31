# X338 declared run, shard 1 of 8

- Commit: cleverly-tmle `ba043e627006ed15107854b74f3cadec5e528454`, local branch `x338-run` tracking `claude/project-thread-v9m2dt`, a new lean worktree. No result or cache of an earlier run was used.
- Launcher: `run_shard.py` of plans main 27f03de0 for the first call; of 933699c6 for the second (the same file as main c7670530 announced, taken from the current main).
- Command, both calls: `.venv/bin/python <plans>/rows/X338/run_shard.py 1/8 <out>`, no `--limits`.
- Start 2026-12-31 08:09:29Z. First call ended about 11:45Z at Rare draw 150 (`stopped: a failed draw`, exit 4 by the launcher's table). Second call 11:48:20Z to 11:50:07Z, returned 0.
- Over both calls: 3.67 hours, 14.55 CPU-hours, peak 2.25 GB of all processes, 4 jobs on 4 cores.
- Versions: Python 3.13.14, numpy 2.5.4, scipy 1.18.1, pandas 3.1.1, scikit-learn 1.9.1, joblib 1.6.0 (`uv sync --locked --extra dev`).
- Draws: 52,000 of 52,000. `shard.json` says `complete: true`. It lists only the second call under `runs`, because the first was stopped from outside.
- Failed draws: 2, both of Rare and both named in the launcher: 150 and 352. None was repeated.
- Printed at the end: `52000 files read, separated draws of Rare: ['150', '352']`.
- The checkpoints are in `part-*.tar.gz`, to be unpacked in order. The thread's controlling process restarted during the run; the fit processes were detached and ran on.
