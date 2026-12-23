needs another review

Blockers 1, majors 3, minors 0, nits 0.

Static review of library bdeda566241...870164a6ad3 against X271 revision 3. No tests, studies or docs-impact command run locally per brief. GCP checks pending separately.

## Verified, no finding

- The default TMLEResult callback path, transformed estimates, numeric derivatives and median callbacks retain their calculations. The gap record strips the result citation and keeps input conditions. The bootstrap gate follows the finite-draw and settings checks. Neither arithmetic nor resampling changed. The full-refit study calls at tests/studies/canonical_full_refit_bootstrap.py:346 and full_refit_bootstrap_properties.py:310–316 concern longitudinal or survival results.
- The three counterexamples exercise object, summary, dictionary, frame and interval geometry with plot notes. The arithmetic tests separate log slopes, covariance terms, exact residual shares, variance versus targeting probabilities and the historical first-order correction. The centered rule for the stacked arm group agrees with estimators/tmle.py:10803–10805.
- Shared edits are necessary and do not game validation. test_support_review_fixes.py:190–204 retains the supported RR and adds the fitted ATE beside the experimental callback. test_support_label.py:773–783 pins narrower evidence, limits and the binary condition while leaving the experimental control. test_outcome_tail_grid.py:209–222 retains warning counts and retargeting against the supported parent and tests the separate callback disclosure. Disclose all three in the PR. No exemptions, thresholds, plot kinds, nuisance selection or study gates changed.
- Guide examples explain the fitted ATE, built-in ratio, opaque callback and separate bootstrap. The technical reference distinguishes covariance before and after leverage. The direct RZ01 exclusion of OR and the T12 diagnostic-role exclusions agree with the plan.

## Findings

1. **Blocker** — src/cleverly/inference/results.py:900–903. With the ordinary T01.binary fixture, call smooth_contrast(ordinary.estimates, lambda p: 1 / (p[0] - p[1]), ("ey1", "ey0"), n=ordinary.n, support_kind="wald"). Both parent records are identical and the row grants Wald, so combine_support returns the supported parent. The conditional skips the point gate. "point" works too. This directly violates section 3.2. Run the point-origin check for every support_kind. The gate already leaves non-point records alone, including longitudinal restricted means. Test the valid alternate kinds and the default. The sibling ratio helper already applies the check unconditionally.

2. **Major** — src/cleverly/estimators/base.py:1409–1441. The means-only branch assumes procedure equality on every iid route. In test_fitted_targets_and_alpha_are_required, change just the stored ey[1] reference_df to 9 in the means-only fit. minimum_reference_df carries that into the post-fit interval, but there is no registered result and no iid check. This still gets the canonical 95% claim, while the same discrepancy with a stored ratio is rejected. Removing both stored arm corrections also escapes comparison. The same shortcut applies inside each repeat. Establish the expected procedure from the fitted route when the native result is absent, including expected reference, correction availability and repeat configuration. Preserve the valid means-only control. Mutate those fields on means-only fits and compare against the corresponding fit with registered ratios.

3. **Major** — src/cleverly/_support_rows.py:507–516 and tests/unit/test_point_contrast_support.py:441–508. The inventory checks a row against its own key and study slug. It does not check the cited coverage fields or pass actual fitted identities through the matcher for most retained rows. A concrete missed regression is the analytic Riesz twin. _support.py:5424–5429,5443–5456 deliberately gives an analytic fit the shipped TMLE row but keeps its riesz_tmle key. Even an identical registered T02.binary RR or OR fails the engine/key check. Reuse the established analytic twin normalization for that fit only, preserving the direct representer restriction and interval comparison. Add an analytic twin control and bind retained entries to independently specified scored fields and fitted procedure cases. In particular changing a citation to a different extant cell of the same row should fail the inventory test.

4. **Major** — tests/unit/test_point_contrast_arithmetic.py:270–315. The T12 witness permits reference=None and falls back to the leverage cap. At 100 clusters of 10 and 14 the mass count is about 97.3. A normal raw reference plus finite cap can pass every assertion including the comparison to 98. Dropping the curve-dependent cluster reference would then be invisible. Keep this cap-only case and add a finite raw cluster reference witness or focused procedure mutation. Require the raw reference explicitly, show that replacing it changes the limits, and test the means-only refusal when the minimum input reference differs from the registered curve reference. Preserve the existing floor. If a finite raw reference cannot coincide with supported inputs and matched post-fit limits, separate the numeric reference test from the supported control and document that constraint.

## Remediation at f0ae5a4befc

All findings adopted. GCP verification pending.

| Finding | Change |
| --- | --- |
| 1 | 0f15450ce7c checks the point origin across helper kinds. test_point_callback_kinds.py exercises the bypass. |
| 2 | 18cd55f8add reconstructs the missing registered comparison from saved draws. ee91a513e52 and d2d1921c8bf challenge reference, correction and median mismatches. |
| 3 | eec6358a339 normalizes the analytic twin, 69a79e4fb7f checks both routes, 8af33ab1e2b pins the scored artifacts, and 33e45bf4d53 compares fitted procedures. |
| 4 | a405ed8efaf separates the binding cluster reference from the cap-only case. |
