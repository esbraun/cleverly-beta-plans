# Queue after fixes

Static preflight at plans ddd1ece641e1, library 8eb4dc1501c8 and 06d43aef940e. No workload executed. Two operational findings. Neither changes the benchmark declaration.

| Fixed case | Pass probability | Scan control sensitivity | Smallest nominal fold |
| --- | --- | --- | --- |
| Baseline interactions | N/A | 467 reads, 467 vs 1 scan | 1,000 held out |
| Candidate interactions | N/A | 1 read and scan in both | 1,000 held out |
| Baseline Linear | N/A | 72 reads, 72 vs 1 scan | 1,000 held out |
| Candidate Linear | N/A | 1 read and scan in both | 1,000 held out |

Joint pass probability and statistical power are inapplicable. These are reporting clocks on a frozen input. One cold and three warm observations reproduce the historical comparison, with no independent Monte Carlo draws, ladder, calibration gates, sequential looks, R comparison or learner claims. An extra getter read deterministically fails the count check. Timing direction is reviewed separately and cannot justify a retry.

## Findings

1. **Blocker, setup feasibility.** runner-brief.md lines 28–46 combine blobless sparse clones with unrestricted git ls-files --eol. This requests index content even for omitted paths and can trigger per-blob lazy fetches. The plans tree contains 33,816 entries and the lean library skips 15,193. Even 15,193 fetches at 0.25 s each would exceed the setup hour. The trailing true also swallows listing errors. Check LF on the materialized text inputs only, e.g. a checked git ls-files -z listing filtered to existing regular non-symlink source files and a Python byte check for CRLF. Do not request index content for omitted files. Brief only.
2. **Should-fix, recovery and completion.** runner-brief.md lines 52 and 74–76 require all OUT privately but set snapshot O to the clean receipt folder. A receipt alone cannot satisfy replay.py validate, which rereads status, time, archive/sources and events. Specify O="$OUT" for the private packet after each exit including failure, separately allow-list public receipts, and retain partials before cleanup. Capture the detached command's exit in its marker even under errexit, handle wait_run exit 10 explicitly and require marker status zero plus successful validation before advancing. Exit 10 alone establishes marker existence. Brief only.

## Checks with no finding

- All eight blob IDs match the pinned trees. The archived configuration and X159 route use point binary n=10,000, p=100, seed 0, difference contrast, clipped continuous modifiers, by-arm L0 and one job. Both Bernoulli probabilities lie in [0.05, 0.95]. A nominal 9,000 training rows give at least 450 expected rows per arm before fold conditioning. Ten treatment and twenty outcome fits cover 180,000 training rows and 30,000 probability rows per estimate. Both archived warm logs support width 355 and these totals. Auxiliary truth plays no role.
- At estimators/base.py lines 2212–2229 the baseline reads once per coefficient plus once for the test. The candidate reads once. With one named intercept, effect_modification.py lines 660–667 imply 467 × 465 = 217,155 or 72 × 70 = 5,040 numeric column checks versus 465 or 70. The forwarding and reuse probes restore the property and compare complete answers. Both keep covariance and solve work. Multiple draws belong to the unit tests.
- The adapter preserves the archived report and removes the separate budget experiment. The phase checks cover four native pairs, separate test, curve and interval clocks, attempts, post calls, control totals, finite Wald fields, ordered terms and matched environments. Compare paired ratios, ratio of medians and build-plus-plan sensitivity as declared. Withhold interpretations on drift or reversals.
- The two fresh processes per arm use the same locked environment and verified import roots. Historical cold allowances of 151 and 38 seconds fit 480 and 240 second caps. Four ceilings sum to 1,440 seconds. Address, available-memory and sampling guards match the historical workload. Keep one worker, coordinator release and private custody throughout.
