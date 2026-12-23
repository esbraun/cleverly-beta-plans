# The width of in-sample longitudinal regressions

This study measures how many columns the regressions of an in-sample longitudinal fit (`n_folds=1`)
may hold before its 95% interval is too narrow. It checks the limits that the support label reads at
each visit: one column per 50 effective rows, people or clusters, .20 columns per cluster where the
shares that follow a plan do not differ between clusters, and one column per 12.5 effective events.
The limits come from the formula for the loss, not from this study.
[Width of a longitudinal regression](../inference.md#width-of-a-longitudinal-regression) states the
rules and their derivation. The [point-treatment study](in-sample-design-width.md) covers one
treatment.

**No canonical implementation is compared.** The interval is the package's own, and each cell is read
against an exact truth. A zero-row equivalence artifact records the absence of a comparator.

## What was tested

| setting | declaration |
| --- | --- |
| fits | `LTMLE`, `SDR`, `IPSI`, `SequentialGComputation` and `ParametricGFormula` with `n_folds=1`, every other option at its default |
| laws | two to four visits; independent standard normal covariates that enter through their scaled sum, or states of fixed risk; outcomes after the last visit, survival and two competing causes |
| outcome regressions | unpenalized least squares or logistic regression. The model of the last visit is correct. The earlier visits of a design with later covariates, and of iterated-mean survival, are close to correct: the part of the residual variance that the misfit adds is at most .001 |
| mechanisms | correct in every design: the observed share where treatment is randomized, a logistic regression where it is not, and the observed share of each dose bin |
| designs at a limit | 34, from 2,000 to 16,000 people and from 100 to 1,900 clusters. One of them, `narrow_2k`, has 3 columns. R = 20,000 each, and 40,000 for the ten with a twin |
| designs past a limit | 10 controls, R = 8,000 each, and 20,000 for the two controls of events |
| one fit past the limit at its last visit | `early_horizon_4k`, R = 8,000 |
| twins | ten designs at a limit fitted again at 1 to 4 columns, R = 40,000, and `persistent_8k` with its twin, R = 20,000 |
| truth | Gauss-Hermite quadrature or a finite sum |
| primary budget | 2,800 replications of `confounded_4k` for the effect and both means, on their own stream |
| calibration budget | the pooled rule of `tests/studies/repeated_sizing.py` on a pilot of 4,000 draws a design (`tests/studies/in_sample_design_width_longitudinal_pilot.csv`) |
| seeds | `seed=20267762` and `resampling_seed=20267763` |
| policy | gated: no red result was predicted |

The laws, designs, budgets, controls and seeds were fixed before the run.
`tests/unit/test_in_sample_design_width_longitudinal_design.py` recomputes the truths, the counted
columns, the units and the pass probabilities. The reading of a red cell was declared in
`tests/canonical/in_sample_design_width_longitudinal/regenerate.py`.

## Accuracy against known truth

<!-- generated: accuracy -->
<!-- /generated -->

## Theory properties

| family | what it asks | how it fails |
| --- | --- | --- |
| `interval_calibration` | at each limit, are the SE-ratio interval inside 0.93 to 1.07, the coverage interval inside 0.92 to 0.98 and the standardized bias inside $\pm 0.25$ | `narrow_past_limit`: ten designs past a limit must read an SE ratio below 0.95, or 0.80 for the widest |
| `inside_limit`, `label_supported` | does the label find the width inside its limit, and read `supported`, on at least 99% of the draws | the designs of `names_width` |
| `names_width` | does the label name the width on every completed fit past a limit | the designs of `inside_limit` |
| `early_horizon` | does an estimate at the first visit keep its label when the model of the last visit is too wide | the estimate at the last visit, whose label must name the width in the same fit |
| `twin_ratio`, `levels` | readings with no verdict: the designs at a few columns, and the mean under the plan of interest at each limit | none |

`label_supported` is gated for the four designs that a registered row covers. The other designs read
`experimental` for another reason, so their gate is `inside_limit`.

<!-- generated: properties -->
<!-- /generated -->

## Result

TODO verdict sentence, failed fits.

TODO SE ratios and coverage at the limits; the event designs apart; levels.

TODO past the limit; the two event controls are past the limit on rows too (1.2 and 2.0 times), which
alone explains a loss of at most .024 and .040.

**The size of the loss.** The gate passes a design whose true ratio is .95, so it does not bound the
loss. Dividing each SE ratio by that of its twin does, with a joint 99% interval over the ten pairs:

TODO table: design, ratio, interval, tolerance, reading.

A reading that is silent rules out a loss of about 4.5%, not one of 2.5%. For `steep_2k` and
`stratum_16k`, whose claim allows a loss of up to 4%, it rules out one of about 6.5%.

TODO `persistent_8k`: its ratio beside its twin, published because no count of events bounds it.

## Measured values

Names beginning `margin:` are thresholds declared before the run. Everything else is measured
from the committed results and checked at the precision printed.

| quantity | value | source |
| --- | --- | --- |
TODO rows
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

- **One effect for each design.** The gate reads the contrast of two plans, or one coefficient of the
  working model. The mean under the plan of interest is reported. Bands, percentile intervals and
  restricted means take the same limits by the same argument, unmeasured here.
- **A few people with uncertain outcomes.** When most people's outcome is almost settled and a small
  group holds the variance, no count of rows or events bounds the loss. `persistent_8k` measures one
  such law, and the row limits state it.
- **`SurvivalCTMLE` is not fitted here.** Its regressions are the hazards that `LTMLE` fits.
- **Dilution.** `early_node_9k` and `gformula_marker_8k` show that a design is safe there. They do not
  measure the loss, because the model at its limit holds a small part of the variance.
- **At most four visits and 16,000 people.** The limit is a fixed ratio, and theory gives no guarantee
  at a fixed ratio as the sample grows.
- **Correct mechanisms and a correct last regression.** No cell pairs a wide regression with a wrong
  one.
- **Equal clusters of 5 to 40 people.**
- **No comparator.**

## Reproduction

`tests/canonical/in_sample_design_width_longitudinal/regenerate.py` regenerates the study and states
the run form. It runs no reference process, because the study has no comparator. The manifest records
the seeds, the margins, the estimator configuration and the source and result hashes, and the run log
records the commit, the clean tree and the wall time.
