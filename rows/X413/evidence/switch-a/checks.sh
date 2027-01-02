# Run in a library checkout with the locked interpreter and the checkout's own import path.
# The first argument selects one batch, with one pytest process.
case "$1" in
  initial) set -- tests/unit/test_{cluster_status,longitudinal_cluster_status,estimated_weight_status,summary_contract}.py -k 'test_a_bootstrap_summary_names_the_arm_mean_floor or test_a_bootstrap_that_reads_the_default_floor_fails or test_a_threshold_of_zero_fails_the_witness or test_the_score_verdict_does_not_claim_an_interval or test_note_numbers_come_from_constants' ;;
  surfaces) set -- tests/unit/test_{support_surfaces,plotting_zipper,learned_rule_fold_covariance_readers}.py ;;
  targeting) set -- tests/unit/test_{targeting_curves,support_label}.py ;;
  nearest) set -- tests/unit/test_{estimated_weight_status,band_exports,outcome_tail,outcome_tail_grid}.py ;;
  reports) set -- tests/unit/test_{baseline_bootstrap_docstrings,cluster_status,score_label,record_summaries,point_density_learner_support,structural_support,point_tuned_cap_support,inference_status_reach,cluster_population}.py ;;
  controls) set -- tests/unit/test_cautions.py tests/unit/test_longitudinal_mixed_node_sites.py::test_every_level_set_read_sits_in_a_reviewed_function tests/unit/test_{point,longitudinal}_memory_guard.py::test_the_installed_constants_are_the_calibration_records tests/unit/test_planned_fits_refit.py::test_every_engine_defines_a_preview_beside_its_fit tests/unit/test_causal_study.py::test_the_listing_and_the_count_come_back_in_the_study_backend tests/unit/test_summary_contract.py::test_every_pilot_note_fires ;;
  plots) set -- tests/unit/test_{plotting_core,plotting_curves,plotting_evalue,plotting_x100_curve,cautions,atmle_workflow,continuous_survival_refute,truncation_label,targeting_curves}.py -k 'two_places_share or experimental_estimate or forest_names_shared or experimental_band or experimental_curve or truncation_plot_of or each_cause_draws or per_arm_evalue or trial_contrast_interval_target or t12_the_fitted_row or sweep_labels_each or forest_numbers_share or targeting_curves' ;;
  static) export CLEVERLY_TEST_TIER=static; set -- tests/unit ;;
  *) exit 2 ;;
esac
python -m pytest -q --tb=short --disable-warnings "$@"
