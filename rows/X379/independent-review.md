# X379: independent review of the build

2027-01-01. **Verdict: clear to merge**, once the one commit of the review is read and CI is green. Build 050bede0 on main ab7b9df6, reviewed as 05a20728. **0 blockers, 0 majors, 2 minors**, both repaired here. Scripts in [independent-review/](independent-review/).

## What I ran

| check | result |
| --- | --- |
| 1,500 seeded fits, main against the build (`panel.py`): degrees 1 to 4, seven orders of spread, heavy tails, fractional targets, zero weights | 817 raw successes byte-identical, 638 refusals recovered, 44 refused as unresolved, 1 as separated |
| the recovered fits against a separate solution in an orthogonal basis | equal within 2e-11. Five first looked wrong by up to .06. There my reference had stopped early, and a converged one agrees |
| estimate and limits of 24 C-TMLE fits, in sample and with 5 folds, against the plan's prototype on main | identical, 10 of them with a recovered fit |
| coverage on the build, 5 folds (`coverage.py`) | .958 of 240 at −4/.1 and .939 of 247 at −3/.05 (simulation error .014). Weighted with n = 1,000: 89 of 89, with the wide intervals that the plan review described |
| 15 mutations of the rule and the stack (`mutate.py`) | 14 failed a test, 1 passed all (m1) |
| static tier, Ruff, docs impact | pass |

## Findings

- **m1, repaired.** Leaving the mixed knots out of the count of forced roots passed all 24 new tests, although it would refuse finite fits as separated. `test_polynomial_knots` now has two mixed knots between separated ends, at each degree.
- **m2, repaired.** A docs sentence on inference status had moved behind a paragraph on bootstrap draws.

The departures in the build report are fine: the linear predictors in the independent equations, and the three digests that were already pinned.

## The crash in `inference/multiplier.py:919`

**No row.** Line 919 is a plain NumPy product, `xi @ centred`, on arrays that cleverly only reads. I could not reproduce it: the report's own recipe (`parents.py` with default simultaneous bands) ran through under forced Haswell, Sandybridge and the native kernel, twice each, with NumPy 2.6.0 and 2.5.5. So did default fits on main with five kernels and one or four threads. A crash there comes from the numerical library or the machine of the build. Open a row if it occurs again, and record then the output of `threadpoolctl.threadpool_info()`, the processor, and whether the product alone crashes.
