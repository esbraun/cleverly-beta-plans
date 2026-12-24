Needs another review. 0 blockers, 3 majors, 1 minor.

## X314 staged adapter review

Static review of library b8036ff0f3dc..91ff49aad57 against plans ca69a76d4ad5, plan §5 and pilot-review.md. No imports, fits, tests, simulations or pilot changes. The pilot remains on b8036ff0f3dc. Final sizing, registration, evidence pages, committed CI results and VM testing are future stages.

## Verified, no finding

- Dprimary uses the shared replicate seed. Its primary rows correctly retain level SEs with identity inference and actual range-logit and MOVER endpoints under evidence/schema.py:25–44. The driver applies the ordinary bias, coverage and SE ratio rules with no reporting exception. D and W properties separately use the logit delta SE for EY1 and level SE for ATE. Dnegative projects the scaled report and retains both originals. L tests all ATE draws. DA, both ladder rungs and L EY1 are diagnostic. The property rejection indicator means a miss of the declared truth.
- The nine property settings give 31,600 paired keys and 63,200 rows at the provisional counts. Each draw goes to exactly one shard by integer division. Both targets share its checkpoint, both are charged for a recorded loss, and the last shard adds the primary. The paired digest, projected columns, seed checks, sorted bootstrap inputs and target-major ordering survive an out-of-order join by inspection. The final change keeps cells contiguous for manifest.py:332–359. A single compressed cell still has to fit 90 MB. Check actual sizes in the approved environment since warnings and crossings vary.
- The smoke proxy caps both generation hooks at two draws. Its structural pass grants no scientific verdict. The ordinary smoke skips property generation. No threshold, exemption, floor or shared validation was weakened. Both ONCE entries in tests/tiers.py:132–133 cover new study adapter tests. At registration bind the stream collision test in test_drtmle_sparse_driver.py:16 through STREAM_SEEDED_STUDIES as test_method_evidence.py:4578–4586 otherwise expects cell.dgp.name and cell.seed.

## Major 1. A valid cached primary can fail replay

tests/canonical/regenerate.py:1208–1214,1228–1234,2595 and tests/studies/drtmle_sparse_support.py:393–410. Interrupt an unsharded declared run after the primary phase stamp, then resume into fresh output using the same scratch. The driver reloads the gzipped CSV with default float parsing. A decimal estimate, SE or endpoint can change by a last bit while the same number in the audit JSON survives exactly. The exact frame comparison then aborts before property recovery. The checkpoint-only tests miss this second cache. No sibling study adapter uses this exact frame assertion.

Read the primary cache with float_precision="round_trip", as the property spool does. Keep the exact comparison. Exercise the driver's fresh and cached paths with a synthetic nontrivial double, refuse any refit and verify identical projections and a rejection after changing one endpoint.

## Major 2. The registered primary loses its paired summaries

tests/studies/drtmle_sparse_support.py:393–410,496 and tests/studies/drtmle_sparse_support_properties.py:271–287. The development loop summarizes every setting. In registration the primary hook emits raw audit JSON only and the readings loop explicitly skips Dprimary. For example, a nonconverged numerical Dprimary draw remains in the ordinary primary table but there is no published primary exit frequency or paired subset summary. The ordinary performance table also cannot supply rule-specific support, widths, median and RMS ratios or the matched logit diagnostics required in §5.

Emit a primary readings artifact from the already validated ordered audit records with the scheduled bootstrap seed. Keep the shared performance verdict authoritative. Suppress or distinguish the separate Dprimary gate in metrics.py:327–334, which uses the matched scale and another bootstrap stream and could contradict the ordinary EY1 gate. Pin one mixed-exit pair and check artifact regeneration from the audit.

## Major 3. The declared differential reads its own answer

tests/studies/drtmle_sparse_support_properties.py:304–354, tests/studies/drtmle_sparse_support_metrics.py:301–335 and tests/studies/evidence/property_failures.py:3952–4005. The only clause reads row["passed"]. A flipped summary verdict necessarily agrees with that clause. Both registered paths also call the same metrics.gates. Dropping the S increment, reversing the L limit or deleting a Dnegative leg there survives both comparisons. The existing mutations in test_drtmle_sparse_design.py:243–266 cover the headline shares and D calibration legs. The differential excludes boolean extras from perturbation at property_failures.py:3857–3858.

Keep zero loss tolerance. Read the rules from measured endpoints or the relevant rows independently of the final bit. Add a flipped-verdict disagreement test and deterministic mutations at the S increment, each negative upper endpoint and L direction, including one-target failures. Exercise all-labelled and never-labelled projections through the adapter. The same direct assignment from the verdict appears in cumulative_bound_rate, ep_cate, learner_assessment_{dose,families,longitudinal,point,reassignment}, snmm_clustered_thin and snmm_near_floor property modules. This finding concerns the independent evidence needed for X314's multiple statistical legs.

## Minor 1. Saved interval tags can contradict the matched scale

tests/studies/drtmle_sparse_support_metrics.py:110–123 and tests/studies/drtmle_sparse_support_readings.py:302–305. A saved EY1 record with both interval fields set to identity and scale still logit passes validation. The live reader would reject it. The same gap permits an invalid ATE interval on both sides. Comparing the fields only to each other misses this in both adapters. The projection digest protects against a one-sided edit after generation.

Share the live allowed interval check with replay and mutate both fields together for each target. Keep the sparse-status equality and superseding exclusion already tested.

## Remediation

| Finding | Decision | Change |
| --- | --- | --- |
| Major 1 | Adopted | 3d054bdf1ba reads the shared phase cache with round-trip precision and tests exact recovery, refusal to refit and rejection of a changed endpoint. |
| Major 2 | Adopted | 74e2e055289 emits primary-readings.csv from the ordered records and scheduled bootstrap stream. The ordinary performance gate alone decides primary success. |
| Major 3 | Adopted | a859964d774 reads measured endpoints independently. a1aacf14672 and 4bfd1be26ce add flipped verdict, reversal, one-target, all or no labels and boundary witnesses. |
| Minor 1 | Adopted | 053ee22235f binds both saved interval tags to the live contract. |

Static checks only. Execute the new tests on GCP after design clearance. These commits are on the separate registration branch and do not change the pilot.
