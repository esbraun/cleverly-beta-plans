Needs another review of the stacked quantile passage after correction.

0 blockers, 1 major, 0 minors, 0 nits.

X210 statistical claims review of `codex/x210-coverage`, `e4fbbc29054e...e2e9665d273a47aaed66ff67da9bee086a205e38`, against plan rev 2 at `7ee81a72d380` and scope at plans `8f37a1b7015c`. The later change through `2167189dc89a` touches only unit tests. I checked the changed pages and study docstrings against source and committed evidence. No new samples, study runs or regeneration.

## Verified, no finding

- `inference.md:2176–2181` and `tests/studies/evidence/property_verdicts.py:922–980`. The control tests the strict upper bound below 0.95. The positive tests containment in [0.92, 0.98]. Both accept [0.924, 0.937], the actual survival band interval in both roles, and even the reversed example in the plan. Neither compares paired observations. Scale and reference gain clauses run separately. No changed estimator, nuisance condition, rule or threshold.
- `default-simultaneous-bands.md:30,140–149`. All seven primary rows pass in `tests/canonical/default_bands/performance-tests.csv`. From `properties.csv`, all 25 control upper endpoints are at most 0.92669 and 23 bands pass. Only categorical_ltmle and cde_z0 fall below the lower edge, matching `docs/roadmap.md:617` under reporting. Replicate coverage means agree with the table. I recomputed exact two-sided 99% binomial endpoints from the success totals for all three studies' joint rows. The maximum discrepancy from summary endpoints was below 2e-16.
- `ordinary-survival-curve-longitudinal-tmle.md:186–204`. The calibration path in `ltmle_survival_properties.py:311–375` supplies one fit per pair. Pivoting the committed `ltmle_survival/property-replicates.parquet` all_reported joint rows by replicate and role gave 0 through 9599 once per side, n = 2,000, requested 9,600 and zero failures. Both covered 6,940, band alone 1,996, pointwise alone zero, neither 664. The band covered 8,936/9,600 = 0.93083 [0.92389, 0.93734], pointwise 6,940/9,600 = 0.72292 [0.71099, 0.73462]. The signed difference rounds to 0.20792 and the nominal shortfall to 1.92 percentage points. The band upper endpoint remains below nominal. The former-band comparison reuses fits, consistent with the selection caveat in roadmap line 617.
- `simultaneous.py:282–323,477–512` computes separate maxima using band scales and pointwise scales. Every recorded bit matches its own statistic against its own cutoff. All 9,600 paired maxima differ. The sample counts establish neither nesting nor a cutoff effect. The descriptive interpretation is appropriate.
- `stacked-arm-indexed-missing-outcome-cvtmle.md:288–300` and `mar_arm_indexed_laws.py:379–391`. The Gaussian calculation uses standardized influence correlation and a fixed pointwise normal cutoff. The per-law test at `test_arm_indexed_cvtmle_method_study.py:183` checks below 0.90. The measured `tmle_mar_arm_indexed_cvtmle/properties.csv` control upper endpoints reach at most 0.91886 and all four band intervals lie between 0.93052 and 0.96827. Quantile accuracy is a separate comparison.
- Re-reading committed stacked band maxima at the two diagonal cutoffs from test lines 461–474, with family sizes 5, 3, 9, 5, gives Šidák counts 1,933, 1,926, 1,948, 1,931 and Bonferroni counts 1,933, 1,926, 1,948, 1,932 out of 2,000 per law. Both cutoffs exceed every corresponding stored critical value. Only L3 fails, with upper endpoint 0.98228. Three of four is supported on these recorded fits.

## Finding

**Major — stacked-arm-indexed-missing-outcome-cvtmle.md:304–309.** The table and explanation immediately defining the revised quantile claim retain the former 1,000-draw calculation, contradicting line 419. The current test uses `DEFAULT_N_REPLICATES` from `src/cleverly/inference/multiplier.py:411`. At 10,000 draws its target level is (9999 × 0.95 + 1)/10001 = 0.94991 rounded. The stated minimum mutation gap of 0.08 fails for L2 (0.0754 per test commentary). The test requires both gaps above 0.07. The 0.005 tolerance clears the observed absolute offset by more than four Monte Carlo standard errors of the mean. It is not itself four standard errors. See `tests/unit/test_arm_indexed_cvtmle_method_study.py:333–348,387–398,441–474`.

Limit the amendment to the stacked quantile explanation, table and focused checks. Correct the draw count, adjusted target, mutation bound and uncertainty wording. Omit the obsolete 0.054 or give the test's approximate per-draw-set quantile SD range 0.0166–0.0174. Retain the existing 0.005 rule and distinguish the two mutations from the band versus pointwise comparison. No new statistical rule or rerun is needed.

## Remediation

| Finding | Disposition | Reason |
| --- | --- | --- |
| Stacked quantile table | Fixed in f83a8ad0519 | The table now follows the 10,000-draw test and the observed offset. It states the mutation gap and the L3 calibration result separately. The documentation witness failed before correction and passed after it. |
