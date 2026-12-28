# X348 part 1 independent review

Reviewed head `ed5ff4fb402` against its merge base `6c3037ae`: `tests/point_targets.py` and `tests/unit/test_measured_target_inventory.py`.

| no. | severity | finding | state |
| --- | --- | --- | --- |
| 1 | major | One of the 236 placements is wrong. The calibration cell of `fold-targeted-cvtmle` draws a bounded continuous outcome, and its fit reaches no support row. The test places it on `T04`, which is a binary row. | fixed in the attached patch |
| 2 | major | For 112 of the 236 cells, nothing connects the cell's own fit to the row. The test compares a handwritten table with a support case that was chosen by the same table. A classifier cell placed on the known-density row `T22` passes, and so does a continuous selector cell placed on the binary row `C01.greedy`. | fixed in the attached patch |
| 3 | major | The four pinned rows are not the full list of labels that are too wide. The test fits only four rows. Fits of the other rows show 14 more rows, for a total of 80 labels in 18 rows. | listed for a new row, no change here |
| 4 | minor | The counts 241 and 374 fail on every new passing point cell, with no message that says what to do. Two pull requests that each add a cell can both pass and leave main red. | fixed in the attached patch |
| 5 | minor | A good change fails. If `T13` cites its own calibration cell beside its primary scenario, the test reports a wrong citation. | fixed in the attached patch |
| 6 | minor | A study declaration that names another estimand of the same family mostly passes. Eleven of thirteen planted changes passed, such as `ey1` for `ate`. | open, state the limit |
| 7 | minor | `T14` cites the primary scenario `stratified_binary`, which is an in-sample run, and `T14` is a cross-fitted row. The test does not read scenario citations. | open, in the label list |

## 1. Is the mapping right

All 241 cells were checked, not a sample. For each cell the study's own draw and fit code was run, and the support row that the fit reached was read, together with the name of the estimate where the study records it.

- 235 of the 236 placements agree with the row that the study's fit reaches.
- The one that disagrees is `fold-targeted-cvtmle`, `correctly_specified`. Its law is a beta outcome with declared bounds. `T04` covers a binary outcome only. The label of `T04` is still backed by the binary primary scenario, and a limit of the row says that the property cells draw bounded outcomes. So no label is wrong, but the placement is.
- The same cell is listed as a source of `T04` in `POINT_SCORED`, which is already on main. That entry should lose the cell in a later change.
- All five listed exceptions are right. The stacked selector, the stacked three-arm fit, the classifier fit and the two arm-mean fits reach no support row.
- The declared names `log_rr` and `log_or` are the log scale of the reported `rr` and `or`. This is a naming difference and not an error.

## 2. Can a wrong citation pass

| planted error | shipped test | with the patch |
| --- | --- | --- |
| 15 swapped or added calibration citations: estimand, pooled for stratum, `rr` for `or`, level for contrast, continuous for binary, one-step for Newton, stacked for in-sample, classifier for density | all fail | all fail |
| a family added to `T14` or `T54.stacked` | fails | fails |
| classifier cell placed on the known-density row `T22` | passes | fails |
| bounded selector cell placed on the binary row `C01.greedy` | passes | fails |
| bounded cross-fitted cells placed on `T02.binary` or `T03.binary` | fails, but only through the pinned family list | fails on the row that the fit reaches |
| another study added to the evidence of `T14`, alone, with one of its scenarios, or with a cell outside part 1 | passes | passes |
| the scenario citation of `T03.continuous` changed to `binary` only | passes | passes |
| the declared estimand of a cell changed inside its family | 11 of 13 pass | 11 of 13 pass |

The test is strong for the 124 cells that a row cites by name, and this is the purpose of the row. The last three lines are outside what it reads. The docstring should say so. A citation that names no cell at all is caught by `test_support_row_citations.py`.

One limit stays with the patch. Some studies fit several settings on one draw, and the patch reads the first fit only. This concerns the adaptive weighting, known-score, stopping-rule and categorical odds-tilt studies. Almost all of their cells are cited by name, so the citation check covers them.

## 3. Failures for harmless reasons, and size

- **Counts.** The patch replaces the two counts with the set of 45 studies whose cells declare no estimand. A new study that declares its estimands does not touch the set. A new study that does not declare them fails with a message. The set can only become smaller in part 2. This is as strong for the purpose, because a cell that stops declaring its estimand moves its study into the set.
- **Lean checkout.** The new tests read only small tables and pass in a lean checkout.
- **Tiers and budget.** The module is already in the `once` tier. The placement test took 1.4 seconds before the patch and 5.9 seconds with it. Both are far inside the budget.
- **Four pinned fits.** Each uses one fixed draw, and the lists depend on which strata pass the effective sample guard on that draw. This is acceptable. A change of the guard will move the lists, and the message then names the row.
- **Repeated code.** The function `reached` repeated a test that `test_support_rows.py` already runs for every case. The patch replaces it with a check of each cell's own fit. The handwritten table `PRIMARY` could now be removed as well, because the row can be read from the fit. The patch keeps it, as a second statement of what is expected.
- The patch adds 138 lines and removes 15, and 45 of the added lines are the study list.

## 4. The four pinned rows

All four are confirmed with fits on the study laws. The extra labels read `supported`, and no passing calibration cell or primary scenario measured them under the same configuration. The 374 cells outside part 1 were included. The list also holds for 14 other rows that the test does not fit. The full list is in the label scope that goes with this review.

The lists `ate`, `att`, `atc`, `par` and the two arm means of `T13`, pooled over strata, and the arm means of `T14` are members of a band whose joint coverage was measured. That is evidence for the band and not for the single interval.

## 5. The seven rows with an unmeasured family

| row | family | verdict | evidence |
| --- | --- | --- | --- |
| `T02.continuous` | ratios | not reachable | `rr`, `or` and `paf` are refused for a continuous outcome, and a ratio built from two arm means reads experimental |
| `T02.continuous` | ATT and ATC, population targets | supported | primary scenario `continuous` passes for `att`, `atc`, `ey_obs` and `par` |
| `T05.continuous` | ratios, ATT and ATC, population targets | the same two verdicts | primary scenario `continuous` of `repeated-crossfit-tmle` |
| `T03.continuous` | ATT and ATC | supported | primary scenario `continuous` passes for both |
| `T08` | ratios | supported, with a stated limit | `or[low vs high]` passes. The other three ratios are conservative: the upper confidence end of the SE ratio is at most 1.2031, against a ceiling of 1.2. The row states this as an accepted limit |
| `D09` | ratios | supported | the primary scenario passes for both risk ratios and both odds ratios |
| `C10.multi_arm` | ratios | not too wide | every estimate except the one measured difference already reads experimental |
| `T25` | arm means and ATE | supported | primary scenario of `mar-tmle` passes for `ate`, `ey0` and `ey1` |

The comment above this list in the code says that the passes give no evidence for the extra families. That is true of the calibration cells only. It should say that the primary scenarios supply the evidence.

## 6. Checks

- The inventory module at the reviewed head gave 661 passed.
- With the patch, the inventory, seed, tier, docs map, docs impact, support row, support label, citation, scope and provenance tests gave 2,080 passed and 2 failed. Both failures are `C09.learners` cases that need a study file missing in a lean checkout. They fail in the same way without the patch.
- Ruff check, Ruff format and mypy pass. The docs impact check passes with no page and no waiver.

## Recommendation

Merge after the patch is applied. Without it, the test asserts one placement that is false and cannot detect the same error in 111 other cells. No label, study or library code needs to change in this pull request. Open a new row from the label list, because 14 of its 18 rows are not visible in this test.
