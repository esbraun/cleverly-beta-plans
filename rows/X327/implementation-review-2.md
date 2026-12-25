**Verdict: merge after fixes.** The fix of finding 1 is two lines and was checked in a copy. It needs its own test, not another review.

Reviewed: `f94d0682...7996c4de`. Counts: 1 blocker, 0 major, 1 minor, 0 nit.

## Verified, no finding

- **Fixes of review 1.** Findings 1 to 9, 12 and 13 are fixed in the cause. (11 is a PR-body note, not checked.)
- **Rejection 10 is true.** The forest, influence and overlap figures draw this class, and none draws a band. The sensitivity functions called on a fit with withheld estimates refuse the method, or fail on a missing attribute or argument, before they read a status.
- **Statement on `_decided` is true.** `derived_deciding` and the inherited label are in `36006ebb`.
- **`contrast()`, randomised.** 1,750 seeds, about 860 fits: rows, singletons, random clusters, 8 to 30 clusters, weights of log SD .2 and 1, estimated weights, 1 to 3 repeats, 1 to 5 folds, binary and continuous outcomes, about one fit in five saved and loaded. Named estimates against the identity, and the regimen contrast against `v0 - v1`, with an analytic gradient, a repeated name and a zero slope. No call raised. Status, `design_status`, `reference_df`, `deciding_df`, row count in the label and label text agree everywhere. The numbers agree except in finding 1. (The derived support says "licenses no derived estimate" where the named one is supported. That policy is older than this change.)
- **Ratio, log transform, constant function, function that is 0, 2 to 4 clusters, loaded result.** Right.
- **`covariance()`.** `_draw_estimates` and the former `as_reported` version give bit-equal matrices in 600 selections of repeated fits, thin cells included. Against `36006ebb` on 40 fits without thin cells the statuses, points, references and texts are equal. The matrices move by at most 1.9% (most under .4%), which is the exact root of this change and not the draws.
- **Node scaling.** A dense computation (unit outcomes, own `V`, node correlation .6, weights of log SD .75) gives relative errors of 6e-14 or less for two and three nodes at scale ratios up to 1e9, for rows and clusters. At scales .1 to 10 the scores move 1e-12 relative from `f94d0682`.
- **Trace skip.** The trace of a positive semidefinite matrix bounds its largest eigenvalue. No mismatch with the version without it in up to 4,000 random designs, 1,077 with silent rows, ill-scaled columns included.
- **Mutations.** These fail a named test: singleton stamp, `min(df, fitted)`, no label, labelled inputs, wrong split's record, repeated name, `any` to `all`, node scale, `read` mask, trace skip set too high. Removing `with_precedent_status` from `_draw_estimates` survives; the 15 contrasts compared on 5 fits with mixed split statuses were unchanged without it, because the median stamps again.
- **Tolerances and seeds.** Relative tolerances are 1e-6 to 1e-12 on seeded data. The exact zeros go through `cleared_sum` or a mask. No finding.
- **Docstrings and docs changed in the diff.** They match the code, except the sentence in finding 1.

## Findings

### 1. Blocker: with clusters and weights, a contrast that reads a withheld input has the wrong variance
`src/cleverly/inference/influence.py:1317-1322` (cause), `src/cleverly/inference/results.py:876-900` (effect)

- **Failing input:** a clustered, weighted fit where fewer than 3 clusters decide one level, and the regimen contrast is shown. In 16 such fits `contrast(v0 - v1)` of the two levels gave an interval .958 to 1.056 times as wide as the named `ate_regimen[...]`, with the same degrees of freedom. One case: 1,000 rows, 20 clusters, cluster weights of log SD .8, `reference_df` 2.1, ratio .958 (8% less variance). A sum of two withheld blips was up to 3.8% too narrow. In 281 fits with no withheld input the ratio is 1.
- **Cause:** `restamp_cluster_reference` returns a withheld estimate before `_restamped_variances`, so it keeps `centring=None`, one per row, and not the weights. The derived estimate then centres that input's cluster totals on row counts. If one input is withheld it mixes two masses through `cluster_terms`; if both are, it uses the row counts alone.
- **Why it matters now:** in `36006ebb` a function of a withheld SNMM input was itself withheld, so no interval showed this variance. This change shows it. The size is small and the inputs are rare, but the interval is wrong. `structural-dynamic-effects.md` says that the two agree "in every number". Projection coefficients pass through the same code and could show it before this change (by reading, not run).
- **Fix, checked in a copy:** in the `if not supplies_inference(status):` branch add
  `if status == FEW_DECIDING_UNITS_STATUS: changes.update(_restamped_variances(estimate, reference))`.
  All ratios become 1 to 1e-10, and the 479 tests of the few-rows, deciding-clusters, projection-deciding-units, cluster-centring and effective-clusters modules pass. It also corrects the plug-in standard error of withheld estimates, projections included.
- **Test:** a clustered fit with unequal weights and one withheld level: `ci`, `variance` and `centring` of the derived contrast equal the named one. No current test has clusters, weights and a withheld input together.

### 2. Minor: no test that a repeated `contrast()` reads the label from every split
`src/cleverly/longitudinal/structural.py:5099`

- **Edits that survive:** `_with_label(derived, records[:1])` and `_with_label(derived, records[-1:])` leave the few-rows, leverage and repeats modules green. The code is right (the randomised comparison covers it). `test_the_label_reads_the_fewest_rows_...` tests `_label_note` alone, and `test_a_repeated_fit_reads_the_fewest_rows_of_its_splits` checks only the derived status.
- **Fix:** in a repeated fit whose splits round to different row counts, with the fewest in the middle split, assert that the derived support reason equals the named one's "About K rows" sentence.

## Remediation

| finding | answer |
| --- | --- |
| 1 | Fixed in 31aa2837 as proposed. `test_a_withheld_level_enters_a_contrast_at_the_weights_mass` fails without it |
| 2 | Fixed: `test_a_repeated_contrast_reads_the_label_of_every_split`, with the thinnest split first, in the middle and last |
