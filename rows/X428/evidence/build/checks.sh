# Run from the checkout after inspecting seed-sites.txt and the selected helpers.
set -u
omit='not the_warm_reading_finds_a_real_executor and not an_interval_tipping_value_reads_the_whole_span and not a_zero_tipping_value_reads_no_tilted_limit and not the_report_names_every_cause and not a_wide_outcome_model_qualifies and not an_uncovered_fit_keeps and not the_combined_report_reads_the_search and not test_committed_results'
CLEVERLY_TEST_TIER=static python -m pytest -q tests/unit -k 'not paired_studies_share_their_samples'
ruff check .
ruff format --check .
mypy
python -m pytest -q tests/unit/test_{point_memory_guard,ctmle_search_memory,attributable_mar_stack,attributable_mar_capabilities,influence_gateaux_attributable_mar,remainder_attributable_mar,mar_hidden_design,tilt_sweep_reuse,fold_average_record,missingness_tilt_targeted,x428_design,cluster_attributable,policy_ratio_interval,hidden_variance_refits,hidden_flag,x424_design}.py -k "$omit"
