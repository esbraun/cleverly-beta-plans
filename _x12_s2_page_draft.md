# Longitudinal modified treatment policies

This study validates longitudinal TMLE under modified treatment policies at its nodes. The main
law has two nodes, a dose at each node, a covariate between them, and a binary outcome. The
[modified treatment policies at a node](../longitudinal-tmle.md#modified-treatment-policies-at-a-node)
section states the estimator, its conditions and its exact-law evidence.

The study pairs each fit with pinned `lmtp` 1.5.4. Both sides read the per-node density ratio
that this package computed (`node_ratio`) and the same policy values. The adapter
`tests/canonical/lmtp_mtp_adapter.R` writes both into an `lmtp` task, so `lmtp` fits no ratio.

## What was compared

| scenario | law and plans | pairing |
| --- | --- | --- |
| `mtp_continuous` | a truncated-normal dose at both nodes; `up` (a capped shift at both nodes), `scale at 2`, and `up then history`, whose second node reads the first dose | exact, at one fold |
| `mtp_continuous_crossfit` | the same plans at five folds | `reporting`: the two sides run different fluctuation constructions |
| `mtp_categorical` | six integer levels at both nodes; `minus one` at both nodes and an `L2`-gated variant | exact, at one fold |
| `rr_tilt` | a binary treatment at both nodes; `RiskRatioTilt(0.25)` at both nodes against `lmtp::ipsi(0.25)`, through four copies of each unit | exact, at one fold |

| setting | `cleverly` | R `lmtp` |
| --- | --- | --- |
| datasets | 1,000 samples of 2,000 rows per scenario | the identical rows |
| density ratio | an oracle binned density at a continuous node, with `ceil(320 (n / 2000)^(2/3))` bins (320 at n = 2,000), and the generating probabilities at a categorical node | the same ratio array, read from the replicate data |
| node regressions | a quasibinomial GLM at the last node and least squares at the first | `SL.glm` on the same columns |
| intervals | pointwise 95% Wald from the influence curve | the same, from `lmtp`'s influence curve |

At five folds `lmtp` fits each node's fluctuation on the training rows of each fold, and this
package solves one pooled fluctuation per node. The owner row `mtp-crossfit-construction` holds
any red cross-fitted pair.

## Accuracy against known truth

<!-- generated: accuracy -->
<!-- /generated -->

## Agreement with the canonical implementation

<!-- generated: agreement -->
<!-- /generated -->

## Theory properties

<!-- generated: properties -->
<!-- /generated -->

The continuous truths come from Gauss-Legendre quadrature, checked at twice the order and against
a simulation of Definition 1 of Díaz, Williams, Hoffman and Schenck (2023). The finite-law
truths and efficiency bounds come from the exact laws and their complex-step derivatives.

The oracle's bin count grows as $n^{2/3}$. A first run at a fixed 80 bins found that a binned
density ratio is not consistent at a fixed count, so the package default now grows with $n$
and this study re-ran under a fresh declaration. At a growing count the ratio error falls
faster than $n^{-1/2}$, which the cells with a wrong outcome regression need. The
[bin count paragraph](../longitudinal-tmle.md#modified-treatment-policies-at-a-node) gives the
measurements.

`classifier_route` estimates the ratio by stacked classification, with a logistic regression on
the true log ratio, so the classifier is correctly specified. `inverse_necessity` fits `up then
history` twice on one sample. The positive arm reads Equation (3) at the declared inverse, and
the control reads it at the dose itself.

## Measured values and declared margins

Names beginning `margin:` are thresholds declared before the run. Everything else is measured from
the committed results and checked at the precision printed.

| quantity | value | source |
| --- | --- | --- |
| `replicates` | 0 | paired replications |
| `n` | 0 | observations per paired replication |
| `independent_tests_passed` | 0 | truth tests passing |
| `independent_tests_total` | 0 | truth tests reported |
| `paired_tests_passed` | 0 | paired comparisons passing |
| `paired_tests_total` | 0 | paired comparisons reported |
| `property_cells_passed` | 0 | property cells passing |
| `property_cells_total` | 0 | property cells reported |
| `max_standardized_bias` | 0 | largest primary standardized bias |
| `min_coverage` | 0 | lowest primary coverage |
| `max_margin_utilization` | 0 | largest paired similarity-margin share |
| `properties[crossfit_overfitting/cross_fitted_mtp_ltmle]:coverage` | 0 | cross-fitted tree coverage |
| `properties[crossfit_overfitting/in_sample_control]:coverage` | 0 | in-sample tree coverage |
| `margin:confidence_level` | 0 | Monte Carlo confidence level |
| `margin:standardized_bias` | 0 | standardized-bias margin |
| `margin:coverage_floor` | 0 | primary coverage floor |
| `margin:calibration_se_ratio_lower` | 0 | calibration SE-ratio lower bound |
| `margin:calibration_se_ratio_upper` | 0 | calibration SE-ratio upper bound |
| `margin:calibration_coverage_lower` | 0 | calibration coverage lower bound |
| `margin:calibration_coverage_upper` | 0 | calibration coverage upper bound |
| `margin:paired_difference` | 0 | paired similarity margin in pooled SDs |
| `margin:overfit_control_ceiling` | 0 | in-sample tree SE-ratio upper bound |
| `margin:alpha` | 0 | test size |
| `margin:bootstrap_replicates` | 0 | bootstrap replications |
| `margin:nominal_coverage` | 0 | nominal interval coverage |
| `margin:over_coverage_ceiling` | 0 | descriptive overcoverage threshold |
| `margin:se_ratio_sanity_lower` | 0 | primary SE-ratio lower screen |
| `margin:se_ratio_sanity_upper` | 0 | primary SE-ratio upper screen |
| `margin:coverage_noninferiority` | 0 | coverage-difference noninferiority bound |
| `margin:rmse_noninferiority` | 0 | RMSE-ratio noninferiority bound |
| `margin:calibration_noninferiority` | 0 | calibration-excess noninferiority bound |
| `margin:root_n_slope` | 0 | expected root-n slope |
| `margin:root_n_slope_lower` | 0 | root-n slope lower bound |
| `margin:root_n_slope_upper` | 0 | root-n slope upper bound |
| `margin:excluded_slope` | 0 | slower rate the interval must exclude |
| `margin:union_model_se_lower` | 0 | union-model SE-ratio screen, lower limit |
| `margin:union_model_se_upper` | 0 | union-model SE-ratio screen, upper limit |
| `margin:efficiency_ratio_lower` | 0 | exact-EIF ratio lower bound |
| `margin:efficiency_ratio_upper` | 0 | exact-EIF ratio upper bound |
| `margin:shrunken_se_factor` | 0 | negative-control SE multiplier |
| `margin:targeting_displacement` | 0 | minimum targeting displacement |
| `margin:inverse_displacement` | 0 | minimum inverse displacement |
| `margin:type_i_ceiling` | 0 | type-I upper bound |
| `margin:minimum_power` | 0 | power lower bound |
| `margin:overfit_se_floor` | 0 | cross-fitted tree SE-ratio lower bound |
| `margin:overfit_coverage_gain` | 0 | minimum paired coverage gain |

## Limits

| limit | what it means for use |
| --- | --- |
| one continuous law, one categorical law and one binary law, each with two nodes | the evidence covers these laws with policies fixed before the run |
| the density is an oracle | a continuous node reads the generating density through a bin count that grows with $n$. The default estimated density is not tested here |
| the cross-fitted pairs compare two constructions | `lmtp` 1.5.4 fluctuates on the training rows of each fold. The `mtp-crossfit-construction` owner holds a red pair |
| the tilt pairing copies each unit four times | the pairing needs every branch weight on a grid of one quarter |
| a vector node with a continuous component is refused | [X31](../../roadmap.md#x31-continuous-vector-components-at-a-node) owns it |
| a policy must be known and fixed | a policy learned from the sample, or one that depends on the law, is outside this evidence |
