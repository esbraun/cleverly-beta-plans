# X429: independent review of plan rev 1

**Verdict: clear. Build it.** 0 blockers, 0 majors, 3 minors for the builder. Read at plans `78383109`, code at cleverly-tmle `f53face3`.

Dividing each tilt column by its weighted mean absolute value, and the coefficient by the same number, leaves every linear predictor unchanged. So the likelihood, the clipping and the roots stay the same, and only the stopping tests of the inner solver become free of units.
The round still counts as solved only by the outer score in the original units.

## What I ran again

| check | as shipped | scaled |
| --- | --- | --- |
| 200 fits at Y times 1, .01, .002, .0001 and 1,000,000 | 52 warn (from the plan) | 0 warn; estimates agree to 7e-16 |
| against an independent root finder, Y times .0001 | 6.9e-8 SE, 20 of 20 capped | 3.6e-13 SE, 0 capped |
| change at the ordinary scale | | 3.5e-13 SE or less |
| a score that no tilt can solve | `bounds_pinned` | `bounds_pinned` |
| battery of X415 with Y times .0001, four routes | `iptw` fails | all pass |

Reversed rows, rows of weight 0, folds with repeats, clusters, strata, a constant arm, a rare arm, binding limits and a cap of one round give the same answer at three scales. The other callers of the solver see the same covariates at every scale, so keeping the repair local is right.

## Minors

1. **Very small units give a wrong estimate, not only a false warning.** My scope said that no number is wrong. That holds down to about 1e-4, not below 1e-8: `_newton_logistic` takes a covariate with entries below 1e-8 for zero (`np.allclose(x, 0.0)`) and returns without a tilt.
   With Y times 1e-9, such as nanomoles recorded in moles, all 12 fits stop at the cap, and the estimate is off by up to .17 after scaling back, near one SE. With Y times 1e13 it is off by up to 2.6e-4 with no warning.
   Scaled, both agree to 7e-16 ([extreme_units.py](independent-review/extreme_units.py)). The repair is the same. Add 1e-9 and 1e13 to the test in section 4, and do not write "preserve numbers" for those units in the notes. The warning keeps this at S3.
2. **X413 no longer has `raw_tilt`.** Its repair dropped the field. Sections 2 and 8 ask the build to preserve it; leave that out.
3. **`few` in the attack list** tests a column where three rows carry everything. Keep it in the test file: it is the one case where the outer score improves at the ordinary scale.

## Order of the builds

1. **X429 first.** It changes a few lines in `_solve_key`.
2. **X422 next.** It changes no library code, only `adaptive-iptw.md` and the `iptw` entry of X415's battery, which X429 also edits. So build it on X429's branch or after its merge, never beside it.
3. **X413 part 3 last.** Its `iptw.py` changes are mostly in `_assemble`, and it waits for X385 anyway. It merges main and keeps the scaled solve.

All three need X415's battery (cleverly-tmle PR 1405) on main.

## Checks with no finding

- No study reruns. The change at the ordinary scale is rounding, so the four registered studies stand with a note.
- No refusal, status, default or option changes.
