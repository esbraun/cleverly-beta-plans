set -u
cd tmle
pytest -q --tb=short tests/unit/test_{longitudinal_memory_guard*,x94_sc_reading,x341_uncounted_learners_reading,scope_survival_drtmle,scope_tuned_caps,inference_status_registry,continuous_survival_settings_table,assessment_coverage_table,refusal_test_names,refusal_codes,reruns_pending,mediation_registry}.py \
 tests/unit/test_registry.py::TestEvidenceManifest \
 tests/unit/test_support_rows.py::TestTheoryAndOptions::test_each_anchor_row_is_a_row_of_the_evidence_page \
 tests/unit/test_dose_response_design.py::TestThePagesQuoteTheCurrentSupportSplit \
 tests/unit/test_{survival_calibration_continuous,survival_calibration_local,longitudinal_calibration}_registry.py::test_the_pages_state_the_committed_rates \
 tests/unit/test_longitudinal_calibration_registry.py::test_the_page_states_the_remaining_rates \
 tests/unit/test_two_fold_package.py::{test_the_page_holds_the_committed_tables,test_the_roadmap_lists_the_readings_outside_the_band,test_the_page_states_the_probe_of_the_present_standard_error,test_the_page_states_the_probe_of_the_blip_standard_error} \
 tests/unit/test_x326_moved_mean_limits_reading.py::{test_the_inference_page_states_the_lowest_coverages,test_the_pages_state_where_the_limits_still_cover_too_little}
first=$?
pytest -q --tb=short tests/unit/test_documentation_runtime.py -k 'technical-reference or development or documented_example_is_registered or every_python_example or registry_names_real_documents'
second=$?
test "$first" -eq 0 && test "$second" -eq 0
