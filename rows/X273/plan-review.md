amend then implement

X273 rev 1 at plans `2291db9520aed1c45950f87a50b9471ec6e66339`, library `bdeda5662418857d758475b5b8d540aefb53ce54`. Static review on audit/x273. No runs.

0 blockers, 2 majors, 1 minor, 0 nits.

| Claim checked | Verdict |
| --- | --- |
| Scope, EFA-090, D-derivative-review.md lines 18–55 and 110–186 | Confirmed. Independent and replay witnesses have opposite sparse arms. Keep both, plus the reference-only sparse control. |
| Study declaration, five cells and score (§0 study locators) | Confirmed. Also see ctmle_derivative_properties.py:213–220 for cluster_robust. Only the selected estimate enters the score. The other arm difference, levels and direct ratios have no positive evidence. |
| Historical procedure | Confirmed from tests/canonical/ctmle_derivative/manifest.json generated_with.subject.cleverly_commit, daf64b25564789555bce9b1fef1b4aead84dd2be. At that revision ctmle_derivative_properties.py:181,394 selects the same target, influence.py:1728,1911–1956 uses .05 and conditional MOVER with cluster exclusion, and tmle.py:4659 applies leverage. Keep recorded-before.md:112 and the historical qualification. |
| Identification, arm curve, signed product remainder and cluster aggregation | No finding. Under the conditions at collaborative-tmle.md:492–510 the true-law mean of the estimated residual term plus the plug-in error gives the stated product. No estimated-index swap. No new claim of inference with one inconsistent nuisance. |
| Row construction, kind gates, positive evidence and limits | _support_rows.py:188–223,2571–2620 and _support.py:2093–2102,3292–3323,3548–3572,3791–3948,5789–5806 confirm the overreach. Removing implicit derived locally is appropriate. See finding 1. |
| Native order and reference, including relabeling | No finding. data/causal_data.py:1538–1566, tmle.py:7808–7857,9059, targets/base.py:128–182,753 and targets/builtin.py:691–710 support forward construction from resolved codes. Enforce §3's unique native identity independently of the display name, including binary collapse and post-fit renames. |
| Procedure, sparse status and propagation | influence.py:2208–2268,3459–3476, _arm_leverage.py:331–344,780–799,888–949 and _inference_status.py:1735–1755 confirm the scale rule and independent F44. See finding 2. _support.py:336–419,5095–5111,5454–5525 justify checking combined records, stored records and bands. Keep X271 separate. |
| Shared tests, study decision, plots and assessment | test_support_rows.py:1055–1088 requires replacement of unconditional positives. test_support_label.py:951–984 pins the alpha control. Retain these checks. No mathematical change, new sweep, plot entry, study or rerun under method-benchmarking.md:673–682. Check propagated labels as planned. |
| Docs and open questions | Reviewed roadmap and architecture sections cited, collaborative-tmle.md:534–545, reading-output.md:228–262 and references from searching docs and tests for C10, X273 and ctmle-derivative. Page scope appropriate. See finding 3. No open questions. |
| Nuisance standard | No new learner, learner inspection, certification or learner advice. The declared logistic outcome and missingness regressions, treatment lasso path, unused treatment placeholder, DummyRegressor and omitted-confounder control belong to existing study designs. No label should read them. Preserve user choice, validation responsibility and validation links on learner pages. |

## Findings

1. **Major — binary mixed requests.** Sections 1 and 3 preserve mixed ATE through the three-arm envelope only. In _support.py:662,2028–2035,2093–2102 a binary request containing ate and rr or or needs both P1 and P2. All four binary rows have P1 alone. Matching fails before the planned target gate, so adding an unmeasured ratio can remove the eligible binary ATE. Specify C10-only matching for mixed native requests preserving all non-target conditions and the original family information. Keep standalone binary ratios unmatched. Require a same-data ATE-alone versus mixed assertion on every applicable binary path, with unchanged ATE evidence and experimental ratios. Exercise both APIs where composition is available.

2. **Major — distinguish final support from early stamping.** Section 3 requires final procedure identity but the two named stamp points cannot establish it. tmle.py:4949–4962,9565–9583 and influence.py:1049–1064 stamp before tmle.py:5105–5108,5167–5180 corrects only the headline. Dense _arm_leverage.py:920–949 applies the correction without rebuilding support. Direct retarget explicitly returns before leverage (tmle.py:8896–8898), and repeats and CV reports can be restamped (tmle.py:1402–1412, base.py:446–455). Approving the early interval can leak a positive to an uncorrected report. Requiring correction there alone loses the dense positive. Specify a final qualification after leverage and before bands, retaining sparse reasons and conditions, with provisional records ineligible for interval credit. For sweeps tmle.py:5405–5414 passes tuple(estimates) to classification, which can be rendered keys instead of stems. Carry resolved native context through that step. Test dense uncorrected retarget and draw against corrected headline, equivalent corrected sweep at fitted bounds, and sparse sweep with both target and F44 reasons where applicable. Assert no F44 solely for a missing correction stage. Preserve the numerical retarget contract.

3. **Minor — current evidence locator.** The §7 evidence page references at 127 and 133 now point to control prose and a table divider. Cite method-evidence/ctmle-derivative.md:145 for calibration and :139 for the bias check. Keep the generated page unchanged.

## Remediation in rev 2

| Finding | Decision | Sections changed | Resolution |
| --- | --- | --- | --- |
| 1 | Adopted | 1, 3, 4 | Match mixed binary native ATE requests through a temporary P1 lookup, preserve actual families and conditions, and test ATE stability across designs. |
| 2 | Adopted | 1, 3, 4 | Reserve interval credit for completed leverage correction, carry native requests through sweeps, and distinguish sparse diagnostics from provisional records. |
| 3 | Adopted | 7 | Cite the current calibration and bias rows separately. |
