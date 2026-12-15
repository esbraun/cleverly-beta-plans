# B2a acceptance cells (X162-F2, fix-table 9l)

cleverly-tmle `claude/project-thread-8jhxx3-b2` at a6e50783 (base main 5535a74b), same harness,
route and machine class as `../scale.md` (4 cores, 15 GB cloud session). Records here; script
`/tmp/x136c/acc/run.sh` (scratch). Above data = fit peak RSS minus the plan-stage baseline.

| cell | n | learner | above data GB (designs) | main (scale.md) | overhead s |
| --- | --- | --- | --- | --- | --- |
| R0 natural, 5 mediators | 100k | L0 | 0.75 (2.62) | 1.03 (3.63) | 18.9 |
| R0 natural, binary mediator | 100k | L0 | 0.74 (2.59) | 1.03 (3.62) | 18.2 |
| R0 interventional | 100k | L0 | 0.75 (2.61) | 1.02 (3.60) | 16.2 |
| R0 incremental | 100k | L0 | 0.69 (2.44) | 1.01 (3.56) | 16.0 |
| n ladder | 30k | L0 | 0.21 (2.43) | 0.33 (3.89) | 5.2 |
| n ladder | 300k | L0 | 2.21 (2.59) | 3.09 (3.62) | 56.9 |
| R1 natural (CatBoost), LOADED | 100k | L1 | 1.69 (5.97) | 2.02 (7.1) | 21.1 |

The 10k rung reads below its baseline (allocator noise at 28 MB designs) and is not used.

- 1M x 100 extrapolation: 2.21 GB / 300k rows = 7.4 kB per row, **7.4 GB** (main 10.2), under
  the 8 GB line. The slope 100k to 300k is 7.3 kB per row, the same.
- R1 was loaded by the targeted test run; its memory does not depend on load. Overhead 21 s
  (threshold 2 min).
- Library overhead at R0 rose from about 15 to 16-19 s: `at()` rewrites every column (review 5,
  finding 1). Within the threshold.
- The first R1 run failed: CatBoost's `predict` marks its input read-only, so the next rewrite
  raised. Fixed in a6e50783 with a witness test; the R1 above is the rerun.
