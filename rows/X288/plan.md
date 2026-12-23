# X288 Bind simultaneous support to the scored target set
Rev 1, 2026-12-23

## 0. Sources read

All code and study locators below refer to cleverly-tmle at `6a08da3dad9`. Paths under
`src/cleverly/` omit that prefix.

- [Scope](scope.md) and [EFA-105](../../external-review/external-follow-up-audit-findings.md#efa-105-the-seven-target-cross-fitted-band-grants-support-to-larger-joint-families)
  give the paired fixture, fold and marginal controls, endpoint changes and draw control.
  [DG reproduction](../../external-review/external-follow-up-audit/DG-reproduction.md) records the repeat.
- `tests/studies/default_bands.py:57–59,97,307–319,345–365` fixes the binary default fit,
  ten pooled folds, seven estimates and band settings. `tests/studies/default_band_properties.py:187–198`
  dispatches the two different fits. `tests/canonical/default_bands/properties.csv`, rows
  `default_fit__simultaneous_band` and `default_fit__pointwise_joint_control`, and
  `docs/technical-reference/method-evidence/default-simultaneous-bands.md:98–99,203–204`
  record 2,400 replicates at n = 1,000, with joint coverage 0.9517 and 0.8662 respectively.
- `tests/studies/canonical_tmle.py:43–49,246–253` gives ten targets with cross-fitting off for
  `ordinary_binary`. `tests/studies/canonical_cvtmle.py:133–137,177,207–213` switches simultaneous
  inference off in the cross-fitted comparator. Neither validates a ten-member stacked maximum.
- `docs/user-guide/inference.md:358–365` and `docs/technical-reference/inference.md:1872–1880`
  require matching joint evidence. `docs/architecture-invariants.md:53–59` excludes learner
  settings from the support rule. No new statistical method or external theorem is invoked.

## 1. Scope

Correct only the joint evidence claim on T02.binary. Keep computing every currently defined
band over its actual members. An unmatched family gets `experimental` with a reason such as
“Row T02.binary measured simultaneous coverage for ate, att, atc, ey1, ey0, rr and or together.
This band adds ey_obs.” Name missing and extra members deterministically. Explain an unmatched
level independently. No new refusal, change to marginal support, extension to other study cells,
new evidence credit or change to the numerical method.

## 2. Theory

The estimands retain their existing identification assumptions, influence curves and remainders.
For family F the multiplier critical value is the empirical 1 − α quantile of the maximum
absolute standardized curve perturbation over F. Permuting coordinates leaves each maximum
unchanged. Adding, removing or replacing coordinates can change the quantile even with identical
shared curves. A subset with its own recalculated critical value does not inherit a measured
superset's joint calibration. Separate pointwise checks cannot establish that calibration.
No reduced regression on an estimated index, new interval or linear-remainder issue arises here.
H1, H2 and known-mechanism exceptions are inapplicable.

## 3. Code and current defect

- `_support_rows.py:645–663,10675–10682` enables the band on the stacked binary row from
  `default_bands:simultaneous_coverage/default_fit__simultaneous_band`. At
  `estimators/tmle.py:5577–5586,5608–5637` the numerical band sees the filtered estimates and
  α, but the support call sees member records, options, draws and shape without names or α.
  `_support.py:6465–6468,6494–6530` can therefore combine supported members and kind into
  supported joint output regardless of membership. This confirms the bug statically.
- Add an optional immutable requirement on `SupportRow` (`_support.py:3563–3593`), populated
  beside the T02.binary band grant. Bind that cell's default option to the unordered set
  {ate, att, atc, ey1, ey0, rr, or} at α = 0.05. Keep the stacked split match on the row,
  the existing Mammen/logit/normal checks and ≥10,000 draw rule. Preserve the row's split
  convention (pooled cross-fitting, independent of fold count). Document the ten folds actually
  studied. Do not infer eligibility from the requested list, family code, size or marginal labels.
- Pass actual returned band keys and `bands.alpha` (`inference/multiplier.py:477–488`) to
  `band_support` (`_support.py:6394–6448`) as optional keyword inputs. Use canonical built-in
  estimate identities on this row. Verify that keys correspond one-to-one to filtered members.
  Missing data, duplicates, a different set or a different level fail closed on this requirement.
  Append mismatches through the existing experimental option path, preserving draw, option,
  member and shortfall reasons. No positive override. The existing `measured_bands` mechanism
  restores pre-target records on a match and imposes no negative gate. Keep it separate, along
  with bootstrap, projection and longitudinal semantics.
- `estimators/_point_summary.py:490–511` currently prints a coverage promise even for an
  experimental band. Select nominal wording for experimental point bands in both summary
  views, e.g. “These experimental bands target 95% joint coverage across 10 rows.” Include
  the family or level qualification, retaining exclusions. Use `_summary/vocabulary.py:829–832,856–859`
  without changing shared supported prose. Check `estimators/base.py:1861–1864` and
  `inference/multiplier.py:496–521,553–625` keep exporting the same joint record.

## 4. Tests

Use targeted unit tests with the EFA-105 binary draw (seed 78037, n = 1,000), study logistic
learners and fit seed 0. This is a deterministic classification witness, with no new law,
curve sign, mask or counterfactual block. Pin the row requirement to the registered selector,
study ESTIMANDS, settings and two source routes in the band mapping tests.

1. Check supported defaults, explicit seven and reversed order. Compare members and endpoints
   by name. Require positive finite critical values and ordered finite bounds. Test ey_obs,
   par and paf individually and together at 10,000, a proper subset, a same-size substitution
   and a reordered expansion. All changed sets are experimental. Check the filtered set drives
   the decision with a controlled omitted member. Direct tests reject omitted or malformed
   metadata and an experimental member on an otherwise matching band.
2. For each audit expansion compare folds row by row and original points, SEs and marginal
   limits within 1e−10. Require supported marginal records and a shared endpoint change above
   1e−8. A shifted fold vector and deleted member must fail the comparison. Preserve PAF's
   own identity transform under global logit. Compare to the distinct in-sample ten-member
   source and assert it cannot confer T02.binary support.
3. Isolate 9,999 draws on the unchanged seven with its own reason, verify above-floor acceptance,
   and vary α, reference, multiplier and scale separately. Combined failures keep both reasons.
   Check the band record, both to_frame exports (joint label, reason, evidence, limits versus
   marginal fields), and both summaries. Reject an unconditional coverage promise for an
   experimental band. Keep unrelated row and existing mapping, support and summary tests green.
   Review any shared expectation edits and list them in the PR. No relaxed floors or exemptions.

## 5. Studies

Unaffected — default-simultaneous-bands (including both binary sources), canonical-cvtmle,
canonical-tmle and other registered callers. The support decision follows fitting and band
construction. No study input, scored estimate, endpoint, control or verdict moves. Under
`guide/studies.md` “When a study reruns” and `docs/development/method-benchmarking.md:673–680`,
neither fix nor invalidation applies to a study. No new claim, study, rerun, comparator,
simulation sizing or runner. Budget 0 study CPU-hours.

## 6. Plots and assessment

No new estimator, option, engine, result class, method, estimand, target family, support-key
value, KINDS entry or matrix exemption. Plot and assessment capabilities are unchanged. Any
consumer displaying the band label must inherit the corrected record. Inputs to refutation,
validation and sensitivity computations stay identical.

## 7. Docs

Update `docs/user-guide/inference.md:358–365` and `docs/technical-reference/inference.md:1872–1880`
with the exact seven, split, nominal level, draw floor, order independence and an expanded
example with separate marginal labels. Link the existing evidence page and distinguish
ordinary_binary. Run the docs impact review including summary examples. No X288 entry exists
in `docs/roadmap.md` at this base.

## 8. Order and dependencies

No other row needed. Review the plan, add failing witnesses, implement the registry and call
together, correct summaries and docs, run targeted tests, review implementation and remediate
until clean. Complete docs review and record study classifications before the merge PR.

## 9. Open questions

None.
