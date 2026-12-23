# X287 Check the target of percentile bootstrap support
Rev 1, 2026-12-22

## 0. Sources read

The audit contract is in rows/X287/scope.md (EFA-104). The following anchors refer to
cleverly-tmle at 29ac96dbf48. The defect survives the separate draw-count repair.

- src/cleverly/_support_rows.py:379-387 binds T01.binary to boot_ate_point_tmle and limits
  the bootstrap kind to P1. P1 includes both arm means and the difference.
- tests/studies/full_refit_bootstrap_properties.py:187,232-253,290,326-334 selects ATE
  truth, requests only ate and scores result["ate"].bootstrap against that truth. The
  point cell disables the shrunken control (tests/studies/canonical_full_refit_bootstrap.py:91).
  Neither arm is scored.
- src/cleverly/_support_rows.py:2029-2037 also lists bootstrap on T31 across P1-P3.
  tests/studies/known_mechanism_properties.py:179-198,355 requests and scores only ate
  for its percentile cell. This is the same attribution gap on a second point row.
- docs/roadmap.md:225-233,364-377, docs/architecture-invariants.md:10-15 and
  docs/development/{contributing.md:151-157,testing-strategy.md:116-121,
  method-benchmarking.md:626-633} govern evidence, checks and docs. X287 has no entry
  in that roadmap. Apply guide/rules.md, guide/science.md (Natural extensions and
  The linear-remainder check) and guide/studies.md (Sizing). No new literature claim.

## 1. Scope

Restrict direct supported percentile summaries on those two point rows to the measured
ATE. Preserve the T01.binary whole-request family restriction. Continue returning every
currently available estimate and numerical interval. For an otherwise eligible unmeasured
target use experimental with the reason "The percentile study measured the ATE only.
It did not assess the percentile interval for {name}." No fit refusal. No changes to
analytic evidence, BCa, resampling, inference status, confidence levels or draw thresholds.

## 2. Theory

For binary treatment write Q_a(W) = E[Y | A=a,W] and g_a(W) = P(A=a | W).
Under consistency, conditional exchangeability and positivity the intervention mean is
m_a = E[Q_a(W)]. Its influence curve is I(A=a)(Y-Q_a)/g_a + Q_a-m_a.
ATE and its curve are the arm-1 minus arm-0 differences. The ordinary arm remainder
is E[(g_hat_a-g_a)(Q_hat_a-Q_a)/g_hat_a], zero with correct known g.
No linear-remainder extension or new interval is involved. Adding the same random
error to both arm estimates leaves every paired difference unchanged while altering
both marginal error laws. Thus even perfect difference coverage cannot certify either
level. The same restriction applies to functions of levels absent separate evidence.

## 3. Code

1. Follow src/cleverly/estimators/tmle.py:5116-5146 into
   src/cleverly/inference/results.py:2126-2257. The fit supplies one classification.
   summary has the resolved output name, but support_for at 2228-2234 sees only the
   classification and inference metadata. Leave that general lookup and its family
   decision intact.
2. In results.py alongside _PERCENTILE_SETTINGS:1742-1750 declare the two ATE-only
   rows with their cell names in comments. In the direct summary path immediately
   before _finalize_bootstrap, restrict only percentile, provisionally supported,
   listed-row outputs whose canonical name differs from ate. Use positive equality
   for eligibility so a new output cannot inherit the license. Replace the support
   label and reason as above, clear evidence, keep row and limits, and append the
   existing outcome conditions and applicable rate sentence as at 1791-1793.
   Do not override prior experimental reasons or attach a measured setting to a
   target with no cell. Update the classification docstring at 2151-2161.
3. Pass the resulting record through the existing finalizer (1763-1822). Its
   experimental path preserves incomplete-draw diagnostics, and eligible ATE still
   requires exactly 200 requested and usable, no failures and alpha .05 with the
   current tolerance. Keep raw intervals unclassified. Leave derived composition
   (1918-1941) to consume corrected parents. A user-supplied contrast name cannot
   establish target identity. No changes to projection or longitudinal gates.
4. Verify support propagation in src/cleverly/inference/_summaries.py:161-168,603-615
   and influence.py:3079-3082. The short representation must not imply a study setting
   for an unmeasured level. Use one source of truth for summary and export.

## 4. Tests

- Extend tests/unit/test_bootstrap_intervals.py:85-110 with deterministic public
  binary TMLE fits requesting ey0, ey1, ate and rr separately, then both arms with
  ate in two orders. Include ey with ate to guard against a two-name denylist. Require 200 requested, 200 finite, zero failed, 95% and a
  supported analytic baseline. Only ate retains percentile evidence in P1.
  For rr and mixed ate+rr preserve the existing whole-fit P1 exclusion for every
  output (test_bootstrap_percentile_support.py:113-117). Repeat the target check
  with known treatment probabilities on T31 including a non-P1 negative and a
  measured ate positive. Pin the two scorer-to-target correspondences against
  the registered cells. Removing either restriction or gating the whole P1 fit
  must fail. Include a derived contrast of experimental levels to catch laundering.
- Compare each estimate, analytic support, standard error and Wald limits to the
  same fit without bootstrap. Compare draws, bootstrap SE and limits to the raw
  interval and independent empirical quantiles. Check label, row, evidence, limits,
  conditions, reason naming the target, summary text, repr and to_dict/table fields.
  For failed or nonfinite draws retain counts and selection warnings alongside
  the target reason. Exercise wrong count and level on ate and arms.
- tests/unit/test_bootstrap_percentile_support.py:24-35,53-100 currently reuses
  a longitudinal canonical_boot estimate under every classification. Use a genuine
  ate estimate and matching draw key for the two point rows in that settings matrix.
  Preserve every existing count, alpha, missing-setting, ratio and longitudinal
  assertion. Document this fixture correction in the PR and verify it in review.
  Run targeted tests for those files plus test_bootstrap_resolved_estimands.py,
  test_support_review_fixes.py, test_derived_scale_and_bootstrap.py and relevant
  longitudinal, BCa and full-refit cell-design regressions. CI owns the full suite.

## 5. Studies

Zero study CPU hours. This removes unsupported metadata using the existing scoring
definitions. No new estimator, numerical change, calibration claim, control, comparator,
simulation or artifact refresh. A future extension to levels requires separate measured
coverage for each target and design review before running it.

## 6. Plots and assessment

No new class, method, engine, family, estimand, option or support key. Plot, refutation,
validation and sensitivity capabilities stay unchanged because estimates, curves and
draws are unchanged. Consumers displaying interval support inherit the corrected record.
No matrix entries, exemptions or capability sweep edits.

## 7. Docs

Clarify the request restriction and per-output rule in docs/technical-reference/inference.md:
1745-1758 with a joint example. Align method-evidence/full-refit-bootstrap-and-derived-contrasts.md:
123-130 and method-evidence/known-treatment-mechanism.md under the same directory with
the ATE-only percentile claim. Preserve the analytic scope and historical study results.
Run docs impact and prose checks. No roadmap deletion.

## 8. Order and dependencies

Review this plan, then add failing witnesses, implement the restriction, update docs,
run targeted checks and review the diff independently before the merge PR. Build on the
existing EFA-024 finalizer. No runner dependency.

## 9. Open questions

None. Keep the established T01.binary mixed-family exclusion and narrow only otherwise
eligible direct summaries. T31 needs the same check because its separate scorer also
measures just the difference.
