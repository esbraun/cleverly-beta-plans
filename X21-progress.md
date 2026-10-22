# X21 progress

## 2026-10-21 — A1: re-read after X33 (main `01d85381`)

Read every site the plan cites (sections 1-4, the A1 list, the 2.7 grep) at `01d85381`. No code
changed. The plan became rev 3.7 (`X21-plan.md`; rev 3.6 saved as `_x21_plan_rev36.md`). The
"Rev3.7: drift after X33" table records each design change (A1-A21). No check ran; the cloud has
no `Rscript`.

### File:line map at `01d85381`

Paths under `src/cleverly/` unless stated.

| site | file:line | change since `d7727727` |
| --- | --- | --- |
| `InferenceStatus` | `_inference_status.py:56-67` | members now end with `constant_node_plugin`, `stack_failure_plugin` |
| `StatusRecord` | `_inference_status.py:137-219` | new fields `alternative`, `code` (default `INFERENCE_GAP`), `interval` (`shown`/`withheld`, default withheld), `shown_reason` |
| `STATUS_RECORDS` (was `NON_INFERENTIAL`) | `_inference_status.py:226-523` | renamed; `estimated_weight_plugin` at 295-330 is `shown`, reason lists DRTMLE, sequential baselines, per-arm CTMLE, `StructuralNestedMean` |
| `supplies_inference`, `precedent_status` | `_inference_status.py:552, 618` | two-tier precedence (withheld beats shown, then table order) |
| `PARAMETER_STATUSES` | `_inference_status.py` | new: per-parameter `constant_node`, `stack_failure` |
| registry test `PRECEDENCE`, `SHOWN` | `tests/unit/test_inference_status_registry.py:40-50, 54` | `SHOWN = ("estimated_weight_plugin", "few_cluster_plugin")`; withheld reasons need "no confidence interval, no p-value and no standard error" and "plugin_std_error and plugin_interval"; reason "{id} in docs/roadmap.md"; note "{id} in the roadmap"; heading `^#{2,4} X36\. ` |
| `Kind`, `Support`, `SupportKey` | `_support.py:80, 86, 248` | new (RM42b) |
| `_ARM_FAMILIES`, `_point_families`, `point_key` (options 541-552) | `_support.py:~430, 456, 475` | new; engine from `_assessment_method`; regime family P6 when any `Stochastic`, else P5 |
| `SupportRow`, `classify_key`, `support_for`, `classify_point_fit` | `_support.py:768, 892, 961, 1274` | new |
| `default_options`, `point_row`, D rows | `_support_rows.py:49, 80, 805-970` | `default_options` covers tmle, drtmle, ctmle only |
| pending-comparator limit precedent | `_support_rows.py:2544, 2717, 3082` | new |
| `EXEMPT_STUDIES`, `OPTION_ALLOWLIST`, `FAMILY_THEORY` | `_support_rows.py:3187, 3205, 3244` | new |
| `point_option_conditions` | `estimators/_option_support.py` | new; `treatment_adjustment=` adds an X76 group-A condition |
| `RefusalReason`, `Refusal` | `_refusal.py` | new (RM42a) |
| `CapabilityError` | `exceptions.py:143` | needs `reason=` |
| `missing_data_route`, `composite_bounds`, `composite_mechanism`, `_message` | `estimators/composite.py:117, 223, 253, 463` | moved |
| `missing_treatment_refusal` | `estimators/composite.py:484` | tuple at 538; known branch 546-547 (`KNOWN_TREATMENT_DELTA_REFUSAL`); `cross_fit` branch 557-578 names F21 (drtmle) and X53 (tmle), `IMPLEMENTATION_GAP` |
| `missing_treatment_design_refusal` | `estimators/composite.py:636` | raises the shipped known-treatment refusal |
| `KNOWN_TREATMENT_DELTA_REFUSAL`, `KNOWN_SCREEN_REFUSAL` | `data/known_mechanism.py:105` | new, `INVALID_DECLARATION` |
| `TMLE._assessment_method`, `_inference_status`, `__init__` | `estimators/tmle.py:853, 855, 980-1032` | new keywords `outcome_by_arm`, `ratio`, `stopping`, `step_bound`, `step_search`, `iterate` |
| `_preflight_fit_configuration` | `estimators/tmle.py:1687` | order: vector, known compositions, missing-treatment gate, learned rule, policies, incremental, `_resolve_estimands_for_data`; `droppable` about 1771-1781 |
| `_fit_single` | `estimators/tmle.py:1966` | classifies support at 1993 |
| `_resolve_estimands_for_data` | `estimators/tmle.py:2252` | now applies natural-course and arm-indexed contracts and `point_option_conditions` |
| `_refuse_cross_fitted_missing_off_contract`, `_outcome_scale_refusal` | `estimators/tmle.py:2383, 2424` | moved |
| `_on_arm_indexed_stacked_surface`, `_resolve_arm_indexed_missing_contract` | `estimators/tmle.py:2482, 2496` | new; TMLE-specific notes |
| `_admits_natural_course_with_missing`, `_resolve_natural_course_contract` | `estimators/tmle.py:2681, 2683` | new |
| `_preflight_arm_indexed_folds`, `_preflight_training_support` | `estimators/tmle.py:2880, 3177` | new / moved |
| `_axis`, `_reference_arm`, `_nuisances` | `estimators/tmle.py:3450, 3604, 3948` | moved |
| `_is_natural_course`, `_is_joint_natural_course` | `estimators/tmle.py:320, 345` | moved |
| `drtmle_axis_refusal`, `DRTMLE`, `_assessment_method`, `__init__`, `_inference_status` | `estimators/drtmle.py:291, 325, 565, 567, 598` | moved |
| `_validate_drtmle_settings`, `_nuisances`, `_resolve_estimands_for_data`, `_check_drtmle` | `estimators/drtmle.py:708, 805, 1148, 1169` | DRTMLE overrides estimand resolution |
| DRTMLE cross-fitted missing refusal | `estimators/drtmle.py:1238-1246` | names F21 |
| `UnfittedPropensity` | `estimators/_nuisance.py:300` | raises `ValueError` |
| `NuisanceEstimates`, `missingness_at_realised_arm` | `estimators/_nuisance.py:463, 661` | moved |
| `cross_fit_companion`, `ConstantFit` | `estimators/_nuisance.py:895, 1061` | new `constant_folds` branch |
| `fit_nuisances` | `estimators/_nuisance.py:1723` | moved |
| `fit_reduced` (partial refusal 580-585), `reduced_designs`, `_reduced_column`, `_stratified_column`, `_pooled_column` | `estimators/reduced.py:425, 800, 832, 901, 965` | moved |
| `solve_bounded_mechanism`, `solve_armwise_bounded_mechanism` | `fluctuation/mechanism.py:645, 815` | the binary solver takes `carry=` |
| `stratify_columns` | `fluctuation/submodel.py:1554` | moved file |
| observation tilt bound | `estimators/targeting.py:2879-2898` | moved |
| `stamp_inference`, `std_error`, `plugin_std_error`, `ci`, `plugin_interval`, `pvalue`, `make_estimate` | `inference/influence.py:458, 844, 857, 878, 891, 905, 1184` | moved |
| `BASELINE_POINT_REFUSAL`, `SDR_POINT_REFUSAL` | `methods.py:110, ~117` | alternatives name tmle, drtmle, collaborative_tmle |
| `MethodAvailability` | `methods.py:258` | moved here |
| `Targeting` | `methods.py:473` | fields to `node_bounds` |
| `SHORTCUTS` | `methods.py:781` | group shortcuts only |
| `_LONGITUDINAL_POINT_ONLY` | `methods.py:~845` | new |
| `TMLEMethod` | `methods.py:917` | `_ratio_refusal`, `_density_bins_refusal` 965-1005; `estimator_kwargs` 1057; point path refuses `ratio_trim`, `node_bounds`, `hazard_pooling`, `survival_model`, `isotonic` |
| `DRTMLEMethod`, `IPWMethod` | `methods.py:1383, 1737` | moved |
| treatment restriction | `study.py:3208-3211` | moved |
| `_variant_roadmap` | `study.py:3350` | new |
| `available_methods` doctest, body | `study.py:4084-4085, 4095` | fixed tuple about 4183-4217 |
| constructor map, dispatch | `study.py:4533-4542, 4575-4580` | moved |
| point capability default tuple, `corrections` | `assessment.py:335-340, 390` | moved |
| `RESTRICTION_TEMPLATE`, `drtmle_restriction_line` | `data/treatment_covariates.py:43, 74`; read at `base.py:1572-1576` | template claims double robustness |
| stale weighting text | `data/weighting.py:122-130, 655-670` | says the interval is withheld |
| `MEAN_GROUP_ESTIMANDS` | `base.py:119` | moved |
| `Rule`, `Stochastic`, `refuse_regime_densities`, `RegimeSet`, `evaluate`, `is_static` | `interventions/base.py:267 (rule_kind 311), 351 (density_kind 396), 755, 833, 883, 1011` | moved |
| learned-rule method lookup | `interventions/learned.py:386-388` | `{...}[method]` |
| regime targets; `all_names`, `default_names`, `resolve_estimands` | `targets/builtin.py:763-776`; `targets/__init__.py:91, 104, 214` | moved |
| natural-course readers | `targets/population_intervention.py:66, 106, 122` | moved from `assessment.py` |
| E-value | `sensitivity/evalue.py:409, 508` | moved |
| score check | `validation/score.py:742-758` | moved |
| `PhaseResult`, `fit_replicates` | `tests/studies/evidence/replication.py:96, 452` | new (RM39) |
| `pending_reference` | `tests/studies/evidence/registry.py:192` | new; `comparison` required with it |
| `study_stage` | `tests/canonical/study_harness.R:88` | new |
| drtmle runner | `tests/canonical/drtmle/run_drtmle.R` | pattern for the follow-up |
| `BIAS_GATED`, `ENDPOINT_GATED`, `DIAGNOSTIC` | `tests/unit/test_method_evidence.py:1370, 1422, 1528` | `root_n_rate` is endpoint-gated |
| `KINDS`, `_kind` | `tests/unit/_capability_sweep_support.py:879, 856` | moved |
| roadmap BP row, X21 section | `docs/roadmap.md:129, 611-627` | |
| F21 | `docs/roadmap.md:2207-2224` | DRTMLE only |
| X53 (c), X55, X61, X76 | `docs/roadmap.md:1234, 1270, 1356, 1586` | X53 (c) holds the TMLE cross-fitted missing treatment |
| hard-stop review F21 rows | `docs/hard-stop-review.md:110-116` | |
| status table | `docs/technical-reference/inference.md:112+` (rows 125-130) | columns: status, declared by, accessors, label, reopen |
| pending comparator rules | `docs/development/method-benchmarking.md:274-277, 496-513` | |

### 2.7 grep dispositions (`_assessment_method`, `== "drtmle"`, `isinstance(.*DRTMLE`)

| hit | what it does | AdaptiveIPTW disposition |
| --- | --- | --- |
| `interventions/learned.py:386-388` | `{...}[method]` lookup | `KeyError` risk. `_check_iptw` runs first in the overridden preflight, so R2b refuses `learned_rule=` before it (A14) |
| `tmle.py:1288` | `collaborative` flag | not reached (`False`) |
| `tmle.py:1852-1856` | CTMLE vector refusal | not reached; R1 refuses first |
| `tmle.py:1916` | CTMLE known refusal | not reached |
| `tmle.py:2085` | `fitted_method=self._assessment_method` | records `"adaptive_iptw"`; readers below |
| `tmle.py:2403` | cross-fitted missing off-contract, TMLE only | not reached (`!= "tmle"`); AdaptiveIPTW does not call it (2.2) |
| `tmle.py:2493` | arm-indexed surface excludes drtmle | not reached: AdaptiveIPTW overrides `_resolve_estimands_for_data` (A13) |
| `tmle.py:2532` | CTMLE refusal | not reached |
| `tmle.py:2681` | natural-course contract admitted for tmle only | not reached (override) |
| `tmle.py:2748-2751` | DRTMLE `guard=()` remedy | not reached |
| `tmle.py:2874` | arm-indexed fold preflight, tmle only | not reached; `_check_iptw` adds its own per-key training-support check (A15) |
| `tmle.py:3224` | training-support subject names | would print "cross-fitted TMLE"; the override passes its own subject "cross-fitted AdaptiveIPTW" |
| `tmle.py:3586` | in-sample remedy, tmle only | not reached |
| `composite.py:162` | `declared` known mechanism for drtmle | not reached: AdaptiveIPTW never calls `missing_data_route` (2.2) |
| `composite.py:513` | method read for the gate | the tuple member and exemption (A6) |
| `sensitivity/positivity.py:1478, 1512` | DRTMLE solved corrections | `False` for adaptive_iptw; `truncation_curve` is refused first (2.7) |
| `sensitivity/omitted_variable.py:324, 518` | DRTMLE bound refusal | the omitted-variable surfaces are refused first (X65) |
| `sensitivity/_simulated_confounding_fixed.py:58` | `.get(method, "X66")` | names X66, which the 2.7 refusal names too |

Route records (finding 16): the scalar natural-course record `"missing_outcome"` and the joint
`"composite"` record reach `is_natural_course_fit`, `natural_course_names` and
`reads_natural_course_mean` in `targets/population_intervention.py` (moved from `assessment.py`).
B2 confirms each reader with a fit.

### Open for the orchestrator

Q26-Q31 in plan section 5.

## 2026-10-21 — rev 3.8: rev3.7 review remediated

`X21-plan-review-rev37.md` (0 blockers, 4 majors, 8 minors, 9 nits): all 21 findings adopted,
none rejected. Rev 3.7 saved as `_x21_plan_rev37.md`. The row owner's decisions of 2026-10-21
settle Q26-Q31; Q32 (the id of "AdaptiveIPTW follow-ups", written `X81`) is open for TRACKER.

- M1: the mutation rule (a witness counts only against an independent test-side value or a
  count) applied to all 21 mutations. New or changed: W1 (d), W1b (GLM `Qr`, test-side IRLS,
  1e-7), W4 (b), W6 (a)-(b), W10 weights (b), W11 spy. M7 redefined (drop the
  `P(Delta_A = 1 | W)` factor). M3, M6 and M10 also moved off identities. Reviewer probes:
  `/tmp/claude-0/x21/review-scratch/probe_{w1,m5,m7,m12}.py`.
- M2: separate study `adaptive-iptw-pairing` (`reference="drtmle"`), own budget about 9,800
  Python fits and 15,100 R calls (3 to 12.5 CPU-hours). Gate seeds and artifacts untouched.
- M3: cross-fitted missing-data keys share F21's open term [B]; points only; X53 (c) cited for
  the composite mechanism only; row limit added.
- M4: one row per configuration (`merge_rows` for P1 + P4, cross-fitted missing outcome).
- No theory, study law or scope item changed.

## 2026-10-21 — code stage (A2, B1-B4, C1, C3) implemented

Branch `claude/project-thread-alognj` of cleverly-tmle (base `01d85381`). Commits `1e3c04c2`
(estimator), `8a4ef9cb` (study wiring, docs rows), `ce38d1e4` (tests). Pushed. Out of scope and
not done: C2/W9 R fixtures, registered study modules (D1+), docs pages E1-E3 beyond docstrings.

### Validation (commands and results)

- `.venv/bin/ruff format .` (1528 files unchanged) and `.venv/bin/ruff check .` (all passed) on the final tree.
- `.venv/bin/mypy`: no issues in 141 source files.
- `python -m tests.prose` reviewed; `--update` run; the ledger test passes in the fast suite.
- `nox -s docs`: fails only on offline intersphinx warnings (environment). No other warning.
- A2/B4 replay: `python -m tests.canonical.replay_committed replay --all --replicates 20 --jobs N --write DIR`
  on base (git worktree of `01d85381`) and modified tree, then `compare A B --rtol 0`:
  `compare: equal`. Default fits of shipped estimators are bit-identical.
- Fast suite `pytest -q -n auto --dist loadgroup` on the tree before the commits: 31,015 passed,
  620 skipped, 1 xfailed, 4 failed in 54 min. All 4 were mine: three `test_adaptive_iptw_composite`
  tests (test-side `expit` overflowed, `error::RuntimeWarning` turns it into a failure; fixed with
  `np.exp(-np.logaddexp(0, -x))`) and `test_estimator_contract::test_the_beginner_facing_root_is_pinned`
  (`AdaptiveIPTWMethod` added to the pinned root). After the fixes: 337 adaptive tests plus the whole
  `test_estimator_contract.py` pass (391 passed). The full suite was not run a second time. The
  earlier baseline on main ended exit=124 at 61% with no failures (incomplete).
- Tests added: `tests/unit/{_adaptive_iptw_support,test_adaptive_iptw_exact,_composite,_regimes,_status,_refusals,_api,_surface,_support}.py`.
  Changed: `_capability_sweep_support`, `test_capability_row_predicates`, `test_inference_status_registry`,
  `test_sequential_baselines_study`, `test_omitted_variable_refusals`, `test_simulated_confounding`,
  `test_causal_study`, `test_estimator_contract`.

### C3 mutation results (one at a time, sha256-verified restore, first failing test)

M1 W2 score-solved (24 failed); M2 W4 one-step (8); M3 W1 shipped value (23); M4 W1 (10); M5 W1b GLM IRLS (5);
M6 W4 initial nuisances (3); M7 W6 composite value, drop P(DeltaA=1|W) factor (8); M8 W8 clip applies at every step
(1, after redefining the mutation as bounds `(1e-9, 1-1e-9)`: the first form `(0,1)` only crashed the solver
guard with 30 failed + 29 errors, a crash kill, so it was replaced); M9 W4 (25); M10 W2 weights (17);
M11 W10 strata (3); M12 W11 constant design (1); M13 W14 regime (6); M14 W15 natural course (2);
M15 W14 mechanism at rule arm (6); M16 solver pin scalar vs joint ey_obs (2); M17 W16 stochastic arm key (1; first run
died with `IndexError`, so the test now asserts `len(shipped) > 0` first and fails on that message);
M18 W16 (1); M19 W17 out-of-fold product (4); M20 W17 status plugin (8); M21 W18 status routing (2).
All 21 killed; all sources restored with matching hashes.

### Decisions and deviations

- W12: psi_1 > 1 was not found at convergence (corrected 2026-10-22; the first note said "not constructible"); the test uses the psi_0 = 0 variant plus a hand-set upper-side case.
- Per-key solver epsilon differs from the armwise wrapper by 1 ulp (memory layout); the pin keeps `propensity` and the strided-layout `epsilon` bit-identical and pins the contiguous `epsilon` at rel=1e-14 (corrected 2026-10-22; the first note said 1e-15 abs).
- W18(g) known g with `treatment_covariates` is refused by the data layer first; asserted there.
- Support rows deferred: a row needs a registered evidence slug, so every estimate takes the `experimental` label
  with the "no registered study" reason. The plumbing (key engine, `form` option, allowlist) is tested.
- Complete-data `ey_obs` alone still fits the treatment learner once.
- Roadmap/docs exception: minimal `docs/roadmap.md` headings (X81) and rows needed by the registry and refusal tests.
- `g_bounds="auto"` clips on tiny n, so exact tests use explicit `g_bounds`.
- Remainder identity uses Q_0 - Qr*, not Qr_{0,g*}.
- R4 uses code IMPLEMENTATION_GAP, roadmap F5. Combined missingness_tilt operation record.
- Test-side `expit` made overflow-safe (the repo turns RuntimeWarning into errors).

### Still open

Full fast suite on the three commits not rerun after the four fixes; C2/W9 R fixtures; registered studies D1+;
docs pages E1-E3; support rows.

## 2026-10-22 — review 1 remediation (commit 8bce9254, pushed)

Review `X21-impl-review-1.md` (1 blocker, 2 majors, 4 minors, 2 nits). M2 (full fast suite) is the coordinator's.
Checks: `ruff format .` and `ruff check .` clean, `mypy` no issues (141 files); tests run with -n 2: 8 adaptive
files plus `test_estimator_contract`, `test_capability_row_predicates`, `test_inference_status_registry`,
`test_omitted_variable_refusals`, `test_capability_row_sweep`, `test_variable_importance*` (1663 passed), and
`test_documentation_links/prose`, `test_assessment_contract`, `test_refusal_codes`, `test_refusals_before_the_nuisance_fit`,
`test_summary_and_message_accuracy` (all passed). `python -m tests.prose --update` left the ledger unchanged.

- B1: `_inference_status(data, estimands=None)` reads the names a call reports; `_retarget_detailed` passes `requested`,
  `_closed_form_only` is a static function of `(data, names)`. Hunt: the same pattern sat in `_apply_range_rule`
  (`self.estimands is None or "all"`), so a `retarget` to `rr` on a default-constructed estimator dropped with a warning.
  It now drops only when the call reports exactly the default names (`_resolved_names`), and raises otherwise.
  `variable_importance.py:290` reads the template's own list for the same fit it then runs: consistent, unchanged.
  W18 (k): `["ey_obs"]` estimator, `retarget(["ey1","ate"])` withholds with `std_error`/`ci`/`pvalue` raising;
  the reverse call keeps the closed form. M22 (restore `self._inference_status(data)` in `_retarget_detailed`): killed by (k) alone.
- M1: W4 (b) now runs on the W1b GLM sample against a test-side IRLS one-step (1e-7). Floor: |one-step - targeted
  value at g*| > 1e-4 (measured gap 1.4e-3), and |one-step - naive| > 1e-3. Narrow M6 (one-step branch of
  `_owner_values` reads the targeted terms): killed by the new test (`0.55358 == 0.55495 +- 1e-7`) and by the
  W1b irls test, both against test-side values.
- m1: W12 upper side with hand-set means (`or` 1.2, `rr` -0.1; a converged sample sits at `1 +- 1e-12`, so a sample
  would decide the test by rounding). M23 (drop `psi < 1.0`): killed. Decision: keep the drop-with-warning for the default
  list and `"all"` (neither names a target; an error on a default fit with one event-free arm would hide the arm means),
  record as plan deviation from 2.3 step 6, tested (names removed, kept estimates equal the explicit fit, warning text).
  M24 (drop condition ignores the call's names): killed by the new retarget test.
- m2: row added to F5 table (heading kept, many anchors); m3: X55 row (d) merged into the table with four cells (the base
  cell says no read source derives it); m4: `settings_refusal` refuses non-default `intermediate_learner` with R4, tested.
- n1: left for E2. n2: left. Skipping the treatment fit for a complete-data `ey_obs` alone made `retarget` from that fit fail
  (`UnfittedPropensity`), and the case (k) retarget needs the mechanism; the code comment says why.
- Another agent's untracked `tests/studies/adaptive_iptw_laws.py` was left alone and not committed.

## 2026-10-22 — stage 3: docs and roadmap (E1-E3, commit 8650f929, pushed)

Checks: `python -m tests.prose` (5 findings fixed by splitting paragraphs; `--update` left `tests/prose-report.md`
unchanged, 9 findings, 0 undecided); `nox -s docs` (`sphinx-build -W`) first failed with one warning, the new page
missing from the toctree; after adding `adaptive-iptw` to `technical-reference/index.md` it passes with no warning
(no offline-intersphinx warning appeared this time); `ruff format .`, `ruff check .`, `mypy` clean; with -n 2:
`test_documentation_{runtime,examples,links,prose,api}`, `test_inference_status_registry`, `test_estimated_weight_status`,
`test_refusal_codes`, `test_refusals`, `test_cluster_status` and the weight tests (3701 + 3147 passed).

Written: `docs/technical-reference/adaptive-iptw.md` (what it solves with a runnable example, estimator and key
kinds, contract, S1-S11 table, inherited conditions, "When an interval is reported" with the four-step derivation,
the H1/H2 table, per-fit status, the "fits those keys on their own" sentence, the three WP302 defects, the
working-paper-only sentence, result surface, D1-D8, validation); `inference.md` (X36 anchor, link to the page, sibling
rows for `estimated_weight_plugin`, `few_cluster_plugin`, `no_cluster_variance_plugin`); `scope-and-refusals.md`
("AdaptiveIPTW refusals", with codes, plus the operation refusals); `natural-extension-verdicts.md` (parts (ag)-(ao)
cover S1-S11, S3 x S5, S9/S11 x S3, S9 x S5, S10 x S5, S10 x S2, S11 x S5 and the one-step form; each says "point
estimate everywhere, interval under H2" or "no interval"; count 32 -> 41); `evidence.md`, `index.md` (matrix row,
toctree), `references.md` (new section with the plan's locators, drtmle permalinks at `538a3a2`; unread notes on both
van der Laan (2014) entries); `methods-learners.md` (method paragraph and a run fence); `capabilities.md`;
`data/weighting.py` (docstring and report text now say the `estimated_weight_plugin` interval is shown and name
AdaptiveIPTW); `tests/unit/test_documentation_runtime.py` (PRELUDES entry for the new page).
Roadmap: BP row and X21 section removed (no other `#x21-adaptive-propensity-iptw` reference existed); F21 gets the shared
term [B] / points-only / X53 (c) sentence and the triage question; X36 retitled "Projected variance for AdaptiveIPTW with
a declared parametric mechanism" (plan n1) with the projected-variance content and a part (b) for `PARAMETER_STATUSES`; X81
parts carry their base result; F5 and X55 (d) were done in the review round. Q26 owner parts X61 (d), X55 (d), X67 (f),
X81 already existed from stage 1.

Decisions: (1) No `validation-grid.md` row and no method-evidence page: `test_method_evidence.py` requires one grid row per
registered study and one study per row, so a row without a study fails; the matrix and `evidence.md` rows say "Python
property evidence, registered study pending". The study agent adds the grid row and the page. (2) The new page claims no
mutation count (the mutation records live outside the repo). (3) The F5 heading is not widened (many anchors); the F5 row
and a sentence carry the AdaptiveIPTW controlled-direct-effect claim. (4) `AdaptiveIPTWMethod` docstring example and the
`study.py` doctest were done in stage 1 and still pass; the example does not fit data, since a fit costs too much for a
fast doctest and the page example carries the fit.

## 2026-10-22 D1 and D2 (Sonnet subagent)

Commits on `claude/project-thread-alognj`: 4dd212ab (study package, design test, descriptions, test_method_evidence classification, driver, README) and a2516393 (property-differential subject and ten clause bindings).

Design test (`tests/unit/test_adaptive_iptw_study_design.py`, 39 tests, all pass). Constants it fixes: R_CAL 2,000 (P(pass) 0.935; 1,800 gives 0.894), R_BIAS 400, R_LADDER 1,000, R_VL 1,200 (spread excludes 1 with 0.961; finite ratio 1.0885), R_RAISED = {m_rate 600, p_rate 600, rm 800}. Sizes verified: N_PD 2,000, N_P 3,000, ladder 500/1,500/4,500, N_M 2,000, N_CN 2,000, N_RM 3,000, N_MA 2,000, N_MA_CF 7,000, N_VL 2,000, N_CL 200, N_C 2,000, N_WT 2,000, N_ST 3,000.
Items that failed at planning values: (1) rm_d displacement 1.11 SD gave P 0.893 at R 400, so the rm scene runs R 800 (0.961); (2) P `rate` b up to 0.126 at n 500 and 0.086 at n 3,000, so p_rate R 600 and ladder R 1,000; (3) law M `rate` ey[low] b -0.198 and ate[low vs high] b -0.196 pass at no R up to 1,600, so both are routed to reporting (`DESIGN_ROUTED`); (4) item 3 as written fails on the Gaussian tail of the quadrature grid (law M min g 0.0021), so the test bounds the expected clipped rows over a whole run (below 1e-3) instead of the grid minimum.
N_MA_CF: 6,500 clears the bare 1.05 threshold (ratio 1.061 at 4 x 1,000 draws), 7,000 clears it with the 0.03 seed margin (1.096). The plan's 7,000 is kept.
Roles: all rows follow the item 2 rule; controls: P wrong (3), VL1 level-set breaking (b -0.697), the seven untargeted necessity arms. No role override.
Necessity rows (displacement, P at declared R): p_ey0 5.31, p_ey1 2.80, p_ate 6.04 (R 600), pd_d 2.12, pd_s 2.45, cn_ey_obs 3.31 (R 400), rm_d 1.11 (R 800, 0.961). All P >= 0.96.

D2 smoke (R = 20 per cell, Python only, 1 process, OMP threads 1): 2,440 property rows, 123 summary cells equal to `STUDY.property_cells`, no failure records, 660 fits in 303 CPU-s. Projection of the full Python run from the declared counts: 3.81 CPU-h property phase + 0.20 primary = 4.0 CPU-h (28,600 fit calls). Largest: wt_known 0.58, st_known 0.50, pd_known four fits 0.91, p_flexible 0.20. Per-cell file: `/home/user/cleverly-beta-plans/X21-d2-smoke-breakdown.csv`.

Checks run: ruff format and ruff check over the tree (clean); mypy (141 files, no issues); design test; test_study_provenance, test_canonical_runner_parity, test_oracle_independence, test_property_loops, test_study_drivers, test_python_phase_failures, test_replication, test_harness_failures, test_canonical_line_endings (1,578 passed, 3 skipped); test_method_evidence selected by -k (517 passed) and TestPropertyDifferential; tests/canonical/property_differential.py -k adaptive_iptw (75 passed). The whole test_method_evidence.py was started and stopped at 49% (no failure) because it ran about 10 minutes per percent.

Deviations: a primary phase (known_arms on PD at R_CAL) that the plan budget does not list; about 14,000 known-g fits instead of 10,000 (the one-step cells need their own fits); simultaneous band over five names (ey0, ey1, ate, rr, or); per-scene R in place of one R_BIAS; law M and the finite laws use the unprojected SD; necessity variance bound assumes independent arms; the `flexible` learner has no computable b; the family-wise all-green probability over about 100 verdict rows is low. Open: R files and the pairing study, the docs page, registration, the declaration commit (D3) and the full run (D4).

## 2026-10-22 Rev3.9: design review fixed (Sonnet subagent)

Commit d8a423e4 on `claude/project-thread-alognj` (pushed). Plan: `X21-plan.md` rev 3.9 (rev 3.8 saved as `_x21_plan_rev38.md`), "Rev3.9" table at the top. Not committed to any repo.

Corrections to the D1/D2 entry above: the claim "no role override" was inexact (the code rule differs from plan item 2; M1 below fixes the plan text and the code). Item 3 budget is 0.01 expected clipped rows (actual at most 1.3e-4), not 1e-3. Fit calls: 30,600 including the 2,000 primary fits; after B1, 30,400 (28,400 property + 2,000 primary), 3.99 CPU-h (breakdown CSV updated: `m_rate` at 400).

- B1: law M `rate` learner is now `ShrunkMultinomial`: `(1 - e) p + e / 3`, `e = 2 n^(-1/3)`. A logit scale has no sum-to-one form on three arms (a renormalised scale couples the arms and breaks the level sets), so the mixture is the level-set-preserving form. `b` is below 1e-3 for all five keys at n = 2,000, 8,000, 32,000 (and 1.1e-5 to 2.9e-5 at 2,000). The untargeted mean is displaced by -0.14 to -0.22 SD, so the zero is the targeting. `m_rate` runs R_BIAS 400; `R_RAISED` = {p_rate 600, rm 800}; `DESIGN_ROUTED` is empty. Real-estimator check: 8 draws of the scene fit and give mean errors within 0.034 of truth.
- M1: role rule in code and plan: middle band positive only with a reachable R (at most 1,600, P >= 0.90) and `|b(4n)| < |b(n)|`. Design test: `trend`, `routed_cells`, a test that every kept middle-band bias row falls, and a mutation control (VL1 `lsb` grows). The P `rate` rows and ladder rungs fall with n and stay positive.
- M2: `RED_READING` (primary, calibration, bias, ladder, necessity, control) and `EXPECTED_CHANCE_REDS` {calibration 2.0, other 1.5, total 3.4} in the runner module and `CONFIGURATION`; the design test recomputes both. Also in the `regenerate.py` docstring and README.
- M3: `regenerate.py` calls `declared_run.run(..., reference=REFERENCE)`. Checked: `--replicates 4 --output <scratch>` runs the smoke form; a declared form without a clean tree and thread variables refuses with the guard text. `pending_reason` carries the placeholder clause.
- m2 descriptions, m5 and m1 in README, m7 exact paired variance in the design test (rm_d 0.999 vs 0.961), n1, n2, n3 done. m3, m4 accepted, no change.

Checks: design test 44 passed; ruff format and check clean; mypy clean (141 files); test_study_provenance, test_canonical_line_endings, test_canonical_runner_parity, test_study_drivers, test_property_loops, test_evidence_property_helpers, test_omitted_variable_plugin_design: 1053 passed, 3 skipped; test_method_evidence selected by -k (incl. TestPropertyDifferential): 523 passed; property_differential.py -k adaptive_iptw: 75 passed.

Run command (after the declaration commit is pushed):
`cd /home/user/cleverly-tmle && export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 && .venv/bin/python tests/canonical/adaptive_iptw/regenerate.py --output /tmp/adaptive-iptw-run-1 --jobs 4 > /tmp/adaptive-iptw-run-1.log 2>&1; echo "exit $?"`
Resume: same commit, same command with a new empty `--output` (e.g. `/tmp/adaptive-iptw-run-2`); checkpoints are in `~/.cache/cleverly/runs/adaptive-iptw/<key>`; `--fresh` discards them; a container that loses `~/.cache` restarts (about 4 CPU-h). Then `.venv/bin/python -m tests.studies.evidence.document --slug adaptive-iptw`.

## Rev4.0 F1 implementation (2026-10-22)

Branch `claude/project-thread-alognj`, commits `2292b2ac` (F1 and review-2 fixes), `b0e50c3b`
(merge of `origin/main` at `cc213462`; X66/X67 moved into X82, so the AdaptiveIPTW `refute` and
`simulated_confounding` refusals now name X82 part I), `53d1d42b` (prose split).

- F1: fold-wise reduced regression on leave-two-folds-out designs, one pooled epsilon, each fold's
  slab tilted along its own covariate from the first step. R21 refuses `cross_fit=True` with
  `n_folds < 3`. Cost `K(K-1)` mechanism fits per factor. In-sample and TMLE/DRTMLE paths
  unchanged; `_nested_column` not edited (X83).
- Helpers: `_nuisance.FoldMechanisms`, `fit_fold_mechanisms`, `NuisanceEstimates.at_fold`;
  `reduced._reduced_column(fold_designs=...)`, `reduced._foldwise_column`; `iptw._tilt_fold_slab`
  (private, per the X83 update).
- Witnesses: `tests/unit/test_adaptive_iptw_foldwise.py` (round-0 invariance, test-side lstsq,
  shipped equals test-side loop, replayed-epsilon grid invariance in every round, KNN
  leave-two-out designs); W17 leave-two-out check.
- Mutations (copied tree, iptw.py sha256 96eda2fd... before and after, logs in
  `/tmp/claude-0/x21/mut/m2_*.log`): pooled design 9 failed; production-covariate tilt 5 failed;
  exact range rule 1 failed; old variable_importance preflight 1 failed.
- Study: rows record `rounds`, `converged`; summary reports `nonconverged_fits`, `max_rounds`
  (reported only; run-1 rows add no column). Saturated-basis wording qualified. Design test 47
  passed. No seed, R, n, margin, law or learner change. Declared study not run.
- Review 2: M1, m1 (margin `tol` x score scale; all-event witness), m2, m3, m4, m5 (fitted
  example), n1-n6 fixed. Plan rows 371 and 376 corrected; Rev4.0 section added.
- MC, shipped code, declared learners (`/tmp/claude-0/x21/diag2/f1_*.summary`): WT estimated
  R=400 std bias 0.012/0.068/0.051; CN R=400 -0.049/-0.018/-0.027/-0.005; MA cross-fitted R=400
  -0.072/-0.071/0.011; WT known R=2000 SE ratio 0.976/1.002/0.986, 99% bootstrap CIs inside
  [0.93, 1.07]. All green.
- Checks: ruff format/check clean, mypy clean, adaptive + DRTMLE + reduced 1036 passed, prose 0
  undecided, ledger unchanged. `nox -s docs`: 59 warnings, all unresolved `python:`/`numpy:`
  intersphinx refs because the proxy blocks docs.python.org and numpy.org; none from this change.
  Full fast suite not completed (4 cores, ~9% in 13 min); a targeted post-merge set ran instead:
  adaptive, outcome-adaptive, DRTMLE, reduced, documentation, method evidence, study provenance,
  refusal, inference-status, variable-importance, simulated-confounding and serialization tests,
  12,314 passed, 590 skipped, 1 failed (the builtin refusal scan, fixed in `9051a9a7`; rerun 71
  passed). Pushed at `9051a9a7`.

## Review 3 fixes (fix3)
- M1: `generate_property_rows` reindexes to `REPLICATE_COLUMNS + CONVERGENCE_COLUMNS`; test in
  `test_adaptive_iptw_study_design.py::TestConvergenceColumnsReachTheOutput` runs the real path at budget 1
  and reads the summary columns. `stamp`, `set_aside`, `reconcile`, `write_rows` accept the columns.
- M2: `iptw.refuse_untrainable_mechanism_pairs` (called from `AdaptiveIPTW._preflight_training_support`,
  after the folds are drawn, before any learner). Refusal type: `DataError`, because the same
  preflight already raises `DataError` for an empty training class (`missing_training_support`). No RM42 code.
  Tests: `tests/unit/test_adaptive_iptw_untrainable.py` (each factor, spy learners, zero fits).
  NOTE for X83: its `refuse_untrainable_leave_two_out` (`_strata.py`, DR-TMLE, arm x observed outcome x
  stratum) is a different predicate; X21's is not copied or imported. X83 may later merge the two.
- m1: `TestNaturalCourseSlabIgnoresItsOwnFold` (foldwise tests). Mutation: natural-course fold slab
  replaced by the production pi; 1 failed (log `/tmp/claude-0/x21/fix3-scratch/mut_nc.log`). iptw.py
  sha256 105aac27... before and after, restored from a verified backup.
- m2: S5 text, verdict part (ak) and plan Rev4.0 row say the finite step history (at most `max_iter`).
- Nits n1, n2, n3 done (docstrings, user-guide cost sentence).

## Registration, step 1: composite_l3 confirmation probe (2026-10-22)

Probe of `bias/ey_low__composite_l3` (run 2: std bias -0.153, 99% interval about [-0.282, -0.023]).
Script `/tmp/claude-0/x21/register-scratch/probe_c_l3.py`, rows `probe_c_l3_rows.csv`, output
`probe_c_l3.out`, both in `/tmp/claude-0/x21/register-scratch`.

- Cell: the study's own scene `c_l3` (law c_l3, n = 2,000, fit `c_l3`: cross-fit, 10 folds,
  `DesignBasisGLM(3)`, oracle `LawTreatment`/`LawResponse`, `G_BOUNDS`, `TOL`, `MAX_ITER`), built
  with `study.draw_frame`, `study.FITS`, `study.truths` and the study's own `_estimate_row`. Run
  from a clean worktree of HEAD (`b1c76209`), 4 workers.
- Seeds: `stream_seed(STUDY, "confirm_probe_sample" | "confirm_probe_fit", "c_l3", r)`. The study
  uses only the labels `property_sample` and `property_fit`. An overlap check of the 8,000 probe
  seeds against the 800 study seeds of the scene found 0 shared values.
- Definition as the study: errors = estimate - truth, SD = `np.std(errors, ddof=1)`, interval =
  Student 99% interval of the mean error, divided by the SD.
- Result, 4,000 draws: mean error -0.000300, SD 0.027231, std bias -0.0110, 99% interval
  [-0.0518, 0.0297]. 0 nonconverged fits, max rounds 7. The interval contains 0 and lies inside
  the margin of 0.25. The run-2 reading (-0.153) is a 2.7-sigma excursion of a 400-draw cell,
  where the SE of a standardized bias is about 0.05. Not a defect suspect; the cell takes an
  owner row (reporting) that cites this probe.

## Registration, steps 2 to 5 (2026-10-22)

Registered `adaptive-iptw` (run 2 is the committed run; no seed, size, margin, law, learner or
verdict logic changed, and no artifact regenerated).

- Owner rows (`red_cells.py` CLAIMS, roadmap "Red-cell owners", generated `red-cells.md`):
  `adaptive-iptw-flexible-learner` (3 rows), `adaptive-iptw-finite-sample` (16 rows: `ate__rate`,
  the 14 necessity rows, and `ey0__known_clustered`) and
  `adaptive-iptw-composite-l3` (1 row, cites the probe: 4,000 fresh draws, -0.011 [-0.052, 0.030]).
  The page counts 20 red cells; 13 are positive reds, which the disposition table holds.
- Evidence page `method-evidence/adaptive-iptw.md` (generated blocks, claims-backed measured table,
  convergence reading from `nonconverged_fits` and `max_rounds`, a "Support label" section),
  validation-grid row, `evidence.md`, technical-reference index row 47, `capabilities.md` and the
  contract page's Validation section moved from "study pending" to Python property evidence with the
  drtmle comparator pending.
- Support rows (`_support_rows.py::_adaptive_iptw_rows`): 21 `AI.*` rows. Known mechanism (7):
  `wald`, plus `band` and `derived` on `AI.known_arms.targeted` only, `derived` on `.one_step`.
  Estimated mechanism (14): `point` only, each with the plug-in diagnostic caveat, the pending
  comparator, the learner limit and the Qr-selection limit; the cross-fitted missing-data rows add
  the open term [B]. `RowCase`s in `support_cases.py` (23 cases, the study's own `FITS` up to the
  classifier). Experimental by design: one-step with an estimated mechanism, a known mechanism in
  sample, a known mechanism with a missing outcome, treatment adjustment, declared-estimated weights,
  fewer than 40 clusters, in-sample natural course, `rr`/`or` with an estimated mechanism.
- Dispositions (`support_dispositions.py`): 13 positive reds. 10 are "supported with a stated limit"
  (`MEASURED_LIMITS` on the row note), 3 flexible-learner cells are "experimental" with a
  `NO_SHORTFALL` reason, because the key cannot read the mechanism learner; the row
  `AI.points.cross_fit` states the limit in its note. `bias` added to the point families of `kinds_of`.
- Decisions to confirm: (1) the committed manifest listed `configuration.replicates` as a per-stream
  dict, which `test_the_manifest_hashes_every_published_result` rejects against the record's 2000.
  Renamed the study's key to `replicates_by_stream` and edited the committed `manifest.json` to
  carry `replicates: 2000` and `replicates_by_stream` (configuration only; no hash, no artifact
  byte changed). (2) Clause bindings moved from the synthetic module to the slug `adaptive-iptw`
  (`SYNTHETIC_MODULES` lost the module; 10 witnesses re-searched on the committed rows, 793
  perturbations, 2,083 s). (3) `AI.known_clustered` is supported with a stated limit (SE ratio
  interval ends at 1.072 against 1.07), the X13-finite-sample precedent.
- X83: not on origin/main at registration (`git grep -i x83 origin/main` finds nothing), so there is
  nothing to compare. `AdaptiveIPTW._preflight_training_support` and `_strata.refuse_untrainable_
  leave_two_out` stay separate predicates; no replacement was attempted.
- Pushed `55476518` (registration commit `358f1e2f`, then merges of origin/main through #393 `03bfe494`).
  Checks: ruff format/check clean, mypy clean, prose 0 undecided (9 judged, ledger unchanged),
  `nox -s docs` only the 19 proxy-blocked `python:` intersphinx warnings (none in touched files),
  test_method_evidence -k adaptive 60 passed, support-row, disposition, red-cell, provenance,
  documentation and adaptive-iptw tests 314 passed after the last merge. The full fast suite was not run.
