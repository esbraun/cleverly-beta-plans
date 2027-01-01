# X421: rows of weight 0 move the bin edges of a treatment density

Found on 2027-01-01 by the [review of X415's plan](../X415/independent-plan-review.md), at cleverly-tmle `ab7b9df6`.

**What is wrong.** `bin_edges` (`src/cleverly/learners/density.py:510`) places equal-mass edges at the unweighted quantiles of the doses. Rows of weight 0 count
in those quantiles, and in the row counts that merge thin tail bins. `DoseResponseTMLE` passes all rows (`estimators/dose_response.py:1914`). So a fit with rows of weight 0 differs from the
fit without them, although they belong to no one in the weighted sample. X382 repaired the same kind of fault in the node variance.

**Witness** ([script](evidence/weight_zero_edges.py)): 500 rows, 60 added rows of weight 0, in sample, 20 bins, unpenalized learners. On 8 seeds of 8 a point moves by .012 to .235 SE
and a standard error by 2.4% to 14.8%. With edges taken from the rows of positive weight, points agree to 6e-6 SE.

**Severity.** S3. It needs rows of weight 0. Both sets of edges give a legitimate density fit, so the estimate is not inconsistent. The intervals in the witness are withheld for low dose support.

**The work.**

1. Take edges, tail merges and the default bin count from the rows of positive weight, at each caller: `dose_response.py:1914`, `msm.py:1179`, `density.py:1791` and `1822`,
   `_nuisance.py:3035`, `sequential.py:2476`, `2503` and `3297`, `joint_density.py:1500`, and the memory guards that count bins. Only dose response was tried. A capped point `Shift` in sample does not move.
2. Decide whether edges should be weighted quantiles in general. That changes every weighted fit, so it needs its own reason.
3. Fits without rows of weight 0 stay bit-identical. Delete X415's known failure for this cell.
