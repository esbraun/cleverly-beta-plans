# Build and verification inventory

Library offsets at 830b94d61c45. Paths in the first table start at src/cleverly/. Change only the indicated routing, provenance, explanatory text and readers. The other locations are dependencies to test. No library file was changed here.

| Responsibility | File and line |
| --- | --- |
| Record proper hits separately from whole cells, allow independent refusals to finish, resolve after assembly | estimators/tmle.py:12140,12324–12472,13184,13396–13503,13759. Check repeats, retarget, resampling and warnings at 1530,6390,6481,7069,10004,12918 |
| Keep the scorer intact and retain each cause, including separation | longitudinal/sequential.py:5307,5340,5358 and longitudinal/estimator.py:7637–7691,7875–7950,8032,12145–12210 |
| Construct direct levels and pairs before release, refresh after restamps | longitudinal/estimator.py:6429,6704,6886–7010,7074,7142,7225–7314,7538. Exclusion checks at 1477,2366,2383,5151,5165,8053,8222–8241,8855,8994,12721,12896,13236,16500,16616–16696,16838–16907 |
| Read both records, directions, decision count and actual nonempty groups | inference/_hidden.py:77,97,107,134,151,161,212,316,386. Keep cuts, residual credit and fold scaling |
| Add cause and decision fields. Factor the existing candidate calculation so it runs once before the final status. Keep numeric rules | inference/influence.py:333,527–547,2385,2786,2826,2865–2933,3067–3190,3292,3426,3729–3762,3793–3898,4078,4799,4870,5022–5156,5209,5850,5911,6043–6225 |
| Later calls, covariance, derivation and replay | estimators/base.py:1170,1256,1430,1566,1656 and longitudinal/estimator.py:2853,2981,3099. inference/results.py:271,353,771,839–875,1047–1105,1184–1335,1410,1445,1515,1651,1692,1803,2176,2301–2356. Keep the ratio veto before X352 (plans https://github.com/esbraun/cleverly-beta-plans/blob/b380f195d0917cd15f389b2b14646808d84a9a40/rows/X352/plan.md:236,250,313) |
| Exclude from unsupported families and bootstrap inference even at zero addition | inference/multiplier.py:963,1475–1574,1869, inference/bootstrap.py:708, inference/results.py:2398,2463,2629–2652,2829,2960 and inference/influence.py:550–662 |
| Text and readback | _inference_status.py:1272,2074,2296,2566,2693, _summary/_estimates.py:192,257, _summary/vocabulary.py:706, inference/_summaries.py:590,700, inference/influence.py:4204,4224. Check estimators/base.py:655,689,2024, longitudinal/estimator.py:4021,4426,4468, estimators/serialize.py:118,195,251,289, plotting/_core.py:1804, plotting/_forest.py:60, plotting/_curves.py:145,160 |

## Tests under tests/unit/

- Keep test_fold_average_record.py:81,185,216,223,270 and test_x334_design.py:153–158 unchanged. Add public-access tests separately. Update the binary pair expectation in test_constant_level.py:47–60. Extend 232,273,332,362,380,650,712,740,896,945,1136,1146,1171,1204,1259,1398,1616,1661 for controls and consumers.
- Reuse test_correlated_contrast_interval.py:192,215,231,271,348,360,449,511,696,733,757,829 and test_hidden_flag.py:59,76,116,159,196,218,261,268,300. Check test_hidden_variance_refits.py:37,50,114,168. Study integration checks at test_x334_design.py:28,231 and test_x334_registration.py:30,68. Add the revision's mutation cases alongside these fixtures.

## Documentation under docs/

Update user-guide/inference.md:62,274,317,585 and user-guide/longitudinal-estimators.md:65. Update technical-reference/inference.md:150,287,434–504,1301,2020,2026,2176,2180,3769, technical-reference/longitudinal-tmle.md:1131,1362,1631–1637,1852–1860,2554,3676, technical-reference/scope-and-refusals.md:74,174,180,185 and architecture-invariants.md:319–348,383–384. Check cross-references at technical-reference/point-treatment-tmle.md:1594,3658, technical-reference/sequential-baselines.md:112, technical-reference/validation-methods.md:4044 and roadmap.md:2693,2827,2856. Correct the release copy from plans rows/X385/release-note.md:3–9 when building.

## Readers under tests/studies/

- correlated_contrast_interval.py:128,190,281,299,313–365,403,468. The MOVER control at 343–345 needs private pre-level arm limits where public means have none. Use the ordinary pair for published coverage and private copies exclusively for the named diagnostic. Never call a withheld mean's ci. x334_fits.py:114,121,144,169,220,275,294,332, x334_parts.py:18,24,124,151 and x334_gates.py:102,120,191,217,405,553,672,748. Keep the bare control separate and count a withheld interval as lost, not a failed fit. Check tests/canonical/correlated_contrast_interval/gates.csv:81–91.
- canonical_hazard_time_varying_multinode.py:97,119,173,194,377,446,499, hazard_time_varying_multinode_law.py:322, hazard_time_varying_multinode_properties.py:338,765,794. Check the full-family reader even when a narrower contrast survives. Confirm continuous-only exclusion at canonical_mtp_policy_variance.py:411,474,604, mtp_policy_variance_properties.py:277,293,475, canonical_mtp_boundaries.py:374 and canonical_mtp_pricing.py:295.
- Check status versus available limits at evidence/schema.py:58,80, evidence/properties.py:528, evidence/simultaneous.py:374,486, evidence/document.py:243,333,2553, canonical_sdr_repeated.py:603, sdr_repeated_properties.py:568,648,1961, canonical_thin_node_supplement.py:134, thin_node_supplement.py:400,513. Unscreened engines retain their current losses. No edits to thresholds, seeds or committed study files.

## Frozen replay surfaces under plans rows/X385/replay/

Neither run is edited. First-run.md (file first-run.md:5–13) and runner-brief.md:3,30–40 plus follow-up.json:2–8 define the two assignments. Audit inject.py:35,59–102, worker.py:56,120–175,214–237, bands.py:12,28,62,92, replay.py:29,130,184,247–270, reduce_gates.py:31,48,98,139,277, other_readers.py:17,27,73,118,196,259,307,433 and extend.py:227,344. Preserve keys, flags, fixed windows, paired witnesses and band membership. A mixed reading is a separate postprocessing check against the exact two sides, never a replacement dispatcher.
