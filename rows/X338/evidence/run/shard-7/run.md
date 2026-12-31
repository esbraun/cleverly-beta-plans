# X338 declared run, shard 7 of 8: run record

Run only. No code, threshold, seed or test was changed, no draw was repeated, and no result was read.

- Commit: cleverly-tmle ba043e627006ed15107854b74f3cadec5e528454, lean checkout, local branch `x338-run` tracking `claude/project-thread-v9m2dt`, clean tree, `uv sync --locked --extra dev`. Nothing taken from the pilot.
- Command, both calls: `.venv/bin/python <plans>/rows/X338/run_shard.py 7/8 <out>`, without `--limits`.

| call | start (UTC) | end (UTC) | exit | `run_shard.py` | outcome |
| --- | --- | --- | --- | --- | --- |
| 1 | 12-31 08:13:20 | 12-31 12:06:09 | 4 | as on plans main 27f03de0 | stopped at the failed draw Rare 3024, 51,529 draw files saved |
| 2 | 12-31 12:08:28 | 12-31 12:10:37 | 0 | as on plans main c7670530 | `complete: True` |

- Over both calls: 3.91 hours, 15.53 CPU-hours, peak 2.10 GB for all processes. 4 processes on 4 cores, 15 GB, Linux.
- Failed draws, all of stream Rare and all among the 21 named in the script: 3024, 3112, 3382, 3387, 3485, 3498.
- Python 3.13.14, numpy 2.5.4, scipy 1.18.1, pandas 3.1.1, scikit-learn 1.9.1, pyarrow 26.0.1.
- The second call was first refused by the runner's permission check. It ran after the row's thread gave the facts and the coordinator attached Eric's earlier messages on resuming interrupted studies.
- Archives: the `files-*.tar.gz` here hold 52000 draw files. Unpack them in order of their names. They leave out the transient `.lock`, `.tmp` and `.started` files. `shard.json` and `run.log` also lie here as plain copies.
