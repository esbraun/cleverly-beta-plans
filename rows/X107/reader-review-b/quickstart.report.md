# Mechanical report for quickstart.md

Gated measures: PASS.

| measure | value | pass |
| --- | --- | --- |
| repeated bold openers | 0 | yes |
| step numbers | 0 | yes |
| main-path words | 1980 of 2000 | yes |
| dropdowns | 4 | reviewed |
| tables with fewer than three rows | 0 | needs a reason |
| "on this draw" | 0 | judged as a tell |
| "X, not Y" | 1 | judged as a tell |

## Bold openers

None.

## Step numbers

None.

## Dropdowns

| cell | title | words |
| --- | --- | --- |
| L14 | Details: the causal graph and deaths | 133 |
| L55 | Details: the estimand and its identification | 77 |
| L146 | Details: how the interval and the bounds are built | 106 |
| L204 | Details: what each check shows and what backs the interval | 215 |

## First use of each library word

| term | cell | context |
| --- | --- | --- |
| design | L14 | ](../examples/index.md#the-shared-study-design) describes the program. \| column \| rol |
| positivity | L55 | these data can confirm it \| \| overlap (positivity) \| each kind of patient had some chance |
| overlap | L55 | o test on these data can confirm it \| \| overlap (positivity) \| each kind of patient had |
| ATE | L55 | antity is the average treatment effect (ATE) in the discharged population. A simple |
| identify | L80 | ed with usual support, coded 0). `study.identify` checks that the question fits the data |
| nuisance | L146 | helper models, which the package calls nuisance models: an outcome model, which predict |
| experimental | L146 | e this one. `supported` means they do. `experimental` means they do not, or a condition the |
| benchmark | L204 | mitted-variable-bounds-robustness-value-benchmark-and-contours) give the exact definition |
| sensitivity analysis | L204 | y tied to both, the conclusion stands. [Sensitivity analysis](../user-guide/results-assessment.md#se |
| E-value | L204 | sts is a question about your data. The E-value row asks the same question as a risk ra |
| cross-fitting | L288 | o keep the default out-of-fold fitting (cross-fitting: each row's prediction comes from model |
| folds | L288 | are unknown, so keep the default out-of-fold fitting (cross-fitting: each row's pred |
| q_bounds | L288 | s measured needs that range, such as `q_bounds=(0, 100)` for a 0-to-100 score, passed |
| estimand | L368 | odels and flexible learners. - Use the [estimands and interventions guide](../user-guide/ |
| protocol | L368 | to record a written study description (`StudyProtocol`). - Read [data and study design](../us |

## Tables in prose

| cell | rows | columns |
| --- | --- | --- |
| L14 | 3 | 3 |
| L55 | 4 | 3 |
