# X407: an odds tilt beside a fitted policy

Opened on 2026-12-30 from [X369's implementation review](https://github.com/esbraun/cleverly-beta-plans/blob/ed5371ff/rows/X369/implementation-review.md). Eric has not been asked for this row; its priority is S3, because the fit stops with an error and shows no wrong number.

**What is wrong.** `LTMLE` with one regimen that has an odds tilt (`Incremental`) with a declared treatment mechanism at visit 1 and a `FittedPolicy` at visit 2 raises `ValueError: X has 2 features, but LinearRegression is expecting 3 features as input.` The message names neither node. Each of the two fits alone. Seen under both cluster variances on main `efd57bf0`, and with [the script](probes/tilt_and_fitted_policy.py) at `9f9899c2` (main `3896fb6b` with X369's change).

| regimen | result |
| --- | --- |
| tilt, then a static arm | fits |
| static arm, then the fitted policy | fits |
| tilt, then the fitted policy | the error |

**Likely cause, read and not tested.** `_resolve_tilts` in `src/cleverly/longitudinal/estimator.py` gives the declared mechanism to the plan that joins the folds. The recursion of a fold takes the plan of that fold from `fold_plans` (`sequential.py`, `carry_plan`), which does not get it.

**To decide in the plan.** Support the pair, or refuse it before any learner with a message that names both nodes. If it is supported: a tilted fold plan needs a check against a fit where the tilt is written as the known policy it equals, `target="population"` needs the same look, and the refits of the cluster jackknife take the policies of `fold_plans` too (X369), so they need a test with a tilt.
