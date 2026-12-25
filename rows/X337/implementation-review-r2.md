# X337 implementation review, second round

**Verdict: merge after fixes.** Five of the seven retested findings are fixed. B1 is fixed for a rule that no fold can solve, and not for a fold-specific fit where only some folds have no solution. The accepted part of B2 rests on a label that ordinary fits do not get. 40 tests fail at this commit.

Reviewed: `git diff 9d41f90b 7f8fc769`, against plan rev 8, `progress.md` and the Remediation table of the first review.

| severity | count |
| --- | --- |
| blocker | 2 |
| major | 1 |
| minor | 2 |
| nit | 0 |

## The first review's inputs, run again

| finding | result |
| --- | --- |
| B1, rule whose followers have no event, `targeting_scheme="fold"` | Fixed. `rooted=False`, `converged=False`, the rule is withheld, `never` keeps its interval |
| B1, few events in arm 0, 4 folds | **Not fixed.** The record is right (`rooted=False`, `converged=False`), but the interval stays. See R1 |
| B2, three arms with a constant arm, and a rule without events | Fixed. The rule and its contrast read `separated_score_plugin`, the constant arm `constant_arm_cell_plugin` |
| B2, `strata="s"` with no event in arm 0 of one stratum | The stratum's estimates are withheld. `ey[0]` and `ate` over the whole sample keep an interval and read `supported`. See R2 |
| B3, `cv_evaluation=True` | Fixed. The status is carried. Removing the carry fails its test |
| B4, saved Riesz result | Fixed. `test_riesz_persistence.py` passes |
| M1, fold-average record | Fixed. The record joins all folds, and a fold without a solution other than the first withholds the regimen |
| M2, labels of mediation, dose and blip | Fixed. The tests fail when the sentence is removed in each of the three |
| M3, group tests | Fixed for the point fits. Removing the policy groups fails "rule" and "policy", and removing the modifier levels fails "modifier level", each alone |

## Verified, no finding

- **`separated_rows`.** On 1,500 random problems it equals the definition, one linear program per row. The problems have mixed signs, zeros and fractional outcomes. The answer is unchanged under column scales of 1e-6 to 1e6, a collinear column, a zero column and rows of zero weight. `certified_root` never passed a separated problem.
- **Row scales.** `finite_root` was right on 1,500 problems at each row scale range up to 1e4. With row scales from 1e-6 to 1e6, 3 of 1,500 answers changed. No bounded weight reaches that range.
- **A failed linear program** marks every row, so it withholds. That is the safe side.
- **`separated_columns`** agrees with the design in the point, stratified, working-model and longitudinal working-model fits. ATT and ATC, whose columns are not the arms, fall back to withholding all. I found no estimate with a solvable column that loses its interval in a pooled fit.
- **Fixed number.** With `alpha=.9995`, the estimates, standard errors, statuses and influence curves equal those of `36006ebb` on 55 fits: 4 laws (one with an empty cell, one with a rule without events, one a cost), with point fits (pooled, fold, one-step, rule, working model, tilt, strata, ATT/ATC, `scaled_var`), LTMLE with 1 and 3 folds, and both hazard walks. 7 more raise the same type of error on both. DR-TMLE with and without strata and `cv_evaluation=True` were compared on one more law by estimate, standard error and status, and are equal.
- **Mutations.** 15 separate changes, each caught by its test: no separation record, no carry, the band, all columns open, no joined record (point and longitudinal), no open terms, the levels, the policy groups, the mediation root check, the few-event sentence in mediation, dose and blip, the dose floor at 1e-5, and the later clip of the tilt.
- **Changed tests.** No assertion was weakened without a reason in `test_longitudinal_repeats.py`, `test_survival_ctmle*.py`, `test_longitudinal_learned_regimen*.py` or `test_ltmle_repeated_method_study.py` (read from the diff). `test_drtmle_projection.py` now accepts one more status, and still refuses the one it is about.
- **Performance.** No linear program ran on ordinary fits. A cross-fitted TMLE makes 2 root checks, 4 ms in total at n = 20,000 in a fit of 1.2 s. A hazard fit makes none. On a separated design of 8 columns the linear program takes 0.7 s at n = 50,000 and 3 s at n = 200,000.
- Ruff check and format pass.

## Blockers

### R1. A fold-specific fit keeps the interval of an arm that some folds cannot solve

`src/cleverly/estimators/tmle.py:11980` (`_unsolved_codes`), called at `:11350`.

The function joins the separated rows of all folds and then asks whether the other rows of the *whole sample* fix the column. In a fold-specific fit each fold has its own coefficient. The rows of arm 0 in a fold with events "fix" the coefficient of a fold without any. `Fluctuation.separation.columns`, which holds the right answer, is not read.

- Input: 800 rows, 1 event in arm 0, `targeting_scheme="fold"`, 4 folds. Three folds have no solution, and `separation.columns` is `[True, False]`. `ey[0]`, `ate` and `rr` read `influence_curve`.
- Input: 1,500 rows, 6 events in arm 0, default folds, 30 draws. All 30 fits have a fold without a solution, and all 30 keep the interval of `ey[0]`.

The Remediation table says that the estimates that read the fold are withheld. The pages say that an estimate whose own column has no solution withholds. The longitudinal fold average does withhold on one such fold (`test_a_fold_of_a_regimen_that_costs_nothing_withholds_the_regimen`), so the two routes disagree. The new fold test passes because no fold has an event among the followers.

The number itself is not far off. With 6 events in arm 0 the fold fit and the pooled fit give the same standard error (.00165). So the defect is the broken rule and claim, not a wrong standard error.

Fix: when the fluctuation has folds, run `separated_columns` on the rows of each fold and join the answers. Add the 1-event input as a test. The other choice is to state another rule for folds, on the pages and in the longitudinal route too.

Same pattern elsewhere: none. The longitudinal routes read the joined columns or `rooted`, and `cv_evaluation=True` carries the pooled status, so R1's fix covers it.

### R2. An estimate that keeps its interval beside a missing solution reads `supported`

The own-column rule is accepted on one condition: the result reads experimental. That condition does not hold. The few-event flag fires only when an *initial* prediction lies within .0005 of an end. The score check does not fire, because the score of a separated fit is near zero. Nothing reads `separation` for the label.

- Input: 3,000 rows, `strata="s"`, no event in arm 0 of stratum 1, logistic learners, default settings. `converged=False`, `rooted=False`, `few_events=False`. `ey[0]`, `ate`, `ey[1]` read `influence_curve` and `supported` (row T14). `cv_evaluation=True` and a stratified `DRTMLE` do the same.

Is the rule right? The column has a valid score equation, so keeping the interval is defensible. It is the interval that main reports. But `ey[0]` averages over the empty stratum, whose residuals are zero, so the standard error leaves that stratum out. That matters when arm 0 is rare there. I ran 300 draws of n = 1,000 with arm 0 at 10% in stratum 1 and a true mean of .03 there:

| draws | number | coverage of `ey[0]` | mean error in SE | label |
| --- | --- | --- | --- | --- |
| solution exists | 226 | .965 | 0.16 | `supported` |
| no solution in the stratum | 74 | .851 | -1.16 | `supported`, all 74 |

Coverage over all draws is .937. The fit knows which draws are the bad ones and does not say so. An unstratified fit covers .905 on the same 74 draws, so part of the loss is the empty cell and not the rule.

These sentences are false today: `point-treatment-tmle.md:979-980`, `inference.md:1534`, `msm-projections.md:80-81`, and the B2 row of the Remediation table ("reads `experimental` from the event count"). `docs/user-guide/inference.md:18-19` says that an estimate gets no interval when a combination of treatment and stratum that it reads has no events. The whole-sample `ey[0]` reads that combination and gets one.

Fix: add a support condition when a fluctuation the estimate reads has `separation`, next to `floor_reason` (`_support.py:5075`, used at `tmle.py:1486` and `longitudinal/estimator.py:6574`), and test it with the input above. Correct the user-guide sentence and the last sentence of the release note in `pr-body.md` to "its own score column". `test_score_label.py::test_a_constant_arm_cell_is_left_to_its_status` pins `supported` for the other arm, so decide whether an arm that shares no row with the separation is exempt, and state the choice.

## Major

### R3. 40 tests fail at this commit

Run at `7f8fc769` with a clean tree.

- `test_dose_response.py`, 5 tests, and `test_dose_response_tiles.py`, 21 tests: they call `DoseResponseTMLE._target` without its new `floor` argument, and stop with a `TypeError`. The M2 fix moved the floor out of that method. Until they are repaired, no unit test of the recovery of the truth, of the targeting mutations or of the tiles runs on the changed code. Pass the floor of `resolve_dose_floor`, not a fixed one.
- `test_small_sample_scale.py`, 6 tests that are controls and no longer show what they were written to show: `..._shows_a_narrow_interval_that_misses`, `..._gated_on_bounds_shows_the_ratio`, `..._static_regime_reads_its_arm...`, `..._detector_reads_only_rows...[weights]` and `[observed]`, `..._whole_sample_alone_shows_the_interaction`. Each removes the constant-cell check and expects `influence_curve`. The estimate now reads `separated_score_plugin`. This is good behavior, but the control must remove both checks or assert the new status.
- `test_rm19_one_sided_increment_diagnostic.py`, 6 tests: the diagnostic compares with a transcription at .9995, and the package now runs "auto". The values differ by up to 1.4e-3 against a tolerance of 1e-9. Pass the number there, as for the four R comparisons.
- `test_restricted_mean_estimand.py::...[competing_rmtl]`: the expected reason lacks the few-event sentence. The sentence looks right for that law.
- `test_score_label.py::test_a_constant_arm_cell_is_left_to_its_status`: `ey0` reads `experimental` and not `supported`. Settle it with R2.

Fix: as listed. Do not relax the controls to accept either status.

These pass (734 tests): the survival C-TMLE, repeats, learned-regimen, truncation-refit, repeated-method, status-registry, hazard-bound, joint-stack and Riesz files that the fixes touched, except the search-speed file, which I did not run. `test_drtmle_projection.py`, `test_riesz_persistence.py`, `test_composite_missing_data.py` and the two outcome-floor files pass too.

## Minors

- **r1.** `inference.md:263`, "the targeting step has no finite solution": the page then speaks of the estimate's own column. Say "the estimate's own score column has no finite solution", as line 1534 does.
- **r2.** `test_outcome_floor_witnesses.py` tests the rows and the columns by themselves, and no fit where the marginal column and the solved columns differ. A stratified fit is that case, and it is the one that B2 was about. Add it with R2.

## Not checked

- The registered study, the support-row labels and the two wide test groups still running, as the brief says.
- The hazard cases of the group tests read the resolved pair and not an estimate. That is stated on the page and was accepted in `progress.md`.

## Remediation

Fixed on cleverly-tmle `claude/project-thread-mf2t03` at `3113d450`.

| finding | answer | what changed |
| --- | --- | --- |
| R1 | adopted | `_unsolved_codes` reads the rows of each fold by itself and joins the answers. The 1-event input is a test. It fails when the folds are pooled |
| R2 | adopted | A fit whose separated rows lie outside the arms with one outcome value reads experimental, with its own sentence. On a longitudinal fit this covers a working model that keeps a coefficient. A regimen's node has one coefficient, so its status covers it. Choice stated on the page: separated rows that all lie in an arm with one outcome value change no other label, because every estimate that averages them is withheld. Such an arm no longer counts for the few-event flag either. The pages and the release note are corrected |
| R3 | adopted | The dose tests pass the floor that `fit` resolves. The controls of the constant-cell check also remove the check for a solution. The RM19 diagnostic passes .9995. The expected sentence of the restricted-mean case has the few-event part. `test_a_constant_arm_cell_is_left_to_its_status` passes unchanged |
| r1 | adopted | "the estimate's own score column" |
| r2 | adopted | The stratified fit is a test, pooled and with `cv_evaluation=True` |

One control changed its expected status: with both checks removed, the interaction coefficient over a constant cell reads `few_deciding_units_plugin` and not `influence_curve`, because the cell's residuals are now exactly zero.

To follow up in plan 5.2: on the RM19 laws "auto" moves the doubly robust estimate by up to 1.4e-3 (.07 standard errors) from its value at .9995, although no initial prediction is below .3 or above .75. The reductions have extreme values on a few rows. Without a clip after each step, up to 28 targeted predictions pass .9995, and the alternation settles at another solution. Both fits converge with scores near 1e-17. The screen must compare the coverage of the registered DR-TMLE laws under both settings.
