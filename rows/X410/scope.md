# X410: rounding can join two cuts of the node reach and narrow the interval

Opened on 2026-12-31 from the [second reading of X382's merge](../X382/merge-reading-2.md). Checked on cleverly-tmle main `810f4aeb`. It came with X353.

**What is wrong.** `cell_reach` (`src/cleverly/inference/node_variance.py`) rounds each row's order to nine significant digits, so that rows equal up to numerical noise share a cut.
Two groups whose orders differ by less than that can land on one value or on two, depending on the last bit. When they land on one, a group with mass and no follower is hidden behind the followers of the other,
and the reported variance falls.

**Witness, no row of weight 0** ([script](evidence/row_order.py)): 384 rows, weights 1 and 1.000000000468753, `LTMLE`, one fold. Shuffling the rows alone moves the result. The status is `influence_curve` and the label `experimental` in both cases.

| survival model | as built, and 3 of 4 shuffles | the fourth shuffle |
| --- | --- | --- |
| iterated mean | SE .172, .017 to .694 | SE .031, .114 to .238 |
| hazard | SE .144, .025 to .605 | SE .031, .114 to .238 |

Moving the weight by 4 units in the last place does the same.

**Severity.** S3. It takes two groups whose orders agree to about nine digits without being equal, and one of them must hold no follower. No ordinary design was found that has this. Look for one first: weights computed in two ways, or fitted chances that agree only to solver tolerance.

**The work.** Find a rule that never lowers the variance and does not depend on the row order. Candidate: where neighbouring orders lie within some 1e-12 of a rounding edge, or within the rounding step of each other, compute the reach with the cuts joined and with them apart, and take the larger.
Taking them apart everywhere is not free: true ties split by noise would be cut inside the group. Compare both on the study laws of `thin-node-supplement` before choosing.
