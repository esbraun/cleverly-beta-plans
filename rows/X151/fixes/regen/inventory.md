# X151 joint F1 + F5 regeneration inventory

Every committed record that the shipped F1 and F5 code can move, at cleverly-tmle
`e6dc31285fcc3d3b5caefa17bd043bd766833b5f` on `claude/project-thread-rnoq4v`. This file is drawn
from `fixes/F5/regen-inventory.md` (the F5 reclassification at `4081fe7676`) and the F1 Part 2 rows
of `fixes/F1/runner-brief.md`. The commits since `4081fe7676` change the F5 constants (b = 0, F = 20,
F_is = 160, kappa, `ATT_ARM_FLOOR` = 40) and documentation. They move no record outside this set,
because the set is fixed by which fits go through the correction, not by the constants. A
constant change does move every row of it again. No study was regenerated, and no record,
threshold, floor or seed was edited.

**Size:** 80 canonical directories, plus five F1-only directories and two items without a
directory of their own (the `few-cluster-point-estimands` property record, counted in its row
below, and `few-cluster-confirm`).

**Cost:** about 2,063 to 2,301 core-h. The upper end counts both OVB studies at their estimated
cost (about 238 core-h). The lower end assumes the replay shows that they reproduce.

| part | core-h |
| --- | --- |
| 80 directories (F5 moves them; 9 of them are F1 rows too) | 2,250 |
| F1-only: `continuous_time_longitudinal` 16, `few_cluster_floor_ltmle` 19, `learned_rule_stacked` 8.7, `few_cluster_arm_means_ltmle` 4.8, `few_cluster_crossfit_ltmle` 0.9 | 49 |
| `few-cluster-confirm` (no directory) | 1.5 |
| **total** | **about 2,301 (2,063 if both OVB studies reproduce)** |

## Run forms

The drivers come in three forms. These were checked with each driver's `--help` at the head.

- **Declared** (`tests/canonical/declared_run.py`, 53 directories). Takes `--output`, `--jobs` and
  `--fresh` only. A few also take `--shard i/k` and `--merge`. It copies its artifacts into the
  study directory itself. A declared study with a reference runs that reference in Docker every
  time, because the form has no `--skip-reference`.
- **Shared** (`tests/canonical/regenerate.py` `main`, 27 directories). Writes only into `--output`,
  so the runner copies the artifacts into the study directory. Fifteen reuse their committed R or
  zEpid rows with `--skip-reference`, since the comparator code did not change. Seven cannot,
  because their record declares extra artifacts or a `reference_artifacts` hook, and the driver
  refuses the flag. Those seven run their reference in Docker. Five have no reference.
- **Docker reference:** 15 directories, about 333 core-h. Their images are drtmle, txshift, ltmle,
  ctmle, tmle-mar-attributable and tmle-mar-arm-indexed-cvtmle.

## Directories

| directory | core-h | run form | runner | note |
| --- | --- | --- | --- | --- |
| `few_cluster_point_estimands` | 919 | property: 96 shards + combine; then declared primary | P0-P11 |  |
| `few_cluster_adaptive_learners` | 376.1 | declared | A1 |  |
| `omitted_variable_bound_plugin` | 228 | shared, no reference | A3 | estimated (upper); replay first |
| `adaptive_iptw_pairing` | 153.7 | declared, Docker reference | A2 |  |
| `few_cluster_arm_means` | 63.8 | declared | C1 |  |
| `few_cluster_floor_tmle` | 61.4 | declared | C2 |  |
| `replicate_weight_tmle` | 53 | declared, 2 shards + merge | C3 + C4 |  |
| `drtmle_stratified` | 50.6 | declared, Docker reference | D1 |  |
| `two_phase_tmle` | 42.8 | declared, Docker reference | D3 |  |
| `refuter_calibration_point` | 38.4 | declared | C3 |  |
| `drtmle_mar_multi_arm` | 26.6 | declared, Docker reference | D1 |  |
| `riesz_direct` | 18.7 | declared | C4 | label |
| `stratified_drtmle_foldwise` | 16.1 | declared | S2 |  |
| `adaptive_iptw` | 15.4 | declared, Docker reference | D2 |  |
| `riesz_point` | 14.7 | declared | C4 | label + interval |
| `drtmle_composite` | 12.4 | declared, Docker reference | D2 |  |
| `small_sample_wald` | 12.4 | declared | S2 |  |
| `ltmle_few_cluster` | 12.2 | declared, Docker reference | D3 |  |
| `omitted_variable_bound` | 9.5 | shared, no reference | S1 | estimated; replay first |
| `riesz_weak_overlap` | 7.9 | declared | C4 | label; replay `analytic_*` |
| `marginal_bound_limit_coverage` | 7.1 | declared | S2 |  |
| `drtmle_foldwise` | 7 | declared | S2 |  |
| `band_t_reference` | 7 | declared | S2 |  |
| `drtmle_foldwise_n1500` | 6.7 | declared | S2 |  |
| `tmle_mar_attributable` | 5.3 | shared, Docker reference | D4 |  |
| `ctmle_oat_per_arm_parametric_crossfit` | 5.1 | declared | S3 | status admitted at `be3d6cce` (brief, Before launch 2) |
| `known_mechanism_drtmle` | 4.8 | shared, `--skip-reference` | S1 |  |
| `ctmle_oat_per_arm_parametric` | 4 | declared | S3 | status admitted at `be3d6cce` (brief, Before launch 2) |
| `refuter_sampled` | 3.5 | declared | S3 |  |
| `tmle_mar_arm_indexed_cvtmle` | 3 | shared, Docker reference | D4 |  |
| `cvtmle_fold` | 3 | shared, no reference | S1 |  |
| `drtmle_oat_per_arm_strata_missing` | 3 | shared, Docker reference | D2 |  |
| `tmle3_cvtmle` | 3 | shared, `--skip-reference` | S1 |  |
| `tmle3` | 3 | shared, `--skip-reference` | S1 |  |
| `few_cluster_floor_stacked` | 3 | declared | S3 |  |
| `drtmle_one_wrong` | 2.8 | declared | S3 |  |
| `multi_arm_ctmle_selector` | 2.3 | shared, no reference | S1 |  |
| `drtmle` | 2.3 | shared, Docker reference | D2 |  |
| `ctmle_selector` | 2.3 | shared, `--skip-reference` | S1 |  |
| `ctmle_derivative` | 2.3 | shared, Docker reference | D4 |  |
| `option_patience` | 2.1 | declared | S3 |  |
| `ctmle_oat_per_arm_parametric_extensions` | 1.9 | declared | S3 | status admitted at `be3d6cce` (brief, Before launch 2) |
| `known_mechanism` | 1.9 | shared, `--skip-reference` | S1 |  |
| `option_stopping_point` | 1.6 | declared | S3 |  |
| `few_cluster_fold_variance` | 1.6 | declared | S3 |  |
| `drtmle_oat_per_arm` | 1.5 | shared, Docker reference | D2 |  |
| `zepid_cvtmle` | 1.5 | shared, `--skip-reference` | S1 |  |
| `ctmle_sequences` | 1.5 | shared, Docker reference | D4 |  |
| `missingness_tilt_inference` | 1.4 | declared | S3 |  |
| `fold_evaluated_strata` | 1.4 | declared | S3 |  |
| `clustered_unequal_cvtmle` | 1.3 | declared | S3 |  |
| `two_phase_tmle_small` | 1.2 | declared | S3 |  |
| `refuter_calibration_band` | 1.2 | declared | S3 |  |
| `learner_assessment_reassignment` | 1.1 | declared | S3 |  |
| `adaptive_iptw_repeats` | 1 | declared | S3 |  |
| `tmle3_stratified` | 1 | shared, `--skip-reference` | S1 |  |
| `inverse_weight_calibration` | 1 | declared | S3 |  |
| `default_bands` | 1 | shared, no reference | S1 |  |
| `tmle_weighted` | 0.8 | shared, `--skip-reference` | S1 |  |
| `lmtp_clustered_tmle` | 0.8 | shared, `--skip-reference` | S1 |  |
| `tmle_learned_weighted` | 0.8 | shared, `--skip-reference` | S1 |  |
| `tmle_mar` | 0.8 | shared, `--skip-reference` | S1 |  |
| `ctmle3_oat` | 0.8 | shared, `--skip-reference` | S1 |  |
| `drtmle_mar` | 0.8 | shared, `--skip-reference` | S1 |  |
| `multi_arm_ctmle3_oat` | 0.8 | shared, `--skip-reference` | S1 |  |
| `multi_arm_drtmle` | 0.8 | declared, Docker reference | D2 |  |
| `multi_arm_tmle3` | 0.8 | shared, `--skip-reference` | S1 |  |
| `case_control_known_prevalence` | 0.7 | declared | S3 |  |
| `known_sample_weights` | 0.6 | declared | S3 |  |
| `band_t_reference_held_out` | 0.5 | declared | S3 |  |
| `repeated_crossfit` | 0.5 | declared | S3 |  |
| `asymmetric_wald` | 0.5 | declared | S3 |  |
| `multi_arm_drtmle_foldwise` | 0.5 | declared | S3 |  |
| `evalue_limit_coverage` | 0.4 | declared | S3 |  |
| `ovb_limit_coverage` | 0.3 | declared | S3 |  |
| `option_outcome_by_arm` | 0.2 | declared | S3 |  |
| `known_score_att` | 0.2 | declared | S3 |  |
| `option_treatment_adjustment` | 0.2 | declared | S3 |  |
| `case_control_known_prevalence_small` | 0.1 | declared | S3 |  |
| `learner_assessment_point` | 0 | declared | S3 |  |
| `continuous_time_longitudinal` | 16 | declared, 3 shards + merge (F1 only) | F | its `tests/canonical/reruns-pending.md` row (fix 5) must go in the same change that commits the new run |
| `few_cluster_floor_ltmle` | 19 | declared (F1 only) | F | |
| `learned_rule_stacked` | 8.7 | declared, `--jobs 4` (F1 only) | F | |
| `few_cluster_arm_means_ltmle` | 4.8 | declared (F1 only) | F | |
| `few_cluster_crossfit_ltmle` | 0.9 | declared (F1 only) | F | |
| (`few-cluster-confirm`) | 1.5 | `tests.studies.few_cluster_confirm run` and `summarize` | F | no resume |
