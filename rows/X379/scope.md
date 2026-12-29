# X379: fit ParametricMechanism where its Newton steps stall at rounding size

Opened on 2026-12-29. A test of X337 fitted `CTMLE(strategy="oat")` with `ParametricMechanism()` and passed or failed by processor. Checked on cleverly-tmle `15be3f69`.

**What is wrong.** `ParametricMechanism` regresses the treatment on 1, l, l² and l³, with l the logit of the outcome prediction. Where the predictions lie far from one half and close together, these columns are nearly collinear. The Newton steps then stop shrinking at rounding size, above the tolerance of 1e-12. After 100 steps the fit raises `DataError` and names separation as the usual cause. There is no separation: the maximum exists, and the fit is at it.

**How to see it.** [stall.py](probes/stall.py) draws 200 samples of 400 rows, with a treatment that depends on one covariate and so has a finite fit.

| centre of the logit | SD of the logit | refused of 200 for no convergence |
| --- | --- | --- |
| 0 | .1, .3, 1 | 0, 0, 0 |
| -4 | .1, .3, 1 | 81, 3, 0 |
| -7 | .3, 1 | 21, 0 |
| -9 | .3, 1 | 49, 0 |

At -7 and -9 with an SD of .1, all 200 are refused because the information matrix is numerically singular. That refusal is a separate check and names collinearity, so it is not part of this row.

At -7 and .3, a tolerance of 1e-10 in place of 1e-12 refuses 0 of 200, and the largest score is 1.3e-10.

**How serious.** No wrong number: the fit is refused, with a wrong reason. A rare outcome or a wide declared range gives such predictions, and the same data can fit on one computer and fail on another.

**The work.** Accept a step that has stalled when the score is at rounding size, or center the polynomial basis before the solve, which also removes most of the collinearity. Keep the refusal on data that are separated, and test both. The solver is shared by every learner in `learners/parametric.py`, so check that their committed numbers do not move.
