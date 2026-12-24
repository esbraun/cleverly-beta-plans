# Clustered arm interval at few effective clusters

This study checks the 95% interval of a clustered `TMLE` arm mean, difference or ATT where few clusters hold the
weight of an arm. The interval multiplies each arm's own part of the variance by a factor between 1 and 2 and reads
a Student $t$ at the smallest of four counts
([clustered arm estimates](../inference.md#clustered-arm-estimates)). The study asks whether that interval covers,
and whether its standard error is neither short nor wide. It reads the fits on both sides of the count floor
apart, where one cluster holds half of an arm's weight.

No canonical implementation is compared. No package known here gives these degrees of freedom for a cross-fitted
arm, and the zero-row equivalence artifact records the absence. `tests/unit/test_cluster_form.py` checks the rule
against a dense calculation.

## What was tested

Each law has a normal cluster covariate, a normal row covariate, a shared outcome term in each cluster and a binary
outcome. The treatment model is correct. The outcome model leaves out the interaction that the shared
term induces, which the correct treatment model covers.

| cell | clusters | treatment | kept fits |
| --- | --- | --- | --- |
| `site` | 80 of 25 | by cluster, steep in the cluster covariate | 80,000 |
| `siteu` | 80 of lognormal size, with a stronger shared term | as `site` | 80,000 |
| `site24` | 24 of 30 | by cluster | 80,000 |
| `within14` | 14 of 10 to 50, with an effect that varies by cluster | by row | 40,000 |
| `insample14` | as `within14`, fitted in sample | by row | 40,000 |
| `fold15` | 15 of 30, fold-evaluated, no ATT | by row | 40,000 |
| `thin` | 150 of 12 | by row, probability 0.7 in 40 clusters and 0.03 in the others | 40,000 |
| `weights` | 60 of 20, one lognormal weight a cluster | by row | 40,000 |
| `drtmle14` | as `within14`, `DRTMLE` with declared probabilities | by row | 4,000, no gate |

A *kept fit* returns an interval on every estimate. Samples are redrawn until one does, and each lost sample counts
as a miss in the lower coverage gate. Every fit uses `GLM` learners, and five folds in one split unless it is in sample.

| gate | rule |
| --- | --- |
| coverage, low | the exact 99% interval starts at 0.935 or more, over all the samples drawn |
| coverage, high | it ends at 0.98 or less, over the kept fits |
| SE ratio | the 99% bootstrap interval of the root-mean-square SE over the SD of the estimate lies inside [0.93, 1.07] |
| both sides of the floor, by-cluster cells | coverage at cluster counts under 2, and at counts from 2 to 3, starts at 0.935 or more |
| no jump, by-cluster cells | the median width over the uncorrected one at counts 1.7 to 2 is at most 1.3 times that at 2 to 2.3 |
| label | the `sparse_arm_plugin` label is there exactly when the declared rule says so, in every fit |
| lost | at most 1.5% of the samples are lost |
| controls | on the same fits, the replaced rule, no factor, fewer constraints on the degrees of freedom and more of them each fail their gate on the declared side |

The verdicts are in `gates.csv`, the lost samples in `attempts.csv`, coverage and width by cluster count in `counts.csv`, and the median of each
degrees-of-freedom term in `references.csv`.

## Limitations (to complete with the results)

- average coverage hides a shortfall at counts of 3 or more on `site` ATT (declared before the run)
- ATT where one cluster holds nearly all of the reference arm (expected red)
- correct GLM treatment model; binary outcomes; one split; no missingness; working covariance of independent rows
