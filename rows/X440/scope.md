# X440: the overlap report fails on a g-formula plan that tilts and has no policy

Found on 2027-01-02 in the review of X439. It is on cleverly-tmle main at e42b1656, and X439's change leaves it.

**What happens.** A `ParametricGFormula` fit whose plan holds `Incremental(...)` and no stochastic or modified policy fits and prints. Then `result.diagnostics.support()`, `diagnostics.run_all()` and `result.assess()` raise a bare `IndexError: tuple index out of range`. The [script](evidence/readers.py) shows it.

**Cause.** The stage report reads `fit.policy` at a tilt node (`_longitudinal_stagewise` in `validation/longitudinal.py`). X439 attaches the tilted law only to a plan that also holds a policy, so a tilt-only fit stores an empty `policy`.

**Severity.** S2, from S3. The report stops with an unclear error. The [review](independent-review.md) also found that the same missing law makes the interval of a contrast with such a plan many times too wide.

**The work.** Attach the tilted law to every plan with a tilt, and let the diagnostic product divide by the natural probability at the tilted visit, as X439 does for a mixed plan. Check the report against `LTMLE` with declared probabilities on the same plan, and against a hand product. The estimates and curves must stay bit for bit. The intervals of contrasts with such a plan change. Check what else reads `cumulative_numerator` or `cumulative_unbounded` of such a fit, because these change.
