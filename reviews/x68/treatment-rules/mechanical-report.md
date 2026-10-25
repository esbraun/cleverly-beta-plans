# Mechanical report for treatment-rules.ipynb

Gated measures: PASS.

| measure | value | pass |
| --- | --- | --- |
| repeated bold openers | 0 | yes |
| step numbers | 0 | yes |
| main-path words | 2251 of 2600 | yes |
| dropdowns | 2 | reviewed |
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
| rule-reading | Details: when the interval can be trusted | 73 |
| sensitivity-reading | Details: the limits of the bound | 52 |

## First use of each library word

| term | cell | context |
| --- | --- | --- |
| protocol | protocol-heading | ssumptions First, describe the study (`StudyProtocol`): who is in it, when follow-up starts, |
| design | protocol-heading | description](index.md#the-shared-study-design). |
| identify | identify-heading | ule that the fit learns from the data. `identify` checks that the columns can answer tha |
| overlap | identify-reading | l")`. The two that matter most here are overlap, which the weight check below partly ch |
| folds | estimate-heading | e The fit splits the patients into ten folds, groups of 200. For each fold, it fits |
| experimental | lottery-reading | he intervals, and `cleverly` marks them experimental. Warning [1] concerns flexible models, |
| robustness value | sensitivity-heading | onfounder move the lottery's gain? The robustness value asks how strong a missing confounder wo |
| benchmark | sensitivity-reading | its at 0.0124 to 0.0400. That is a weak benchmark, because living alone moves the offer a |
| CV-TMLE | method-evidence | -- \| \| the learned rule \| [learned-rule CV-TMLE](../technical-reference/method-evidence |
| method evidence | method-evidence | ed-rule CV-TMLE](../technical-reference/method-evidence/learned-rule-cvtmle.md) \| another law o |
| placebo | refutation-heading | wn way and refit each fit 20 times: - `placebo` swaps in random offers that mimic the |
| random_common_cause | refutation-heading | plain share who stayed home, 0.6695; - `random_common_cause` adds a pure-noise column, so the estim |
| subset | refutation-heading | so the estimate should barely move; - `subset` refits on random 70% samples, so the r |
| plasmode | refute-reading | nd on both, so the true gain is known. `plasmode` also redraws the patients from the dat |
| verdict | refute-reading | 0 refits leave wide room around it. The verdict reads `descriptive`: `cleverly` gives a |
| estimand | where-next | ons of the learned-rule value, and the [estimands guide](../user-guide/estimands.md#learn |

## Tables in prose

| cell | rows | columns |
| --- | --- | --- |
| method-evidence | 3 | 3 |
