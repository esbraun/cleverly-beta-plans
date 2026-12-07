# X148-F7 fix plan: one covariance rule for repeated point fits and fold-evaluated estimates (rev 3, after [review 1](review-1.md) and its re-review)

Finding: `external-review/library-audit-2026-12-06/findings/X148-F7.md`. The minors review moved
it here. One cleverly-tmle PR after #1015 (touches `estimators/base.py`, `_nuisance.py`,
`inference/influence.py`, `inference/results.py`; X150 told before the push).

## (a) Repeated point fits: covariance, contrasts, ratios and MSM means

Now `TMLEResult.covariance()`, `contrast()` and `ratio()` refuse a median-combined repeated point
fit (`base.py:932, 1052, 1149`) saying no established joint rule exists, and
`working_model_means` refuses (`msm.py:1752`). Repeated projection and longitudinal fits apply
Chernozhukov et al. (2018) eq. 3.14 (`median_covariance`) and, for derived values, eq. 3.13 per
draw (`median_derived`, `results.py:937`), which carries the central draw's derived curve, so the
skew-t interval's df and acceleration come from a real curve.

Change:
- `RepeatFit.projection` becomes `RepeatFit.estimates` (every reader found by grep and renamed in
  the same change: median bands, `se_without_displacement`, tests). The projection-only paths
  (heterogeneity test, effect curve, `se_without_displacement`, the projection covariance branch)
  keep gating on `effect_modification`, not on the draws being present; a test holds a repeated
  non-projection fit to `se_without_displacement == {}`.
- With that rename: every repeated point fit (`repeats` above
  1, median-combined) keeps each draw's full `ParameterEstimate` map with curves, as projection
  fits already do (`tmle.py:4344`) and `LongitudinalResult` does (`_draw_estimates`). The
  `RepeatFit.psi` docstring that calls this memory waste is rewritten (and its "mean" corrected
  to "median"). Cost: R k n floats per fit, e.g. 5 draws x 5 estimates x 100,000 rows = 20 MB,
  in memory and in the saved file; the features do not enter. Stated in the docstring and in
  `docs/user-guide/run-time-and-memory.md`.
- `covariance()`, `contrast()`, `ratio()` reuse the longitudinal path verbatim (`_as_reported`
  harmonizing, `median_covariance`, `median_derived`), not a copy. Withheld inference: follow
  `LongitudinalResult.covariance` (plug-in diagnostic matrix under the status) for consistency
  with the single-draw point fit; the projection path's `covariance()` refusal is aligned to the
  same choice, while `heterogeneity_test()` and the curve's SE and band keep refusing (they are
  inferential). `conditional-effects.md` 612-619 is updated, with a test of the new
  `covariance()` behavior.
- MSM `working_model_means`: `median_derived` of each level's linear predictor on the link scale,
  replacing the refusal.
- Bootstrap: a repeated point `contrast()` or `ratio()` attaches no bootstrap summary (the
  bootstrap replicate is a median of draws, so f of it is a different estimator), and the
  docstring says so.
- Out of scope: simultaneous bands of a repeated non-projection point fit stay refused; with
  curves stored `median_bands` could serve them, which is a feature, not this fix. The refusal
  text is reworded to say not supported rather than impossible.
- Learned-rule fits (mean over splits, `_median_draws` 1) are unaffected by (a).

## (b) Fold-evaluated estimates: the matrix the variance is the diagonal of

Now a fold-evaluated estimate stores the cross-validated second moment as its variance but
declares `covariance_rule="centered"`. Unclustered, `covariance()` is `n/(n-1)` times the
variance (0.25 % at n = 400). Clustered (40 clusters, V = 4, review probe p4) the diagonal is
off by -2 % to +19 %, and `contrast(ey[1] - ey[0]).variance` is 1.133 times `ate.variance`
for the same quantity: a wrong variance on a supported path.

Change: a new `covariance_rule="fold_evaluated"`.
- Rows (unclustered): `n^-2 sum_i phi_i phi_i'` on the stored curves, which already carry the
  `n/(V n_v)` fold weights (`tmle.py:9760`); exact for unequal folds and for the mean over
  splits, whose averaged curve has no single partition. That case is rows-only because
  `refuse_learned_rule_composition` refuses repeats above 1 with clusters.
- Clusters: `sum_v J_v cov_ddof1(cluster sums of phi in fold v) / n^2`, the matrix analogue of
  `cross_validated_variance` (review p4 reproduces the stored variance to 2e-16). It needs the
  validation partition: the estimate carries a shared partition record (`compare=False`, with
  its own `_cache_token` returning the array digests, so a cache key never reads a truncated
  array repr; one object shared by the fit's estimates, written once per pickle) when the rule is
  `fold_evaluated` and the fit is clustered, and `make_estimate`, `smooth_contrast`,
  `ratio_contrast` and `transform_estimate` read it; a derived estimate without one refuses
  with the reason. A median-reported estimate never needs it (its joint quantities go through
  the draws), and `median_estimates` builds estimates without it. `mean_over_splits` copies the
  first split's record, safe only because a clustered learned rule refuses repeats above 1:
  asserted in code, not assumed.
- Every site that declares or copies the rule: `_average_over_folds` (`tmle.py:9784`, the
  fold-evaluated stamp, where the clustered partition is attached), `tmle.py:8987` (stratum
  estimates re-made through `make_estimate` with the copied rule: implementation confirms
  whether fold-evaluated stratum estimates reach it, and if so their recomputed variance must
  still equal the stratum's cross-validated variance and a clustered stratum fit carries the
  partition), `tmle.py:9410`, `_strata.py:919` (stratum mixture), `mean_over_splits`, `two_phase.py:1364`,
  `iptw.py:2027`, `sensitivity/_tilt_targeting.py:675, 696`, `survival/result.py:1942`,
  `base.py:1763`; and every reader: the `CovarianceRule` Literal (`influence.py:176`),
  `make_estimate` (2998-3075), `small_sample_df` and `acceleration` (1404, 1413, uncentered as
  for `second_moment`), `results.covariance_rule` and its cluster guard (111-136),
  `estimate_covariance` (663), `multiplier.py:1219-1231` (bands allowed under the new rule: the
  curves are mean zero, so the learned-rule strata band keeps building, tested),
  `replicate.py:822` (unreachable, replicates refuse `cv_evaluation`; branch added). Already
  right: `msm.py:1787`, `effect_curves.py:430`.
- ATMLE `form="cv"` (`atmle_result.py:1092`, `atmle.py:1591`): its variance is fold-centred,
  `mean_v var_v(D_v) / n`, so the rows form does not fit it. The partition record carries a
  `form` of `"second_moment"` or `"fold_centered"`; ATMLE's cv estimates declare
  `fold_evaluated` with the `fold_centered` form, whose matrix is `mean_v cov_v(D_v) / n` (and
  its df and acceleration read centered within folds). Its 1 x 1 `covariance(["ate"])` then
  equals the stored variance, tested.
- Diagonal equality is tested at rel 1e-12, not bit for bit (different arithmetic order).

## Studies

The interval of an unclustered fold-evaluated estimate is skew-t and reads df and acceleration,
which switch to the uncentered form. The stored curves have means near 1e-12 sd, so the
expected change is rounding. A measurement script runs one cell of every study module that sets
`cv_evaluation` (canonical_cvtmle, cvtmle_properties, repeated_crossfit and its properties,
clustered_unequal_cvtmle and properties, clustered_few_cluster_tmle, fold_targeted_cvtmle,
support_cases, missingness_tilt_inference, few_cluster_floor_tmle, fold_evaluated_cvtmle,
fold_evaluated_strata and its properties, few_cluster_fold_variance, and every learned_rule_*
study) before and after, and reports max |change| in df, acceleration and interval endpoints.
Nothing below last-digit rounding is regenerated; anything above goes through a design review
and a runner brief. The clustered diagonal change reaches only `covariance()`, `contrast()` and
`ratio()` on clustered fold-evaluated fits; no cv study calls those (checked by grep and stated).
Part (a) changes no reported estimate or interval; it lifts refusals, and it grows a repeated
point fit's memory and `save()` size by the stored draws.

## Tests

- (a) On a repeated point fit with two estimands: `covariance` equals `median_covariance` over
  the stored draws, its 1 x 1 is the reported variance; `contrast` and `ratio` equal
  `median_derived` computed by hand; on a gaussian fit the repeated contrast's `effective_df`
  and `acceleration` equal the central draw's derived curve's; MSM means match the per-draw
  rule. Mutation controls: drop the displacement term; use f(median t) instead of the median of
  f(t_r). Save and load keep the draws.
- (b) For every fold-evaluated fixture, `covariance()` has the reported variance on its diagonal
  (rel 1e-12), unclustered and clustered; on the p4 clustered design
  `contrast(ey[1] - ey[0]).variance == ate.variance`. A shifted-fold-mean witness separates the
  centered and uncentered df. `tests/unit/test_cv_targeting.py::TestTheFoldEvaluatedCovarianceRule`
  is rewritten (it asserts today's gap); refusal tests in `test_repeated_crossfit.py` and any
  text matches in `test_riesz_longitudinal.py` are updated.
- Docs: `inference.md` 223-283 (including the covariance-rule table row and refusal-table rows
  for the new rule), `conditional-effects.md` 612-619, `cv-tmle.md` 235-241, the msm docstring's Raises, the base.py
  covariance, contrast and ratio docstrings, run-time-and-memory.

## Review

Re-review of rev 2 before code; implementation review before the PR.
