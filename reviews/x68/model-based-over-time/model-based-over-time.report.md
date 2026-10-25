# Mechanical report for model-based-over-time.ipynb

Gated measures: PASS.

| measure | value | pass |
| --- | --- | --- |
| repeated bold openers | 0 | yes |
| step numbers | 0 | yes |
| main-path words | 2311 of 2600 | yes |
| dropdowns | 5 | reviewed |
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
| plan | Details: what each arrow and missing arrow asserts | 143 |
| gformula-plans-reading | Details: the page's 400 repeated draws | 72 |
| failure-reading | Details: the wrong models over 400 draws | 44 |
| snmm-reading | Details: the blip model over 400 draws | 35 |
| compare-reading | Details: the model check over 400 draws | 30 |

## First use of each library word

| term | cell | context |
| --- | --- | --- |
| protocol | protocol-heading | e study design The study description (`StudyProtocol`) says who is in the study, when follow |
| design | protocol-heading | ## Write down the study design The study description (`StudyProtocol` |
| identify | identify-heading | ple with one offer per decision. `study.identify` with `RegimeMean` asks for the mean sc |
| overlap | identify-reading | may drive both the offer and the score. Overlap means that patients with every record t |
| folds | compare-reading | s. It refits LTMLE on the same rows and folds; LTMLE needs the score's known range (` |
| q_bounds | compare-reading | ; LTMLE needs the score's known range (`q_bounds`, 0 to 100 here). The two gains, 10.80 |
| experimental | compare-reading | ove them right. The check itself reads `experimental`, because no simulation study covers it |
| LTMLE | compare-reading | e blip model against longitudinal TMLE (LTMLE), a method that makes no assumption abo |
| placebo | refutation-heading | l's gain of `always` 20 times each. The placebo swaps in random offers, so the gain sho |
| subset | refutation-heading | se, so the gain should barely move. The subset check refits on random 70% samples, who |
| verdict | refute-reading | 1.028, ideal 1). `descriptive` in the `verdict` column means no simulation study backs |
| method evidence | method-evidence | etric g-formula](../technical-reference/method-evidence/parametric-gformula.md) \| other simulat |

## Tables in prose

| cell | rows | columns |
| --- | --- | --- |
| method-evidence | 2 | 3 |
