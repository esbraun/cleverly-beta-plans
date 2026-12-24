# X319 implementation review 3: the fixes of review 2 and of the Codex findings

Reviewer: a fresh Claude Opus 5.6 (medium) that did not read `external-review/`. Diff `f419db36..7afc3a49`. All probes ran real fits or the shipped functions.

**Verdict.** The joint reference holds its size, and the study's laws, truths and gates check out. Three major findings.

| # | severity | finding | evidence |
| --- | --- | --- | --- |
| 1 | major | A controlled direct effect misses the empty cell: the check counted rows at every level of the intermediate. | 200 fits with no control at `Z = 1`: all shown, coverage 0.86 |
| 2 | major | Under `strata=` the marginal coefficient misses a cell that is empty in one stratum, which solves its own equations. | 200 fits: all shown, coverage 0.12 |
| 3 | major, regression | On a repeated fit where only some splits withhold two coefficients, their dense contrast is withheld: `as_reported` set the status without `design_status`. `restamp_parameter_statuses` had the same gap. | 4 of 11 weighted three-split fits |
| 4 | minor | `design_status` was frozen before the arm-count label, so a contrast of withheld coefficients lost it. | in sample, 200 rows |
| 5 | minor, regression | The guard on a tested term without variance compared rounding error with 0. | 38 of 50 and 50 of 50 singular designs accepted |
| 6 | minor | The docs dropped the limit for a cell with one or two rows of an arm. | 60 rows, estimated propensity: 0.60 with one control, 0.80 with two, 0.86 with five; labelled |
| 7 | minor, study | The width gate has little room: `dense100_ltmle` `d` and `d_V` read 1.0047 and `dense100_blip` `V_1` 1.0044 against 1.005 (200 fits, simulation error 9e-5). The plan says "at most 0.2%". | |
| 8 | nit | `stamp_inference(reference=None)` set `deciding_df` on a clustered estimate. The interval did not change. | |

**Checked and right.** The algebra of the joint reference; its size on nine designs of 3,000 samples (0.044 to 0.055 at 0.05, 0.007 to 0.013 at 0.01, where the chi-square rejects 0.10 to 0.17); 48 estimates of well-supported fits equal to `f419db36` in every number but four joint p-values (at most 0.0006 apart); every other route to an empty cell (missing outcomes, zero weights, a third arm, `DRTMLE`, log ratio); the truths of all 13 laws at n = 150,000; the gates and the paired control.

**Not checked.** The full suite, lint and docs build; the study's rates at any real size; the timing figures of the joint test; `BlipProjection` and `LTMLE(msm=)` empty cells, whose code did not change.

## Fixes

| # | fix | test |
| --- | --- | --- |
| 1 | A row informs a cell only where the solved covariate is not 0. | `test_a_direct_effect_reads_the_arms_at_its_own_level` |
| 2 | `empty_cells(block=)` reads each block of the fluctuation. A cell empty in one block is unread, as a working model's direction is. | `test_a_cell_that_one_stratum_leaves_empty_withholds_the_marginal_coefficient` |
| 3 | One helper, `influence.status_before`, for all three places that stamp a draw. | `test_a_contrast_stays_when_some_draws_alone_withhold_its_inputs` |
| 4 | `label_sparse_arms` adds the label to `design_status`. | `test_a_contrast_of_withheld_coefficients_reads_the_arm_label_of_the_fit` |
| 5 | The guard is relative (1e-12 in variance). | `test_a_tested_term_without_variance_is_refused` |
| 6 | The limit and its figures are in "Limits" of `inference.md`. | |
| 7 | The sizing pilot reads every width. The limit does not move. | |
| 8 | A clustered estimate is returned as it is. | |

Each new test was run without its fix and failed.
