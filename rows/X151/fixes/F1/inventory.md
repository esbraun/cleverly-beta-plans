# X151-F1 inventory (plan rev 6, section 9)

Written by `inventory.py` with `--draws 200` on the implementation branch. A row per clustered scenario of every registered StudyRecord; columns as the script's docstring defines them. `K` is design-only (the label count); `ratio` is E[V3]/E[V0] under independent rows. `cross` lists the floors (and 40) that `J` and `floor(K + 0.5)` fall on different sides of in some draw; `cond` is the share of draws with I > 1.07; `df` marks K < J below 40; `bands` is the share of draws that keep 40 clusters but lose `simultaneous_bands()`; `psu` is (fires at floor 10, fires at floor 20) for a replicate scenario.

Clustered scenarios read: 36; scenarios whose label, tier, condition or df can move: 22; studies among them: 9.

## Studies to regenerate (K, df, label, condition or variance moves)

From the anchor scenarios drawn here (`var` marks a variance-only move, E[V3]/E[V0] off 1 by more than 5e-4):

- `clustered-few-cluster-tmle`: few_unequal_informative_j20
- `clustered-unequal-cvtmle`: unequal_noninformative (var), unequal_informative (var)
- `continuous-time-longitudinal`: day_cf (var), cont_cf (var)
- `few-cluster-confirm`: equal10_share_j6, equal10_share_j8, equal10_share_j10, equal10_share_j12, equal10_share_j15, equal10_share_j20, unequal_share_j6, unequal_share_j8, unequal_share_j10, unequal_share_j12, unequal_share_j15, unequal_share_j20
- `few-cluster-floor-stacked`: floor_stacked_d5_estimated_unequal_informative_j10
- `few-cluster-floor-tmle`: floor_unequal_informative_j10
- `few-cluster-point-estimands`: point_estimands_unequal_share_j10
- `learned-rule-stacked`: clustered (var)
- `replicate-weight-tmle`: a31_linearized_brr

From the property cells on laws that are not equal-size (not drawn; see the docstring):

- `clustered-few-cluster-tmle`: unequal_informative (33 cells)
- `few-cluster-adaptive-learners`: nonlinear10 (30 cells)
- `few-cluster-arm-means`: unequal_arms (1269 cells), unequal_informative (1269 cells)
- `few-cluster-arm-means-cross-fitted-ltmle`: unequal40 (270 cells)
- `few-cluster-cross-fitted-ltmle`: unequal40 (6 cells)
- `few-cluster-floor-cross-fitted-ltmle`: unequal40 (159 cells)
- `few-cluster-floor-stacked`: unequal_informative (304 cells)
- `few-cluster-floor-tmle`: unequal_informative (761 cells)
- `few-cluster-point-estimands`: unequal_arms (11080 cells), unequal_dose (450 cells), unequal_informative (11080 cells), unequal_rule (900 cells), unequal_ruleanti (900 cells), unequal_ruleweak (900 cells), unequal_ruleweak_step1 (90 cells), unequal_share (11080 cells), unequal_share3 (1872 cells), unequal_share_step1 (180 cells), unequal_strata (8096 cells)

From the implementation grid (a key's dependence tier or row moves):

- `case-control-known-prevalence`: row `T-case-control.design-ii`

## Every clustered scenario

| study | scenario | draws | J | K (5%, 50%, 95%) | I (median, max) | ratio | cross | cond | df | bands | psu |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `clustered-tmle` | clustered_binary | 200 | 200 | 200.0, 200.0, 200.0 | 1.000, 1.000 | 1.000 | - | 0.00 | - | 0.00 | - |
| `clustered-unequal-cvtmle` | unequal_noninformative | 200 | 200 | 156.1, 161.7, 166.5 | 1.001, 1.001 | 1.002 | - | 0.00 | - | 0.00 | - |
| `clustered-unequal-cvtmle` | unequal_informative | 200 | 200 | 156.3, 161.2, 166.0 | 1.001, 1.001 | 1.002 | - | 0.00 | - | 0.00 | - |
| `clustered-unequal-cvtmle` | unequal_informative_cluster_average | 200 | 200 | 118.7, 124.7, 131.8 | 1.000, 1.000 | 1.000 | - | 0.00 | - | 0.00 | - |
| `clustered-few-cluster-tmle` | few_unequal_informative_j20 | 200 | 20 | 14.7, 16.3, 17.6 | 1.006, 1.013 | 1.025 | 15,20 | 0.00 | yes | 0.00 | - |
| `clustered-cross-fitted-ltmle` | clustered_end_of_study | 200 | 100 | 100.0, 100.0, 100.0 | 1.000, 1.000 | 1.000 | - | 0.00 | - | 0.00 | - |
| `few-cluster-cross-fitted-ltmle` | few_equal_j20 | 200 | 20 | 20.0, 20.0, 20.0 | 1.000, 1.000 | 1.000 | - | 0.00 | - | 0.00 | - |
| `longitudinal-repeated-crossfit` | law_c | 11 | 800 | 800.0, 800.0, 800.0 | 1.000, 1.000 | 1.000 | - | 0.00 | - | 0.00 | - |
| `mar-attributable-tmle` | binary_mar_attributable_clustered | 200 | 100 | 89.2, 92.6, 94.9 | 1.000, 1.000 | 1.000 | - | 0.00 | - | 0.00 | - |
| `learned-rule-compositions` | clustered | 200 | 200 | 200.0, 200.0, 200.0 | 1.000, 1.000 | 1.000 | - | 0.00 | - | 0.00 | - |
| `learned-rule-stacked` | clustered | 200 | 200 | 181.4, 183.3, 185.2 | 1.000, 1.000 | 1.001 | - | 0.00 | - | 0.00 | - |
| `continuous-time-longitudinal` | day_cf | 200 | 1000 | 494.7, 519.6, 546.8 | 1.000, 1.000 | 1.001 | - | 0.00 | - | 0.00 | - |
| `continuous-time-longitudinal` | cont_cf | 200 | 1000 | 490.3, 515.3, 542.1 | 1.000, 1.000 | 1.001 | - | 0.00 | - | 0.00 | - |
| `few-cluster-fold-variance` | equal10__v5_j20 | 200 | 20 | 20.0, 20.0, 20.0 | 1.000, 1.000 | 1.000 | - | 0.00 | - | 0.00 | - |
| `few-cluster-floor-tmle` | floor_unequal_informative_j10 | 200 | 10 | 7.1, 8.3, 9.2 | 1.013, 1.044 | 1.051 | 8,9,10 | 0.00 | yes | 0.00 | - |
| `few-cluster-floor-cross-fitted-ltmle` | floor_equal40_j10 | 200 | 10 | 10.0, 10.0, 10.0 | 1.000, 1.000 | 1.000 | - | 0.00 | - | 0.00 | - |
| `few-cluster-floor-stacked` | floor_stacked_d5_estimated_unequal_informative_j10 | 200 | 10 | 7.1, 8.2, 9.1 | 1.014, 1.038 | 1.054 | 8,9,10 | 0.00 | yes | 0.00 | - |
| `few-cluster-arm-means` | arm_means_equal10_arms_j20 | 200 | 20 | 20.0, 20.0, 20.0 | 1.000, 1.000 | 1.000 | - | 0.00 | - | 0.00 | - |
| `few-cluster-arm-means-cross-fitted-ltmle` | arm_means_equal40_j10 | 200 | 10 | 10.0, 10.0, 10.0 | 1.000, 1.000 | 1.000 | - | 0.00 | - | 0.00 | - |
| `few-cluster-point-estimands` | point_estimands_unequal_share_j10 | 200 | 10 | 6.3, 8.1, 9.1 | 1.014, 1.035 | 1.055 | 6,8,9,10 | 0.00 | yes | 0.00 | - |
| `few-cluster-adaptive-learners` | equal10_j20_stacked | 200 | 20 | 20.0, 20.0, 20.0 | 1.000, 1.000 | 1.000 | - | 0.00 | - | 0.00 | - |
| `structural-nested-mean` | s2c | 56 | 200 | 200.0, 200.0, 200.0 | 1.000, 1.000 | 1.000 | - | 0.00 | - | 0.00 | - |
| `replicate-weight-tmle` | a31_linearized_brr | 200 | 62 | 27.8, 44.1, 50.4 | 1.000, 1.001 | 1.004 | 15,20,40 | 0.00 | yes | 0.25 | (False, False) |
| `replicate-weight-ltmle` | l31_linearized_brr | 200 | 62 | 60.7, 61.0, 61.2 | 1.000, 1.000 | 1.000 | - | 0.00 | - | 0.00 | (False, False) |
| `few-cluster-confirm` | equal10_share_j6 | 200 | 6 | 6.0, 6.0, 6.0 | 1.000, 1.000 | 1.000 | 6 | 0.00 | yes | 0.00 | - |
| `few-cluster-confirm` | equal10_share_j8 | 200 | 8 | 6.2, 8.0, 8.0 | 1.000, 1.000 | 1.000 | 6,8 | 0.00 | yes | 0.00 | - |
| `few-cluster-confirm` | equal10_share_j10 | 200 | 10 | 7.5, 10.0, 10.0 | 1.000, 1.000 | 1.000 | 6,8,9,10 | 0.00 | yes | 0.00 | - |
| `few-cluster-confirm` | equal10_share_j12 | 200 | 12 | 9.6, 12.0, 12.0 | 1.000, 1.000 | 1.000 | 10 | 0.00 | yes | 0.00 | - |
| `few-cluster-confirm` | equal10_share_j15 | 200 | 15 | 11.8, 15.0, 15.0 | 1.000, 1.000 | 1.000 | 15 | 0.00 | yes | 0.00 | - |
| `few-cluster-confirm` | equal10_share_j20 | 200 | 20 | 16.4, 20.0, 20.0 | 1.000, 1.000 | 1.000 | 20 | 0.00 | yes | 0.00 | - |
| `few-cluster-confirm` | unequal_share_j6 | 200 | 6 | 3.7, 4.9, 5.6 | 1.025, 1.089 | 1.098 | 4,6 | 0.03 | yes | 0.00 | - |
| `few-cluster-confirm` | unequal_share_j8 | 200 | 8 | 5.0, 6.5, 7.5 | 1.017, 1.080 | 1.069 | 6,8 | 0.01 | yes | 0.00 | - |
| `few-cluster-confirm` | unequal_share_j10 | 200 | 10 | 6.5, 8.1, 9.1 | 1.013, 1.042 | 1.052 | 6,8,9,10 | 0.00 | yes | 0.00 | - |
| `few-cluster-confirm` | unequal_share_j12 | 200 | 12 | 7.4, 9.7, 10.8 | 1.011, 1.033 | 1.043 | 8,9,10 | 0.00 | yes | 0.00 | - |
| `few-cluster-confirm` | unequal_share_j15 | 200 | 15 | 9.5, 11.9, 13.4 | 1.009, 1.017 | 1.035 | 9,10,15 | 0.00 | yes | 0.00 | - |
| `few-cluster-confirm` | unequal_share_j20 | 200 | 20 | 12.2, 15.7, 17.3 | 1.006, 1.012 | 1.026 | 15,20 | 0.00 | yes | 0.00 | - |

## Implementation-grid keys whose dependence tier moves

Support-row cases classified: 538; clustered: 32; tier moves: 1; row changes: 1. `old` is `fewest_clusters` (positive-mass labels), `new` the shipped `floor(K + 0.5)`; each count is the smallest the classifier read for the case.

| row | study | cell | old count | old tier | new count | new tier | row under the new count |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `T-case-control.design-ii` | `case-control-known-prevalence` | case_control_design_ii_j2_ate | 300 | clustered | 31 | t | none (unlisted) |

Clustered cases whose count moves but whose tier holds: `T10.cluster_average` (200 to 191), `G06` (25 to 20), `T42.clustered` (200 to 185), `T49.clustered` (800 to 400), `T49.clustered` (800 to 400), `AI.known_clustered` (200 to 163), `AI.points_clustered` (200 to 163).

## Tests that fail under the switch

Compiled from the branch's targeted runs (plan section 9 asks for one fast-suite run; the implementation thread runs targeted modules only). Each is edited on the branch or waits for its study's regeneration, as the reason says.

| test | reason |
| --- | --- |
| `tests/canonical/test_estimand_floor_snapshot.py::test_no_floor_falls (5 params: drtmle_known strata, ltmle_in_sample one node, one node msm, tmle_in_sample_known strata, tmle_stacked_estimated strata)` | committed `_estimand_floor_snapshot.json`: unequal designs read K below the floor, so `influence_curve` / `few_cluster_estimand_plugin` become `few_cluster_plugin`; the ratchet admits only moves to `unmeasured_estimand_plugin`. Ruling needed (impl-notes) |
| `test_clustered_crossfit_ltmle_design.py::test_every_cell_reads_t_with_j_minus_two` | few-cluster-cross-fitted-ltmle pins `J - 2`; unequal40 at J=20 reads df 16.1 / 11.4. Regeneration |
| `test_clustered_crossfit_ltmle_design.py::test_the_declared_cells_are_the_cells_a_run_publishes[few-cluster-cross-fitted-ltmle]` | same study, same pin. Regeneration |
| `test_clustered_unequal_study.py::TestTheDraws::test_every_few_cluster_fit_reads_its_t_reference[unequal_informative]` | clustered-few-cluster-tmle pins `J - 2`; J=10 reads 5.88 / 5.76. Regeneration |
| `test_clustered_unequal_study.py::test_the_declared_cells...[clustered-few-cluster-tmle]` | same study. Regeneration |
| `test_few_cluster_arm_means_design.py::test_the_declared_bounds_of_an_estimated_mechanism_tame_the_witness` | few-cluster floor arm means pins `J - 2`; tmle_stacked_d5_estimated at J=10 reads 3.90. Regeneration |
| `test_support_rows.py::TestCases::test_a_case_classifies_to_its_own_row[...case_control_design_ii_j2_ate]` | case-control-known-prevalence: unequal matched-set masses read K < 40, key dependence moves clustered -> t; row `T-case-control.design-ii` needs regeneration |
| `few-cluster-confirm record` | committed run used the V0 defect check; study code now checks V3. Regeneration |
| `inference/cluster.py doctest (cluster_inference_status)` | already failing at cd198b3d (the old 300/700 example reads K = 11.03 and `influence_curve`); fixed in 83c76164: the giant-cluster example (400/600) now reads K >= 3 |
| `test_structural_nested_mean.py few-cluster interval` | fixed in 83c76164: df read within 0.2 of the Kish count |
| `test_clustered_cross_fitted_ltmle.py zero-mass mutant` | fixed in 83c76164: the mutant also patches the restamp's count |
