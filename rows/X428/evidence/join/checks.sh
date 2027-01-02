set -u
cd tmle
case "$1" in
static) CLEVERLY_TEST_TIER=static python -m pytest -q --tb=short tests/unit -k 'not paired_studies_share_their_samples';;
tools) ruff check src tests/unit tests/studies tests/tiers.py tests/docs_map.py; ruff format --check src docs README.md tests/unit tests/studies tests/tiers.py tests/docs_map.py; mypy;;
required) python -m pytest -q --tb=short --disable-warnings tests/unit/test_{cluster_attributable,x428_design,policy_ratio_interval,mar_hidden_design,tilted_attributable,x399_design,attributable_mar_capabilities,hidden_flag,hidden_variance_refits}.py;;
near) python -m pytest -q --tb=short --disable-warnings tests/unit/test_{point_memory_guard,ctmle_search_memory,attributable_mar_stack,influence_gateaux_attributable_mar,remainder_attributable_mar,tilt_sweep_reuse,fold_average_record,missingness_tilt_targeted,x424_design,correlated_contrast_interval}.py -k 'not the_warm_reading_finds_a_real_executor and not an_interval_tipping_value_reads_the_whole_span and not a_zero_tipping_value_reads_no_tilted_limit and not the_report_names_every_cause and not a_wide_outcome_model_qualifies and not an_uncovered_fit_keeps and not the_combined_report_reads_the_search and not test_committed_results';;
esac
