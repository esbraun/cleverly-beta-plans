# X432: the classifier route reads its dose range from rows of weight 0

Found on 2027-01-01 by the [review of X421's build](../X421/independent-review.md), at cleverly-tmle `99dbbbdf`. Same kind of fault as [X421](../X421/scope.md), on the other density-ratio route. That route is the default of a shift policy.

**What happens.** The classifier of the density ratio gets a step column where the policy moves doses past the edge of the observed range. That edge is the smallest or largest dose of all training rows, weight 0 included
(`src/cleverly/interventions/policy.py`, `_policy_steps`, `observed_bounds`). So excluded rows move the step, and with it every ratio.

**Witness** ([script](evidence/classifier_range.py)): 600 rows, four samples, unpenalized logistic learners, no cross-fitting. Largest gap to the fit without the excluded rows, in SE.

| excluded rows | `TMLE` | `LTMLE` | both, with the range read from positive weights |
| --- | --- | --- | --- |
| 70 copies of rows in the sample | 2.9e-14 | 5.3e-14 | 5.3e-14 |
| 70 rows with doses in [-9, 14] | .031 to .12 | .015 to .052 | 5.3e-14 |
| trimming: weight 0 for the 2% smallest and 2% largest doses | .021 to .11 | .051 to .20 | 7.5e-14 |

X415's battery adds copies, so it cannot see this.

**Severity.** S3, as X421. Trimming by weights is ordinary use, and the move reaches a fifth of an SE.

**The work.** Read the range from training rows with positive weight, by X421's `positive_rows`. Callers are the point route (`policy.py`) and the longitudinal one (`longitudinal/sequential.py`). Then check:

- the warning that doses leave the observed range (`_warn_outside_support`), which also reads excluded rows on this route, and the refusals for declared atoms;
- vector treatments and folds;
- a battery cell with excluded doses outside the sample, for every route that takes a dose. X421's test `test_excluded_doses_reach_no_decision_of_a_density_route` has such a sample.
