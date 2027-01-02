# Run from the parent, in the locked environment, one numerical thread.
set -u
export PYTHONPATH=$PWD/tmle/src:$PWD/tmle
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
cd tmle
exclude='not (test_an_interval_tipping_value_reads_the_whole_span_it_claims or test_a_zero_tipping_value_reads_no_tilted_limit or test_the_report_names_every_cause_of_a_descriptive_tipping_value or test_a_wide_outcome_model_qualifies_every_tipping_value or test_an_uncovered_fit_keeps_the_general_qualification or test_the_combined_report_reads_the_search_it_ran or test_the_warm_reading_finds_a_real_executor)'
check_group(){ python -m pytest -q --disable-warnings --tb=short "$@"; }
case "$1" in
 near) check_group tests/unit/test_{fold_average_record,point_memory_guard,correlated_contrast_interval,attributable_mar_stack,missingness_tilt_targeted,serialization,point_contrast_support,asymmetric_default,static_rr_interval,derived_scale_and_bootstrap,influence_gateaux_mar,influence_gateaux_attributable_mar,influence_gateaux_natural_course_mar,influence_gateaux_cde,remainder_mar,remainder_attributable_mar,remainder_natural_course_mar}.py -k "$exclude";;
 invariant) check_group tests/unit/test_estimator_invariances.py;;
 matrix) check_group tests/unit/test_{capability_row_sweep,plotting_result_matrix}.py -k 'point_tmle or missing or multi_arm or calibrated or binary or cde or ordinary or interval_families';;
 final) check_group tests/unit/test_{policy_ratio_interval,mar_hidden_design,tilted_attributable,x399_design,x424_design,attributable_mar_capabilities,hidden_flag,hidden_variance_refits}.py -k 'not test_committed_results';;
 warm) check_group tests/unit/test_point_memory_guard.py::test_the_warm_reading_finds_a_real_executor;;
 static) CLEVERLY_TEST_TIER=static check_group tests/unit;;
esac
