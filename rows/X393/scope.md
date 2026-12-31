# X393 A declared node bound can make a jackknife or refitted replicate standard error too small

Found by the independent challenge of [X369](https://github.com/esbraun/cleverly-beta-plans/blob/ed5371ff/rows/X369/independent-plan-review.md)'s plan, finding 4, as "a refit whose targeting did not converge counts without a warning". Two plans were stopped by their reviews. What they showed narrowed the row to node bounds.

## The finding

With `node_bounds=` and `cluster_variance="jackknife"` or `replicate_variance="refit"`, refits whose event proportion lies outside the bound stay near it. They differ too little, so the standard error is too small. The full fit can converge, and then nothing warns. With a bound of .03 the interval of the regimen's mean covers .733, .424 and .613 in three cells, against 1.000, .871 and 1.000 without the bound ([output](probes/output-bound.txt)). `inference.md`, "Cluster jackknife", documents the limit (cleverly-tmle PR 1375).

**Settled, not to be opened again without new evidence:**

- Refits stopped by a cap on steps do no harm in the settings tried, so a rule on the convergence flag takes sound intervals ([check of the first review](independent-plan-review-check.md)).
- Refits must keep the fit's own controls and centre. Solving them in full describes another estimate.
- The full fit keeps its status: with the influence curve such fits cover ([output](probes/output-excluded-indep.txt)).

## What a fresh plan must solve

[Plan rev 2](plan-rev2.md) counts an excluded refit as failed. Its [second review](independent-plan-review-2.md) stopped it. All points are [confirmed](independent-plan-review-2-check.md).

1. **Averaged horizons.** `isotonic=True` averages a later excluded level into an earlier one, and the earlier interval stays. The mark must follow the blocks that are averaged.
2. **The hazard floor.** A hazard regimen with events left, but with a risk below the bound, loses the spread too (38% at seed 412), and `bound_excludes_data` is empty. The global `bounds_pinned` flag names no arm. A criterion per regimen is needed, or a scope that says so.
3. **The fold record.** `_fold_fluctuations` (`longitudinal/sequential.py`) keeps the failure reason of the first fold only. Repairing the joined reason changes the stored record of fits without a bound. A private mark on bounded refits does not.
4. **Zero-scale columns.** A custom replicate column with scale 0 does not enter the variance, and must not remove an interval.
5. **The study gate.** All declared cells, paired counts with both directions of missing intervals, .92 judged on its own, a stop at the first failed cell, and the share of intervals kept beside their coverage. The rule only withholds: it cannot repair an interval.
6. **The cost.** It takes the contrasts (334, of which 320 cover) and the intervals of fitted policies (437, of which 424 cover). A plan has to say why that is worth it, or find a narrower rule.

A warning in place of a withheld interval has not been tried. It avoids point 6.

## A separate fault: supplied splits

`refit(frozen_folds=(a, b))` with a refit variance gives a point estimate from both splits and a variance from the first alone. Reversing the two moves the shown standard error ([split.py](independent-review-2/split.py), seeds 393 and 396). It is on main today and needs no node bound. [X369](https://github.com/esbraun/cleverly-beta-plans/blob/ed5371ff/rows/X369/plan.md)'s build refuses several supplied splits, for `replicate_variance="refit"` too, with a test (its commit 9f9899c2, not yet on main on 2026-12-30). So it needs no row of its own.
