# Mechanical report for discharge-to-readmission.ipynb

Gated measures: PASS.

| measure | value | pass |
| --- | --- | --- |
| repeated bold openers | 0 | yes |
| step numbers | 0 | yes |
| main-path words | 2594 of 2600 | yes |
| dropdowns | 1 | reviewed |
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
| estimate-reading | Details: what the intervals assume | 98 |

## First use of each library word

| term | cell | context |
| --- | --- | --- |
| protocol | protocol-heading | ssumptions First, describe the study (`StudyProtocol`): who is in it, when follow-up starts, |
| design | protocol-heading | description](index.md#the-shared-study-design). |
| identify | identify-heading | k (`ey_regime`) at days 30, 60 and 90. `identify` checks that the columns can answer tha |
| overlap | identify-reading | ving follow-up, and of readmission; - overlap: every kind of patient had a real chanc |
| experimental | estimate-reading | he intervals, and `cleverly` marks them experimental. |
| cross-fitting | team-estimate-reading | hat the fit counts teams. This fit uses cross-fitting: each patient's predictions come from m |
| folds | team-estimate-reading | els trained on other teams, like out-of-fold predictions in cross-validation. The te |
| E-value | sensitivity-heading | ve the answers? For the first fit, the E-value measures how strongly a missing confoun |
| method evidence | method-evidence | atment survival](../technical-reference/method-evidence/point-treatment-survival.md) checks the |
| refute | refutation-heading | None can detect a missing confounder. `refute` needs the first program's day-90 diffe |
| placebo | refutation-heading | the day-90 difference of each fit: - `placebo` swaps in random offers that mimic the |
| random_common_cause | refutation-heading | the difference should be near zero; - `random_common_cause` adds a pure-noise column, so the diffe |
| subset | refutation-heading | o the difference should barely move; - `subset` refits on random 70% samples, so the r |
| verdict | refute-reading | d 20 refits easily give 0.7 to 1.4. The verdict reads `descriptive`: `cleverly` gives a |
| plasmode | refute-generated-reading | se fits Other checks do not run here. `plasmode`, which redraws patients from models fi |

## Tables in prose

None.
