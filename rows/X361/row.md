---
priority: S1
title: [An arm mean of DR-TMLE with declared probabilities undercovers with flexible reduced regressions](scope.md)
status: waiting for owner decision
owner: local builds (plan)
next: choose the scope after two failed arm-mean rules. See probes/findings.md. Statistical
---

## Log

- 2026-12-28: X361 opened.
- 2026-12-28: severity S2. All 800 tree fits measured read `experimental`, also with a binary outcome; the binary fits that read `supported` have cubic regressions and cover 0.948 and 0.965. An S1 would need undercoverage under `supported`.
- 2026-12-30: claimed for the plan.
- 2026-12-30: S1. A 100-step spline in the mechanism-residual slot alone gives 57 hits among 105 supported binary ATE intervals. All 105 pass the score check. See [measurements](probes/findings.md).
- 2026-12-30: stopped before a plan. On the same binary sample the nearest correction gives 1.051923 and the shifted equation has no solution.
