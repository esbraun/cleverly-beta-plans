# Review of the merge resolution in 5979df3d (X331 regret allowance + X332 fold covariance)

Tree read: 7245d8dd. Probes: /tmp/x331merge/probe*.py (n = 400 fits, one of n = 2,400), single-threaded BLAS.
No suite was run and nothing in the checkout was edited.

**Verdict.** The code is correct. One false sentence in the docs should be fixed before the merge.
Counts: 1 blocker (docs only, false claim about the current label), 0 major, 1 minor, 3 nits.

## Findings

### Blocker 1. A page says the optimal value's limit is licensed now
`docs/technical-reference/method-evidence/ovb-limit-default-level.md:43-47` says "of the learned-rule rows
only that of S7, the value of the optimal rule, licenses a limit now". X332 wrote it when the optimal value
still had a support row. X331 withdrew that row, so it is false in the merged tree.
- The same page contradicts it at line 509: "so its row licenses no limit".
- `learned-rule-ovb-limits.md:33-37` had the same paragraph and was corrected; `validation-methods.md` says
  none of the eight rows licenses a limit.
- Probe: S7's setting (known g, 10 folds, 2,400 rows, cf .03, level .95) returns `licensed=False`, "the estimate
  that these limits adjust is experimental".
- The paragraph comes unchanged from the X332 side; the resolution of this file added the X331 text above and left it.
- Fix: reuse the corrected paragraph of `learned-rule-ovb-limits.md:33-37`.
- It is a blocker by the letter of the scale (a wrong claim). No code or number depends on it.

### Minor 1. The summary gives two notes for one fact
A contrast of the optimal value whose rule copies the comparator on every row prints both X331's note
(`regret_copied`, `src/cleverly/_summary/_estimates.py`, text in `_summary/vocabulary.py:853`) and X332's
(`copied_comparator`, `src/cleverly/estimators/_point_summary.py`, `_copied_comparator_notes`). Each row added
its own note, and only the merged tree prints both. They agree, so nothing is wrong, only repeated. Fix: skip
`copied_comparator` for a name that has `regret_copied`, which says more.

### Nits
1. `docs/technical-reference/validation-methods.md:2155` breaks the line after "a plain cross-fitted", so the
   paragraph is wrapped unevenly.
2. `docs/technical-reference/point-treatment-tmle.md`, "The label." paragraph of the optimal value: the resolution
   dropped X331's reason that $\hat R$ is itself an estimate. The reason still holds; the replacement names only
   learners whose folds agree.
3. `src/cleverly/_support_families/_exempt.py`, `learned-rule-optimal-value`: the text does not say that the run
   predates both terms, while `learned-rule-cvtmle` says so for its own. The study's page does say it.

## Checks

**1. Both fields, once each: no finding.**
- Read: `make_estimate`, `TargetContext.finish`, `_ey_optimal_rule` and `_learned_column_contrasts`,
  `_average_over_folds`, `_equal_fold_weights`, the stratum embedding and mixture (`_strata.py`), `mean_over_splits`,
  `smooth_contrast`, `ratio_contrast`, `transform_estimate`, the cluster restamp, `median_estimates` (refuses an
  allowance), the bands and the bound.
- The `ParameterEstimate(...)` calls outside `make_estimate` that can hold a learned rule pass both fields.
- `_LearnedRuleRegimes` is built by position; the order (margin, fold_rules, spread, pair_rules) matches the class.
- Probe: plain, contrasts in both directions, natural course, strata, stacked, stacked strata, 3 splits, fold
  targeting, clusters, clusters with weights, weights, blip and EP. In each the optimal fit has the point and
  variance of the learned-rule fit, the variance is curve + added, and the ends are the learned-rule ends plus
  the allowance once. An intermediate at each level and strata over 2 splits carry both fields.
- Fixed rules and the natural course carry neither. Pickle, `dumps`/`loads` and a retarget keep the interval.
- MOVER components a fit builds carry the fold term and no allowance; the interval adds the allowance at its end.
- Spread: it is built only in the outer-fold fit (`_nuisance.py`, `fold_effect_spread`) and the outer loop of
  `rule_learner_treat`. `fit_pair_rules` and `rule_learner_pairs` return arm codes only. Probe: the spread is
  equal bit for bit with `fold_covariance` on and off, in all 13 settings.

**2. Interval, test, band and limits: no finding.**
- `_interval_limits` = `_with_allowance(_rule_limits)`, and `_rule_limits` reads the total variance. This holds on
  the range-logit, identity, MOVER, ratio and transform routes.
- p-values agree with the interval at nulls 1e-6 either side of both ends, in every setting above.
- Bands use Sidak's critical value and then move each end by its own allowance once.
- Omitted-variable limits at strengths 0, .03 and .1: removing the allowance moves only its own end, by exactly
  the amount; removing the fold term narrows both ends at every strength. At strength 0 and level .975 they equal
  the interval, clusters included.

**3. Labels and reasons: no finding.**
- No row with family P11 or P12 is left in the registry. Against each parent, the merged registry lost only the
  withdrawn P11 rows (X332) and P12 rows (X331: T46, T51.optimal, five T57 rows). The exemptions of both sides
  are there, with `learned-rule-ep` and `learned-rule-ep-declared` added because both of their rows are gone.
- Every probed estimate reads experimental. The optimal value and its contrasts read OPTIMAL_RULE_REASON, a fixed
  rule and the natural course read FIXED_BESIDE_LEARNED_REASON, and NO_FOLD_COVARIANCE_REASON is added for
  `fold_covariance=False` and 2 folds, not to a fixed rule and not in sample.
- `reason_kind` maps each reason to its own summary text. All four note codes of the two rows are present.

**4. Docs in the conflict: no finding beyond the ones above.**
- A line-by-line comparison with both parents shows that the lines missing from the merged text are the ones
  that the other row made false, or are reworded; the exception is nit 2.
- `inference.md`, `evidence.md`, `roadmap.md`, `index.md` and `learned-rules.md` agree with the code and with each
  other. The page of limitations for `learned-rule-ep-declared` keeps all four rows.
- The in-sample text ("a fit past the size ... says so beside that label") matches the printed reason.

## Not checked
Whole suites, the docs build, the `treatment-rules` notebook's outputs beyond a search for "supported", and the
study code. Three arms were fitted once: no allowance, fold term kept, experimental.
