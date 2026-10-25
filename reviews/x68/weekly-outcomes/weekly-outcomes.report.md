# Mechanical report for weekly-outcomes.ipynb

Gated measures: PASS.

| measure | value | pass |
| --- | --- | --- |
| repeated bold openers | 0 | yes |
| step numbers | 0 | yes |
| main-path words | 2597 of 2600 | yes |
| dropdowns | 7 | reviewed |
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
| plan | Details: what each arrow and missing arrow asserts | 199 |
| ltmle-reading | Details: the models, and the page's 400 repeated draws | 164 |
| failure-mode-reading | Details: the separate fits over 400 draws | 26 |
| total-reading | Details: the two intervals over 400 draws | 25 |
| ipsi-reading | Details: what this estimate relies on | 101 |
| sensitivity-reading | Details: the sensitivity tools that do not apply here | 77 |
| sdr-reading | Details: SDR over 400 draws | 18 |

## First use of each library word

| term | cell | context |
| --- | --- | --- |
| protocol | protocol-heading | e study design The study description (`StudyProtocol`) says who is in the study, when follow |
| design | protocol-heading | ## Write down the study design The study description (`StudyProtocol` |
| identify | identify-heading | he columns recorded up to then). `study.identify` lists what must hold for the answer to |
| overlap | identify-reading | code, or tracking loss, and the order. Overlap means every kind of customer had a real |
| LTMLE | ltmle-heading | targeted maximum likelihood estimation (LTMLE), uses each earlier order only to adjus |
| experimental | ltmle-reading | .0915, holds the truth. They are marked experimental, because no study checks a band over ju |
| placebo | refutation-heading | of a code every week 20 times each. The placebo swaps in random codes, so the estimate |
| subset | refutation-heading | so the estimate should barely move. The subset check refits on random 70% samples, who |
| verdict | refutation-reading | s cannot resolve. `descriptive` in the `verdict` column means no simulation study backs |
| folds | method-evidence | ithin groups of identical records: five folds at 8,000 rows with fitted offer and tra |
| method evidence | method-evidence | ngitudinal TMLE](../technical-reference/method-evidence/repeated-outcome-longitudinal-tmle.md) |
| IPSI | method-evidence | R package `lmtp` \| \| doubling the odds (IPSI) \| [repeated-outcome IPSI](../technical |
| double robustness | sdr-heading | ### A second method: sequentially doubly robust estimation Sequentially doubly robust |

## Tables in prose

| cell | rows | columns |
| --- | --- | --- |
| method-evidence | 3 | 3 |
