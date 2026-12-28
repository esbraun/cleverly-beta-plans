# Batch M on codex/batch-m at ecfaa5522

No open questions. All seven repairs can stay within the batch. X358 applies only to the two working-model routes.
The probes below used the checkout's source. Paths to code start at src/cleverly. No study, registry, support rule,
threshold, seed or public option changes. If a repair requires a different fitted result, separate that row before proceeding.

## X358 · S4 · Bootstrap memory

Confirmed with 48 rows, two terms, one fold, one job, no band, dummy learners and 2,500 full refits at seed 0.
For row i starting at zero use A = i % 2, W = i % 3 and Y = (i // 2) % 2. Warm once without a bootstrap,
then start tracemalloc at fit entry and capture the outer guard's predicted bytes. These are allocation peaks above
entry, not process RSS. Both fits passed a 32 GiB budget. No out-of-memory failure was needed.

| Fit | Forecast including 1.35 margin | Peak bytes | Peak / forecast |
| --- | ---: | ---: | ---: |
| TMLE, MSM.linear(), cross_fit=False | 21,773 | 3,599,427 | 165.32 |
| LTMLE, saturated always/never at visit 1 | 1,000,896 | 4,206,756 | 4.20 |

BlipProjection and StructuralNestedMean both raised TypeError for n_bootstrap=2500 before fitting.
The one-node 48-row blip control without it peaked at 199,066 against 20,178,180. Leave both guards alone.
With two float pairs per draw and no refit, inference/bootstrap.py's _bootstrap_design and _run_draws alone
peaked at 3,149,812 and 3,146,916 bytes for the two sets of names. The design alone peaked above 1.32 MB.
Copying _projection_prediction's 16 bytes per coefficient per replicate adds only 80,000 before margin.
It misses the seeds, draw objects and both lists of dictionaries and pairs live beside the arrays.

In estimators/_memory.py predict after the projection dispatch, and longitudinal/_memory_guard.py predict
when msm is set, add parent storage once to the bootstrap phase before the existing margin.
Use the existing bootstrap count B and coefficient count C including strata or causes. For C > 0 use a shared private
byte calculation in inference/bootstrap.py of B × (1,024 + 320 × C), allowing 1 KiB for the design and row
containers and 320 bytes per term for keys, pairs, numbers and the two arrays. This allowance adds 4,160,000 before margin here. With fresh term names per draw the no-fit control
peaked at 12,815,316 bytes for 16 terms and 45,908,700 for 64, below 15,360,000 and 53,760,000 respectively.
Check both full fits again after implementation. Keep the existing 1.35 margin.
Keep concurrent workspace, projections, replicate weights, B=0, other fits and every admitted result bit-identical.
Test B beyond the worker count, serial and parallel, and vary C. Dropping records, charging only active jobs,
or using just the arrays must fail. Check preview and fit at the forecast and one byte under with a counting learner.
Document the two storage terms in user-guide/run-time-and-memory.md and the point and longitudinal TMLE memory sections.

## X367 · S3 · Fitted policies in balance

Confirmed on both LTMLE and SDR. With 180 rows, three training calls of 120 rows returned deterministic
shifts .1, .2 and .3. The stored targets had those offsets. balance_components raised DataError and calls
stayed at three. No wrong deterministic table emerged. resolve_plans rejects the declaration before fit_policy.
The categorical start policy with probabilities .1/.3/.6 also raised in the component reader. The public
dose check short-circuits on categorical-only data. Four-fold reflection at .5 throughout or .25/.75 alternating
also raised. Substituting only the stored plan gave a right-hand dose mean of 6.61e-18 in both cases.
The hand means and ratio-weighted observed means agreed at .25 and .267857142857 respectively.

In validation/_learner_longitudinal.py remove the duplicate _plans and reuse validation/_weight_longitudinal.py's
_plans. It prefers result.replay_recipe.plans. The fit already stitches held-out rows and pads absent branches
with zero mass. The weight reader uses these plans and _mtp_probabilities. The plasmode resolves new simulated
histories. Search found no other second resolution of a fitted declaration in validation.
In balance_components keep the one-target path exact. For multiple fitted branches evaluate balance_columns
and user functions at each carried target, then sum the right columns with plan.policy_at(t) row probabilities.
Keep node_ratio, the observed side, risk mask, categorical skip, weights, fitted values and ordinary tables unchanged.
Use test_fitted_policy.py's balanced folds, reflection and categorical maps on both estimators, equal and unequal
probabilities, a zero branch and deterministic shifts. Exhaust the callback after fitting. Check each row and
the aggregated moment against (1-p) f(D) + p f(abs(D)), including a nonlinear f that separates averaging doses
from averaging functions. First-branch and swapped-fold mutations must fail. Check categorical arm masses by
summing g over mapped levels, with no dose row. Explain this distinction in technical-reference/validation-methods.md.

## X370 · S3 · Cumulative calibration

Confirmed with the scope's six plans at n=180 and density_bins=8. For both estimators, one-fold learners,
nuisance_models and run_all raised the empty maximum ValueError on keep then Shift. Four-fold
longitudinal_members(statistics=False) reproduced it. Keep then mixed raised CapabilityError at F+D.
It came from cumulative_rows calling node_codes at 1683, the same missed omission as the dose at 1702.
Stochastic or fixed then Shift, reverse order and two modified visits returned.
In validation/_weight_longitudinal.py _collect, setdefault preserves the first IW_MTP. Only that reason
still lets _cumulative_builder compute descriptive numbers. Dose first blocks calculation, stochastic
and fixed visits leave the slot free, and two categorical visits have matrices throughout.

Let the first reason that prevents calculation replace IW_MTP at the noncategorical and both missing-matrix checks.
Keep IW_CONTINUOUS_NODE, IW_MIXED_NODE or IW_NO_LEVELS as appropriate and preserve any earlier such reason.
Use the existing empty omitted member. Skipping one factor changes the product. Using the dose ratio supplies
only the observed value, while PairBuilder.step needs the full law, a maximum over labels and redraws.
The per-visit loop and technical-reference/validation-methods.md reserve density ratios for ratio_balance.
Clarify the cumulative omission there. Keep categorical descriptive numbers, mixed cell checks, other members,
family rules and fits bit-identical. Test the six orders at one and four folds on both estimators and all three
public calls on the failing case. Trap cumulative_rows on an omitted plan, check the reason and retain a
nonzero categorical cumulative witness. First-reason wins, dropping all modified plans or skipping a dose must fail.

## X371 · S4 · Recomputed intervals

Confirmed by m2_base.py. For truncated_cumulative_plugin both limits were (0.2448703035, 0.3200147556).
Attached diagnostic/withheld was True/True and interval(name) gave False/False.
In inference/results.py attach_bootstrap capture the finished summaries' diagnostic, withheld, boundary_node,
below_floor and cluster_floor by name on a replaced BootstrapResult. Keep the existing summary logic in place.
In inference/bootstrap.py give this private field an empty default and apply the marks to every interval return,
including fewer than two finite draws and withheld_reason. Keep the existing percentile and BCa calculations,
support, draws, limits, SEs and unattached results bit-identical. Do not copy support across interval kinds.
In survival/result.py attach_bootstrap the success path only adds support. The unstable early return has no
attached summaries. With identical successful draws, 1/100 failures ran, 2/100 withheld the fit's intervals
yet interval returned (0.2164664, 0.2164664) unmarked. At 100/100 it returned unmarked NaNs.
Carry the existing unstable decision as diagnostic and withheld for every name there, including empty draws.
Leave the failure rule, status, band and absence of attached intervals intact.
Test shown and withheld names together, a boundary node and a floor, percentile and BCa with the same acceleration,
before and after save/load. Check raw results and the three survival counts. Removing storage, sharing flags
across names or bypassing an early return must fail. Document re-reading in user-guide/inference.md and interval.

## X373 · Raise S4 to S3 · Native thread limits

The ordered assertion did not fail here. With torch 2.16.0+cpu, one pytest process ran dose_response_study then
the serial thread checks (118 passed, 49 deselected to avoid workers). Both torch and the cache were present.
Under limit 2 the pools were vcomp=2 and libiomp=4. _openmp reads only the first, so order hides the defect.
A real TMLE outcome learner after building the controller and importing torch saw torch.get_num_threads()=4
under threads_per_fit=2. The built-in fit_threads wrapper saw 2. After refresh_thread_pools the learner saw 2
and exit restored 4. The gap affects a user's own learner. A fixture refresh alone would hide it.

In learners/_threads.py let _controller notice a completed late torch import via sys.modules without importing it.
Track whether the cached scan included torch. Recheck under _CONTROLLER_LOCK and rebuild once at the next
outer limit, using the existing refresh lifecycle. Defer replacement during active blocks so the root snapshot
can restore every changed pool. Preserve explicit refresh, fork reset, overlapping limits and the cached fast path.
Keep already covered pools, default None and fit arithmetic unchanged. Check bitwise fit parity against explicit
refresh. A learner whose numerical outputs change with thread count requires separate review outside this batch.
Test a stale controller and both pool orders with a spy learner, including restoration on error and overlapping
blocks. A first-pool-only spy, no refresh or a scan per entry must fail. Retain the torch wrapper test.
Document import timing and manual refresh for other native backends in user-guide/run-time-and-memory.md.

## X375 · S4 · Weightless folds

Confirmed using 180 rows, owner i % 3 and weights 1/0/1 by fold. All six previews returned and all six fits
raised ZeroDivisionError, weights sum to zero. These were LTMLE, SDR and point TMLE with either a fitted shift
or Shift(.2, cap=DoseQuantile(.9), target="fold_average"). The scope's point probe also stopped at influence.py:6454.
Changing only the cap target to population gave estimates of -0.01665331, -0.01221524 and -0.02402004 in that order.
The patch misses previews and can reach a tuner in an earlier regimen. Check the whole declaration before any
tuner or learner. In longitudinal/regimen.py use declares_fold_average at entry to resolve_tuned_plans and
plan_tuned_fits on actual splits (nominal_folds is None). In estimators/_tuned_policies.py use check_point_tunings for fit and preview.
Preserve one-fold and declaration refusals. Share the mass check beside Folds in learners/crossfit.py.
For a multi-fold fold-average target use bincount on assignment with data.weights and minlength=n_folds.
Raise DataError listing every zero-mass validation fold and suggest fewer folds or removing zero-weight units.
Never redraw or drop a fold. Population targets, ordinary weights, splits and all successful estimates stay exact.
Repeat the six cases with callbacks and learners that fail if reached, a later affected regimen and a clustered
split. Checking training or global mass, guarding only fit or skipping tuned caps must fail. Keep a zero-mass
population control and add the scope's test_population_target.py to test_unseen_history_share.py to catch
unconditional checks or equal weighting of population folds. Add the refusal to technical-reference/scope-and-refusals.md.

## X376 · S4 · Coincident missingness

Confirmed with test_causal_study.py's delta_missing question and per-arm OAT. available_methods returned
invalid_declaration. planned_fits and estimate with cross_fit=False raised plain ValueError with the same condition.
In estimators/ctmle.py CTMLE._preflight_per_arm_design test the entire _recorded_nonrespondents mask first
within the missing-outcome branch, even for multiple folds. Share the sample Refusal from study.py's
available_methods as a private constant in ctmle.py and use CapabilityError.from_refusal. Keep listing precedence.
If only a training complement lacks a row, retain ValueError and the remedy as in refuse_untrainable_stratum_folds
and the adjacent inner-split check. All admitted fits and listing text stay bit-identical.
Extend test_coincident_missingness_requires_recorded_nonrespondents to compare type, reason and condition across
list, preview and fit in sample. At two folds both calls already raised CapabilityError for 118 missing treatments.
Keep that earlier refusal. With treatment complete, hold out the only nonrespondent, then put enough
in each training set to fit. This catches the old type and converting every split error.
Explain sample versus split failures in technical-reference/scope-and-refusals.md.

## Order and shared files

Take X367 then X370 so public diagnostics exercise both. Follow with X373, X375, X376, X371 and X358.
Keep one commit and acceptance check per row, one plan review, shared implementation review and one library PR.
Recheck codex/x334 and codex/x335 for overlap in inference/results.py and longitudinal/estimator.py.
Limit the first to X371's return in attach_bootstrap. The second needs no edit. Its with_bootstrap_target_check changes only support. Its _preflight and _plan_state
already pass the realized splits to the regimen functions. Run the paired preview and fit checks after integration.

## Test files found by search

These are targeted checks for implementation, under tests/unit unless indicated. Search covered function and
file names, fit declarations, public callers and the reviewed function lists. Run the affected cases only.

- X358 uses test_point_memory_guard.py, test_longitudinal_memory_guard.py, test_blip_memory_guard.py,
  test_structural_memory_guard.py, test_longitudinal_memory_guard_pooled.py, test_longitudinal_memory_guard_joint.py,
  test_longitudinal_memory_guard_drift.py, test_baseline_memory_guard.py, test_riesz_memory_guard.py,
  test_msm_deferred_arrays.py, test_cross_fitted_longitudinal_msm.py, test_continuous_msm_integral.py,
  test_replicate_weights_longitudinal.py and test_memory_budget.py.
  Also check test_longitudinal_design_rows.py, test_hazard_multinode.py, test_pooled_hazard.py and test_longitudinal_ratio_trim_hazard.py.
- X367 and X370 use test_fitted_policy.py, test_learner_assessment_longitudinal.py, test_learner_assessment_dose.py,
  test_learner_assessment_families.py, test_learner_check_flags.py, test_weight_calibration_longitudinal.py,
  test_weight_calibration.py, test_inverse_weight_calibration_longitudinal_design.py and test_post_fit_assessment_battery.py.
  Also check test_learner_assessment_dose_design.py, test_point_vector_treatment.py and test_survival_guard_support.py.
- X371 uses test_bootstrap_intervals.py, test_bootstrap_floor_note.py, test_boundary_node_variance.py,
  test_bootstrap_percentile_support.py, test_bootstrap_resolved_estimands.py, test_ltmle_bootstrap.py,
  test_continuous_survival_bootstrap.py, test_results_cluster_bootstrap.py, test_derived_scale_and_bootstrap.py,
  test_cluster_status.py, test_longitudinal_cluster_status.py, test_estimand_floors.py, test_projection_fold_rank.py,
  test_projection_compositions.py, test_restricted_mean_estimand.py, test_estimator_contract.py, test_serialization.py
  and tests/e2e/test_public_api_parity.py.
  Also check test_policy_map_label.py, test_plotting_diagnostics.py, test_plotting_result_matrix.py, test_point_contrast_support.py,
  test_projection_deciding_units.py, test_sweep_coverage.py, test_support_reason_text.py, test_support_review_fixes.py and
  test_case_control_known_prevalence_design.py.
- X373 uses test_dose_response_study.py before test_threads_per_fit.py in one process, test_thread_limit.py,
  test_torch_core.py, test_torch_joint_learner.py, test_cost_warning.py and test_continuous_survival_blocks.py.
- X375 uses test_fitted_policy.py, test_mtp_tuned_caps.py, test_mtp_tuned_components.py, test_mtp_joint_tuning.py,
  test_mtp_tuned_compositions.py, test_point_tuned_caps.py, test_point_tuned_components.py, test_scope_tuned_caps.py,
  test_unseen_history_share.py, test_tuning_diagnostics.py and test_keep_learners.py.
  Also check test_keep_learners_longitudinal.py, test_hazard_refusals.py, test_riesz_refusals.py, test_settings_ownership.py and
  test_simulated_confounding_tuned.py.
- X376 uses test_causal_study.py, test_outcome_adaptive_per_arm.py, test_outcome_adaptive_per_arm_extensions.py,
  test_outcome_adaptive_status.py, test_ctmle_projection.py, test_capability_row_sweep.py and test_refusal_paths.py.
  Also check test_outcome_by_arm.py, test_evalue_part_g.py, test_natural_course_boundary.py and test_support_key.py.
- Check reviewed functions and refusal paths in test_planned_fits_parity.py (including _resolve_tuned_plan),
  test_planned_fits.py, test_planned_fits_longitudinal.py, test_planned_fits_refit.py, test_planned_refits.py,
  test_planned_fits_sites.py, test_refusal_codes.py, test_keep_learners_sites.py, test_assessment_cache_sites.py,
  test_longitudinal_mixed_node_sites.py (_Scores.arm and level readers), test_design_width_longitudinal_sites.py
  (attach_bootstrap.summary), test_learned_rule_fold_covariance_sites.py, test_skew_interval_sites.py and
  test_small_sample_scale_sites.py. Keep the checks intact. No new exemption is expected.
