# Repeated cross-fitted longitudinal TMLE, SDR and IPSI

This study measures the repeated cross-fitted report of the longitudinal estimators. A fit with
`repeats=3` draws three outer splits and fits each draw completely. It reports the median of the
draw estimates and the split-adjusted median variance.

For draw-specific points $\hat\psi_r$ and variances $\hat\sigma_r^2$, the report is

$$
\widetilde\psi = \operatorname{median}_r(\hat\psi_r), \qquad
\widetilde\sigma^2 = \operatorname{median}_r\left\{
\hat\sigma_r^2 + (\hat\psi_r - \widetilde\psi)^2
\right\}.
$$

[Chernozhukov et al. (2018), Definition 3.3 and equation
(3.14)](https://academic.oup.com/ectj/article/21/1/C1/5056401) supply this fixed-repeat rule.

**No canonical implementation is compared.** The pinned `lmtp` and `npcausal` adapters accept a
supplied fold list. Their parity for one draw is the evidence of the single-draw rows. Neither
adapter takes a repeat option. A run of either one per draw, with this package's median applied
after it, compares the aggregation with itself. The zero-row equivalence artifact records the
absence of a comparator.

## What was tested

| setting | declaration |
| --- | --- |
| construction | five outer folds, three complete fold draws, two learner folds |
| nuisances | saturated cell means in every slot, refitted in every fold of every draw |
| bounds | `g_bounds` of 0.01 to 1; the smallest true cumulative product is 0.0352 on law D and 0.0401 on laws S and C |
| variance | median within-draw variance plus squared split displacement |
| law D | two censored decisions; `LTMLE` and `SDR`; regimens `never`, `always` and `treat_if_l2`; n = 8,000 |
| law I | incremental law with three nodes; `IPSI` at odds multipliers 0.5, 1 and 2; n = 80,000 |
| law S | survival over three nodes; `LTMLE` risks and risk differences at horizons 1 to 3; n = 8,000 |
| law C | clusters of 10 with `id=`; `LTMLE` static means and their contrast; n = 8,000 |
| law M | law D with an identity working model; the duration term is centred at 1.2304; n = 8,000 |
| Monte Carlo inference | 99% intervals around all declared endpoints |

The design test `tests/unit/test_longitudinal_repeated_crossfit_design.py` states every size and
every pass probability. It reads them from the sizing probe in `tests/diagnostics/x46_sizing/`.

## Accuracy against known truth

<!-- generated: accuracy -->
<!-- /generated -->

## Theory properties

| family | what it measures |
| --- | --- |
| `interval_calibration` | the SE ratio and coverage of nine contrasts at 24,000 replications, each with a control that multiplies the reported SE by 0.70 |
| `simultaneous_coverage` | the joint coverage of the shipped band on each law, with a pointwise control |
| `repeat_increment` | the median SE ratio minus the first draw's SE ratio on law S; horizon 3 is gated at 0.03, with a control that multiplies the median SE by 1.05 |
| `repeat_stability` | the spread of the three-draw median over the spread of its first draw, on one fixed sample per law |
| `root_n_and_efficiency` and `root_n_rate` | the law-D static contrast at n = 2,000, 8,000 and 32,000; the slope rows carry the check, because the 2,000 rung cannot fail at 800 replications |
| `ipsi_primary` | law I's means and contrasts at n = 80,000, read by the primary rules |
| `single_draw_reading` and `split_displacement` | the first draw's calibration and the displacement share, reported only |

<!-- generated: properties -->
<!-- /generated -->

## Declared red-cell reading

The study module states this reading before the run, in `RED_CELL_POLICY`. Each red row is first
a defect suspect. The owner of a reported red row is `X46-finite-sample`. A row goes to the owner
only when its diagnosis finds no defect.

| red row | diagnosis | reported with the owner when |
| --- | --- | --- |
| calibration or band, SE-ratio interval contains 1 | the `single_draw_reading` row against the median row, the `split_displacement` share and the pilot reading | the coverage interval contains 0.95 and the diagnosis finds no defect |
| calibration, SE-ratio interval excludes 1 | the same diagnosis, and the unit witnesses of the split adjustment at the run's commit | the draw-0 row is off by the same amount, the share is below 0.01, and the pilot agrees within its Monte Carlo error |
| `ipsi_primary` | the law-I calibration rows at the same size, and the pilot bias of +0.067 and -0.077 SD | the draw-0 rows share the bias and the pilot agrees |
| `root_n_rate` | the per-rung rows and the pilot segment slope of -0.587 | the positive rungs and the pilot explain the slope |
| `repeat_stability` or `repeat_increment` | a defect suspect in the repeat layer | never |
| a cell that lost more than 1% of its replicates to recorded fitting failures, or whose clause fails at its worst case | the records in `property-failures.csv` and `property-failure-accounting.csv`; the summary is read again from the checkpoints | the records show no defect |
| a control that does not fail | a design defect | never |

A median red row whose draw-0 row is green is a defect suspect in the repeat layer. A cell that
lost 1% or less of its replicates keeps its verdict only when each declared clause holds at its
worst case. The cell publishes the count in `failed_replicates`.

The design test states the declared pass probability of each gated cell. The nine calibration
cells pass together with probability 1.00 at the pilot reading. With the pilot's correlated
errors integrated out, that probability is 0.89. A red calibration row has a probability of about
0.11, and this table reads it. Each band cell passes with probability 0.99 or more.

## Result

<!-- The run fills this section. -->

## Measured values

<!-- generated: measured -->
<!-- /generated -->

## Limitations

| limitation | what it means for use |
| --- | --- |
| The row publishes under the reporting policy, not gated | The fast tier recomputes each verdict and does not fail on a red one |
| There is no comparator | No pinned implementation repeats a longitudinal fold draw. The single-draw rows rest on the parity of the cross-fitted longitudinal studies |
| The nuisances are saturated cell means on finite laws | The row does not measure flexible learners, continuous covariates or a misspecified nuisance |
| The repeat count is three | The row does not establish behavior at other repeat counts |
| Each draw uses one unstratified split | The row does not establish a stratified, grouped by design, or supplied split plan |
| The calibration, `ipsi_primary` and band cells cannot see the split adjustment | The pilot displacement share is 1.2e-4 to 0.0050 on the calibration labels, so the adjustment moves a reported SE by 0.25% or less. Only `repeat_stability` and `repeat_increment` at horizon 3 read the repeat layer. The unit witnesses of the library tests carry the exact check of the displacement term |
| Every calibration and primary fit uses `random_state = 0` | All replications share one set of three fold partitions. The folds do not depend on the data, so each replication stays valid |
| `SDR` equals `LTMLE` under saturated cell means | The pilot SE ratios of the two estimators correlate at 1.000. The `SDR` cells exercise the code path of `SDR`, not independent statistical evidence |

## Reproduction

The [fixture README](https://github.com/esbraun/cleverly-tmle/blob/main/tests/canonical/longitudinal_repeated_crossfit/README.md)
gives the regeneration command and the commands that run the study in parts.
