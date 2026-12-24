# X314 existing evidence audit

Pre-implementation review of plan rev 2 at plans `93639603709d` against library `b8da26d12e79`. This is a source audit. No studies, replay or pilots were run. **Recheck against the implementation diff and the registry at its actual base before accepting these classifications.** Below, study paths are relative to `tests/studies/`, runtime paths to `src/cleverly/`.

## Decision

Eleven studies **stand**. No existing study is targeted for a fix or judged invalidated. The remaining registrations are **unaffected** on this design. This corrects §5 for the two t-reference studies, whose declared cells never select the DR adapters. The new detection and yield claims need X314's own evidence.

Under `guide/studies.md:266–288` and library `docs/development/method-benchmarking.md:679–709`, the question is whether the change targets an existing result or puts its verdict in doubt. The extra warning can change a fit's qualification. It leaves the solved fit, influence curve, leverage correction, reference, limits and numerical band intact. It does not lift an existing red cell. The sparse status shows its interval and stays in the band (`_inference_status.py:1766–1804,2351–2357,2393–2411`). This argument requires unchanged stronger statuses, including refusals.

## Standing registrations

Checked the returned records in `evidence/registry.py:950–1172` against the actual fit and row writers. Each number in the middle column is an **existing** line of library `tests/canonical/recorded-before.md` and the name is its manifest directory.

| Study | Ledger line and directory | Affected fit and evidence reader |
|---|---|---|
| `canonical-drtmle` | 105 `drtmle` | `canonical_drtmle.py:365–441` reads the public CI, point and SE on the pooled fit. Sparse still supplies all three. |
| `canonical-multi-arm-drtmle` | 106 `multi_arm_drtmle` | `canonical_multi_arm_drtmle.py:272–322`, `multi_arm_common.py:138–174` keep the same arms, contrasts and scale. Bound checks still use the same scores. |
| `canonical-stratified-drtmle` | 158 `drtmle_stratified` | `canonical_stratified_drtmle.py:281–337` reports the same stratum targets through the shared numerical reader. |
| `drtmle-foldwise` | 116 `drtmle_foldwise` | `drtmle_foldwise.py:192–232,394–419`, `drtmle_foldwise_properties.py:709–728,765–803` include the multi-arm and stratified properties. Fits enter by declared cell and target. |
| `drtmle-foldwise-n1500` | 117 `drtmle_foldwise_n1500` | `drtmle_foldwise_n1500.py:49–54,290–307,480–492` retains primary estimates, coverage and numerical displacement comparisons. |
| `multi-arm-drtmle-foldwise` | 134 `multi_arm_drtmle_foldwise` | `multi_arm_drtmle_foldwise.py:45–50,231–257,345–369` measures the same arm and comparison estimates on the declared scales. |
| `stratified-drtmle-foldwise` | 146 `stratified_drtmle_foldwise` | `stratified_drtmle_foldwise.py:69–73,374–423` retains the stratum-specific numeric rows. |
| `drtmle-one-wrong` | 118 `drtmle_one_wrong` | `drtmle_one_wrong.py:431–475,543–575,691–716` includes estimated-mechanism complete fits. The projected SE diagnostic and paired comparisons read unchanged numbers. Known and missing routes stay outside. |
| `small-sample-wald` | 91 `small_sample_wald` | `small_sample_wald.py:368–378,498–503` includes both stratified reductions and both non-H1 law L settings. `small_sample_wald_properties.py:210–232,415–423,490–503` uses numerical errors and paired ratios. Retain the non-H1 limitations. |
| `default-simultaneous-bands` | 115 `default_bands` | `default_bands.py:122–144`, `default_band_properties.py:130–148,202–204,244–255,278–290` select complete binary and multi-arm DR. The missing-outcome source is outside. See band checks below. |
| `refuter-calibration-point` | 141 `refuter_calibration_point` | `refuter_calibration_point.py:205–206,516–541,555–561,626–662,683–706` measures estimated D2 placebo size and stale-row power. D1 declares its mechanism. See configuration caveat below. |

The common primary reader records every requested estimate, including log ratios, through plug-in arithmetic (`point_study_helpers.py:154–181`, `evidence/schema.py:54–84`). The separate admission check accepts both statuses (`point_study_helpers.py:184–201`). No affected numerical gate selects a supported subset. Do not reinterpret all-fit coverage as coverage among newly unlabelled fits. The optional split in `evidence/property_verdicts.py:2394–2428` requires a flag, and these DR gates do not use it.

## Consumers that could change the interpretation

- **Bands.** `evidence/simultaneous.py:346–371,469–496` filters on supplied inference for the scale check and counts out-of-range refusals and skipped constant cells as misses. `inference/multiplier.py:1357–1401` still admits sparse members. Require identical membership, critical values, endpoints, refusal and miss counts. A newly experimental member must qualify the band. The old joint coverage does not establish supported-band yield.
- **Placebo.** `validation/refute.py:7174–7188` reads the refitted point and plug-in SE. The study takes the statistic and raw p-value, not a printed pass flag. **There is a status-dependent configuration check.** `validation/_interpretation.py:511–524,1918–1926,1992–2024,4190–4191` records the original ATE inference and restricts D2 to `influence_curve`. `refuter_calibration_point.py:610–615` and `refuter_calibration_point_properties.py:173–209,280` require a single configuration apart from event counts. A mixture on replay would stop the writer, even if every p-value matched. The committed trial configuration is historical. Keep sparse D2 descriptive, preserve the recorded scope (`tests/unit/test_refuter_calibration_point_registry.py:85–126`), and test a newly flagged original and a flagged refit for unchanged raw readings and applicable verdict suppression. No assumption that every old D2 draw clears the new rule. Investigate any actual replay failure before sign-off. A changed rejection denominator or a claim of calibrated decisions conditional on clearing the new warning requires fresh assessment.
- **Observed support.** `support_cases.py:125–135,166–217,1085–1197,1242–1261` captures classification and keys. `_support_rows.py:2389–2442,2485–2508,2586–2655` supplies D01–D03, estimated D07 and D11–D13. Keep the same row matches and measured targets. Inspect final estimate and band labels separately. Historical per-status counts (`support_measurement.py:388–414`) can differ on replay and provide no guarantee of current yield.

## Unaffected candidates

- `band-t-reference` and separate reporting slug `band-t-reference-held-out` (`evidence/registry.py:1168–1169`). The DR module names in `band_t_reference.py:511–525` are shared dependencies. The actual list at lines 160–194 uses categorical longitudinal, CDE, strata, six-regimen, ordinary binary and MSM sources. The strata route, including held-out n = 1,000, calls `canonical_stratified_tmle` (`band_t_reference_properties.py:175–192,213–218`). Neither selects either DR source. No X314 ledger edit for these.
- Known treatment, MAR, multi-arm MAR, composite missing and composite targets use declared mechanisms or missing-data fits (`canonical_known_mechanism_drtmle.py:179–201`, `support_cases.py:1221–1238,1264–1318`, `_composite_targets_law.py:244–268`). Projection fits remain separate (`projection_methods.py:523–544`, `support_cases.py:3438–3459`).
- Clustered and few-cluster families retain cluster IDs or declarations, including the underlying DR fit for the iid variance control (`clustered_unequal_properties.py:248–263`, `clustered_few_cluster_properties.py:216–241`, `few_cluster_floor_tmle.py:541–583`, `few_cluster_arm_means.py:31`, `few_cluster_point_estimands.py:13–23`).
- Survival uses another engine (`support_cases.py:3098–3104`). R comparator names in adaptive IPTW, per-arm C-TMLE and option fixtures do not implement this Python path (`canonical_adaptive_iptw_pairing.py:82–89`, `canonical_ctmle_oat_per_arm.py:16–23`, `canonical_option_outcome_by_arm.py:25–26`). The standalone inverse-weight pilot (`inverse_weight_calibration_pilot.py:388–411`) is not a registered DR verdict. Other registrations do not select an eligible guarded complete discrete DR fit.
- Preserve the separate `sparse-arm-support` historical exception. Its `DRTMLE_scale` measured a different, calibrated variance (`sparse_arm_support.py:644–646`). Its label safety and coverage calculations (lines 2092–2149) cannot be transferred to X314. Keep `not_shipped` and the historical report intact.

## Implementation review and PR

Confirm the shared arithmetic does not move any reported variance, status precedence, refit success or eligibility outside the intended scope. A variance change fails the plan and reopens `docs/roadmap.md:625`. Repeat the registry and consumer check for intervening changes. If a gate could move by its margin, apply the review and paired-probe rule before assigning a rerun. Drop unsupported claims where a route loses support. Record all classifications in the PR.

For each standing directory above, verify the current manifest digest and extend the existing ledger row and corresponding linked **Recorded before** note, preserving prior reasons. Follow `tests/canonical/recorded-before.md:10–28` and `tests/unit/test_recorded_before.py:52–75`. Keep verdicts, grid and historical labels. Do not add a pending rerun or a new provenance hash for bytes that never ran (`guide/studies.md:505`).
