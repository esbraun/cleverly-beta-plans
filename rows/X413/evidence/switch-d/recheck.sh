set -u
e=plans/rows/X413/evidence/switch-d
export PYTHONPATH="$PWD/tmle/src:$PWD/tmle"
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
(cd tmle; time pytest -q --tb=short tests/unit/test_{scope_survival_drtmle,scope_tuned_caps,inference_status_registry,continuous_survival_settings_table,assessment_coverage_table,refusal_test_names,refusal_codes,reruns_pending}.py tests/unit/test_support_rows.py::TestTheoryAndOptions::test_each_anchor_row_is_a_row_of_the_evidence_page tests/unit/test_x326_moved_mean_limits_reading.py::{test_the_inference_page_states_the_lowest_coverages,test_the_pages_state_where_the_limits_still_cover_too_little}) >reviewpages.log 2>&1
(cd tmle; time pytest -q --tb=short tests/unit/test_documentation_runtime.py -k 'technical-reference or development or documented_example_is_registered or every_python_example or registry_names_real_documents') >reviewruntime.log 2>&1
