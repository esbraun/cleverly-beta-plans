# X369: the cluster jackknife refits a fitted policy

Opened on 2026-12-28 from the [review of X362](../X362/independent-review.md).

**What is unclear.** `cluster_variance="jackknife"` accepts a `FittedPolicy` and calls its fitting step again for each left-out cluster (3,200 extra calls with 800 clusters). The bootstrap refuses a fitted policy, because each refit has a different target. The fold-average target is conditional on the policies that the folds learned.

**The work.** Work out what the jackknife estimates here, and whether its interval covers the fold-average target. Then either hold the policies fixed, or refuse with a reason, or show that the refits are right. This changes an interval or a refusal, so the plan is statistical.
