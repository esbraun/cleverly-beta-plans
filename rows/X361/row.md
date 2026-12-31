---
priority: S1
title: [An arm mean of DR-TMLE with declared probabilities undercovers with flexible reduced regressions](scope.md)
status: build reviewed and ready to merge; pull request in CI; statistical
owner: local builds (build), cleverly-tmle branch codex/x361
next: merge the pull request of the build once CI is green, then close the row
---

## Log

- 2026-12-28: X361 opened.
- 2026-12-28: severity S2. All 800 tree fits measured read `experimental`, also with a binary outcome; the binary fits that read `supported` have cubic regressions and cover 0.948 and 0.965. An S1 would need undercoverage under `supported`.
- 2026-12-30: claimed for the plan.
- 2026-12-30: S1. A 100-step spline in the mechanism-residual slot alone gives 57 hits among 105 supported binary ATE intervals. All 105 pass the score check. See [measurements](probes/findings.md).
- 2026-12-30: stopped before a plan. On the same binary sample the nearest correction gives 1.051923 and the shifted equation has no solution.
- 2026-12-31: S1 checked on 300 fresh draws (`screen.py`, seeds 90000, 91000, 92000 and 93000, 75 each, 32bbb935): 132 of 257 supported ATE intervals cover (0.51), SE over spread 0.40, all pass the score check. Asked the owner: ordinary TMLE for flexible reductions only with declared probabilities, and no `supported` label for flexible reductions with estimated ones (recommended); ordinary TMLE for every declared fit; or the label alone.

- 2026-12-30: [Rev 1](plan.md) ready for independent challenge against f692d5fe2474410363e82ca6718dda70aaa77f76 under assumption A. S1 retained.
- 2026-12-31: independent review of Rev 1: 1 blocker, 1 major, 4 minor. Cross-fitted fits with flexible reductions cover .97 to 1.00 on screens of 60 to 110 draws where in-sample ones cover .52 to .77, so the rule reaches too far, the default fit included. See [the review](independent-plan-review.md).
- 2026-12-30: [Review check](independent-plan-review-check.md) and [rev 2](plan.md) complete on 0f6148eb. Exempt foldwise fits, keep pooled caution and the four-coefficient limit. No build or study rerun.
- 2026-12-31: Rev 2 cleared, 0 blockers, 0 majors, 2 minor. The limit stays four: with 20 pieces in all three slots 257 of 300 supported intervals cover in a trial of 500. See [the reading](independent-plan-review-repeat.md).
- 2026-12-31: Eric approved assumption A of [rev 2](plan.md): foldwise cross-fitted fits stay; other fits with a flexible reduction use ordinary TMLE with declared probabilities, and read `experimental` with estimated ones.
- 2026-12-31: [built](build-report.md) as codex/x361 at 833c0e0c. With declared probabilities, a flexible helper regression (more than four coefficients) now means ordinary targeting; with estimated ones the interval stays, experimental, with a warning. No registered number or label moved in its checks. A changed reduction setting keeps its detailed `CapabilityError`, where plan section 3 names a `DataError`.
- 2026-12-31: independent review of the build: 0 blockers, 0 majors, 0 minors; hold cleared. An own TMLE matches the declared fallback to 1e-11, and 28 of 28 fits outside the rule are identical to the base. The detailed `CapabilityError` stays. See [the review](independent-review.md).
