# X429: adaptive IPTW does not solve when the outcome is in small units

Found on 2027-01-01 by the [review of X422's plan](../X422/independent-plan-review.md), at cleverly-tmle `f53face3`.

**What happens.** Multiplying Y by a small constant makes `AdaptiveIPTW` stop at its round limit with a `ConvergenceWarning`. The warning blames the learner, which is not the cause. More rounds do not help.

**Witness** ([script](evidence/small_units.py)): 20 samples of 600 people with good overlap, declared probabilities and default limits.

| Y times | fits that warn |
| --- | --- |
| 1 | 0 of 20 |
| .01 | 0 of 20 |
| .002 | 6 of 20 |
| .0001 | 20 of 20 |

**Cause.** The loop asks for a relative score of 1e-10 (`src/cleverly/estimators/iptw.py:1667`). The Newton solver under it stops at an absolute score of 1e-12 (`src/cleverly/fluctuation/iterative.py`, `_newton_logistic`).
The covariate Q/g has the units of Y, so with a small Y the inner rule is met first and the loop repeats without moving.

**Severity.** S3. The estimates agree with the rescaled fit to about 1e-8, so no number is wrong at these scales. Below about 1e-8 the solver takes the covariate for zero and does not tilt: with Y times 1e-9 the estimate is off by up to one SE, with the warning ([review](independent-plan-review.md)). The user gets a false warning and a stop reason of `cap`, for an outcome such as a rate or an amount in millions.

**The work.** Dividing Q/g by its weighted mean absolute value before the solve changes the scale of epsilon and nothing else. It solved all but 2 of 1,024 fits over 24 designs, and those 2 also fail at the original scale.
Keep the reported epsilon in the old units. Then check the other callers of `solve_mechanism` and `solve_bounded_mechanism` (`src/cleverly/estimators/targeting.py:1181,1956,2039,3392`), whose covariates may carry the units of Y too. The
battery of X415 tests Y times 4, which is too near 1 to show this. Add a small factor there.
