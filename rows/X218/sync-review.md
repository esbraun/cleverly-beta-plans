Merge after fixes. Implementation and statistical claims pass with one wording nit.

0 blockers, 0 majors, 0 minors, 1 nit.

Fresh repeat on audit/x218 from 45de5214264 to 2884ebb3c01 after implementation-review-2.md and claims-review-3.md. Scope limited to the two merges and their effects on X218.

## Verified, no finding

- Inspected both combined diffs and compared against the parents. In 23fc15a5312 the T21 limits keep the fitted grid restrictions, restore ordinary targeting without cross-fitting and identify cap removal once as a wrong-policy control. The learned row retains explicit 40 and stacked cross-fitting. The study settings do not become learner gates.
- Checked canonical_shift_policies.py and shift_policy_properties.py against tests/canonical/lmtp_shift. The 320-core-bin primary has five passing Python targets and five passing paired comparisons over 800 draws of 2,000. At 20 core bins, both-correct interval calibration covers only the capped +0.5 difference against natural course. The two cells have 4,000 draws of 2,000 with coverage 94.9% and 82.0% under SE shrinkage. The density-correct, wrong-outcome arm uses 320. The natural identity supplies no population interval check.
- Recomputed mean SE divided by empirical SD from tests/canonical/point_shift_learned_density/summary.csv. Across 1,200 draws the +1.0 contrast yields 0.8025 in sample and 1.0382 cross-fitted with coverage 0.8967 and 0.9583. The in-sample oracle gives 0.9570. The declaration uses exact conditional bin probabilities, 40 bins and three folds for cross-fitting with declared outcome bounds.
- In 2884ebb3c01 both imports survive. In _support.py lines 3738–3788 a qualifying 20-bin difference keeps the property qualification and assumption before the general interval rate sentence. A mean gets the calibration gap. Only the SNMM engine selects the structural sentence. Point support omits either rate sentence. Combining matching records removes only rate suffixes for comparison. The rowless derived guard and bootstrap checks add no path to grant T21 eligibility. test_policy_map_label.py checks the property qualification and gap, and test_support_reason_text.py checks both rate endings and combination.
- Both X218 tier additions import OracleShiftDensity from study code and retain every-interpreter coverage. Main's new reason and bootstrap modules remain there too. No exemption, threshold, dependency, learner read or study change from resolution. git diff --check 12764c199c0 HEAD passed. The parent owns test and docs-impact runs. No studies ran.

## Findings

- Nit, docs/technical-reference/point-treatment-tmle.md:3267. The registered study reports both the +1.0 mean and its difference against current practice. The quoted ratios are correct for the difference. Name it explicitly as “the +1.0 shift against current practice” to distinguish the mean, whose cross-fitted ratio is 1.0092.

## Remediation

| Finding | Commit | Verification |
| --- | --- | --- |
| Contrast wording | 6b0c0f5a517 | The +1.0 shift is explicitly compared with current practice. The three numbers are unchanged. Rendered HTML checked after strict build. |
