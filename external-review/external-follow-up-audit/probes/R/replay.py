"""Replay selected regression witnesses from the pinned unit tests. No study runs."""
from pathlib import Path
import os
import random
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
source = Path(sys.argv[1]).resolve()
pin = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
assert subprocess.check_output(["git", "-C", source, "rev-parse", "HEAD"], text=True).strip() == pin
for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[key] = "1"
os.environ["MPLBACKEND"] = "Agg"
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
sys.dont_write_bytecode = True
sys.path.insert(0, str(source))
os.chdir(source)
random.seed(20261219)
import numpy as np
np.random.seed(20261219)
import cleverly
import pytest

assert Path(cleverly.__file__).resolve().is_relative_to(source)
cases = """X146-F1 tests/unit/test_learner_input_refusals.py
X146-F2 tests/unit/test_two_class_labels.py
X146-F3 tests/unit/test_learner_input_refusals.py
X146-F8 tests/unit/test_two_class_labels.py
X146-F9 tests/unit/test_parametric_gformula.py::TestCategoricalCovariate::test_an_untasked_super_learner_fits_the_categorical_model_as_a_classifier
X147-F1 tests/unit/test_treatment_covariates.py::test_the_biased_law_of_x147_f1_reads_the_same_effect_through_the_copy
X147-F2 tests/unit/test_causal_study.py::test_a_listed_collaborative_tmle_selects_for_the_identified_estimand
X147-F3 tests/unit/test_causal_data.py::TestWeightsAndClusters::test_a_missing_numeric_cluster_id_is_refused
X149-F1 tests/unit/test_inference.py::TestABandOverClusteredEstimatesNeedsTheirCodes
X151-F12 tests/unit/test_two_phase_weight_label.py
X151-F15 tests/unit/test_arm_leverage.py::test_the_att_floor_labels_an_att_the_arm_floor_would_not
X151-F2 tests/unit/test_replicate_weights.py::test_t8e_delete_one_columns_declared_brr_refuse
X151-F2 tests/unit/test_replicate_weights.py::test_t8e_mutation_without_the_check_the_variance_collapses
X152-F1 tests/unit/test_observed_law_natural_course.py
X152-F2 tests/unit/test_intermediate_levels.py
X152-F4 tests/unit/test_arm_without_respondent.py
X153-F1 tests/unit/test_ctmle_cache_retention.py
X153-F2 tests/unit/test_ctmle_search_cost.py
X153-F8 tests/unit/test_ctmle_slim_path.py
X154-F6 tests/unit/test_atmle_refusals.py::test_a_classifier_outcome_learner_on_an_integer_outcome_refuses_before_any_fit
X155-F1 tests/unit/test_riesz_direct.py::test_a_wide_default_dictionary_is_sized_without_naming_its_terms
X155-F2 tests/unit/test_riesz_direct.py::test_an_oversized_declared_dictionary_is_refused_before_any_learner
X155-F2 tests/unit/test_riesz_longitudinal.py::test_an_oversized_declared_regimen_dictionary_is_refused_before_any_learner
X155-F4 tests/unit/test_riesz_direct.py::test_a_fixed_penalty_fit_reads_experimental
X155-F4 tests/unit/test_riesz_longitudinal.py::test_a_declared_regimen_sieve_keys_apart_from_the_default
X155-F5 tests/unit/test_riesz_direct.py::test_the_default_codes_are_the_sorted_joint_levels_of_the_training_rows
X156-F1 tests/unit/test_policy_request_refusals.py
X156-F6 tests/unit/test_classifier_outcome_refusal.py
X157-F1 tests/unit/test_policy_request_refusals.py
X157-F2 tests/unit/test_stochastic_frame_density.py
X157-F3 tests/unit/test_incremental_tilt_range_support.py
X158-F2 tests/unit/test_continuous_msm_integral.py
X158-F6 tests/unit/test_dose_response_fluctuation.py
X158-F7 tests/unit/test_dose_response.py::test_a_floor_below_the_measured_one_reads_experimental
X158-F8 tests/unit/test_dose_response.py::test_an_unmeasured_kernel_reads_experimental
X159-F1 tests/unit/test_ep_contract.py::TestTheSupportLabel::test_an_unmeasured_outcome_type_is_experimental
X159-F3 tests/unit/test_ep_contract.py::TestTheMeasuredSchedule
X159-F5 tests/unit/test_exact_hot_paths.py::test_the_pattern_scan_holds_a_block_not_the_design
X160-F2 tests/unit/test_rank_exposures_retention.py
X161-F1 tests/unit/test_counterfactual_row_designs.py::test_no_rule_design_reaches_the_cross_fit_whole
X161-F5 tests/unit/test_refute_learned_rule.py::TestAFrozenRuleBindsToItsData
X162-F1 tests/unit/test_mediation_result.py::test_an_incremental_block_ratio_reads_experimental
X162-F1 tests/unit/test_mediation_result.py::test_derived_estimates_read_experimental_where_no_study_measures_them
X162-F2 tests/unit/test_mediation_design_buffer.py
X162-F9 tests/unit/test_mediation_result.py::test_a_fit_under_near_positivity_warns_and_records_it
X162-F9 tests/unit/test_mediation_result.py::test_the_positivity_warning_reads_each_component
X163-F1 tests/unit/test_longitudinal_text_covariates.py
X163-F4 tests/unit/test_longitudinal_at_risk_positivity.py
X163-F6 tests/unit/test_longitudinal_at_risk_positivity.py
X163-F7 tests/unit/test_longitudinal_classifier_pseudo.py
X163-F8 tests/unit/test_longitudinal_classifier_outcome.py
X163-F9 tests/unit/test_longitudinal_design_rows.py
X164-F1 tests/unit/test_bootstrap_fast_path.py::TestSettingsTheReplicateMustReproduce
X164-F3 tests/unit/test_bootstrap_fast_path.py::TestSettingsTheReplicateMustReproduce
X165-F11 tests/unit/test_blip_node_fits.py
X165-F2 tests/unit/test_blip_projection_record.py::test_a_few_cluster_fit_reports_no_band_at_the_default
X166-F1 tests/unit/test_parametric_gformula.py::TestCurveMemory
X166-F8 tests/unit/test_longitudinal_memory_guard.py::test_every_glm_cell_shows_the_failure_without_the_term
X166-F9 tests/unit/test_sequential_baselines.py::test_a_mechanism_factor_term_is_the_projected_score_product
X168-F4 tests/unit/test_longitudinal_at_risk_positivity.py
X168-F6 tests/unit/test_longitudinal_memory_guard_pooled.py::test_the_pooled_prediction_bounds_the_traced_peak_and_a_dropped_term_breaks_it
X168-F7 tests/unit/test_drift_retention.py::test_the_packed_products_hold_tau_tau_plus_one_columns
X169-F2 tests/unit/test_method_engine_options.py::TestRefusals::test_the_collaborative_survival_method_passes_the_budget
X170-F3 tests/unit/test_continuous_survival_blocks.py::test_the_block_walk_equals_the_dense_walk_bit_for_bit
X171-F6 tests/unit/test_continuous_longitudinal_memory.py::test_the_memory_refusal_names_its_budget_and_the_default_ceiling
X171-F8 tests/unit/test_continuous_longitudinal.py::test_the_segment_design_read_by_rows_is_the_built_design
X172-F1 tests/unit/test_negative_control_learner.py
X172-F10 tests/unit/test_negative_control_degenerate.py
X172-F11 tests/unit/test_refute_checkpoint.py
X172-F2 tests/unit/test_case_control.py::TestRefutations
X173-F5 tests/unit/test_reassignment.py::TestExpansionBound
X175-F1 tests/unit/test_omitted_variable_part_g.py::test_the_benchmark_of_a_stratum_value_refits_the_short_model
X175-F2 tests/unit/test_simulated_confounding_missing_laws.py::test_a_missing_treatment_stays_missing_and_the_swap_reads_recorded_rows
X176-F1 tests/unit/test_marginal_bound_limit_registry.py::test_a_larger_gamma_stays_descriptive
X176-F2 tests/unit/test_marginal_sensitivity.py::test_the_default_quantile_programme_has_one_row_per_coefficient
X176-F3 tests/unit/test_tipping_null.py
X176-F4 tests/unit/test_tipping_search.py
X177-F4 tests/unit/test_balance_redraw_pass.py
X178-F1 tests/unit/test_assessment_cache_exact_keys.py
X178-F3 tests/unit/test_score_check_units.py
X179-F1 tests/unit/test_learner_assessment_longitudinal.py::test_a_longitudinal_plan_prices_the_default_library_swap
X181-F4 tests/unit/test_balance_time_scale.py
X182-F5 tests/unit/test_ep_contract.py::TestTheSupportLabel::test_a_narrow_bound_makes_the_curve_experimental
X182-F5 tests/unit/test_score_assessment_tmle.py::test_a_narrow_bound_makes_the_assessment_experimental
X182-F5 tests/unit/test_truncation_label.py
X182-F7 tests/unit/test_truncation_label.py""".splitlines()
targets = sorted({case.split()[1] for case in cases})
assert all((source / item.split("::")[0]).is_file() for item in targets)
# Only these selectors. Exclude the study, verification and slow tiers.
out = ROOT / "runs/R/witnesses.tsv"
if "--remaining" in sys.argv:
    targets = [t for t in targets if t.split('::')[0] > 'tests/unit/test_continuous_msm_integral.py']
    out = out.with_name("remaining.tsv")
out.parent.mkdir(parents=True, exist_ok=True)

class Record:
    @pytest.hookimpl(trylast=True)
    def pytest_collection_modifyitems(self, items):
        if "--remaining" not in sys.argv:
            return
        # Keep distinct scenarios while limiting repeated parameter grids.
        seen = {}
        selected = []
        for item in items:
            case = item.nodeid.split("[")[0]
            seen[case] = seen.get(case, 0) + 1
            if seen[case] <= 2:
                selected.append(item)
        items[:] = selected

    def pytest_runtest_logreport(self, report):
        if report.when == "call" or report.outcome != "passed":
            name = report.nodeid.replace(chr(92), "/")
            ids = sorted({i for i, target in map(str.split, cases)
                          if name.startswith(target)})
            with out.open("a", encoding="utf-8") as stream:
                print(",".join(ids), name, report.outcome, sep="\t", file=stream)
            if report.failed:
                print(report.longreprtext[-1200:], flush=True)

out.write_text("related\tnode\toutcome\n", encoding="utf-8")
print(f"Expected no failures across {len(targets)} selected regression paths", flush=True)
raise SystemExit(pytest.main(["-q", "-p", "no:cacheprovider", "-m",
    "not slow and not study and not verification and not torch", *targets],
    plugins=[Record()]))
