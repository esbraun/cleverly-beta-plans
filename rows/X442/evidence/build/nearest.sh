# Run from library root in the active environment.
export PYTEST_ADDOPTS="-o cache_dir=${PWD%/*}/pytest-cache"
export PYTHONPATH="$PWD/src:$PWD" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
files="drtmle_flexible point_arm_weight drtmle_missing drtmle_crossfit stratified_targets stratified_drtmle_exact point_memory_guard planned_fits_parity refusals_before_the_nuisance_fit treatment_route_validation support_fold_axis"
set --
for name in $files; do set -- "$@" "tests/unit/test_$name.py"; done
pytest -q --tb=short --durations=8 "$@" -k 'not test_registered and not test_two_arm_missing_drtmle_matches_the_pre_f4_fit and not test_three_arms_and_difference and not test_defaults'
