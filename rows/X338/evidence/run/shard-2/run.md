# X338 declared run, shard 2/8: stopped on a failed draw (exit code 4)

Stopped as the brief says. Nothing was started again, and no draw was repeated or replaced.

- Commit of cleverly-tmle: ba043e627006ed15107854b74f3cadec5e528454 (local branch x338-run, lean fresh worktree). Fresh output folder, no earlier results or caches.
- Plans base: 27f03de05e02776236ceb11a91c0afeb0eccc567
- Start: 2026-12-31T08:09:23Z. The run stopped within four minutes.
- CPU-hours 0.204, hours 0.056, peak memory 1.75 GB (shard-2.limits.json). 375 files read.
- Versions: Python 3.13.14 numpy 2.5.4 scipy 1.18.1 pandas 3.1.1 scikit-learn 1.9.1 joblib 1.6.0

The printed line:

```text
stopped: a failed draw {"implementation": "cleverly-msm-cumulative-bound", "group_id": "properties/msm_cumulative_bound/Rare__bounded/r000000501", "scenarios": "msm_cumulative_bound/Rare__bounded;msm_cumulative_bound/Rare__open", "replicates": "501", "attempt": 1, "class": "fitting_failure", "stage": "cleverly fit", "call": "cleverly.longitudinal.sequential:_naming_fit", "message": "DataError: the outcome regression of regimen 'always' at node 2: GLM: the information matrix is singular, so the Newton step is undefined. The usual cause is separation or a design cell with no row", "seed": "NA"}
```

Files: archive-1.tar.gz (the shard folder with its checkpoints, the limits file and the log), shard.json, run.log, shard-2.log.
