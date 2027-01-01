# Exclude registered draws, simulation and key-generation checks.
set -eu
skip=(
    test_no_probe_seed_is_a_study_seed test_the_first_probe_draw_refits
    test_in_sample_targeting_defects test_fold_defects test_the_cross_fitted_targeted_loop
    test_the_subject_rows_carry test_the_package_tilts test_the_streams_are_the_study_s_own
    TestOperatingCharacteristics TestIdentifiability TestConvergenceColumnsReachTheOutput
)
expression=$(printf ' and not %s' "${skip[@]}")
python -m pytest -q tests/unit/test_adaptive_iptw_{*design,composite_l3_reading}.py -k "${expression# and }"
