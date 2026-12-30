from pathlib import Path
import contextlib,pytest
tests="""unit/test_few_folds.py
unit/test_simulated_confounding_longitudinal.py::test_the_replays_of_a_longitudinal_fit_on_given_splits_keep_them
unit/test_two_fold_package.py::test_the_page_states_the_probe_of_the_blip_standard_error
unit/test_adaptive_iptw_truncation.py::TestEachPointIsTheFitAtThatBound
unit/test_adaptive_iptw_truncation.py::TestAnActiveBound
unit/test_adaptive_iptw_truncation.py::test_a_saved_fit_draws_the_same_curve
unit/test_post_fit_assessment_battery.py::test_repeated_exact_ratio_preserves_combination_and_retargets_each_repeat
unit/test_post_fit_assessment_battery.py::test_bare_assess_runs_only_the_cheap_cached_nuisance_retarget
unit/test_post_fit_assessment_battery.py::test_reported_baseline_fallback_is_identical_live_saved_and_detached
unit/test_estimand_floors.py::TestThePointModelScope
unit/test_blip_memory_guard.py::test_the_counts_read_the_node_layout
unit/test_blip_memory_guard.py::test_the_kept_node_fits_guard_their_own_refits
e2e/test_sensitivity_and_validation.py::TestTruncationCurve::test_an_unreported_estimand_is_refused_before_any_retargeting
e2e/test_sensitivity_and_validation.py::TestTruncationCurve::test_an_empty_selection_is_refused_before_any_retargeting""".splitlines()
with Path(__file__).with_suffix('.txt').open('w',encoding='utf8',newline='\n') as out,contextlib.redirect_stdout(out),contextlib.redirect_stderr(out):
    raise SystemExit(pytest.main(['-p','no:cacheprovider','--disable-warnings','--tb=short','-q',*['tests/'+s for s in tests]]))
