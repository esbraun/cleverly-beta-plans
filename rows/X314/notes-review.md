Merge after fixes for this stage only. 0 blockers, 2 major, 0 minor, 0 nit.

## Verified, no finding

Reviewed plan rev 2 and evidence-audit.md against library b8da26d12e79..ae56aed0b2f (runtime) and ae56aed0b2f..bf9f8f81ce6 (notes). Source review only. No tests or studies run. Final study, roadmap, docs impact and prose checks remain outside this stage.

- All eleven standing manifest hashes match their files. Each corresponding method page extends its linked Recorded before note. No new pending run, exemption, change of gate or reclassification of historical verdicts.
- The binary, multi-arm and stratified canonical studies, four foldwise studies and one-wrong study retain the estimates, intervals and numerical comparison populations. The common reader retains log-scale ratios and admits either displayed status (tests/studies/point_study_helpers.py:154-201). The small-sample Wald withholding rules are unchanged. Default simultaneous bands still include sparse members and retain scale refusal and constant-cell checks (tests/studies/evidence/simultaneous.py:346-371). None establishes conditional coverage or yield.
- D2 takes raw size and stale-row power readings (tests/studies/refuter_calibration_point.py:626-662). The original ATE status controls verdict eligibility (src/cleverly/validation/_interpretation.py:1918-1926). The replay test covers flagged original, refit and both. A future replay mixing original statuses would stop at the one-configuration check (refuter_calibration_point_properties.py:198-203), without silently selecting trials. Historical configuration and scope stand.
- No omitted standing registration identified. Both t-reference lists use ordinary strata and other non-DR sources (band_t_reference.py:160-194). The separate historical calibrated DR variance stays outside this change, as do declared mechanisms, missing-data, clustered, projection and survival routes.
- The H1 example gives 0.2(45/11)^2 + 0.5(26/11)^2 = 743/121 against 7, agreeing with the test. The three rounded main-only SD ratios agree with its numerical pins. The inverse-weight example gives c about 36.23 and T about 0.165. Historical unregistered simulation figures agree with the prior reference text. They were not independently regenerated and do not measure the new warning.

## Findings

1. **Major** — docs/technical-reference/inference.md:779-782 and 810-812. On a bivariate fit with the g guard, the documented subtraction uses an absent regression. Stored gr2 is NaN (dr-tmle/theorem.md:30-42). Reconstructing the check from that formula would report an unavailable coefficient on a valid fit. Qualify the displayed ratio as univariate in both places. Give the bivariate subtraction (gr - g)/(g gr), hence k = 1/gr with bounded final probabilities, as in src/cleverly/inference/influence.py:5201-5206 and tests/unit/test_drtmle_sparse_support.py:171-192. Keep k = 1/g without the g guard.
2. **Major** — src/cleverly/estimators/drtmle.py:578-592, 834-838. The public estimator docstring still omits the warning requested by plan section 7. A caller setting calibrate_propensity=False can still see an experimental interval above the old floor. Document the eligible guarded complete-data scope, unchanged interval and continued check under either switch setting. Qualify the nearby double-repair comment as a possible effect of replacing the main denominator, consistent with the two finite laws.

## Remediation

| Finding | Decision | Change |
| --- | --- | --- |
| 1 | Adopted | fbc3fbd539e distinguishes the two bounded reductions and the guard in the inference reference. |
| 2 | Adopted | fbc3fbd539e adds the eligibility boundary, unchanged interval and calibration switch behavior to DRTMLE. |
