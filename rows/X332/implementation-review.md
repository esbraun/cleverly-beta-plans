# X332: implementation review

**Verdict: merge after fixes.** Finding 1 makes reported standard errors wrong in one supported composition. Its fix is four lines and was tried. The term itself is right everywhere it was recomputed. Finding 1's fix needs a short read, not a new review.

- Read: cleverly-tmle `9d282be4...e402bc8e` against [plan.md](plan.md) rev 6 and [progress.md](progress.md).
- Counts: 1 blocker, 1 major, 6 minor, 0 nit.
- Not reviewed, because known to be open: the label (2b), registry rows, docs, the study, tier, budget and docs-map entries, notebooks, roadmap.
- The whole suite, mypy and the docs build were not run. Only one interpreter was used.

## Findings

1. **Blocker. A clustered, weighted fit with the stacked report gets the wrong curve variance.** `src/cleverly/inference/influence.py:1005` (`_restamped_variance`).
   - *What happens.* `restamp_cluster_reference` recomputes the variance of a clustered estimate on its centring mass. The new line `or estimate.folds is not None` returns `None`, so an estimate that carries the term keeps the variance from before that step. The known regimes of the same fit are still restamped.
   - *Input.* `cv_evaluation=False`, `id=`, `weights=`. Four samples of 480 rows with 100 small light clusters and 4 large heavy ones: `folds.influence_variance` is .945, .749, .800 and .763 times the variance of the same fit with `fold_covariance=False` for the value, and .758 to .781 times for the contrast with a known regime. Where C is 0 (two samples) the reported SE is .89 and .87 of today's. With mild weights and small clusters the ratio is .997 to .999.
   - *Why it matters.* It breaks "the variance is never below today's" (plan section 2). The value, the direct contrast and `result.contrast()` no longer agree: `result.contrast()` gives .00107068 for the curve's part and `ate_learned_rule` .00106909, where both are .00107191 without the term. The omitted-variable limits read the missing centring too.
   - *Fix.* Drop the guard, and in `_restamped_variances` set `folds = estimate.folds.at(variance)` and `variance = folds.variance` when the estimate has a record. The components need the same two lines. Tried for the estimates: every ratio becomes 1.0, and the contrast's two values agree.
   - *Test.* None fails today, with the guard or without it. Add: for a stacked fit with weights and unequal clusters, `folds.influence_variance` equals the variance of the fit without the term, for the value and a contrast. `test_a_clustered_interval_contains_the_curve_s` covers the fold-evaluated report without weights only.

2. **Major. Two tests that plan section 4 asks for cannot fail.**
   - `tests/unit/test_learned_rule_fold_covariance_readers.py`, `test_the_subset_test_and_its_ladder_read_the_curve_s_error`: it compares `str(ours)` with `str(today)` and the refits' values. The string prints only the mean, the SD and the verdict. With the full SE in `refute.py` (`curve_se = std_error`) all 90 tests of the three new modules pass, although the statistic moves from .956 to .923 and the p-value from .802 to .853. The code is right: with the shipped line every field of the two records is equal. *Fix:* compare `statistic`, `statistic_pvalue`, `expectation`, `detail` and `extras`.
   - `_in_place_replay` (`refute.py`) may keep the pair rules and nothing fails. The plan lists that mutation. *Fix:* a placebo refit of a frozen replay that asserts `folds is None` on the refit's estimate, or a direct test of `_in_place_replay`.

3. **Minor. The note for a copied comparator is false for the natural course.** `src/cleverly/estimators/_point_summary.py`, `_copied_comparator_notes`; text in `_summary/vocabulary.py`.
   - The natural course is the mean of the observed outcomes, not a targeted mean of the observed treatment. A rule that equals the observed treatment in every row therefore has a difference that is not 0. With a misspecified outcome model: estimate .00116, SE .0236, and the note says "their difference is 0 in this fit".
   - It is rare for all rows and possible in a small stratum. `test_the_note_reads_each_stratum_and_the_observed_treatment` pins the wrong behaviour.
   - *Fix:* leave the natural course out of the note, and turn that assertion round.

4. **Minor. The summary of a fit with several splits describes the old standard error.** `_summary/vocabulary.py`, `repeated_splits_mean` and `repeated_splits_mean_known`: "Its std. error is computed from each observation's contribution to the estimate, averaged over the splits." The covariance between folds is no such average. *Fix:* add a clause for a learned-rule fit that holds the term.

5. **Minor. The two parts of the SE are only in `to_dict()` and the frames built from it.** Scope item 4 says that the output prints them. The rendered `summary()` shows one SE and says nothing about the term. *Fix:* a note, or a sentence in the plan that the frame is meant.

6. **Minor. The memory guard does not count the pair matrices.** Plan section 3.10 asks for "the pair fits and their arrays". The fits are counted. `_point_memory_prediction` (`tmle.py`) and `estimators/_memory.py` do not know the `(n, V)` `int8` matrix of each split and level. It is `n V` bytes, so 1.25 floats a row at 10 folds and 6 at 50. *Fix:* add `n * V * splits * levels` to the held bytes when `_fits_rule_pairs` holds.

7. **Minor. Other changes that no test catches**, each found by mutation:
   - `transform_estimate` may drop the record. The site test sees only that the keyword `folds` is passed. No learned-rule route reaches the function today (a mean over splits goes through `smooth_contrast`). A direct test of three lines is enough.
   - `without_fold_covariance` may keep the pairs. Points do not move, so only cost is at stake. Count the pair fits in one `benchmark` or drift refit.

8. **Minor. Rows of plan section 4 without a test:**
   - an EP rule with a rare level, whose pair fit raises inside the curve fit (only a planted `DataError` in the support check is tested, and only for the plug-in rule);
   - the noise test's shift in units of `std_error`: `test_the_noise_shift_is_in_units_of_the_reported_error` compares the refits' values and never reads the shift.

## Checks

| check | result |
| --- | --- |
| 1 plan conformance | sections 3.1 to 3.12 are built, except the arrays of 3.10 (finding 6). Outside the plan: the outcome loop shared with `DRTMLE` moved, as 3.1 asks. No other change |
| 2 correctness | finding 1. Otherwise T, the fold weights, the clip, the sign and the SE 0 test agree with section 2 |
| 3 independent recomputation | below |
| 4 tests and mutations | below; findings 1, 2, 7, 8 |
| 5 readers | findings 1 and 4. No reader double counts the term |
| 6 changed tests | no finding. The pins moved to the curve's part with their tolerances. The tests that now pass `fold_covariance=False` count or record learner calls |
| 7 docstrings | no finding in `src/`. The new code uses nothing that differs between Python 3.11 and 3.13, by reading only |
| 8 nuisance standard | no finding: no gate or label reads a learner's class |
| 9 `no_fold_covariance` | no finding, below |
| 10 cost | finding 6. A fit with `estimands=("ey_known_regime",)` learns the pairs, but it reports the learned value too |

## Verified, no finding

- **The term, by an own script** from the stored nuisances (clipped mechanism, outcome model per arm, weights, folds), against `folds.transfers`. The largest relative difference is 6e-16.
  - Fold-evaluated and stacked, each: plain, weights, clusters, clusters with weights, strata, strata with weights (unequal masses), 3 arms, 2 splits.
  - Also: both levels of an intermediate, fold targeting under both reports, one-step targeting, bounds of .45 to .55, one regression per arm with 3 arms, a blip learner, weighted classification with clusters and weights, and the optimal value.
  - Contrasts with a known regime and with the natural course: the same matrix. The strata marginal of the fold-evaluated report was checked by the package's own test only.
- **Nothing else moves.** Points and known regimes are equal to those of a fit with `fold_covariance=False` in all of these, and so is the curve's part except in finding 1.
- **The key.** The qualifier is absent on every fit with the term and present with `False`, with 2 folds, and on a frozen replay with other folds or 3 splits. An in-sample fit and an in-sample frozen replay do not carry it. A frozen replay on the fit's folds, stacked, or with `fold_rules=True` keeps the term.
- **Fallback.** One level cannot lose its pairs alone: only the plug-in rule takes an intermediate, and its levels share every model.
- **Refused, so no route to check:** a bootstrap, the cluster jackknife, missing outcomes, strata with clusters, `CTMLE` and `DRTMLE` with a learned rule.
- **Joint covariance and contrasts over 1 and 3 splits** give the reported variance.
- **Learners kept with `keep_learners=True`:** plug-in and blip pairs fit without a label error.

## Mutations

Three new test modules (90 tests), one change at a time.

| caught | not caught |
| --- | --- |
| `T * T` for `T * T'` (18 tests fail), no clip (2), row counts as stacked weights (8), no `1/V` weights (7), whole-sample share in a stratum (1) | full SE in the subset test |
| the record dropped at the stratum embedding (5), fold average (42), strata mixture (1), built-in contrast (16), `smooth_contrast` (10), ratio (6); sign (1); first split only (1) | pair rules kept in `_in_place_replay` |
| one fold left out for two, plug-in (31) and rule learner (3); rows of u and v swapped (6); no whole-result fallback (1); no fold check on a replay (3); `rows` keeps the pairs (1) | record dropped in `transform_estimate` |
| omitted-variable term in the bias SE (2) or missing at the end (4); MOVER with full variances at SE 0 (2); exact 0 (2); full SE in `residual_se` (1) and in `score_check` (2); no positive part (1); `[0, 1]` scale (6); qualifier not resolved (2); pairs missing from the fit plan (1 and 3) | point-only refits keep the pairs; the guard of finding 1 removed |

Also run and green on the unchanged code: `test_learned_rule_{arms,bound,bound_limits,contrast,split_mean,strata,strata_harness,compositions}`, `test_stopping_rule_report`, `test_planned_fits`, `test_drtmle_{crossfit,companion}`, and ruff's linter on `src` and the new tests.
