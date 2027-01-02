set -u
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 POLARS_MAX_THREADS=1
function run_group {
    label=$1
    shift
    paths=()
    for stem in "$@"; do paths+=("tests/unit/test_$stem"); done
    python -m pytest --deselect=tests/unit/test_point_memory_guard.py::test_the_warm_reading_finds_a_real_executor --tb=short -q --durations=6 "${paths[@]}" >"../$label.log" 2>&1
    tail -1 "../$label.log"
}
run_group core {restricted_mean_estimand,interval_reference,policy_ratio_interval,hidden_flag,hidden_variance_refits,correlated_contrast_interval}.py
run_group guards {longitudinal_memory_guard,longitudinal_memory_guard_drift,longitudinal_memory_guard_joint,longitudinal_memory_guard_pooled,point_memory_guard}.py
run_group related {inference,results_cluster,derived_scale_and_bootstrap,point_contrast_arithmetic,contrast_conveniences,longitudinal_incidence_total,longitudinal_parameter_names,longitudinal_bound_refit_warning,skew_interval,rule_widened_interval,point_callback_kinds,point_contrast_support,log_ratio_inference,inference_status_registry}.py ltmle_bootstrap.py::TestDerivedBootstrap::test_rmst_reads_the_replicate_risks
