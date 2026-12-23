Needs another review. 0 blockers, 2 majors, 1 minor, 0 nits.

# X271 statistical review 1

Reviewed bdeda566241...b4819967775 against plan rev 3. Static review only. Targeted execution and docs checks are separate. Later branch edits are outside this verdict.

## Verified, no finding

- EFA-088, C-derived-review.md lines 41–71 and tests/unit/test_point_contrast_arithmetic.py lines 54–242 agree on the distinction between marginal and projected corrections. The current binary arm curves are centered even for stacked fitting (estimators/tmle.py, covariance choice for the mean group). The test independently uses variance probabilities, targeted residual sums, squared slopes and one shared factor. The historical synthetic case separately checks the raw second moment. The three derivatives, RR and OR log slopes, transformed endpoints and fitted MOVER signs check out.
- I grouped the cleverly coverage fields in tests/canonical summary.csv files from plan §1. Both ratios occur in tmle3, tmle3_cvtmle, repeated_crossfit, tmle_weighted, multi_arm_tmle3, tmle_mar_arm_indexed_cvtmle, tmle_cde, known_mechanism, both multi_arm_drtmle variants, drtmle_mar_multi_arm, drtmle_composite and the two C11 primary summaries. The recorded three-arm comparisons use the stated references. canonical_tmle.py lines 171–192 uses the observed risk for PAF. None of the three custom functions is that target.
- I checked positive coverage entries in the properties.csv records for clustered_in_sample_tmle (18 log ratio cells), C11 corrected stacks, both adaptive IPTW studies and their two forms, case_control_known_prevalence and riesz_point. The matched design II RR has a failed gated record and remains subject to the existing limitation. The direct declared Riesz cell is RR only. The cluster positive scores plugin_interval (clustered_in_sample_properties.py lines 193, 274–315). The diagnostic and iid control do not qualify.
- Callback names and slopes cannot establish a measured operation. Bootstrap accounting precedes the separate evidence decision. No change to a scored estimator, study statistic, nuisance rule or remainder found. The three shared test edits replace overbroad support assertions with more specific controls. No floor or threshold relaxation.

## Findings

1. **Major** — tests/unit/test_point_contrast_arithmetic.py lines 268–315. The fixture can pass even if the cluster reference is always absent. At 100 alternating sizes 10 and 14 the design Kish count is about 97.3. Absent a low curve-based count, inference/cluster.py lines 1646–1654 returns None. The test accepts this, substitutes the finite arm cap and compares it to 98. Even a mutation returning None throughout the reference helper can survive that comparison. Keep the cap-only check and add a binding finite cluster reference witness. Require a design count rounding to at least 40 for T12, a curve-based count below 40, a finite reference below the cap, and distinct limits from both the cap and J−2. If the post-fit minimum input reference differs from the registered ratio reference, require experimental there and use a separate matching positive. Pin the finite case independently of the production reference helper.

2. **Major** — tests/unit/test_point_contrast_support.py lines 354–497 and estimators/base.py lines 1385–1416. Most retained procedures are exercised only with row.key and a hardcoded study slug. For example, replacing T31's binary_q_correct with its ATE-only percentile cell still satisfies membership and the test that deletes all cells. Neither this swap nor loss of the actual RR coverage field is detected. In a means-only report the native comparison is skipped, so matcher tests also cannot establish equivalence of that path for corrected stacks or repeated procedures. Pin each positive to independent expected cell, implementation, target, coverage field and role from §1. Remove just the relevant cell while retaining unrelated cells. Compare post-fit ratios from means-only fixtures against the corresponding registered fit for each distinct retained procedure, including per-draw and median results where applicable. Withhold any route whose equivalence cannot be established.

3. **Minor** — docs/technical-reference/inference.md lines 518–525. The single-draw covariance recipe calls V a curve covariance for every case. inference/results.py lines 699–705 and 737–773 use a refit covariance for refitted replicate and jackknife designs and skip factors when scales_variance is false. Restrict this recipe to curve-based covariance with variance-scaling corrections, specify that the inputs and gradient must use compatible inference scales, and point readers to the refit rule for those designs.

## Remediation at f0ae5a4befc

All findings adopted. GCP verification pending.

| Finding | Change |
| --- | --- |
| 1 | a405ed8efaf adds the finite raw reference and distinguishes the cap-only control. |
| 2 | 8af33ab1e2b checks committed coverage and role. 18cd55f8add reconstructs native inference and 33e45bf4d53 and d2d1921c8bf test means-only routes and split versus median correction. |
| 3 | 65dd63b5e54 restricts the curve recipe and explains refit covariance. |
