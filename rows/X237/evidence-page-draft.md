# The width of in-sample outcome regressions

This study measures how many columns the outcome regression of an in-sample point TMLE
(`cross_fit=False`) may hold before its 95% interval is too narrow. The support label takes its limits
from here: one column per 50 effective rows or clusters, and .20 columns per cluster where treatment
shares do not differ between clusters. [Width of an in-sample outcome
model](../inference.md#width-of-an-in-sample-outcome-model) states the rule and its derivation.

**No canonical implementation is compared.** The interval is the package's own, and each cell is read
against an exact truth. A zero-row equivalence artifact records the absence of a comparator.

## What was tested

| setting | declaration |
| --- | --- |
| fit | `TMLE(cross_fit=False)` with one parametric outcome learner, every other option at its default |
| laws | independent standard normal covariates that enter through their scaled sum, or a decaying spectrum for ridge; clusters of 20 rows with a random mean each |
| outcome regressions | correctly specified, or a constant arm difference with irrelevant covariates in the clustered laws; unpenalized least squares or logistic regression, except in the ridge designs |
| mechanisms | the treated share in the randomized designs, and a logistic regression on every covariate in `confounded`, `skedastic`, `mechanism` and the clustered designs at a limit |
| designs at a limit | 22, from 1,000 to 8,000 rows and from 40 to 200 clusters, R = 20,000 each |
| designs past a limit | 7 controls, R = 8,000 each, and 2 reported ridge designs |
| truth | closed form or Gauss-Hermite quadrature; for the learned rule, the value of the rule that each replicate learned |
| primary budget | 2,800 replications of `logistic_1k` for the ATE and both arm means, on their own stream |
| calibration budget | the pooled rule of `tests/studies/repeated_sizing.py` on a pilot of 2,000 to 12,000 draws a design (`tests/studies/in_sample_design_width_pilot.csv`) |
| seeds | `seed=20267752` and `resampling_seed=20267753` |
| policy | gated: no red result was predicted |

The laws, designs, budgets, controls and seeds were fixed before the run.
`tests/unit/test_in_sample_design_width_design.py` recomputes the truths, the counted columns, the
matched rows and the pass probabilities. The reading of a red cell was declared in
`tests/canonical/in_sample_design_width/regenerate.py`.

## Accuracy against known truth

<!-- generated: accuracy -->
<!-- /generated -->

## Theory properties

| family | what it asks | how it fails |
| --- | --- | --- |
| `interval_calibration` | at each limit, are the SE-ratio interval inside 0.93 to 1.07, the coverage interval inside 0.92 to 0.98 and the standardized bias inside $\pm 0.25$ | `narrow_past_limit`: six designs past the limit must read an SE ratio below 0.93 or 0.95 |
| `learned_rule_bias` | is a rule that is learned and scored on the same rows biased upward past its studied width | the bias interval must lie above 0.25 SD |
| `label_supported`, `inside_limit` | does the label keep at least 99% of the draws at a limit | the designs of `names_width` |
| `names_width` | does the label name the width on every draw past a limit | the designs of `inside_limit` |
| `arm_means`, `penalty_contrast` | readings with no verdict: the arm means at the limits, and two ridge penalties at a quarter of a column per row | none |

Where a design fixes its units, the three label families read the same answer on every draw. There they
test the reader of the width and not a statistical claim.

<!-- generated: properties -->
<!-- /generated -->

## Result

TODO reading, with this table of values by quantity name.

| reading | value | source |
| --- | --- | --- |

## Limitations

- **The ATE only.** The arm means are reported. ATT, ATC and ratio intervals take the same limits by
  the same argument, unmeasured.
- **Equal clusters of 20 rows.** Unequal clusters, cluster weights, replicate-weight units and a
  continuous dose with clusters are not measured, nor is the count of the smallest group's clusters.
- **The .20 cap at 100 clusters only.** The clustered designs at a limit fit their mechanism.
  `site_100` keeps only draws on which the test of the treatment shares is silent. Its shares are
  independent of the outcomes, so it says nothing about a hidden site effect that confounds.
- **Weights.** `weighted_2k` is inside the limit by its row count too, so it does not show that the
  Kish size is the right count. The unit tests check that count.
- **At most 8,000 rows.** The limit is a fixed ratio, and theory gives no guarantee at a fixed ratio
  as the sample grows.
- **Correct outcome regressions.** No cell pairs a wide outcome regression with a wrong one.
- **No comparator.**

## Reproduction

`tests/canonical/in_sample_design_width/regenerate.py` regenerates the study and states the run form.
It runs no reference process, because the study has no comparator. The manifest records the
seeds, the margins, the estimator configuration and the source and result hashes, and the run
log records the commit, the clean tree and the wall time.
