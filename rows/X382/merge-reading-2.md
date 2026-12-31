# X382 second merge reading

**Do not merge yet.** One major and two minors, including one inherited discrepancy. Reviewed only `f6d78641..ef7968fa`. [Scripts and outputs](evidence/merge-reading-2/) include a serial [runner](evidence/merge-reading-2/run.ps1).

## Major — Five zero-weight rows still erase a group

[Five-row reproduction](evidence/merge-reading-2/five.py) · [Output](evidence/merge-reading-2/five.txt)

Use 32 groups of 12 rows, positive weights 1 and 1.000000000468753, and add five discordant followers of arm a with weight zero. The risk stays near 1/6 with status `influence_curve` and label `experimental`. Both algorithms lose the higher cut.

| Arm a at visit 2 | Zero rows | SE | Interval |
|---|---:|---:|---|
| Iterated mean | 0 | 0.172190 | [0.017304, 0.694335] |
| Iterated mean | 5 | 0.031427 | [0.113757, 0.237588] |
| Hazard | 0 | 0.144262 | [0.025451, 0.605002] |
| Hazard | 5 | 0.031427 | [0.113757, 0.237588] |

For heavy weight h, the exact higher order is `6h/(4+2h) × 2(3+2h)/3`, about 1.08e−14 above 3.333333335. The computed order moves from 3.3333333350000007 to 3.3333333349999994. At nine digits the group with no followers joins the group with 96. Reach falls from 1/3 for iterated means and 5/18 for hazards to 0.031414 for both. The iterated-mean risk-difference interval shrinks from [−0.170834, 0.530991] to [−0.098359, 0.092453].

[Nearby weights](evidence/merge-reading-2/edge.py) also flip the result in the other direction. [Scaling by 17](evidence/merge-reading-2/scan.txt) can change the split at the edge too. This requires a finely placed order, but the effect is large. Add the five-row case to both algorithms and stabilize the inputs to rounding across deletion. Moving the rounding midpoint would leave the same failure elsewhere.

### Why the factor helps

With n rows, p positive rows and raw total S, `data/validate.py:632` gives row i weight `nw_i/S`. Deletion gives `pw_i/S`. Thus the order needs `p/n` exactly once. Mass and coefficients retain their scale because `inference/node_variance.py:209–227` divides reach by n.

The sole production call at `longitudinal/estimator.py:6471` shares one set of loadings across levels and contrasts. Holding fitted quantities fixed, each order is linear in observation weight. Iterated means use the prior numerator over cumulative chance, hazards sum policy shares times inverse chances, and missing orders use the absolute coefficient. Cluster totals sum those coefficients. The same factor covers each node, policy and assembled fold fit, including both cuts in `longitudinal/sequential.py:5527–5534`. This proves cancellation in exact arithmetic. It cannot undo rounding already incurred in normalization, fitted probabilities and sums.

## Minor — Original witness still differs in SE and interval

[Replay](evidence/merge-reading-2/replay.py) · [Parent and trial](evidence/merge-reading-2/replay-before.txt) · [Repair](evidence/merge-reading-2/replay-tmle.txt)

The parent reproduces [0.119014, 0.228451]. The first trial on the parent and the repaired witness both retain two cuts and node variance 0.0289241969. The replay logs the actual inputs to `cell_reach` because the original witness prints orders before the new factor.

| Rows | Estimate | SE | Interval |
|---:|---:|---:|---|
| 585 | 0.16666666661111093 | 0.1718102310 | [0.01739577, 0.69319597] |
| 468 | 0.16666666661111124 | 0.1718109720 | [0.01739559, 0.69319819] |

Both give `influence_curve` and `experimental`. The estimate agrees to floating-point precision. Strict deletion equality fails. The inherited unclustered variance uses all rows with `ddof=1` at `inference/cluster.py:484`. Removing the node variance and multiplying by `(n−1)/n` gives 0.00059354226 in both fits.

## Minor — An event at another visit does not guarantee interior risk

[Endpoint cases](evidence/merge-reading-2/matrix.py) · [Output](evidence/merge-reading-2/verify.txt)

`docs/technical-reference/scope-and-refusals.md:69–77` correctly describes a supported event-free visit and a horizon with no events. In the latter case both algorithms return zero, `out_of_range_plugin` and no interval. But when nobody has the event at visit one and everyone has it at visit two, both return one with the same status and no interval. Condition the supplement paragraph on fitted risk strictly between zero and one.

## Regression checks

- [Controls](evidence/merge-reading-2/controls.py) pass on the repair. On the parent both new cases fail at the reach assertion with 50 extra rows, after the estimate passes. Reach is 0.025864 instead of 1/3 or 5/18.
- The shared-solve minor is closed. [Both mutations](evidence/merge-reading-2/controls-tmle.txt) fail at line 177. Ignoring weights in the shared solve takes both visit-two iteration counts from zero to one. [All three focused pytest cases passed](evidence/merge-reading-2/focused.txt).
- [Comparison](evidence/merge-reading-2/verify.py) found identical serialized estimate and boundary-cell digests for all 36 positive-only fits against the parent. The factor is exactly one. In 36 ordinary deletion pairs, cut counts, statuses, interval access and labels agreed. Maximum absolute differences were 2.39e−15 in estimates, 8.28e−6 in SE and 1.79e−5 in interval endpoints. Cases included true ties, weights from 1e−5 to 1e4, scaling by 17, zeros confined to one arm or one fixed fold of five, four zero-only clusters, multiple nodes, modified policies and contrasts.

## Limits

The byte comparison covers serialized estimates, reported values and boundary cells in the sampled fits. It does not cover every fitted learner or redrawn split. No full suite or large studies ran. Study files were absent. Both worktrees remained clean.
