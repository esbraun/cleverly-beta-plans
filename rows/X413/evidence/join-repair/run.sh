# Pass the evidence directory relative to the library checkout.
set -eu
export PYTHONPATH="$PWD/src:$PWD"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
skip='not whole_family and not level_pair_reader and not shared_follower_difference and not an_interval_tipping_value_reads_the_whole_span and not a_zero_tipping_value_reads_no_tilted_limit and not the_report_names_every_cause and not a_wide_outcome_model_qualifies and not an_uncovered_fit_keeps and not the_combined_report_reads_the_search'
mapfile -t tests <"$1/${2:-priority}.txt"
python -m pytest -q --disable-warnings --tb=short -k "$skip" "${tests[@]}"
