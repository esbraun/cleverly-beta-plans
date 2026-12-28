# Draft of `docs/technical-reference/method-evidence/working-model-few-events.md`

The parts that do not depend on the run, written before it. Marks such as `[silent]` stand for measured values. The
generated tables, "Measured values" and "Reproduction" follow the page of `replicate-thin-projections`.

---

# Working-model coefficients whose deciding rows show one outcome value

This study checks the rule that withholds the interval of a working-model or projection coefficient when
[the rows that decide it show one outcome value](../inference.md#rows-of-one-outcome-value). In a sample
of 1,000, a rare group can hold 40 rows and no event. The fit then sees no noise in those rows, its
standard error leaves that noise out, and the interval of the group's coefficient is too short. The
control reads the same laws without the rule.

No canonical implementation is compared. No package known to the project withholds an interval for this reason.

## What was tested

**Classes of samples.** Each sample is sorted before the fit is read, from its rows alone. It is *silent* when a set of
deciding rows shows one outcome value and the variance that is missed there is large, it *varies* when the outcome varies in
every such set, and otherwise it goes *either way*. The gates read the first two classes. The third is
counted and published, because a fair answer there can be yes or no.

**Fits.** Each cell redraws samples until a fit returns the interval under the rule (a *kept* fit), and, on its own count, until a
fit returns the interval that the library gave before the rule (an *earlier* fit). The coverage of
kept fits is conditional on an interval that the rule leaves in place.

| cells | what they fit | thin rows |
| --- | --- | --- |
| `ltmle_group`, `ltmle_dose`, `ltmle_large_dose`, `dose_spread` | `LTMLE(msm=)` on an end-of-study outcome, a cost or yes/no | 40 to 60 |
| `sdr_dose`, `ipsi_dose` | `SDR(msm=)` and `IPSI(msm=)` | 40, 24 |
| `survival_dose`, `survival_late`, `survival_early` | `LTMLE(msm=)` with two event nodes | 24 to 40 |
| `hazard_dose`, `hazard_causes` | a hazard `LTMLE(msm=)`, fitted in sample, with one cause and as a difference of two causes | 40 |
| `blip_group` | `BlipProjection`, a cost | 24 |
| `point_group`, `point_dose`, `continuous_dose`, `clustered_dose`, `weighted_dose` | a point-treatment `msm`: a group, a dose, a continuous treatment, pairs of rows, unequal weights | 24 |
| `projection_group` | `effect_modification` | 24 |
| `score_slope`, `score_spread` | the calibration slope of `assess_score()` | 24 |
| `loss_confounded`, `loss_terms`, `loss_nodes` | dense fits, which should keep their intervals: strong confounding, ten rare modifiers, 20 visits | none |
| `hazard_140`, `competing_200` | the two hazard laws of the [thin-cell study](projection-thin-cells.md), with 140 and 200 thin rows in place of 60 | 140, 200 |
| `average`, `cost_12`, `hazard_60_low` | averages over many terms, a thinner group, a lower risk over four visits. Reported, with no gate | none, 12, 60 |

| gate | rule |
| --- | --- |
| silent | the exact 99% interval of the share withheld among silent samples lies above the cell's limit, `[limits]` |
| varies | that of the share withheld among samples that vary lies below 1% |
| classes | at least 5% of the samples are silent and 5% vary |
| bystander | the intercept, which does not rest on the thin rows, is withheld in at most 1% of the first shown samples, one for each kept fit |
| coverage | the exact 99% interval of the coverage of 10,000 kept fits lies above 0.94. It has no upper limit, because a kept fit holds an event and runs wide |
| control | the interval of the coverage of 10,000 earlier fits lies below 0.95 |
| loss | in a dense cell, the share withheld lies below 1%, 12% or 10% |
| `hazard_140`, `competing_200` | the gates of the thin-cell study: coverage, SE ratio, width, and at most 1% of the attempts withheld |

A pilot on draws of its own set the sizes. `blip_group` first had another law. Under it the earlier intervals
covered 0.878 of the silent samples but 0.955 of all, so the control could not fail. The law was
changed before the run.

## Result

`[gates]`

**What the rule costs.** `[per coefficient: share withheld by the rule, beside the share of attempts that gave no
interval for another reason]`

**Withheld intervals that would have covered.** The rule withholds an interval when silent rows could hold more than a tenth of its
variance, so many such intervals cover. `[coverage of withheld intervals with a share below .30 and above .30; the pilot has
.969 and .679]`

**Samples that go either way.** `[share per cell, with ipsi_dose named; share withheld among them]`

**Strong confounding.** `loss_confounded` asks only that the rule leaves its intervals alone, which it does. The interval of its
regimen coefficient covers `[.914 in the pilot]` with or without the rule: the estimated propensities are extreme there, which is
another defect.

## Limitations

| limit | what it means for use |
| --- | --- |
| a kept interval | its coverage is conditional on a sample with an event among the deciding rows. Such intervals run wide |
| 140 and 200 thin rows | two sizes at which the rule withholds at most 1% on these laws. They are no minimum for other risks, visits or models |
| the 10% cut | a choice between missed noise and lost intervals. The study checks it on these laws and does not derive it |
| linear and logistic laws | each outcome regression is correct for its law. No other learner is measured |
| a rare outcome that shows a few events | the rule reads whether an outcome varies, not how rare it is |
