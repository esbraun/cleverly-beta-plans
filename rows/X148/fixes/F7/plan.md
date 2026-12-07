# X148-F7 fix plan: one covariance rule for repeated point fits and fold-evaluated estimates (rev 1)

Finding: `external-review/library-audit-2026-12-06/findings/X148-F7.md` (minor, api). The
minors plan's review 1 moved it here: part (a) needs per-draw state that a point fit does not
keep, and part (b) changes a declared rule that degrees of freedom and acceleration read.
One cleverly-tmle PR, after #1015 (it touches `estimators/base.py` and `_nuisance.py`, X150's
hot files: small separate hunks, X150 told before the push).

## (a) Repeated point fits: covariance, contrasts, ratios and MSM means

Now: `TMLEResult.covariance()`, `contrast()` and `ratio()` refuse a median-combined repeated
point fit (`base.py:932, 1052, 1149`), saying no established joint rule exists, and
`working_model_means` refuses at `msm.py:1752`. A repeated projection fit and every repeated
longitudinal fit apply the matrix rule of Chernozhukov et al. (2018, eq. 3.14,
`inference.results.median_covariance`), and a longitudinal `contrast()` runs in each draw and
takes the scalar median rule (eq. 3.13) of the derived value. The refusal's reason is false, and
the point family is the odd one out.

Change: apply the same rules on a point fit.

- **What a draw keeps.** `RepeatFit` gains `covariance: FloatArray | None` and `names: tuple[str, ...]`: draw r's
  `estimate_covariance` of every reported estimate, at the fit's independent unit, on the
  inference scale, computed when the draw's estimates are stamped. `RepeatFit.psi` already holds
  t_r. Storing the k x k matrix instead of the draw's curves is exact for every quantity here:
  eq. 3.14 reads only Sigma_r and t_r, and a smooth contrast's delta-method variance in draw r is
  grad f(t_r)' Sigma_r grad f(t_r). Cost: R k^2 floats (5 draws, 40 estimates: 64 KB), against
  R k n for the curves (at n = 100,000: 160 MB). `None` when the draw's estimates mix covariance
  rules, as `estimate_covariance` refuses then; the operations keep refusing such a fit, with
  that reason.
- **`covariance(names)`.** `median_covariance` over the draws' submatrices for the selection, after the
  precedent-status stamp the projection path applies. One name gives the reported variance bit
  for bit (the function's documented property, tested).
- **`contrast()` and `ratio()`.** Per draw: the value at t_r and its delta-method variance from Sigma_r, then
  the scalar median rule over draws, as `LongitudinalResult.contrast` does (read its code and
  share the helper rather than copy it). A transform sets the scale, as there.
- **MSM `working_model_means`.** Each level's mean is a linear map of the coefficients, so it is the
  same per-draw rule; replace the refusal.
- **Out of scope, named.** Simultaneous bands of a repeated non-projection point fit: a band's critical value
  needs each draw's curves, so that refusal stays and its text stays true.
- **Docs.** Covariance docstring, `docs/technical-reference/inference.md` (the repeated-fit table at
  lines 263-295), `cv-tmle.md:235`, and the MSM docstring and page.

## (b) Fold-evaluated estimates: the matrix the variance is the diagonal of

Now, measured on four learned-rule fixtures and their known-regime rows (X148 probe; not
specific to the learned rule): a fold-evaluated estimate's variance is the cross-validated second moment
(`cross_validated_variance`, `n^-2 sum phi^2` at equal folds), but it declares
`covariance_rule="centered"`, so `covariance()` returns the `ddof=1` sample covariance and the
diagonal is `n/(n-1)` times the reported variance. The docstring states the gap for
fold-evaluated fits; the learned-rule sentence claims there is none. `small_sample_df` and
`acceleration` read `centered=True` from the same declaration, so they describe a different
variance estimator from the one the interval uses.

Change: a fold-evaluated estimate declares `covariance_rule="fold_evaluated"`.

- **The matrix.** `cross_validated_covariance`, the matrix analogue of
  `cross_validated_variance`:
  `V^-2 sum_v n_v^-2 sum_{i in v} IC_{v,i} IC_{v,i}'`, and with clusters each fold's cluster-sum
  `ddof=1` covariance, as the scalar rule does. Its diagonal is the reported variance bit for bit.
  It needs the fold of each row, which the result holds.
- **What reads the rule.**
  - `small_sample_df` and `acceleration` read `centered=False` for it, as for `second_moment`.
  - `simultaneous_bands` refuses it as it refuses `second_moment`, unless the multiplier draws
    can use the fold-evaluated form. Check `multiplier.py:1225` first, and keep any band that a
    study registers today working.
  - Replicate and contrast paths that switch on the rule (`replicate.py:822`,
    `influence.py:2541, 3362`) get the same branch as `second_moment`.
- **Studies.** The interval itself does not change: the variance is unchanged. The reference df and the
  BCa acceleration of fold-evaluated estimates do change: on curves with fold means near zero
  the centered and uncentered forms differ by O(1/n). Measure the change on one cell of each
  study that registers a fold-evaluated interval:
  - `fold_evaluated_cvtmle`, `fold_evaluated_strata_properties`, `few_cluster_fold_variance`;
  - the learned-rule studies (`learned_rule_*`), and `few_cluster_floor*`.

  Any study whose interval moves beyond last-digit rounding is rerun under the usual design
  review and runner brief. The clustered path already uses `J - V` df, which this does not
  touch.

## Tests

- **(a)**
  - On a repeated point fit with two estimands, `covariance` equals `median_covariance` over the
    stored draw matrices; its 1 x 1 equals the reported variance.
  - `contrast` and `ratio` equal a hand computation from the draws.
  - A mixed-rule fit still refuses.
  - The MSM means of a repeated fit match the per-draw rule.
  - Each test has a mutation control: drop the displacement term and watch the test fail.
- **(b)**
  - For every fold-evaluated fixture, `covariance()` has the reported variance on its diagonal,
    with and without clusters.
  - df and acceleration read the uncentered form.
  - A nonzero-fold-mean witness: shift one fold's curve and watch the centered and uncentered
    forms separate, so that the rule switch is visible.
- Targeted runs only in the cloud; CI runs the rest.

## Review

Opus medium plan review before code, and an implementation review before the PR. Both look
specifically at:

- the claim that the k x k storage is exact for (a);
- the cluster form in (b);
- the study-impact measurement.
