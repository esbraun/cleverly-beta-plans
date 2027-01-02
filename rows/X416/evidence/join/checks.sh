# Run from the checkout with the locked environment active and source on PYTHONPATH.
export PYTEST_XDIST_AUTO_NUM_WORKERS=4 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
run_check() {
    name=$1
    shift
    "$@" >"../$name.log" 2>&1
    echo "$name $?" >>../results
}
run_check touched pytest -q -n 4 --dist loadgroup tests/unit/test_{learned_rule_fold_covariance_design,learned_rule_optimal_regret_design,property_runner_smoke,refuter_calibration_point_design,evidence_framework,study_reading,study_shards}.py
run_check static env CLEVERLY_TEST_TIER=static pytest -q -n auto --dist loadgroup tests/unit
run_check lint ruff check .
run_check format ruff format --check .
run_check mypy mypy
