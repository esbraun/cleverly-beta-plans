# X338 declared run, shard 6 of 8: stopped on a failed draw (exit 4)

Run only: nothing changed, nothing restarted, no result read.

- Commit: cleverly-tmle `ba043e627006ed15107854b74f3cadec5e528454`, branch `x338-run` tracking
  `claude/project-thread-v9m2dt`, fresh lean checkout, clean tree.
- Command: `.venv/bin/python <plans>/rows/X338/run_shard.py 6/8 <out>`
- 2026-12-31 08:13:40 to 08:16:00 UTC. Hours 0.039, CPU-hours 0.147, peak memory 1.57 GB.
- Environment: `uv sync --locked --extra dev`. Python 3.13.14, numpy 2.5.4, scipy 1.18.1, pandas 3.1.1,
  scikit-learn 1.9.1, pyarrow 26.0.1. Linux 6.18.44-fc-v5796, 4 cores, 15 GB.

## The printed lines

```
stopped: a failed draw {"implementation": "cleverly-msm-cumulative-bound", "group_id": "properties/msm_cumulative_bound/Rare__bounded/r000002516", "scenarios": "msm_cumulative_bound/Rare__bounded;msm_cumulative_bound/Rare__open", "replicates": "2516", "attempt": 1, "class": "fitting_failure", "stage": "cleverly fit", "call": "cleverly.longitudinal.sequential:_naming_fit", "message": "DataError: the outcome regression of regimen 'always' at node 2: GLM: the information matrix is singular, so the Newton step is undefined. The usual cause is separation or a design cell with no row", "seed": "NA"}
{'hours': 0.03892392805694445, 'cpu_hours': 0.14654166666666668, 'peak_gb': 1.5722808837890625, 'open': 0.0}, 411 files read
```

`checkpoint-01.tar.gz` holds all of `<out>` but the lock file.
