# Mechanical report for treatment-rules.ipynb

Gated measures: PASS.

| measure | value | pass |
| --- | --- | --- |
| repeated bold openers | 0 | yes |
| step numbers | 0 | yes |
| main-path words | 2589 of 2600 | yes |
| dropdowns | 2 | reviewed |
| tables with fewer than three rows | 0 | needs a reason |
| "on this draw" | 0 | judged as a tell |
| "X, not Y" | 0 | judged as a tell |

## Bold openers

None.

## Step numbers

None.

## Dropdowns

| cell | title | words |
| --- | --- | --- |
| rule-reading | Details: when the interval can be trusted | 89 |
| sensitivity-reading | Details: the limits of the bound | 52 |

## First use of each library word

| term | cell | context |
| --- | --- | --- |
| protocol | protocol-heading | the study First, describe the study (`StudyProtocol`): who is in it, when follow-up starts, |
| design | protocol-heading | description](index.md#the-shared-study-design). |
| identify | identify-heading | ule that the fit learns from the data. `identify` checks that the columns can answer tha |
| overlap | identify-reading | (detail="full")`. Two matter most here: overlap, meaning every patient had a real chanc |
| folds | identify-reading | nth of the patients in turn (the "outer folds"), learns a rule without it, and the ta |
| experimental | lottery-reading | an the intervals; `cleverly` marks them experimental, so read the intervals. Warning [1] con |
| robustness value | sensitivity-heading | onfounder move the lottery's gain? The robustness value asks how strong a missing confounder wo |
| benchmark | sensitivity-heading | difference from the reference a row. A benchmark is a recorded variable used as a yardst |
| CV-TMLE | method-evidence | -- \| \| the learned rule \| [learned-rule CV-TMLE](../technical-reference/method-evidence |
| method evidence | method-evidence | ed-rule CV-TMLE](../technical-reference/method-evidence/learned-rule-cvtmle.md) (cross-validate |
| placebo | refutation-heading | wn way and refit each fit 20 times. The placebo test (`placebo`) shuffles the recorded |
| random_common_cause | refutation-heading | o stayed home, 0.6695. The noise test (`random_common_cause`) adds a pure-noise column, so the esti |
| subset | refutation-heading | so the estimate should barely move. The subset test (`subset`) refits on random 70% sa |
| plasmode | refute-reading | nd on both, so the true gain is known. `plasmode` also redraws the patients from the dat |
| verdict | refute-reading | 0 refits leave wide room around 1. The verdict reads `descriptive`: `cleverly` gives a |
| estimand | where-next | ons of the learned-rule value, and the [estimands guide](../user-guide/estimands.md#learn |

## Tables in prose

| cell | rows | columns |
| --- | --- | --- |
| method-evidence | 3 | 3 |
