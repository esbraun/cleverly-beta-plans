# R7: C2c threads at 32k, 5-pair pilot (2026-11-18)

Code: cleverly-tmle PR #713 at c3d8a8e. 4 vCPU, 16.9 GB, `available_memory()` 14,094,704,640 (r7-env.log).
Phase `c2c-pilot-32k`, alternating pairs, one thread first. Output: size_r7.txt, results.jsonl.

- Output hashes equal in all 10 runs; all completed (1 step, 6 halvings).
- Wall one thread 580/583/610/616/624 s; four threads 389/385/398/410/411 s. Ratio 1.51, SD of log ratio 0.010, pilot lower 95% bound 1.49.
- The claim (lower bound at least 2.0) is not met and the sizing rule gives REVISE (>30 pairs): the ratio is far below 2.0 with tiny variance, so more pairs cannot change the verdict. Sized pairs were not run.
- Incremental RSS: one thread 9.96-9.98 GB; four threads 10.47, 12.20, 11.32, 11.31, 10.62 GB. The walk_prediction marker (n_jobs=4) gives walk 9.18 GB, x1.15 = 10.56 GB, so four of five four-thread fit totals read above 1.15x the prediction (window-exact readings not computed from stage markers; verify with the acceptance reader).

Note (2026-11-18, C2 implementation thread): the 2.0 claim above came from the brief only and
contradicted plan section 6 (DR11), so its "not met / REVISE" reading is withdrawn. The memory
excess was traced and fixed (arena-16k/README.md). R7 continues from pilot 2 (runner-briefs.md).
