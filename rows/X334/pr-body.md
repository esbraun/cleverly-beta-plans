## What this changes

A difference of two bounded means took MOVER, which combines the intervals of the two means, whatever their correlation. When the two means share rows, as two policies on one sample do, those limits can be far too short on one side or much too long overall. In 400 fits of a known-propensity policy contrast labelled `supported`, the 95% interval covered .86. Over a search of 1,184 simulated laws its lowest coverage was .823.

- A difference whose means share a row, or whose means correlate above .3, now reads the skew-widened t of its own influence curve. MOVER stays for means that share no row and correlate at most .3, which is where its study supports it.
- When few or no events fall among the rows that tell two policies apart, the curve cannot see part of the variance. The contrast adds a bound for that part. `variance_source` names it `hidden_variance`, and `to_dict()` gives both parts.
- When no row of the sample tells the two policies apart, the contrast keeps MOVER's limits and reads `experimental`, with the reason.
- A policy averaged over folds is read at each row under the policy of its own fold, and every fold keeps the equal share that the estimate gives it.
- With `calibrate_propensity=True` the check reads the calibrated propensity, as the variance of the reported curve does.
- An arm difference of a direct Riesz fit is ordered by the size of its fitted weights, which can be negative. Such a contrast keeps MOVER unless its two means correlate above .3.
- A bootstrap cannot see the added part. Its range on such a contrast is a diagnostic, and the summary says why.
- For separable effects the trials are grouped by the hazard of each cause.
- In a summary table that shows support labels and has both a degrees-of-freedom entry and a normal reference, the interval prints as `[.027,.077]`, so that the table stays within 78 characters. The values and decimals stay the same.
- Point estimates do not change. Tests, simultaneous bands, covariances, bootstrap notes and sensitivity limits read the same rule as the interval.

Read `src/cleverly/inference/_hidden.py` first, then the choice of the interval in `src/cleverly/inference/influence.py` (`_mover_arms`, `_difference_arms` and `interval_reference`).

Row: X334

## Evidence

**What did not move.** Point estimates and influence curves. In a sample of 12 point-treatment fits outside the new rule, the estimate, the standard error and both limits of 72 results had the same bits before and after the first build of this change. The later repairs were compared with earlier commits of this branch on fixtures of the point and longitudinal routes, and every number outside the repaired case had the same bits. These are samples, not a proof for every route.

**What moved.** Standard errors, intervals, p-values and some labels of bounded differences between two policies, between a policy and an arm, or between strongly correlated arms.

**Tests of the rule.** `tests/unit/test_correlated_contrast_interval.py`, `test_separable_contrast_variance.py`, `test_fold_average_record.py`, `test_hidden_variance_refits.py`, `test_riesz_hidden_variance.py` and `test_longitudinal_record_memory.py` hold the rule against hand formulas and reference numbers worked out before the build. 42 deliberate mutations of the rule each make a test fail. One more on the average over splits, eight on the policies averaged over folds and seven on direct Riesz fits and the band do too. On point, longitudinal, calibrated and direct Riesz fits, the signed parts that the check reads add up to the residual part of the curve. The materialized bootstrap refits give the same spread as the fast path.

**Existing tests that changed.** Tests that named the scale `mover` for a contrast whose means share rows now expect `skew_t`: `test_learned_rule_fold_covariance.py` and its `_readers` module, `test_policy_variance.py`, `test_optimal_rule_regret.py` and `test_unseen_history_status.py`. The regret tests keep every check on MOVER with a pair that shares no row, and run the same checks on the new scale. `test_asymmetric_default.py` moves its two MOVER examples to correlations below .3. `test_ipsi_e2e.py` and `test_repeated_outcome_container.py` expect a diagnostic bootstrap where a contrast has an added part, and keep their old check where it has none. `test_fitted_policy.py` fits a 0/1 outcome without outcome bounds. No threshold or registered gate changed.

**Studies.** No registered study was rerun, and no verdict was recomputed as moved.

- New: `correlated-contrast-interval` is written with 15 cells of 4,000 replicates and its gates, and it has not run. Its page says so. Only 16 smoke draws were made, none lost.
- Possible moves: the refit list of the plan names 1,267 registered groups whose interval, standard error or length the rule could change. 131 entries need a decision per study, and for 218 groups with a low correlation the stored files do not show whether the means share a row. The refits have not run, and until they do no study is classified as moved. `tests/canonical/recorded-before.md` therefore has no new row.
- `asymmetric-wald-intervals`: recomputed from its committed columns for seven groups. No covered count changed.

**Known limits.** With fewer than about 25 rows that tell the policies apart, or when the treatment bound binds for many rows, the interval can still be too short. The user guide says so.

**Tutorials.** Seven notebooks were executed again: `conditional-effects`, `schedules-and-intensity`, `weekly-outcomes`, `separable-effects`, `treatment-rules`, `sequential-offers` and `sequential-pricing`. Limits, p-values and numbers computed from them moved, mostly in the last printed digit, with the sentences that quote them. No point estimate moved, and each interval still holds or misses its true value as before. In `sequential-pricing` some effective sizes and one largest weight also moved in the last digits. They move without this change too, on the machine that ran the notebooks.

## Docs

Updated: the seven tutorials above, `docs/technical-reference/inference.md`, `docs/user-guide/inference.md`, the method pages that said a policy contrast takes MOVER, and the new page `method-evidence/correlated-contrast-interval.md`.

Docs-waiver: docs/user-guide/longitudinal-estimators.md: The estimator choice, assumptions, and examples do not specify a contrast interval rule.
Docs-waiver: docs/user-guide/longitudinal-plans.md: The declarations and examples of treatment plans are unchanged.
Docs-waiver: docs/user-guide/longitudinal.md: The design and analysis workflow do not select the small sample interval.
Docs-waiver: docs/user-guide/results-assessment.md: The assessment operations still read the fitted result.
Docs-waiver: docs/user-guide/sensitivity.md: The public bounds calls and interpretation are unchanged. The technical validation page describes the endpoint arithmetic.
Docs-waiver: docs/user-guide/estimands.md: The point target definitions stay the same. The inference reference explains the new variance.
Docs-waiver: docs/user-guide/learned-rules.md: The rule training and averaging of point estimates are unchanged. The technical inference page covers the split supplement.
Docs-waiver: docs/user-guide/policies.md: The policy declaration interface is unchanged. The user inference guide describes the contrast choice.
Docs-waiver: docs/user-guide/survival-competing-events.md: Cause definitions and risk interpretation do not change. The inference reference covers policy differences.
Docs-waiver: docs/user-guide/survival-fitting.md: No survival fitting setting or default changed. The private hazard record carries existing score terms.
Docs-waiver: docs/user-guide/survival.md: The survival analysis workflow is unchanged. Interval interpretation is covered by the inference guide.

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [ ] `pytest -q -n auto --dist loadgroup`: not run as a whole on the final tree. It was run in a lean checkout on the modules that this change reaches: 6,389 tests in 39 modules pass. All seven tutorials were run again after main was merged, and their stored output matches, except for the source line number in one stored warning. The label `full-ci` runs the rest here
- [x] `python -m tests.docs_impact` passes: every affected page is updated, or waived above with a reason
- [ ] `nox -s docs`: not run, the `docs` job builds the site. The docstring checks of that build pass on `ParameterEstimate`
- [ ] `python -m build` and the install checks: not run, no packaging file changed
- [x] regenerated artifacts: none
- [x] `docs/roadmap.md`: one sentence about withheld means now names both intervals. This row has no entry there
