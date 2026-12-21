Merge after fixes, subject to the remaining integration and CI checks.

0 blockers, 0 majors, 1 minor, 0 nits.

## Verified, no finding

Reviewed plan rev 2 and scope against e016075d85e...bc61228c6f7 on audit/x216.

- Both immutable grids agree with the study declarations. The matched row survives. The classifier checks exact pairs, including adjacent floating values, and replaces one condition while retaining unrelated conditions. The no-row case stays experimental. No rematch to T22. No changes to estimation, branches, folds, scores, variance, masks or warning logic.
- For A natural, B unit scale and C +0.5 capped at 3 or 5 respectively, A as reference fails B vs A, even for a zero difference. C as reference yields two qualifying reversals with unchanged SEs and reflected endpoints. With B a measured uncapped shift, C as reference fails B vs C and A as reference qualifies. Means alone skip the comparison. Deterministic identity pieces remain natural. Nonidentity Scale retains its diagnostic. One violation covers all estimates.
- Traced the fit, retarget and projection-band reclassification through the resolved estimands and estimator reference. A fitted rule returning only shifts cannot acquire fixed-grid evidence. On the fitted tuning row each fold and draw still contributes its resolved kind. The existing fitted Scale test checks retarget and band propagation. No other point resolver callers or analogous missed comparison paths found.
- Ran the baseline point_policy_maps from git show in memory against the head function on matched rows. T21 +1 capped at 3, learned +0.5 capped at 1.5 and the two identity comparisons each changed from zero to one condition. The base test log records 17 failures and the three-module log records 151 passes. Tests include nonzero estimates, warning controls and a grid-removal retarget check on identical nuisances.
- Shared test edits are necessary. test_policy_map_label splits arbitrary shifts only for these rows and substitutes the identity reference to avoid an unintended comparison. Independent tuple pins and the existing kind mutation guard both restrictions. test_point_shift_learned_density_design needs the attached specific limit and preserves declaration and verdict checks. test_point_tuned_cap_support uses cap 3 to isolate the fixed positive, pins T21 and retains the tuned negative. No weakened threshold, red-cell change, allow-list edit or exemption.
- Summarized committed performance and property tables. Known at n = 2,000 has 5 Python and 5 R passes at 800 draws on 320 bins, with separate capped contrast calibration at 4,000 on 20 bins. Learned at n = 3,000 has 7 cross-fitted primary passes at 1,200 and 3 contrast checks plus 6 controls passing at 19,600. The +1 learned SE ratios and coverages round to 0.8025 and 0.8967 in sample, 1.0382 and 0.9583 cross-fitted. Oracle ratio 0.9570. The 3.91 comes from the separate existing probe table. The new limits and evidence pages distinguish measured settings from eligibility.
- All four PR classifications are unaffected. Neither shift-policies nor point-shift-learned-density changes any study input, computation or verdict. The uncapped negative control consumes numeric outputs. mtp-density-tails and policy-point-mtp gain no licensing cells. No fix or invalidation, provenance edit, recorded-before entry or rerun. The in-sample failure stays outside the learned row.
- No learner code or tracking added. Diff search for learner classes and settings found informational prose only. No learner certification. The docs link analyst validation tools. No compatibility, docstring, interpreter or platform tolerance issue identified.
- Worktree docs impact passed with the draft body. The results-assessment waiver matches the unchanged fields, export and persistence contract. Checked the recommended API, example, scope, estimand and reading-output pages for conflicting claims. No map changes. No plot kind, operation, refusal or matrix entry changed. The peer sweep and plot job was still running at review time. Confirm its final status before merge.

## Finding

**Minor** at docs/technical-reference/point-treatment-tmle.md:3086–3087. Copying either identity example raises TypeError because cap is required. Adding only cap=None gives both the same default name. Use Shift(0, cap=None, name="A") and Scale(1, cap=None, name="B") with C as the stated reference. The same abbreviated Shift(0) occurs in an unrelated historical description in evidence.md:595.

## Remediation

| Finding | Resolution | Verification |
| --- | --- | --- |
| Minor, identity constructors | Fixed in 8c56abdf06c | The abbreviated examples raised TypeError. Adding only the cap left duplicate default names. Both revised examples constructed with explicit cap=None and distinct names A and B. Formatting and docs impact passed. No statistical change. |
