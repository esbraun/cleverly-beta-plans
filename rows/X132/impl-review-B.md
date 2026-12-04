# X132 Part B implementation review (2026-12-04)

Reviewer: an independent review agent on the branch diff of cleverly-tmle
`claude/project-thread-nzzhpp` (Part B code at 1f… through 341fa3dfeb) against plan B rev B4.
Verdict: **fix first**. The statistics follow plan B's derivations (ratio member and its draws,
the pair builder's redraw at each step, the weights M_{k-1}, the Omega stratifier, the clustered
variance rule, the over-time denominators, streams, e_min, B = max(2000, 800 m) with its 200 m
floor). One refusal was missing and several "exact-law" tests did not reach the code they named.

| # | severity | finding | disposition (tmle 0bad5e7f1a) |
| --- | --- | --- | --- |
| 1 | major | R-B10 not implemented: replicate-weight and sampling designs ran on longitudinal and blip fits (and their bands) | fixed: `_design_refusal` runs on longitudinal fits and blip projections (any node fit's design too); four refusal stand-ins added |
| 2 | major | test 4.10's exact law came from the code's own `stratum.law` and `layer.lay`, so a wrong redraw law passed | fixed: the law comes from the panel's `p2`; new test pins `stratum.law`, `lay.score`, `lay.clipped = clip(p1 * law)` and the covariates (up to a shift) |
| 3 | major | tests 4.1, 4.2, 4.4, 4.5, 4.7 were hand arithmetic; no policy, IPSI, eliminating or CTMLE fit went through the builders | fixed: member-input tests on `stochastic_categorical`, `ipsi`, `eliminated` and `survival_ctmle` fits read each member's labels, scores and policy weight against the history test's node models; three source mutations (drop `q`, read the composite censoring, swap the competing factor) each fail; SDR added to the cumulative pin (4.6c). IPSI cumulative pin not added (the fit stores no unbounded tilt product to compare with) |
| 4 | minor | test 4.9 tautological | fixed: family size unchanged under permuted, all-0 and all-1 labels; in-sample fit with a declared treatment mechanism tests its nodes only |
| 5 | minor | test 4.11 used one constant for every fold | fixed: a distinct constant per fold, asserted on that fold's held-out rows, and coverage of all rows |
| 6 | minor | longitudinal `nuisance_models().summary()` printed no member lines (plan 1.1 item 5, test 4.12) | fixed: the inverse-weight table, findings, family, reference and seed print; the full detail quotes a refusal; summary fixtures `models_sdr`, a planted-finding witness, and balance-over-time cross-fitted and planted-finding fixtures (fires the three new balance note codes) |
| 7 | minor | blip dedup key CRC32 and label-based | fixed: 128-bit blake2b over the panel rows, indicators, scores, weights and clusters |
| 8 | minor | e_min checked against the whole stratum law | fixed: each layer's own rows |
| 9 | nit | collaborative fit detected by estimator class name; names lacked the horizon (R-B4) | fixed: `result.selection is not None`; members end with "at horizon H" |
| 10 | nit | mixed density nodes reported `IW_CONTINUOUS_NODE` on the cumulative member | fixed: own text `IW_MIXED_NODE` |
| 11 | minor | docs overclaimed the exact-law checks; "Python property evidence" before a study | fixed: validation-methods and the user guide say "unit-tested only, study pending" and describe the checks as they are |

Also fixed while there: a non-finite p-value printed as a NaN cell in the weight table; the
longitudinal cannot-show sentence no longer points to `functions=` (balance over time refuses it);
the non-TMLE refusal text no longer says "clever covariate" (the summary internals check).

Shared-test edits judged legitimate by the reviewer: the refusal-codes allow-list entry (copies
Part A's accessor exemption), the covariate-balance rewrite (plan 1.1 item 3), the removed
LTMLE/SDR/IPSI/blip `FAMILY_REFUSALS` entries, the blip family test. Accepted deviations: Part A
column names, `min_expected_count`, per-exposure in-sample omission, release notes at release.

Still owed before merge (plan 1.1 item 4): regenerate the X130 `__slope` cells and make the
harnesses read `values["family_size"]`.
