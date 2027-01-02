# Run in the workspace root with the locked interpreter. Do not run registered cases.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=$PWD/tmle/src:$PWD/tmle
e=plans/rows/X426/evidence/build
p() { (cd tmle && python -m pytest -q --tb=short "$@"); }
p tests/unit/test_{policy_ratio_interval,hidden_variance_refits,hidden_flag,x424_design}.py -k 'not whole_family and not level_pair_reader'
p tests/unit/test_mar_hidden_design.py
# Exclude the six registered-key callers from all future checks.
mapfile -t closest < "$e/nearest.txt"
p "${closest[@]}" -k 'not (test_an_interval_tipping_value_reads_the_whole_span_it_claims or test_a_zero_tipping_value_reads_no_tilted_limit or test_the_report_names_every_cause_of_a_descriptive_tipping_value or test_a_wide_outcome_model_qualifies_every_tipping_value or test_an_uncovered_fit_keeps_the_general_qualification or test_the_combined_report_reads_the_search_it_ran)'
p tests/unit/test_capability_row_sweep.py tests/unit/test_plotting_result_matrix.py -k 'point_tmle or missing or multi_arm or calibrated or binary or cde or ordinary or interval_families'
git -C tmle show ce2f794c437d5161e86fa11613e6a4a1d5b3ec0d:tests/unit/test_constant_level.py >test_constant_level.py
python -m pytest -q --tb=short test_constant_level.py -k 'not whole_family and not level_pair_reader'
PYTHONPATH=$PWD/base/src:$PWD/base python -m pytest -q --tb=short test_constant_level.py --lf --lfnf=none -k 'not whole_family and not level_pair_reader'
