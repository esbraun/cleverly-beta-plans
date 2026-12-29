# X377: the cells of a mixed visit in the balance reader

Opened on 2026-12-29 from the [review of batch M](https://github.com/esbraun/cleverly-beta-plans/blob/f4bf3cd3/rows/X358/batch-m-review.md), finding 1, where it was shown on LTMLE and SDR at cleverly-tmle `eafb35a9`. The defect is older than that batch.

**What is wrong.** At a visit with a categorical part and a dose, the fit takes its cells from the rows at risk. `_mixed_factor` in `validation/_learner_longitudinal.py` takes them again from the rows at risk with positive weight. When every row of one level has weight 0, the two lists differ. With two levels the balance ratio drops the factor of the level (1.02942 where the fit has 1.02945). With three levels `balance_components` and `longitudinal_members` stop with an `AssertionError`. No estimate or interval is wrong, only the check of the weights.

**The work.** Read the cells and their column order from the rows that the fit used, or from its stored encoding. Apply the weights only when the moments are formed. Test a level that only zero-weight rows hold, with two and three levels, on both estimators, and show that every other balance table stays bit-identical.
