# Mechanical report for workflow.md

Gated measures: PASS.

| measure | value | pass |
| --- | --- | --- |
| repeated bold openers | 0 | yes |
| step numbers | 0 | yes |
| main-path words | 1972 of 2000 | yes |
| dropdowns | 3 | reviewed |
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
| L57 | Build a practice table | 0 |
| L161 | Details: a continuous outcome | 72 |
| L265 | Details: intervals with few households | 91 |

## First use of each library word

| term | cell | context |
| --- | --- | --- |
| protocol | L13 | r. Write the description down in code (`StudyProtocol`), so the fitted result carries it: |
| ATE | L13 | ifference or a ratio). A label such as "ATE" (average treatment effect: the mean ou |
| design | L57 | A design object says what each column is for: th |
| identify | L138 | conditions the answer rests on `study.identify` checks that the question fits the desi |
| overlap | L138 | nterference, no hidden confounding, and overlap (everyone had some chance of each optio |
| folds | L161 | ect; on your own data, the learners and fold counts are the lines to revisit: |
| cross-fitting | L161 | s half a minute to two minutes per fit. Cross-fitting fits the models on other folds of the d |
| sensitivity analysis | L214 | TMLE's adjustment did its job, and the sensitivity analyses that refit nothing. The adjustment shou |
| refute | L214 | wo checks worth running by hand are the refutation tests, which refit after breaking the d |
| benchmark | L214 | r breaking the data on purpose, and the benchmark, which measures how strong a missing co |
| fingerprint | L265 | y`, NumPy and scikit-learn versions and fingerprints of the data and the folds. The package |
| experimental | L265 | cover the fit and passed, as here, and `experimental` when they do not or a condition the su |
| estimand | L316 | a-design.md#observation-weights-are-not-estimand-weights)). - `missingness=` and `treatm |
| ATT | L334 | the treated or the untreated \| `ATE`, `ATT`, `ATC`, `RiskRatio`, `OddsRatio`, `Cou |
| ATC | L334 | eated or the untreated \| `ATE`, `ATT`, `ATC`, `RiskRatio`, `OddsRatio`, `Counterfac |

## Tables in prose

| cell | rows | columns |
| --- | --- | --- |
| L334 | 9 | 3 |
| L348 | 3 | 4 |
