# X368: the learner table fails when one visit is a dose

Opened on 2026-12-28 from the [review of X362](../X362/independent-review.md).

**What is wrong.** `result.diagnostics.learners()` stops with `ValueError: zero-size array` on an `LTMLE` fit with a categorical modified policy at visit 1 and a plain `Shift` at visit 2. The place is `_weight_longitudinal.py:1590`, where a dose visit has no level probabilities. The estimate is not affected.

**The work.** Confirm it on main. Skip or report the dose visit as the table does elsewhere, and test both orders of the two visits, for `LTMLE` and `SDR`. Check the neighbouring diagnostics for the same gap.
