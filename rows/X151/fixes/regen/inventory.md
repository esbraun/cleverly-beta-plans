# X151 joint F1 + F5 regeneration inventory

Every committed record that the shipped F1 and F5 code can move, at cleverly-tmle
`9029c60edcc18b29f7da62a8c22462064330eaaa` (the regen `RUN`) on `claude/project-thread-rnoq4v`. This file is drawn
from `fixes/F5/regen-inventory.md` (the F5 reclassification at `4081fe7676`) and the F1 Part 2 rows
of `fixes/F1/runner-brief.md`. The commits since `4081fe7676` change the F5 constants (b = 0, F = 20,
F_is = 160, kappa, `ATT_ARM_FLOOR` = 40) and documentation. They move no record outside this set,
because the set is fixed by which fits go through the correction, not by the constants. A
constant change does move every row of it again. No study was regenerated, and no record,
threshold, floor or seed was edited.

**Size:** 79 canonical directories (`riesz_direct` dropped, see M6 below), one directory moved by
F1 that the earlier inventory missed (`lmtp_clustered_ltmle`, M7 below), plus five F1-only
directories and two items without a
directory of their own (the `few-cluster-point-estimands` property record, counted in its row
below, and `few-cluster-confirm`).

**Cost:** about 2,081 core-h. Every row runs unconditionally: both OVB studies and
`riesz_weak_overlap` regenerate whatever a replay shows. The `omitted_variable_bound_plugin` cost
is now measured (about 25 core-h, upper), not estimated at 228.

| part | core-h |
| --- | --- |
| 79 directories (F5 moves them; 9 of them are F1 rows too): 2,250 less `riesz_direct` 18.7, less the OVB-plugin estimate 228, plus its measured 25 | 2,028 |
| `lmtp_clustered_ltmle` (F1 moves it; M7) | 1.5 |
| F1-only: `continuous_time_longitudinal` 16, `few_cluster_floor_ltmle` 19, `learned_rule_stacked` 8.7, `few_cluster_arm_means_ltmle` 4.8, `few_cluster_crossfit_ltmle` 0.9 | 49 |
| `few-cluster-confirm` (no directory) | 1.5 |
| **total** | **about 2,081** |

## Run forms

The drivers come in three forms. These were checked with each driver's `--help` at the head.

- **Declared** (`tests/canonical/declared_run.py`, 57 directories, counting the `few_cluster_point_estimands` primary). Takes `--output`, `--jobs` and
  `--fresh` only. A few also take `--shard i/k` and `--merge`. It copies its artifacts into the
  study directory itself. A declared study with a reference runs that reference in Docker every
  time, because the form has no `--skip-reference`.
- **Shared** (`tests/canonical/regenerate.py` `main`, 28 directories). Writes only into `--output`,
  so the runner copies the artifacts into the study directory. Sixteen reuse their committed R or
  zEpid rows with `--skip-reference`, since the comparator code did not change. Seven cannot,
  because their record declares extra artifacts or a `reference_artifacts` hook, and the driver
  refuses the flag. Those seven run their reference in Docker. Five have no reference.
- **Docker reference:** 15 directories, about 333 core-h. Their images are drtmle, txshift, ltmle,
  ctmle, tmle-mar-attributable and tmle-mar-arm-indexed-cvtmle. They run on the local machine
  (runners `L-*`): in a cloud container `dockerd` starts and `docker info` answers, but the R
  images do not build, because CRAN is blocked (`package 'remotes' is not available`).

## Directories

| directory | core-h | run form | runner | note |
| --- | --- | --- | --- | --- |
| `few_cluster_point_estimands` | 919 | property: 96 shards + combine; then declared primary | P0-P11 |  |
| `few_cluster_adaptive_learners` | 376.1 | declared | L-A1 | local; fallback a 4-core cloud runner (~94 h) |
| `omitted_variable_bound_plugin` | 25 | shared, no reference | A3 | measured (upper): 2.54 core-s a replicate in the property phase; unconditional |
| `adaptive_iptw_pairing` | 153.7 | declared, Docker reference | L-A2 |  |
| `few_cluster_arm_means` | 63.8 | declared | C1 |  |
| `few_cluster_floor_tmle` | 61.4 | declared | C2 |  |
| `replicate_weight_tmle` | 53 | declared, 2 shards + merge | C3 + C4 |  |
| `drtmle_stratified` | 50.6 | declared, Docker reference | L-D1 |  |
| `two_phase_tmle` | 42.8 | declared, Docker reference | L-D3 |  |
| `refuter_calibration_point` | 38.4 | declared | C3 |  |
| `drtmle_mar_multi_arm` | 26.6 | declared, Docker reference | L-D1 |  |
| `stratified_drtmle_foldwise` | 16.1 | declared | S2 |  |
| `adaptive_iptw` | 15.4 | declared, Docker reference | L-D2 |  |
| `riesz_point` | 14.7 | declared | C4 | `std_error` moves in 160 of 298 property rows (M6) |
| `drtmle_composite` | 12.4 | declared, Docker reference | L-D2 |  |
| `small_sample_wald` | 12.4 | declared | S2 |  |
| `ltmle_few_cluster` | 12.2 | declared, Docker reference | L-D3 |  |
| `omitted_variable_bound` | 9.5 | shared, no reference | S1 | estimated; unconditional |
| `riesz_weak_overlap` | 7.9 | declared | C4 | `std_error` moves in 6 of 12 property rows (`analytic_*`, M6); unconditional |
| `marginal_bound_limit_coverage` | 7.1 | declared | S2 |  |
| `drtmle_foldwise` | 7 | declared | S2 |  |
| `band_t_reference` | 7 | declared | S2 |  |
| `drtmle_foldwise_n1500` | 6.7 | declared | S2 |  |
| `tmle_mar_attributable` | 5.3 | shared, Docker reference | L-D4 |  |
| `ctmle_oat_per_arm_parametric_crossfit` | 5.1 | declared | S3 | status admitted at `be3d6cce` (brief, Before launch 2) |
| `known_mechanism_drtmle` | 4.8 | shared, `--skip-reference` | S1 |  |
| `ctmle_oat_per_arm_parametric` | 4 | declared | S3 | status admitted at `be3d6cce` (brief, Before launch 2) |
| `refuter_sampled` | 3.5 | declared | S3 |  |
| `tmle_mar_arm_indexed_cvtmle` | 3 | shared, Docker reference | L-D4 |  |
| `cvtmle_fold` | 3 | shared, no reference | S1 |  |
| `drtmle_oat_per_arm_strata_missing` | 3 | shared, Docker reference | L-D2 |  |
| `tmle3_cvtmle` | 3 | shared, `--skip-reference` | S1 |  |
| `tmle3` | 3 | shared, `--skip-reference` | S1 |  |
| `few_cluster_floor_stacked` | 3 | declared | S3 |  |
| `drtmle_one_wrong` | 2.8 | declared | S3 |  |
| `multi_arm_ctmle_selector` | 2.3 | shared, no reference | S1 |  |
| `drtmle` | 2.3 | shared, Docker reference | L-D2 |  |
| `ctmle_selector` | 2.3 | shared, `--skip-reference` | S1 |  |
| `ctmle_derivative` | 2.3 | shared, Docker reference | L-D4 |  |
| `option_patience` | 2.1 | declared | S3 |  |
| `ctmle_oat_per_arm_parametric_extensions` | 1.9 | declared | S3 | status admitted at `be3d6cce` (brief, Before launch 2) |
| `known_mechanism` | 1.9 | shared, `--skip-reference` | S1 |  |
| `option_stopping_point` | 1.6 | declared | S3 |  |
| `few_cluster_fold_variance` | 1.6 | declared | S3 |  |
| `drtmle_oat_per_arm` | 1.5 | shared, Docker reference | L-D2 |  |
| `zepid_cvtmle` | 1.5 | shared, `--skip-reference` | S1 |  |
| `ctmle_sequences` | 1.5 | shared, Docker reference | L-D4 |  |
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
| `lmtp_clustered_ltmle` | 1.5 | shared, `--skip-reference` | S1 | F1 move found by M7: `std_error` in `cluster_robust_unequal` |
| `tmle_learned_weighted` | 0.8 | shared, `--skip-reference` | S1 |  |
| `tmle_mar` | 0.8 | shared, `--skip-reference` | S1 |  |
| `ctmle3_oat` | 0.8 | shared, `--skip-reference` | S1 |  |
| `drtmle_mar` | 0.8 | shared, `--skip-reference` | S1 |  |
| `multi_arm_ctmle3_oat` | 0.8 | shared, `--skip-reference` | S1 |  |
| `multi_arm_drtmle` | 0.8 | declared, Docker reference | L-D2 |  |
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

## Review checks (M6, M7)

Both checks reran 2 replicates of the property stream at RUN (V3) and at the pre-F1 head
`7f92b9e292` (V0), and compared the rows byte for byte. The primary streams were not checked.

- **M6.** No manifest, summary or property column of the Riesz studies records a status or a
  label, so a label-only change moves no committed byte. `riesz_direct` reproduced (58 rows
  identical) and is dropped (less 18.7 core-h). `riesz_point` and `riesz_weak_overlap` stay,
  because their `std_error` moves.
- **M7.** Identical at V3 and V0: `replicate_weight_ltmle`, `boundary_node`, `point_survival_curve`,
  `full_refit_bootstrap`, `conditional_projection`, `projection_evidence`,
  `learned_rule_compositions`, `structural_nested_mean`, `longitudinal_repeated_crossfit`.
  `lmtp_clustered_ltmle` moves (`std_error` 0.040561 to 0.040641 and 0.044725 to 0.044836 in
  `cluster_robust_unequal`), so it joins S1 at about 1.5 core-h (0.059 core-s a row over 52,800
  rows, plus 8,000 primary fits). Its record slug is `clustered-cross-fitted-ltmle`.
- **B1.** Both OVB studies reproduced at 2 replicates (16 and 160 rows identical). They run anyway.
