merge after fixes

Blockers 0, majors 0, minors 0, nits 0.

Static repeat review against X271 revision 3. Compared library f0ae5a4befc..c800d7f1264 and 9459d1b8433..92ddf74ca52, checking the intervening main merge for interactions only. Review 2's disclosure fix is present in pr-body.md under Shared tests. No local tests, mutations, studies or docs-impact run. GCP verification is separate.

## Verified, no finding

- In src/cleverly/estimators/base.py:165–174 the earlier presence check still rejects one-sided centring. The narrowed comparison checks both arrays when present. Lines 1470–1477 still reject missing reports and missing arms. Lines 1496–1525 apply leverage once before mapping the reconstructed report, matching estimators/two_phase.py:2018–2071,2097–2102. A design I means-only fit starts from the saved design-weighted draws and now gets the fitted within-stratum correction. Matched sets retain their cluster curves. Only the eligibility comparison sees this reconstruction. No fitted or scored quantity changes.
- tests/unit/test_point_ratio_routes.py:19–94,140–162 compares means-only and full fits. The matched design at 2,000 sets pins the sparse treated arm and supported control, then 8,000 sets restore the positive RR check with the same law and seed. Both reject OR. Direct Riesz lacks a count even with more observations (docs/technical-reference/inference.md:546–548). The test checks absent leverage, the distinct reason, inherited restriction and arithmetic equality. The analytic twin stays positive. test_point_contrast_support.py:492,541–590 separately checks RR evidence and rejects OR for RZ01, so the input guard cannot hide an inventory error.
- _support_rows.py:4861–4896 limits both T54 rows to P1. test_point_contrast_support.py:502–538 now requires that family, absence of derived permission and rejection of both ratios. No exclusion disappeared.
- test_point_contrast_arithmetic.py:23–65,251–257,277–398 preserves the stacked sample and cluster sizes, improves overlap for the supported cluster control and increases iid sample sizes. The finite-reference witness still distinguishes the fitted df, arm minimum, cap and J minus two, now also checking the means-only refusal. test_point_contrast_support.py:199–232 compares the mimic against subtraction using the same corrected components and distinguishes the fitted ATE correction. The quotient still matches registered limits while failing eligibility.
- _summary/_estimates.py:245–250 removes the complete provenance sentence emitted by _support.py:448–449 before generic ID removal. test_point_callback_kinds.py:12–35 keeps the original row in raw reasons and checks cleaned prose for all three permissions. test_point_contrast_support.py:131–158 checks the short pointer, named full explanation, single condition, exports and forest geometry. The paragraph break at docs/technical-reference/inference.md:1595 changes no claim.
- No production threshold, study, nuisance selection, tier, plot exemption or shared allow-list changes in these ranges. The larger fixtures retain positive assertions and the negative controls distinguish unavailable counts from measured shortfalls.

## Findings

None. No further remediation requested.
