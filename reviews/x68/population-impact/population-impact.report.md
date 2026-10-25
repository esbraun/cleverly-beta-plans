# Mechanical report for population-impact.ipynb

Gated measures: PASS.

| measure | value | pass |
| --- | --- | --- |
| repeated bold openers | 0 | yes |
| step numbers | 0 | yes |
| main-path words | 2596 of 2600 | yes |
| dropdowns | 3 | reviewed |
| tables with fewer than three rows | 0 | needs a reason |
| "on this draw" | 0 | judged as a tell |
| "X, not Y" | 3 | judged as a tell |

## Bold openers

None.

## Step numbers

None.

## Dropdowns

| cell | title | words |
| --- | --- | --- |
| failure-reading | Details: the identity behind the split | 116 |
| tilt-reading | Details: how the outcomes are moved | 107 |
| sensitivity-reading | Details: what the strengths mean | 130 |

## First use of each library word

| term | cell | context |
| --- | --- | --- |
| ATE | title | ering no one. The usual average effect (ATE), 0.1828, compares offering everyone wi |
| protocol | protocol-heading | e analysis First, describe the study (`StudyProtocol`). The description does not change the |
| design | protocol-reading | need the death rows handled by another design before this analysis. |
| identify | identify-heading | er, so the gain is its negative. `study.identify(...)` lists what must be true for the a |
| overlap | identify-reading | or "outcome missing at random". The two overlap rows for recorded outcomes ask for a re |
| folds | estimate-heading | ned without that patient, like out-of-fold predictions in cross-validation. - `Run |
| experimental | estimates-reading | hese models; `cleverly` marks a result `experimental` when no study does. |
| cross-fitting | direct-heading | ation study checks; `cleverly` does not cross-fit this fit with missing outcomes. Its add |
| nuisance | assessment-heading | response models are what the code calls nuisance models. A model's calibration slope is |
| cf_y, cf_d | sensitivity-heading | hare from 0 to 1: on the outcome side (`cf_y`), how much of the outcome's remaining |
| benchmark | sensitivity-heading | characteristic serves as a yardstick (`benchmark`, `omitted_confounding`). |
| CV-TMLE | method-evidence | [stacked missing-outcome natural-course CV-TMLE](../technical-reference/method-evidence |
| method evidence | method-evidence | -course CV-TMLE](../technical-reference/method-evidence/stacked-missing-outcome-natural-course- |
| placebo | refutation-heading | on a comparison of the two options: - `placebo` shuffles the offer, so the estimate sh |
| random_common_cause | refutation-heading | o the estimate should be about zero; - `random_common_cause` adds a column of noise, so the estimat |
| subset | refutation-heading | so the estimate should barely move; - `subset` refits on random 70% samples, so the e |
| verdict | refutation-reading | vey that is not missing at random. The `verdict` column reads `descriptive`: `cleverly` |
| refute | generated-outcomes-heading | Each check runs 10 refits, the fewest `refute` accepts. |
| plasmode | generated-outcomes-heading | on the characteristics and the offer. `plasmode` also resamples the patients and redraw |
| L0, L1, L2 | generated-outcomes-reading | estimates, with a 95% interval. Level `L1` means numbers without a pass or fail, |
| E-value | evalue-heading | nfounder be on a risk-ratio scale? The E-value asks how strongly a missing confounder |

## Tables in prose

| cell | rows | columns |
| --- | --- | --- |
| method-evidence | 4 | 3 |
