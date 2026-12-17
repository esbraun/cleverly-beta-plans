# F2 C1 attribution (2026-12-16/17)

- Trial: 47,600 of 47,600 complete and matching; compare against main's `replicates.parquet`:
  0 keys over 1e-10 standard errors (largest 1.6e-11).
- Selective: 4,800 of 4,800 complete and matching; compare: 86 keys over 1e-10 standard errors,
  the same 86 keys with the same gaps (difference 0.0) as part 1's C1
  (`../../c1/cloud/selective-compare.json`). Every F2 selective row equals part 1's shard row
  at `129134cb` exactly (4,800 joined, largest gap 0.0 standard errors). Part 1's attribution
  refits (`../../c1/cloud/selective-attribution.json`) showed those 86 gaps are main's drift since
  `65a9ed7f`, not X141's. So F2 moves no study row: study moved: none.
- Solver route over both studies: 247.5 million grid points, every one a raw homotopy accept
  (0 bails, 0 restarts, 0 polishes, 0 fallbacks); no non-unique point.
- Shards: all eight on `5fe99ecb`, the same installed digest (`0be3ad67`, 117 distributions)
  and the same module hashes.
