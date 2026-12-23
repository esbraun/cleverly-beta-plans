# The events of in-sample outcome regressions

This study measures how many columns a logistic outcome regression of an in-sample point TMLE
(`cross_fit=False`) may hold when the outcome is rare. It checks the limit that the support label
reads: one column per 12.5 effective events or non-events, whichever are fewer. The limit comes from
the formula for the loss, not from this study. [Width of an in-sample outcome
model](../inference.md#width-of-an-in-sample-outcome-model) states the rule and its derivation. The
[study of rows and clusters](in-sample-design-width.md) covers common outcomes.

**No canonical implementation is compared.** The interval is the package's own, and each cell is read
against an exact truth. A zero-row equivalence artifact records the absence of a comparator.

## What was tested

| setting | declaration |
| --- | --- |
| fit | `TMLE(cross_fit=False)` with one unpenalized logistic outcome regression, every other option at its default |
| laws | independent standard normal covariates that enter the logit through their scaled sum. `uneven` designs: about 6% of rows have the event, and few rows hold most of the residual variance. `rare` designs: about 2% of rows have the event |
| outcome regressions | correctly specified |
| mechanism | the treated share, with treatment randomized to half the rows |
| designs at the limit | 4, on 4,000 or 8,000 rows with 4 to 16 columns in a regression, R = 20,000 each |
| designs past the limit | 2 controls with 80 columns on 4,000 rows, which is exactly one column per 50 rows, R = 20,000 each |
| truth | Gauss-Hermite quadrature |
| primary budget | 2,800 replications of `uneven_4k` for the ATE and both arm means, on their own stream |
| calibration budget | the pooled rule of `tests/studies/repeated_sizing.py` on a pilot of 4,000 or 8,000 draws a design (`tests/studies/in_sample_design_width_events_pilot.csv`) |
| seeds | `seed=20267772` and `resampling_seed=20267773` |
| policy | gated: no red result was predicted |

The laws, designs, budgets, controls and seeds were fixed before the run.
`tests/unit/test_in_sample_design_width_events_design.py` recomputes the truths, the counted columns,
the events and the pass probabilities. The reading of a red cell was declared in
`tests/canonical/in_sample_design_width_events/regenerate.py`.

## Accuracy against known truth

<!-- generated: accuracy -->
<!-- /generated -->

## Theory properties

| family | what it asks | how it fails |
| --- | --- | --- |
| `interval_calibration` | at the limit, are the SE-ratio interval inside 0.93 to 1.07, the coverage interval inside 0.92 to 0.98 and the standardized bias inside $\pm 0.25$ | `narrow_past_limit`: the two designs past the limit must read an SE ratio below 0.98 |
| `inside_limit`, `label_supported` | does the label find the width inside its limit, and read `supported`, on at least 99% of the draws | the designs of `names_width` |
| `names_width` | does the label name the width on every completed fit past the limit | the designs of `inside_limit` |
| `arm_means` | readings with no verdict: the arm means at the limit | none |

<!-- generated: properties -->
<!-- /generated -->

## Result

TODO

## Measured values

Names beginning `margin:` are thresholds declared before the run. Everything else is measured
from the committed results and checked at the precision printed.

| quantity | value | source |
| --- | --- | --- |
TODO
| `margin:confidence_level` | 0.9900 | Monte Carlo confidence level |
| `margin:alpha` | 0.0500 | test size |
| `margin:nominal_coverage` | 0.9500 | nominal interval coverage |
| `margin:bootstrap_replicates` | 10000 | bootstrap replications |
| `margin:standardized_bias` | 0.2500 | standardized-bias margin |
| `margin:coverage_floor` | 0.9000 | primary coverage floor |
| `margin:over_coverage_ceiling` | 0.9900 | descriptive overcoverage threshold |
| `margin:se_ratio_sanity_lower` | 0.8000 | primary SE-ratio lower screen |
| `margin:se_ratio_sanity_upper` | 1.2000 | primary SE-ratio upper screen |
| `margin:calibration_se_ratio_lower` | 0.9300 | calibration SE-ratio lower bound |
| `margin:calibration_se_ratio_upper` | 1.0700 | calibration SE-ratio upper bound |
| `margin:calibration_coverage_lower` | 0.9200 | calibration coverage lower bound |
| `margin:calibration_coverage_upper` | 0.9800 | calibration coverage upper bound |
| `margin:type_i_ceiling` | 0.1000 | type-I upper bound. No cell of this study reads it |
| `margin:paired_difference` | 0.1500 | paired similarity margin in pooled SDs. No cell of this study reads it |
| `margin:rmse_noninferiority` | 1.1000 | RMSE-ratio noninferiority bound. No cell of this study reads it |
| `margin:coverage_noninferiority` | -0.0250 | coverage-difference noninferiority bound. No cell of this study reads it |
| `margin:calibration_noninferiority` | 0.0500 | calibration-excess noninferiority bound. No cell of this study reads it |
| `margin:minimum_power` | 0.8000 | minimum power lower bound. No cell of this study reads it |
| `margin:root_n_slope` | -0.5000 | expected root-n slope. No cell of this study reads it |
| `margin:root_n_slope_lower` | -0.6250 | root-n slope lower bound. No cell of this study reads it |
| `margin:root_n_slope_upper` | -0.3750 | root-n slope upper bound. No cell of this study reads it |
| `margin:excluded_slope` | -0.2500 | slower rate the interval must exclude. No cell of this study reads it |
| `margin:subject_failure_bound` | 0.0100 | declared share of replications a cell may lose to a recordable fitting failure |
| `margin:subject_failures_allowed` | 28 | the same bound, in primary replications |

## Limitations

- **The size of the loss.** The gate passes a design whose true SE ratio is .94, so it does not bound
  the loss at the two percent of the limit.
- **A few rows with uncertain outcomes.** The count of events does not bound the loss when most
  outcomes are almost settled and a small group of rows holds the variance.
- **Randomized treatment and a correct regression.** No cell pairs a rare outcome with confounding,
  with a wrong regression or with clusters.
- **Unpenalized logistic regression.** A penalized regression loses less, and its columns are counted
  in full.
- **The ATE.** The arm means are reported. Ratios of rare risks take the same limit, unmeasured here.
- **At most 8,000 rows.** The limit is a fixed ratio, and theory gives no guarantee at a fixed ratio
  as the sample grows.
- **No comparator.**

## Reproduction

`tests/canonical/in_sample_design_width_events/regenerate.py` regenerates the study and states the run
form. It runs no reference process, because the study has no comparator. The manifest records the
seeds, the margins, the estimator configuration and the source and result hashes, and the run log
records the commit, the clean tree and the wall time.
