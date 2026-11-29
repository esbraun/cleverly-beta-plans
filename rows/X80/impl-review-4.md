# X80 implementation review 4 (narrow): fixes in commit be1e29a07

Verdict: merge.

Counts: blocker 0, major 0, minor 0, nit 0.

## Checks

### B1: the evidence test's family sets: no finding
- tests/unit/test_method_evidence.py:2133-2134 add `hazard_trim_point` and `hazard_trim_necessity`
  to `BIAS_GATED_PROPERTIES`, and :2572 adds `hazard_trim_reported` to `DIAGNOSTIC_PROPERTIES`.
- :2394: the `SAME_DRAW_FAMILIES` entry now lists only the two gated families. This is correct.
  `test_property_families_do_not_reuse_a_law_and_seed` (:3082-3085) drops every family in
  `_diagnostic_families(slug)` before it collects streams. So the stream of law LH holds
  exactly {necessity, point}, and a three-family entry would no longer match. The test passes.
- `test_no_property_row_publishes_another_row_s_verdict[option-ratio-trim-hazard]` now runs its
  per-row bias checks (:1094) and then skips at :2029 ("no cross-fit overfitting cells"), which
  is that test's normal ending for a study with no overfitting cells. This one skip accounts
  for the change from 13 to 14 skips.

### B2: share truths keyed by quantile: no finding
- tests/studies/option_ratio_trim_hazard_properties.py:206-215: `share_name(regimen, node,
  quantile)` returns `trimmed_share[<regimen>, node <k>, q=<q:g>]`. `DeclaredLaw.truth()`
  (:241) and `declared_cells()` (:273, through `_setting_share_name`) both use it. The truth map
  now has 9 keys, with no overwrite.
- A script compared every one of the 57 declared cells, including the 9 share cells, with the
  `truth` column of property-replicates.parquet (one unique truth per cell). The maximum
  absolute difference is 0. The 0.95 shares are 0.502172, 0.159677 and 0.234122, and the 0.99
  shares are 0.100434, 0.031935 and 0.046824.
- Result-neutral: `_fit_replication` (:304-339), `payloads` and the seeds never call
  `share_name`. No column of properties.csv, property-replicates.parquet or summary.csv names an
  estimand, and no file under tests/canonical/option_ratio_trim_hazard/ contains
  "trimmed_share[".
- The manifest hashes still match every recorded module except the two named in
  provenance-revisions.md. Since the run commit 7a70fa58d, the properties module's only change
  is this edit, and the canonical module and the pilot changed only in their docstrings.
- tests/canonical/provenance-revisions.md:1048-1061 is accurate. "Three modules ... records in
  `study_module_sha256`, or that its pilot ran" covers the pilot, which is not in the manifest.
  No recorded hash is rewritten.

### m1 to m3: no finding
- m1: option-ratio-trim-hazard.md:147-149 gives 0.38 to 0.43 (primary 0.377, point cells
  0.386 to 0.431), which matches summary.csv (0.37676) and properties.csv (0.38561 to 0.43097).
  The relabelled rows at :195-198 match the minimum and maximum over the point cells:
  se_ratio 0.3856 and 0.4310, and coverage 0.5267 and 0.5867.
- m2: the controls read -3.0977, -3.0895, -3.0976 and -3.0892, so "-3.09 to -3.10 SD" at
  longitudinal-tmle.md:2343 and "3.09 to 3.10 SD" at option-ratio-trim-hazard.md:139 are exact.
  No stale "3.10 SD" or "0.39 to 0.43" remains in docs/, tests/studies/ or the study README.
- m3: references.md:1873-1876 matches sources.md section 6 (Section 3.3: Q_n is consistent and
  g_n converges to a g* that satisfies positivity, and bounding "can improve finite sample
  performance"). longitudinal-tmle.md:2317-2320 gives the same condition. Its clause "which a
  bounded mechanism does" is the step that sources.md marks [derivation], worded as the review 3
  fix proposed.

## Test runs (scratch logs, deleted)
- `pytest -q -n 4 tests/unit/test_method_evidence.py -k option-ratio-trim-hazard`: 57 passed, 14
  skipped, 0 failed. The two tests that failed in review 3 (the per-row rule and the
  declared-law truth) now run clean, and the stream-reuse test passes.
- `pytest -q -n 4 tests/unit/test_option_ratio_trim_hazard_design.py`: 115 passed.
