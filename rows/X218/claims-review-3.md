Verdict — statistical claims pass. No remediation required.

0 blockers, 0 majors, 0 minors, 0 nits.

Repeat of claims-review-2.md after the two replay findings in implementation-review.md. Reviewed only the changed claims and supporting behavior in audit/x218 52b84c262ed..45de5214264. Inspected the tests and summarized committed results. No tests or studies ran.

## Verified, no finding

- The retargeting description in point-treatment-tmle.md lines 3116–3126 matches src/cleverly/estimators/tmle.py lines 7906–7918 and _support.py lines 4845–4904 and 4939–4947. Each draw must have the matching density kind, splitting scheme and single versus multiple fold status. The saved maps and their order must match, and the common saved reference determines comparisons. Requesting means alone removes the comparison check. The learned-to-known substitution fails at both T21 grid sizes. T21 still reads the fitted grid.
- The index, nuisance guide and learned-density evidence page correctly require explicit 40 on both sides for the learned row. The receiving key distinguishes the rule from 40 (_support.py lines 1355–1371 and 2359–2360, _support_rows.py lines 734–744). The saved route must also say 40 and the diagnostic must report core_bins=40. Only T21 checks realized_core_bins for tie losses. The longitudinal edit only separates paragraphs. See tests/unit/test_policy_map_label.py lines 585–597, 1003–1009 and 1077–1149 for both replay modes, mismatched records and unchanged estimates.
- The study declaration uses 40 bins and three folds (tests/studies/_point_shift_learned_density_law.py lines 111–113). Grouping the committed performance-tests.csv and properties.csv under tests/canonical/point_shift_learned_density confirms seven cross-fitted primary passes, three positive passes and six control passes. The single primary failure belongs to the in-sample learned arm. The unchanged 3.91 ratio matches the untrimmed default-booster probe in point-treatment-tmle.md lines 3244–3261. It remains separate from the registered study.
- The new record stores the known versus learned distinction and estimator configuration. No learner class or hyperparameter enters eligibility. The pages retain analyst validation links and make no broader inference, comparator or learner certification claim.
