# Mechanical report for randomized-pilot.ipynb

Gated measures: PASS.

| measure | value | pass |
| --- | --- | --- |
| repeated bold openers | 0 | yes |
| step numbers | 0 | yes |
| main-path words | 1995 of 2000 | yes |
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
| estimate-reading | Details: why the outcome model can be wrong, and a repeated-draw check | 215 |
| failure-reading | Details: the repeated draws | 46 |

## First use of each library word

| term | cell | context |
| --- | --- | --- |
| ATE | plan | . This is the average treatment effect (ATE). The graph shows what we assume cause |
| protocol | protocol-heading | e analysis First, describe the study (`StudyProtocol`). The description is optional and does |
| identify | identify-heading | keyed by the treatment's value. `study.identify(ATE(reference=0))` then writes down wha |
| design | identify-reading | need judgment, which the [shared study design](index.md#the-shared-study-design) supp |
| overlap | identify-reading | our conditions, the data can check only overlap, and only partly, from the chances they |
| folds | estimate-heading | o deeper" repeats the fit with out-of-fold predictions. - `Inference(alpha=0.05)` |
| nuisance | assessment-reading | calls the outcome and treatment models nuisance models, and "nuisance fits look reasona |
| placebo | refutation-heading | the data in a known way and refit: - `placebo` shuffles the offer, so the estimate sh |
| random_common_cause | refutation-heading | o the estimate should be about zero; - `random_common_cause` adds a column of noise, so the estimat |
| subset | refutation-heading | so the estimate should barely move; - `subset` refits on random 70% samples, so the e |
| verdict | refutation-reading | one below 1 errs on the safe side. The `verdict` column reads `descriptive`: `cleverly` |
| cross-fitting | interpret | analysis of the [shared-teams example](cross-fitting.ipynb). Recording the chances bought tw |
| double robustness | method-evidence | s set by a two-level group \| \| DR-TMLE (doubly robust TMLE) with recorded chances \| [DR-TMLE |
| method evidence | method-evidence | tment mechanism](../technical-reference/method-evidence/known-treatment-mechanism.md), against |
| experimental | comparison-heading | simulation study covers its setup, and `experimental` when none does. |
| targeting | step-bound-heading | ors is zero, usually in one full step. `Targeting(step_bound=...)` caps how far each step |

## Tables in prose

| cell | rows | columns |
| --- | --- | --- |
| method-evidence | 3 | 3 |
