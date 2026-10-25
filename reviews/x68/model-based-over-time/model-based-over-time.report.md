# Mechanical report for model-based-over-time.ipynb

Gated measures: PASS.

| measure | value | pass |
| --- | --- | --- |
| repeated bold openers | 0 | yes |
| step numbers | 0 | yes |
| main-path words | 2596 of 2600 | yes |
| dropdowns | 5 | reviewed |
| tables with fewer than three rows | 1 | needs a reason |
| "on this draw" | 0 | judged as a tell |
| "X, not Y" | 1 | judged as a tell |

## Bold openers

None.

## Step numbers

None.

## Dropdowns

| cell | title | words |
| --- | --- | --- |
| plan | Details: what each arrow and missing arrow asserts | 171 |
| gformula-plans-reading | Details: the page's 400 repeated draws | 86 |
| failure-reading | Details: the wrong models over 400 draws | 44 |
| snmm-reading | Details: the blip model over 400 draws | 34 |
| compare-reading | Details: the two methods and the model check over 400 draws | 80 |

## First use of each library word

| term | cell | context |
| --- | --- | --- |
| protocol | protocol-heading | e study design The study description (`StudyProtocol`) says who is in the study, when follow |
| design | protocol-heading | ## Write down the study design The study description (`StudyProtocol` |
| overlap | protocol-reading | the next section lists, and the fourth, overlap, is probed from the data. |
| identify | identify-heading | ple with one offer per decision. `study.identify` with `RegimeMean` checks which methods |
| folds | compare-reading | n range (`q_bounds`) because, fitted in folds, it rescales the score to 0 to 1. It fi |
| q_bounds | compare-reading | and it needs the score's known range (`q_bounds`) because, fitted in folds, it rescales |
| experimental | compare-reading | not prove them right. The check reads `experimental`: no simulation study covers it for thi |
| LTMLE | compare-reading | e blip model against longitudinal TMLE (LTMLE). LTMLE fits models of the offers and t |
| refute | refutation-heading | ese checks need; on the g-formula fit, `refute(result, ...)` checks one plan mean at a |
| placebo | refutation-heading | .)` checks one plan mean at a time. The placebo swaps in random offers, so the gain sho |
| subset | refutation-heading | se, so the gain should barely move. The subset check refits on random 70% samples, who |
| verdict | refute-reading | 1.028, ideal 1). `descriptive` in the `verdict` column means no simulation study backs |
| method evidence | method-evidence | etric g-formula](../technical-reference/method-evidence/parametric-gformula.md) \| other simulat |

## Tables in prose

| cell | rows | columns |
| --- | --- | --- |
| method-evidence | 2 | 3 |
