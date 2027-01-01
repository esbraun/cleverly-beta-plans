# X422: adaptive IPTW depends on the origin of the outcome

Found on 2027-01-01 by the amendment of [X415's plan](../X415/plan.md), at cleverly-tmle `ab7b9df6`.

**What happens.** Adding a constant to Y moves the ATE of `AdaptiveIPTW` with an estimated mechanism. Multiplying Y moves nothing. It is not the stopping rule: the gap stays at
`tol=1e-12`. The mechanism is tilted along Q/g (`src/cleverly/estimators/iptw.py:1615`), and a shift by c turns that direction into Q/g + c/g. The method solves one score, so
another origin gives another tilt.

**Witness** ([script](evidence/shift.py)): true ATE 1, 12 seeds a line, `tol=1e-10`, treatment log-odds o(W1 - W2/2).

| n | o | rms move, Y + 7 | largest move | rms error of the ATE itself |
| --- | --- | --- | --- | --- |
| 200 | .5 | .0029 | .0063 | .222 |
| 200 | 2 | .093 | .212 | .351 |
| 1,000 | .5 | .0022 | .0057 | .132 |
| 1,000 | 2 | .019 | .047 | .152 |
| 5,000 | 2 | .0079 | .017 | .161 |

Y + 1,000 moves it only a little more, so the effect is bounded.

**Severity.** S3. It is a finite-sample property of the method, not inconsistency, and a fit with an estimated mechanism reports no interval. With weak overlap in a small sample the move is over a quarter of the
estimate's own error, so it is more than rounding.

**The work.** Compare three forms, and read the source of the method first: solve the scores of Q/g and 1/g together, which spans every origin; centre Y at a weighted mean before the
tilt; or keep the method and state the dependence in `adaptive-iptw.md`. Measure error on the study laws of AdaptiveIPTW before choosing. Check the declared-mechanism fit, which shows an interval and was not tried here. Delete
X415's known failure for this cell, or turn it into a reason.
