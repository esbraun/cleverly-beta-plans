# X16 mutation controls (plan section 3.3), run 2026-10-12

Worktree `/home/claude/x16-mut` at `94930c0` (branch `claude/project-thread-lw2yu2`). Python ran
with `PYTHONPATH=src:.`, so it imported `/home/claude/x16-mut/src/cleverly/__init__.py`.
`PYTHONDONTWRITEBYTECODE=1` was set, and each mutation ran serially from a hash-verified backup.

Backups: `scratchpad/mut-backup/`.

| file | sha256 (before each mutation, after each restore) |
| --- | --- |
| `src/cleverly/estimators/ctmle.py` | `c26d637b9d0ffb30deda3cf10ca80a8b0adff98006c6eb1406c6ac49ff3b57a2` |
| `src/cleverly/learners/_l1_logistic.py` | `b6ec70eb6a83616a15fe81ef620a5b222ea3e936f476bd80e4a44e9ab4f5c235` |

Every restore verified both hashes. At the end, `git status --short` printed nothing.

Standard test set for each mutation: `tests/unit/test_ctmle_candidate_sequences.py`,
`tests/unit/test_ctmle_sequence_witness.py`, `tests/unit/test_ctmle.py` and
`tests/unit/test_inference.py::TestTheSelectorStrategyPartition`. The baseline result was 208
passed and 1 skipped. M16 also ran `test_selector_path_inference_reach.py`,
`test_inference_status_registry.py`, `test_outcome_adaptive_status.py`,
`test_capability_row_predicates.py` and all of `test_inference.py`.

Abbreviations: `seq` = `test_ctmle_candidate_sequences.py`, `wit` = `test_ctmle_sequence_witness.py`.
"Fixture" = the R `ctmleGlmnet`/`ctmleGeneral` comparison rows in `wit`.

Baseline effect quantities: the package accepts `(2, 5)` on R's internal arrays, and R accepts
`(2, 5)`. The largest estimate difference from R is 1.3e-8. The final step picks index 15 with
estimate 0.16873767, against R's 0.16873767 (difference 4.3e-9). The largest solver prediction
difference from glmnet is 1.8e-8 (tolerance 1.8e-7).

| # | mutation | exact edit | failed tests | effect size | plan expected | verdict |
| --- | --- | --- | --- | --- | --- | --- |
| M01 | reverse the candidate order in `_indexed_path` | `fluctuate(index, ...)` -> `fluctuate(count - 1 - index, ...)` in the `tries` comprehension | 20 failed. W1: `seq::TestTheIndexedRule::test_jumps_and_the_stop` and 5 more scripted-rule tests. Fixture: `wit::TestCtmleGlmnet::{accepted_penalties_are_exact, estimates_and_losses, the_final_step}`, `wit::TestCtmleGeneral::{accepted_indices_are_exact, estimates_and_losses}`, `wit::TestTheWitnessesBind::{w3, decisions_have_margin}`. Also: `seq::TestLasso` x3, `TestLearners::test_status_and_the_terminal`, `TestSelectionIsForced` x2, `TestArrays::test_the_split_is_the_declared_split` | The R-array path estimates differ from R by up to 0.0119. The final estimate differs from R by -3.9e-3. On the lasso unit fit, `selected` goes from 0 to 3 | W1, fixture | killed |
| M02 | accept every candidate | `choice = int(np.argmin(scores))` -> `choice = 0`, and the stop `if scores[choice] > best: break` -> `if False: break` | 8 failed. W1: `seq::TestTheIndexedRule::{test_jumps_and_the_stop, test_without_the_stop_..., test_a_non_finite_criterion_is_never_chosen}`. Fixture: `wit::TestCtmleGlmnet` x3, `wit::TestCtmleGeneral` x2 | The package accepts 0..18 (glmnet path) and 0..19 (general path), against R's `(2, 5)`. Estimates differ by up to 2.9e-4. The final estimate differs by -1.1e-4 | W1 | killed |
| M03 | never update the initial fit | `current = tries[choice].targeted` -> `current = current` | 14 failed. W1: 7 `seq::TestTheIndexedRule` tests. Fixture: `wit::TestCtmleGlmnet` x3, `wit::TestCtmleGeneral` x2. Also `wit::TestTheWitnessesBind::{w2, w3}` and `seq::TestSelectionIsForced::test_both_beat_a_do_nothing_selector_by_five_times` | The package accepts `(2,)` against R's `(2, 5)`, and its stop flag is False. Estimates differ by up to 5.1e-4. The final index is 19 against 15 | W1 | killed |
| M04 | drop the stop rule | `if scores[choice] > best: break` -> `if False: break` | 4 failed, all fixture: `wit::TestCtmleGlmnet::{accepted_penalties_are_exact, estimates_and_losses}`, `wit::TestCtmleGeneral::{accepted_indices_are_exact, estimates_and_losses}` | The package accepts `(2, 5, 6, ..., 18)` against `(2, 5)`. Estimates differ by up to 1.5e-4 | W2 | killed by the fixture only. **The named W2 tests pass (see finding 1)** |
| M05 | drop the final step | in `final_step`, `if selected >= len(path) - 1:` -> `if True:` (always returns `None`) | 3 failed: `wit::TestCtmleGlmnet::test_the_final_step`, `wit::TestTheWitnessesBind::test_w3_the_final_step_binds`, `seq::TestLasso::test_the_final_step_follows_the_selection` | The fixture final step returns None ("selected index is the last"). On the lasso unit fit, `final` goes from 3 to None and psi moves from 1.19804 to 1.25125 (+0.053) | W3, fixture | killed |
| M06 | fluctuate the selected candidate's **initial** fit in the final step | in `final_step`, start from `path[last j<selected with n_steps < start.n_steps].targeted` (or `self.base.outcome`) instead of `start.targeted` | 2 failed: `wit::TestCtmleGlmnet::test_the_final_step`, `wit::TestTheWitnessesBind::test_w3_the_final_step_binds` | The final index is 19 against 15. The final estimate differs from R by +9.9e-4 (tolerance 1e-6). On the lasso unit fit, psi changes by -2.0e-3 | fixture | killed |
| M07 | penalized loss in the final step | `option.loss` -> `option.risk` in the `losses` array | 2 failed: `wit::TestCtmleGlmnet::test_the_final_step`, `wit::TestTheWitnessesBind::test_w3_the_final_step_binds` | The final index is 6 against 15. The final estimate differs from R by -5.7e-3. On the lasso unit fit, `final` goes from 3 to 1 and psi changes by +0.048 | W3 or fixture | killed (both) |
| M08 | drop the terminal (`learners`) | delete the two lines `propensities.append(self.propensity(names, train, tag))` and `labels.append(f"...[terminal]")` | 11 failed: `seq::TestLearners::test_status_and_the_terminal` (W4), `seq::test_an_empty_learners_list_is_the_ordinary_tmle[*]` x9 (W10), `seq::TestSelectionIsForced::test_both_beat_...` | The labels drop `LogisticRegression[terminal]`. An empty list raises "attempt to get argmin of an empty sequence" | W4 | killed |
| M09 | drop the short circuit (`lasso`) | `if problem.p == 0 or (penalty > 0.0 and null_gradient <= penalty):` -> `if problem.p == 0:` | 2 failed: `seq::TestTheSolver::test_the_default_grid_starts_at_the_intercept_and_ends_at_the_mle[2]` and `[3]` | The first candidate becomes a coordinate-descent fit (`constant is None`). Its predictions differ from the weighted proportion by 1.1e-16. `seq::TestLasso::test_the_first_candidate_is_the_intercept_bit_for_bit` (the fit-level W4) still **passes** | W4 | killed (solver-level W4 only) |
| M10 | penalize the intercept | `_l1_logistic.py`: `+ penalty*abs(intercept[1])` (binary) and `+ penalty*sum(abs(intercept))` (multinomial) in `objective`. Soft-threshold the intercept update in `_cd_class`. Add `+ penalty*sign(intercept)` to the intercept gradient in `_polish`. Use subgradient KKT on the intercept in `_kkt` | The standard set did not finish in 1500 s (multinomial solves churn). A targeted rerun failed `wit::TestTheSolver::test_binary[unweighted]`, `test_binary[weighted]`, `seq::TestTheSolver::test_every_penalty_meets_the_kkt_tolerance[*]` x4, `test_the_default_grid_..._mle[3]` and `test_a_separated_unpenalized_end_raises_with_its_layer`. `wit::TestTheSolver::test_multinomial` hung (still running at 420 s) | The mutated solver raises `L1ConvergenceError` at 18 of the 20 fixture penalties. An independent FISTA solve of the intercept-penalized objective differs from glmnet by **1.2e-3** (the correct objective gives 1.8e-8). That is about 6,600 x the 1.8e-7 tolerance | the solver comparison | killed (through non-convergence. The prediction gap is measured separately) |
| M11 | skip standardization | in `_standardization`, `scale = np.sqrt((w @ (x - center) ** 2) / total)` -> `scale = np.ones(x.shape[1])` | 7 failed: `wit::TestTheSolver::{test_binary[unweighted], test_binary[weighted], test_multinomial, test_lambda_max[unweighted], test_lambda_max[weighted]}`, `wit::TestTheFixture::test_the_seed_redraws_the_inputs`, `seq::TestLasso::test_the_first_candidate_is_the_intercept_bit_for_bit` | The largest prediction difference from glmnet is 0.035 (binary), 0.030 (weighted) and 0.027 (multinomial). `lambda_max` changes by +5.8% | the solver comparison | killed |
| M12 | sample SD | in `_standardization`, `/ total)` -> `/ (total - 1.0))` | 6 failed: `wit::TestTheSolver::{test_binary x2, test_multinomial, test_lambda_max x2}`, `wit::TestTheFixture::test_the_seed_redraws_the_inputs` | The largest prediction difference from glmnet is 3.2e-4 (binary and weighted) and 2.5e-4 (multinomial). That is about 1,700 x the tolerance. `lambda_max` changes by -5.0e-4 relative. The plan estimated "about 1e-5" | the solver comparison | killed |
| M13 | unnormalized weights | in `_normalized`, `return w * (w.size / total)` -> `return w` | 3 failed: `wit::TestTheSolver::test_binary[weighted]`, `seq::TestTheSolver::test_every_penalty_meets_the_kkt_tolerance[True-2]` and `[True-3]` | The weighted prediction difference from glmnet is 0.125. The unweighted case does not change (w = 1) | the solver comparison | killed |
| M14 | fit candidates on all rows inside the CV | `_fit_rows`: in the `train_folds` branch, `return [(self.all_rows, self.all_rows, where)]` (lasso). `_fit_propensity_with`: for `_INDEXED_STRATEGIES` with `train_folds`, one `fit_on_rows(..., self.all_rows, ...)` that predicts every row (learners and terminal) | 2 failed: `seq::TestRowIdentities::test_lasso`, `seq::TestRowIdentities::test_learners` (W7) | The CV risk moves by up to 2.9e-3 (lasso) and 2.8e-3 (learners). The selected index does not change on the unit fixture | W7 | killed |
| M15 | `full` instead of `cv` for array candidates inside the CV | `values = full if self.train_folds is None else cv` -> `values = full` | 1 failed: `seq::TestArrays::test_the_analysis_path_reads_full_and_the_cv_reads_cv` (W9) | The CV-risk difference between the `(full, cv)` pair and `(full, full)` goes from 8.0e-4 to 0.0 | W9 | killed |
| M16 | remove `lasso`/`learners` from `CTMLE_SELECTOR_STRATEGIES` | `{"greedy", "ordered", "discrete", "lasso", "learners"}` -> `{"greedy", "ordered", "discrete"}` | 30 failed and 19 errors. Partition: `test_inference::TestTheSelectorStrategyPartition::{test_the_two_sides_exhaust..., test_the_predicate_agrees...[lasso], [learners]}`. Status reach: `test_selector_path_inference_reach::TestNoAvailableRowDeclinesOnASelectorPath::test_every_row_that_ran_answered[lasso/learners]`, `TestVariableImportanceRefusesBeforeItFits::...[lasso/learners]`. Most `seq` and `wit` fit tests fail too | The construction itself is refused: `ValueError: selection_folds= configure selector strategies and do not apply to strategy='oat'` (21 times), plus the `loss=`/`selection_split=`/`ctmle_estimand=` variants. No fit reaches a status, so no test sees `generated_design_plugin` | the status test sees `generated_design_plugin` | killed, through another route (finding 3) |

Extra probe (not in the plan):

| # | mutation | exact edit | failed tests | effect size | verdict |
| --- | --- | --- | --- | --- | --- |
| M14b | let selection-validation rows enter the inner-fold nuisance fits (drop `train_mask`) for `lasso`/`learners` | `_fit_rows`: `eligible = fit_rows[self.train_mask[fit_rows]]` -> `eligible = fit_rows`. `_fit_propensity_with`: `fit_mask=self.train_mask` -> `fit_mask=None` for `_INDEXED_STRATEGIES` | **none** (208 passed) | The CV risk moves by up to 2.3e-3 (lasso) and 6.8e-4 (learners) | **survived** (finding 4) |

## Findings

1. **W2 is blind at the unit level and in its named R-fixture test (M04).** Dropping the stop
   rule fails only the fixture accepted-index and estimate comparisons. Three tests pass that
   name W2 or the stop:
   - `seq::TestTheIndexedRule::test_jumps_and_the_stop`. The scripted table stops at the last
     candidate. There, "stop" and "accept" record the same fluctuation (`q>1>3`) with the same
     `n_steps`.
   - `seq::TestTheIndexedRule::test_without_the_stop_every_remaining_try_is_accepted`, for the
     same reason.
   - `wit::TestTheWitnessesBind::test_w2_the_stop_binds_before_the_end`. `harness.indexed_path`
     derives `stopped` from the recorded scores (`last[choice] > best_before[-1]`), not from the
     rule's control flow. Its other assertion reads only R's CSV. Under M04 the last round holds
     only candidate 19, its score exceeds the best, and the flag still reads True.

   The mutation is still killed, because the fixture accepts `(2, 5)` and the mutant accepts
   `(2, 5, 6, ..., 18)`. A unit-level witness would need a scripted stop with two or more
   candidates remaining after it.
2. **`wit::TestTheWitnessesBind::test_w1_two_acceptances_and_a_jump` reads only R's
   `glmnet_path.csv`.** It cannot fail under any package mutation. It checks that the fixture
   *has* the property. W1 binds through `seq::TestTheIndexedRule::test_jumps_and_the_stop` and
   the fixture accepted-index rows. That held for M01, M02 and M03.
3. **M16 did not reach the expected `generated_design_plugin` status.** When `lasso`/`learners`
   leave the set, `_validate_ctmle_settings` treats them as `oat` and refuses the constructor
   with the `oat` sentences. The partition test and `test_selector_path_inference_reach` fail
   directly, so the mutation is killed. The plan's stated failure mode ("the status test, which
   must then see `generated_design_plugin`") is not what happens.
4. **M14b (extra probe) survived.** W7 (`TestRowIdentities`) checks only that a model never
   predicts a row it was fitted on (`fitted & predicted` is empty). A selection-validation row
   that enters an inner-fold fit predicts other training rows. That violates the docstring's
   "no selection-validation row reaches a fit that scores it" through the training-side
   fluctuation, and W7 cannot see it. It moved the CV risk by up to 2.3e-3. A W7 assertion that
   no fit inside selection fold `v` contains a fold-`v` validation ID, except the analysis-sample
   fit, would catch it. The literal plan mutation (M14, fit on all rows) is killed.
5. **M09 is caught only by the solver-level W4 test.** The fit-level
   `seq::TestLasso::test_the_first_candidate_is_the_intercept_bit_for_bit` still passes. The
   solved intercept-only fit matches the proportions to 1.1e-16, and that difference does not
   reach `treatment_risk`/`train_risk` bit-for-bit there.
6. **M10 (penalized intercept) kills through `L1ConvergenceError`, not the prediction
   tolerance.** The consistent intercept-penalized mutant does not converge at 18 of the 20
   fixture penalties. It also makes `test_multinomial` (and the standard run) hang past the
   timeouts. The prediction gap of the intercept-penalized objective was measured with an
   independent FISTA solve: 1.2e-3 against a tolerance of 1.8e-7.
7. **M12 (sample SD)** moves predictions by 3.2e-4, not the plan's "about 1e-5". The sample
   has n = 1,000, so the scale factor is `sqrt(n/(n-1))`. The gap is still about 1,700 x the
   tolerance.

Raw outputs: `scratchpad/pytest-<id>.txt`, `scratchpad/diff-<id>.patch`,
`scratchpad/effects/<id>.json`, `scratchpad/pytest-M10-solver.txt`, `scratchpad/m10probe.py`,
`scratchpad/m10effect.py`.
