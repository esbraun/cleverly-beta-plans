# X338 declared run, shard 6 of 8: run record

Finished, exit 0, `complete: True`. Run only: no code, seed, size or limit changed, no result read, not merged.

- Commit: cleverly-tmle `ba043e627006ed15107854b74f3cadec5e528454`, branch `x338-run` tracking
  `claude/project-thread-v9m2dt`, fresh lean checkout, clean tree.
- Command: `.venv/bin/python <plans>/rows/X338/run_shard.py 6/8 <out>`, the same folder each time. `--limits` was
  never passed.
- Environment: `uv sync --locked --extra dev`. Python 3.13.14, numpy 2.5.4, scipy 1.18.1, pandas 3.1.1,
  scikit-learn 1.9.1, pyarrow 26.0.1. Linux 6.18, 4 cores, 15 GB.

## Calls (2026-12-31, UTC)

| call | `run_shard.py` from plans main | start to end | exit |
| --- | --- | --- | --- |
| 1 | as at `27f03de0` | 08:13:40 to 08:16:00 | 4, draw 2516 of `Rare__bounded` |
| 2 | `4433701b` | 08:29:13 to 08:29:14 | 4, draw 2517 as recorded by call 1; nothing fitted |
| 3 | `c7670530` | 08:51:24 to 12:38:09 | 0 |

Calls 2 and 3 were made on the X338 thread's word.

## Totals over all calls

- Hours 3.82, CPU-hours 15.15, peak memory 2.12 GB.
- Failed draws: 4, all named ones of `Rare`: replicates 2516, 2517, 2639 and 2805. 52,000 checkpoint files read by
  the last call.

## Archives

`checkpoint-01.tar.gz` to `checkpoint-07.tar.gz`, unpacked in order, hold all of `<out>` but the lock file. No
checkpoint was pushed between 08:58 and 10:46: the runner's archive script failed twice on marker files that the run
removed while it read them. It was fixed, and the run itself was not touched.
