---
order: 114
title: Falsification test of rate double robustness (Liu, Mukherjee and Robins HOIF test) for cross-fitted point TMLE fits (TMLE estimators only, Eric 2026-11-30); pilot and derivation gates; scope `rows/X133/scope.md`
status: plan rev 7 (six reviews closed), its fixes in repeat review; gate 1 passes with two folds and is weak with ten; gate 2 derived in the plan; progress `rows/X133/progress.md`
owner: thread "Plan rate double-robustness test [X133]"
next: repeat review of rev 7's changes, then the independent challenge of the plan (`guide/early-challenge.md`); no library code before it is closed
feature: 19d | 5 | then X132 inverse-weight calibration and tested balance, then X133 rate double-robustness falsification test | Eric approved the split 2026-12-02; rows 112 to 114. Order follows the survey's priority (X131 high, X132 and X133 medium); none depends on an open row except X132 Part C's `mediation` (after X5)
---

## Log

- 2026-12-24: claimed for the plan phase; early challenge trial, row 2 of 5.
- 2026-12-24: both papers read, pilot run (`pilot.py`), plan rev 1 written.
- 2026-12-24: plan review: 0 blockers, 5 majors, 9 minors, all adopted in rev 2.
- 2026-12-25: repeat review: 1 blocker (support check too loose), 1 major, 5 minors, all adopted in rev 3.
- 2026-12-25: third review: 1 blocker (rare or skewed outcomes break the level), 1 major, 4 minors, all adopted in rev 4.
- 2026-12-25: fourth review: 1 blocker (skewed or rare noise behind a predictable outcome), 1 major, 3 minors, all adopted in rev 5.
- 2026-12-25: fifth review: 1 blocker (a level left out of a coding escapes column-wise checks), 3 minors, 1 nit, all adopted in rev 6.
- 2026-12-25: sixth review: 0 blockers, 2 majors (the final check blocked real rejections; a law no check can see), 2 minors, 1 nit, all adopted in rev 7.
