# X418: clear the higher cluster floors of longitudinal fits

Split from [X413](../X413/plan.md) on 2026-12-31, after two rounds of its review.

**Today and after X413.** A longitudinal fit prints `few_clusters` below a floor of its own design. There are 628 floors, from 5 to 40 clusters. X413 keeps them all.

**What suggests that they can go.** In 12 designs with a yes/no treatment and an outcome at the end, 8 to 40 clusters, the interval and the counts of the same fit were compared. Where few followers were counted, means cover 0.80 to 0.88. Elsewhere they cover about 0.94, at 8 clusters as at 40 ([rev 2 runs](../X413/evidence/rev2/), [rev 3 runs](../X413/evidence/rev3/)). So most misses come from few followers and not from few clusters.

**Why that is not enough** ([second review](../X413/independent-plan-review-2.md), finding 5)

- The runs hold no stochastic plan, survival, competing risks, cross-fitting or projection. Three stochastic means have a floor of 40 because 6% to 23% of their intervals are withheld at 39.
- The two counts were not separated, and the effective number of clusters was not recorded.
- At 40 equal clusters only about 40% of the misses were marked.

**To settle**

1. For each kind of fit, does coverage without `poor_overlap` depend on the effective number of clusters?
2. One line for all, or none, in place of 628.
3. A floor goes only for fits like those that were run.

It saves the user nothing urgent: a caution removes no interval. It would remove a large table from the code.
