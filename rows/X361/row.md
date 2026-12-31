---
priority: S1
title: [An arm mean of DR-TMLE with declared probabilities undercovers with flexible reduced regressions](scope.md)
status: waiting for independent review
owner: local builds (plan)
next: independent challenge of plan.md Rev 1 against f692d5fe2474410363e82ca6718dda70aaa77f76. Statistical
---

## Log

- 2026-12-28: X361 opened.
- 2026-12-28: severity S2. All 800 tree fits measured read `experimental`, also with a binary outcome; the binary fits that read `supported` have cubic regressions and cover 0.948 and 0.965. An S1 would need undercoverage under `supported`.
- 2026-12-30: claimed for the plan.
- 2026-12-30: S1. A 100-step spline in the mechanism-residual slot alone gives 57 hits among 105 supported binary ATE intervals. All 105 pass the score check. See [measurements](probes/findings.md).
- 2026-12-30: stopped before a plan. On the same binary sample the nearest correction gives 1.051923 and the shifted equation has no solution.
- 2026-12-31: S1 checked on 300 fresh draws (`screen.py`, seeds 90000, 91000, 92000 and 93000, 75 each, 32bbb935): 132 of 257 supported ATE intervals cover (0.51), SE over spread 0.40, all pass the score check. Asked the owner: ordinary TMLE for flexible reductions only with declared probabilities, and no `supported` label for flexible reductions with estimated ones (recommended); ordinary TMLE for every declared fit; or the label alone.

- 2026-12-30: [Rev 1](plan.md) ready for independent challenge against f692d5fe2474410363e82ca6718dda70aaa77f76 under assumption A. S1 retained.
