# X433: reserve sampling noise for groups without outcomes in the unclustered PAF

Found on 2027-01-02 by the review of X424's study (cleverly-tmle PR 1414).

**What happens.** A tilted population attributable fraction is computed with five folds, on rows without clusters. When no one in the group has the outcome, the sample says nothing about the sampling noise of that group's risk. The interval of [X424](https://github.com/esbraun/cleverly-beta-plans/blob/92424c8d4b9485fd06262dce9357f92331706a6f/rows/X424/plan.md) covers 1,333 of 1,480 such samples (.901). Over all samples of the same study the coverage holds.

**What is known.** [X428](../X428/plan.md) adds the noise of the moved term for clustered fits, as an optional `noise` argument. Its probe on the same kind of rows without clusters covered 163 of 163 samples without an outcome, against 150 with X424's rule. Over all 450 samples the mean width went from 7.14 to 7.29; over those 163 the median went from 2.29 to 2.70.

**Severity.** S3. The corner is rare, and its intervals are already very wide.

**The work.** After X428 merges, plan the same reserve for unclustered PAF intervals:

- take X428's `noise` argument as it is, if the argument for it holds without clusters;
- leave samples with an outcome in every group unchanged;
- a confirming study with the criterion on the samples without an outcome, and not only on all samples together;
- the price in width, reported for those samples apart.

**Out of scope.** The corner with two responders who disagree, one with the outcome and one without: 1 of 20 covered with five folds. The reserve acts only on groups without any outcome. This corner needs a rule for responders who disagree, the open limit that also stopped [X425](../../archive/closed/2027-01-01-X425.md).
- decide also for tilted estimates: [X399's build review](https://github.com/esbraun/cleverly-beta-plans/blob/fc5ecc74dc54c26eed643e07037f103461734bc2/rows/X399/independent-build-review.md) found 107 of 115 covered at tilt -1 in a law with one very small group.
- the PAR without clusters has the same gap, at zero tilt and off it: [X428's build review](../X428/independent-build-review.md) gives the repair for clustered rows;
- clustered rows at a nonzero tilt have no allowance at all.
