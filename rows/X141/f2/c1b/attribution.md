# F2 stage B C1 attribution (2026-12-18)

Run on cleverly-tmle `bb54610e` (run branch `claude/x141-c1-run-8`), brief `../brief-c1-f2b.md`.

- Trial: 47,600 of 47,600 complete and matching (2 shards); 0 failures, 0 mismatches; largest
  coefficient gap 6.6e-12 (relative), dictionary values exact. Compare against main's
  `replicates.parquet` (main `7f93e021`): 0 keys over 1e-10 standard errors (largest 1.6e-11).
- Selective: 4,800 of 4,800 complete and matching (6 shards); 0 failures, 0 mismatches; largest
  coefficient gap 2.8e-12. Compare: 86 keys over 1e-10 standard errors, the same 86 keys with the
  same gaps (difference 0.0) as stage A's C1 (`../c1/selective-compare.json`), which part 1's
  attribution traced to main's drift since `65a9ed7f`.
- Every stage B row, in both studies, equals stage A's shard row exactly (4,800 and 47,600 joined,
  largest gap 0.0 standard errors on every value column). Stage B moves no study row: study
  moved: none.
- Solver route over both studies: every grid point a raw homotopy accept (0 bails, 0 restarts,
  0 polishes, 0 fallbacks, 0 factorizations); no non-unique point; 0 inexact solutions.
- Shards: all eight on `bb54610e`, the same installed digest (`0be3ad67`, 117 distributions) and
  the same module hashes. Shard result commits: selective s1 `366ec1e9`, s2 `c3a3106a`,
  s3 `1aeb2b5a`, s4 `34e20d15`, s5 `98cd0c37`, s6 `0a9a579b`; trial s1 `ee78450a`,
  s2 `10eabf47` (branches `claude/x141-f2bc1-<study>-s<i>`).
