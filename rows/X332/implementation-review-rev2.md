# X332: implementation review, second read

**Verdict: merge after fixes.** The blocker is closed. This read found one major that was there before the fixes: under the stacked report, the interval of `ate_learned_rule` on a binary outcome can lose part of the term. Its fix is one line and was tried.

- Read: cleverly-tmle `e402bc8e...373647f8`, against [the first review](implementation-review.md) and [plan.md](plan.md) rev 6.
- Counts of open findings: 0 blocker, 1 major, 2 minor, 0 nit.
- Not run: the whole suite, mypy, the docs build. One interpreter.

## The first review's findings

"Mutation" is the fix undone in a scratch checkout, with the new test run on it.

| finding | state | evidence |
| --- | --- | --- |
| 1 blocker, curve variance of a clustered weighted stacked fit | closed | recomputed below; the test fails with the guard back and with the record not updated |
| 2 major, subset test and `_in_place_replay` | closed | both tests fail under their mutation |
| 3 natural course in the copied-comparator note | closed | mutation caught; the note stays right for a known rule |
| 4 text for several splits | closed | "starts from" is true with the term and without it |
| 5 both parts of the standard error in the summary | closed | mutation caught; numbers and order match `curve_std_error`, also with strata and the natural course |
| 6 memory count | open, as new finding 2 | the added count is never read |
| 7 `transform_estimate`; refits read for a point | closed; half open, as new finding 3 | the transform and helper mutations are caught, the call sites are not |
| 8 rare level of an EP curve; unit of the noise shift | closed | both mutations caught |

## New findings

1. **Major. The stacked direct contrast gives MOVER the value's variance without the term.** `src/cleverly/estimators/tmle.py:12147` (`_with_arm_components`).
   - *What happens.* The two means of `ate_learned_rule` are built without `folds=`. The difference holds the full variance and the learned mean only its curve's, so the implied correlation is wrong. Plan section 3.6 asks for three full variances, and `result.contrast()` has them.
   - *Input.* `effect_frame(200, 6)`, `cv_evaluation=False`, default `LearnedRule()`, `Static(1)` and `Static(0)`, no clusters. Against treating no one, `ate_learned_rule` gives (-.105, .306) and `result.contrast()` (-.169, .334). The direct interval is 18% shorter, and 24% shorter than 1.96 standard errors each side. Against treating everyone it is 16% and 22% shorter.
   - *How often.* In 141 contrasts with a positive term from 90 samples of 200 rows, the implied correlation is clipped in 2, both in this sample, and the interval then loses length. In the others the length differs by 2% at most, but the interval is placed differently. Without the term the two intervals agree to 1e-10.
   - *Not affected.* The standard error, the fold-evaluated report, clustered fits and means over splits: their direct contrast does not use MOVER.
   - *Fix.* Pass `folds=context.fold_transfer if code == LEARNED_RULE_CODE else None` to `make_estimate`. Tried: over 30 of the samples the two lengths agree to 3e-11 and nothing is clipped.
   - *Tests to change with it.* The waiver for `_with_arm_components` in `test_learned_rule_fold_covariance_readers.py:71` ("never a learned rule") is false and must go to `CARRIED`. The helper `_without` in `test_learned_rule_fold_covariance.py` must also remove the record from the components: `test_a_rule_that_copies_the_comparator_gets_no_term_in_the_contrast[stacked]` fails otherwise.
   - *Test to add.* The direct interval equals that of `result.contrast()` for a stacked binary fit, on the sample above. Also compare the components in `test_a_clustered_weighted_stacked_fit_keeps_its_centring_mass`: undoing the components' half of the blocker's fix is not caught today, because no component there holds a record. With the fix above, that half matters (the parts would be off by 7% to 13%) and it is right as written.

2. **Minor. The memory count `pairs` is dead code.** `src/cleverly/estimators/tmle.py:6427`, `src/cleverly/estimators/_memory.py:205`, `:232`, `:330`, `:346`.
   - `_point_memory_scope` excludes every fit with `learned_rule=`, so `_point_memory_prediction` returns `None` before it builds the count. Where the count is built, `_fits_rule_pairs` is always false and `pairs` is 0. No test reads it.
   - The first review's finding 6 missed this exclusion, which the user guide states. The arithmetic itself is right.
   - *Fix.* Remove the field, its use and the sentence, and note in the plan that the check does not cover learned rules.

3. **Minor. No test sees that the refits read for a point drop the pairs.** `src/cleverly/validation/_learner_assessment.py:508`, `src/cleverly/sensitivity/omitted_variable.py:4869`.
   - The new test calls `without_fold_covariance` itself. With both calls removed, every `test_learned_rule_fold_*` test passes. Only cost is at stake.
   - *Fix.* Count `check_pair_support` during one `benchmark` or drift refit.

## The blocker, recomputed by an own script

Each fit was run with the term and with `fold_covariance=False`: stacked, weighted, value and contrasts with treating everyone and no one.

| fits | result |
| --- | --- |
| 480 rows: 104 clusters with 4 heavy ones (3 samples), 60 clusters (2), 24 clusters (3); 900 rows: 300 clusters (4). Student t references from 2.1 to 13.8 degrees of freedom, and normal | `folds.influence_variance` equals the variance without the term exactly, for the value and each direct contrast. Points, statuses and degrees of freedom are equal |
| `result.contrast()` as difference, ratio and log ratio | agree to 6e-11, the error of the numerical gradient. The variance of the difference equals the direct contrast's |
| C positive and C negative | `variance` is the curve's plus the positive part of C |
| a contrast that is 0 on every row (`dropped`) | variance and interval equal those without the term |
| components | their variances equal those without the term. They hold no record (new finding 1) |
| 2 splits, weighted, without clusters | each split and the mean agree; `result.ratio()` too. Splits with clusters are refused |
| saved and loaded | same variances and intervals; a contrast of the loaded result is the same |

**No other function skips or doubles the term in a variance.**

- `estimate_covariance`: without the term its diagonal is the stored variance. The term adds a matrix without negative eigenvalues, and for one estimate gives its stored variance.
- Omitted-variable limits of the value at zero strength equal its interval, on 4 clustered weighted samples.
- The arm leverage correction covers the known regimes' own estimates only. No learned-rule estimate gets it.

Also green on the unchanged code: the new tests, `test_learned_rule_{contrast,strata,split_mean,bound_limits}`, `test_stopping_rule_report`, `test_refutation_gate`, `test_summary_coverage`, `test_summary_and_message_accuracy`, `test_point_memory_guard`, and ruff.
