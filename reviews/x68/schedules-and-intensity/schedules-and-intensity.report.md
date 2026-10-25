# Mechanical report for schedules-and-intensity.ipynb

Gated measures: PASS.

| measure | value | pass |
| --- | --- | --- |
| repeated bold openers | 0 | yes |
| step numbers | 0 | yes |
| main-path words | 2594 of 2600 | yes |
| dropdowns | 3 | reviewed |
| tables with fewer than three rows | 1 | needs a reason |
| "on this draw" | 0 | judged as a tell |
| "X, not Y" | 0 | judged as a tell |

## Bold openers

None.

## Step numbers

None.

## Dropdowns

| cell | title | words |
| --- | --- | --- |
| estimate-reading | Details: which model must be right, and a repeated-draw check | 194 |
| dose-estimate-reading | Details: how the classifier gives the weights, and a repeated-draw check | 146 |
| failure-reading | Details: how often the shortcut falls short | 56 |

## First use of each library word

| term | cell | context |
| --- | --- | --- |
| protocol | protocol-heading | imate is about The study description (`StudyProtocol`) is optional and does not change the e |
| identify | identify-heading | and the first is the comparison. `study.identify(...)` writes down what must be true for |
| positivity | identify-reading | of patient to have a real chance of it (positivity), but doubling odds never gives a patie |
| experimental | estimate-reading | right. A fit outside every study reads `experimental`. |
| overlap | assessment-reading | rt. An odds change needs no positivity (overlap), so no AUC is a problem here. |
| verdict | refutation-reading | ld suggest too narrow an interval. The `verdict` column reads `descriptive`: `cleverly` |
| folds | method-evidence | e-level treatment, in sample and out of fold \| [Categorical incremental policies](.. |
| method evidence | method-evidence | mental policies](../technical-reference/method-evidence/categorical-incremental.md). No package |
| MSM | where-next | or-no treatment and a single dose. The [MSM projections](msm-projections.ipynb) exa |

## Tables in prose

| cell | rows | columns |
| --- | --- | --- |
| method-evidence | 2 | 3 |
