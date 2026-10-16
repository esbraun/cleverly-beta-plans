# X40 progress log

Steps B and C of `X40-plan.md` rev 3.1 (part (a) declared support, part (b) declared atoms).
Branch `claude/project-thread-r322db` of `cleverly-tmle`, on top of `05b4355` (bb7a0ce plus X31
head d62c018). Not pushed.

## Commits

| commit | content |
| --- | --- |
| `179859d` | policy layer: `Support`, `Piece(to_atom=)`, `_Branch.lowered` for Shift, Scale, Piecewise and piece branches, `lowered_ratio`, `mixed_ratio`, `branch_ratio`; `MixedDensity`; classifier atom indicators; R-a1, R-a2, R-b1 to R-b4, the seam `_ATOM_CHECK`; support report fields |
| `bf35802` | point fit: `TMLE.fit(treatment_support=, dose_atoms=)`, `CausalData.with_dose_declarations`, `fit_mixed_density`, atom indicators in `treatment_block`, `preflight_point_policies` |
| `b5a943a` | longitudinal fit: mapping `continuous_treatment=`, `dose_atoms=`, `LongitudinalData.with_dose_declarations`/`node_support`/`node_atoms`/`dose_block`, `preflight_declared_doses`, R-b2 per fold in `preflight_mechanism_support`, mixed density per node |
| `5ec911b` | fixture `exact_grid_law` (tests/conftest.py) and its uses |
| `fe13c2d` | oracles (unit grid with the dose 3 declared an atom), `tests/dose_declarations.py`, `tests/unit/test_mtp_declared_support.py` (13 tests), `tests/unit/test_mtp_atoms.py` (64 tests) |
| `87bb0d8` | step D, part (c): `tests/unit/test_classifier_ratio_controls.py` (17 tests), T-c1 to T-c4 and M-c1 to M-c5; no library change |
| `3486b76` | `LongitudinalData.subset` shares `dose_supports` and `dose_atoms` (`_SHARED_FIELDS`); module-scoped `exact_grid_law_module` for the SDR exact-law fixture |

## The seam (test-only)

`cleverly.interventions.policy._ATOM_CHECK` is read once, in `_refuse_undeclared_atoms`, by
module-global lookup. The fixture `exact_grid_law` sets it to `False`. T-s1 is
`test_t_s1_no_public_object_reaches_the_seam`, `test_t_s1_one_reader_in_src` (ast: one load,
one store, no `from ... import _ATOM_CHECK`) and
`test_t_s1_with_the_default_every_exact_grid_law_is_refused`.

## Mutation controls (monkeypatch only; no source file was edited for a mutation)

| id | measured deviation |
| --- | --- |
| M-a1 | T-a3 outcome becomes (inside passes, uniform not refused) = (True, False) |
| M-a2 | the T-a1 policy is no longer refused and reaches the first learner |
| M-b1 | psi unchanged (saturated outcome), curve gap 1.125 (LTMLE) and 1.6 (point) against EXACT 1e-10 |
| M-b2 | psi unchanged, curve gap 2.3e12 (LTMLE) and 1.8e12 (point) |
| M-b3 | point plug-in moves 0.032 (targeted estimate 1.2e-4); LTMLE estimate moves 8.7e-4 |
| M-b4 | point estimate moves 0.064; LTMLE estimate moves 0.060 |
| M-b5 | `Shift(0.5)` fit runs; mean policy ratio 0.611 against 1 |
| M-b6a | witness reaches the learners; estimate misses the declared-atom fit by 1.5e-3 |
| M-b6b | witness reaches the learners (no oracle fit; see deviation 8) |
| M-b6c | witness reaches the learners; estimate misses the all-atom fit (60 atoms) by 1.26e-3 |
| M-b6d | witness reaches the learners (no oracle fit; see deviation 8) |

## Checks

- `ruff format` and `ruff check` over `src` and `tests`: clean. `mypy` (configured): no issues in 114 files.
- Targeted: the 28 modules matching `*mtp*`, `*policy*`, `*density_ratio*`, `*vector*`, `*mixed_node*`, plus the two new modules, all pass, with two exceptions that predate X40 (below).
- 51 further modules that declare a policy or a continuous treatment: 2,753 passed after the fixture fixes.
- Full fast suite (`pytest -q -n 2 --dist loadgroup`) at `fe13c2d`: 47 failed, 19,669 passed, 307 skipped, 39 errors (log `/tmp/claude-0/x40-impl/fast.log`). Against the baseline failure list, 6 were new: 5 SDR exact-law setup errors (module-scoped fixture ran before the function-scoped seam fixture) and `test_ltmle_bootstrap.py::TestTheSubset::test_every_field_has_a_subset_rule`. `3486b76` fixes both (62 passed on the two modules). The other 80 failures are in the baseline too and carry no X40 text: `test_method_evidence.py`, `test_red_cell_ledger.py`, `test_study_provenance.py[vector-mtp]` and `test_canonical_runner_parity.py` (X31's registered `vector-mtp` study, no artifacts yet), and the two `test_vector_mtp_design.py` tests below.

Pre-existing, not caused by X40:

- `tests/unit/test_vector_mtp_design.py::test_the_declared_cells_are_the_cells_a_run_publishes` and `::test_the_preimage_cut_removes_exactly_the_flag_moving_preimage` fail with `TypeError: preimage_cut.<locals>.cut() takes 6 positional arguments but 7 were given`. `joint_density._enumerate` (X31, unchanged here) takes 7 arguments; the test helper in `tests/studies/vector_mtp_properties.py` takes 6.
- `tests/unit/test_longitudinal_mtp_design.py::test_the_continuous_efficiency_bound_has_mean_zero_influence` is OOM-killed in this container (about 10 GB; 400,000-draw quadrature in test code that calls no library code).
- The parent's baseline fast suite ran against the working tree while these edits were made, so its result mixes pre- and post-edit source.

## Deviations from the plan, with reasons

1. **R-b4 remedy on the point fit** reads `dose_atoms=({values})`, not the mapping form, because `TMLE.fit` takes a tuple.
2. **R-b1 scope.** A map with a flat run on the observed frames gets the R-b1 text, with the run's grid points as the interval. A map that is non-monotone without a flat run, or flat only on an X31 counterfactual frame, keeps a separate text ("... by a map that is not strictly monotone there ... (Assumption 4) ...") with X31's conservative-reading note. R-b1 claims an interval of natural mass, which a counterfactual frame does not show; the existing assertion of `tests/unit/test_vector_density_route.py:1527` stays unchanged.
3. **R-b3** is checked on every row at risk; **R-a1** counts the rows at risk that any branch sends outside the support.
4. **R-b2 per fold** runs in `preflight_mechanism_support` on the longitudinal fit (after plan resolution, before any learner) and in `fit_nuisances` before the first learner on the point fit, not in step 1 of plan 3.2. The overall R-b2 check is in step 1.
5. **Vector nodes:** a support or atoms on a vector-node component raise `CapabilityError`, and R-b4 does not run at a mixed-node component. This is re-sync item 2 (step H).
6. **`policy_frame`** gains no atom indicators. The policy maps read the frame; the regressions get the indicators through `history_design`, `outcome_design` and `treatment_block`, from the assigned dose (T-b4, M-b4).
7. **Fixture beyond the six named files.** R-b4 also refuses these grid-dose tests, which now use `exact_grid_law`: `test_longitudinal_mixed_node.py::test_w10_...`, five tests of `test_point_vector_assessment.py`, `test_point_vector_treatment.py::test_h1_...`, `test_shift_fit.py::TestACoarsenedShiftFit`, `test_time_to_event_input.py::test_a_continuous_dose_on_the_long_path_equals_the_wide_held_fit`. No assertion changed.
8. **M-b6 oracles.** The fit-level "misses its declared-atom oracle" runs for (A) and (C). For (B), the all-atom oracle declares about 300 atoms on the density route (about 15 s), and for (D) no moving policy keeps the 200 list atoms on declared atoms. Both keep the control that the witness reaches the learners once the rule is removed.
9. **M-b1, M-b2** move the curve, not psi, on the exact law: the saturated outcome regression makes the targeted estimate the plug-in. **M-b3** is measured on the plug-in for the point fit, because the doubly robust estimate moves only 1.2e-4.
10. **M-b5** is measured by the mean of the policy ratio (a valid ratio has mean one). An oracle "with the atom image declared" needs rows at 3.5, which R-b2 refuses on this law.
11. **T-b6** holds lowered and closed forms to 1e-12 absolute or relative. One of 10^4 rows has ratio 1.85e4 and differs by 3.6e-12 absolute (2e-16 relative).
12. **`_atom_rules`** (with `off=`) and `_atom_rule_flags` were split out of `_refuse_undeclared_atoms`, so T-b8 shows that only its rule fires and M-b6 removes one rule by monkeypatch.
13. **R-b4 runs only for the modified treatment policy classes** on a point fit; other intervention kinds keep their own checks (`test_intervention_kind_refusals.py` witness).
14. **Not done in B and C:** the study-spine fields (`study.py`, re-sync item 3), the validation grid rows, and the docs (`Support` is in `cleverly.interventions.__all__` but not yet in `docs/api/interventions.md` or `object-index.rst`). These belong to steps H and K.

## Step D (part (c))

| id | witness | mutation and measured deviation |
| --- | --- | --- |
| T-c1 | instrumented `fit_learner` and `predict_mean`: no predicted unit is in its model's training rows, at 3 and 5 folds, with and without clusters | M-c1 (a mutant fold loop over stacked rows): leaks > 0 |
| T-c2 | `groups=` at the `fit_learner` call equals the unit or cluster code of every stacked row | M-c2 (the call drops `groups=`): caught |
| T-c3 | integer weights equal the expanded rows (rtol 1e-6, LogisticRegression at tol 1e-12); a (0.25, 0.75) randomizer with a saturated classifier is exact to 1e-12, with unit and W-dependent weights | M-c3 (label-1 blocks weighted as the observed row): 1.75; M-c4 (observation weight dropped from label 1): 0.625 |
| T-c4 | `sum_a g(a\|h) r(a,h) = 1` to 1e-12 on both routes for a support-preserving randomizer; a support-leaving shift reads `1 - g(2\|h)` (gap up to 0.5); `fold_mean_ratio` has one finite entry per fold | M-c5 (label-1 total weight 2): 1.0 |

Deviations in step D: T-c3's weight-equivalence uses a fixed-weight logistic regression rather than a saturated classifier, because a saturated classifier makes the check trivial; T-c4 checks the density route through each branch's closed-form ratio on the exact law, not through a fit. The registered `classifier_split` study pair belongs to step J.

Steps E to H were not started in this session; the next agent starts at step E.

## Note for step J (2026-10-14)

cleverly-tmle #302 (ca535ac9, main) adds the comparator-pending state. For S1/S2 R phases: set pending_reference="<comparator>" and pending_reason="<queue row>" on the StudyRecord, keep the driver Reference, run regenerate with --skip-properties... (see #302). Fast tier asserts the pending state; tests reading reference rows branch on record.comparator_state == "pending". X40 merges on its Python studies alone (Eric rule 2026-10-14 20:16).

## Step E (part (e), longitudinal)

Built on `claude/project-thread-r322db`, six commits after `a33f0f7`:

| commit | content |
| --- | --- |
| `6d966b8` | `interventions/tuning.py`: `DoseQuantile(q)`, `SupportBoundary(learner, q)`, `LinearQuantileRegression(features)`; `Shift`/`Scale` gain `target=` and accept a tuner as `cap`; the tuner fit (HiGHS LP for the linear quantile regression), its influence function (quantile: normal kernel at Silverman's bandwidth; regression: Powell box-kernel J at `h = C n^-1/3`, `C = 0.9 min(sd, IQR/1.34)` of the residuals, fallback `bandwidth="undersmoothed"` halves h), and the kernel `dPhi/dtheta` with the `|e'|` factor; R-e1 to R-e4 with the plan's texts; point `TMLE` refuses a tuned cap; API pages list the three classes |
| `ea83b5e` | `classifier_ratio(assigned_by_fold=)`: fold k's classifier stacks fold k's own assigned doses |
| `3527c1a` | LTMLE and SDR: (e2) population target (plan at θ_n; fold k's training recursion at θ^(−k) (M3); density route reads the fold density at θ_n, classifier route fits at θ^(−k) (N3); curve adds `Σ_t ∂_tΦ_n' IF_t` from outcome probes at the boundary and the last moved dose); (e1) fold average (fold maps on training rows, one fluctuation per fold and node on its own rows, estimate the 1/V mean, curve `n w (D − ψ_v)/(V W_v)`, label `<label>, fold average`) |
| `c98bf66`, `e6a3a30` | `tests/law_q_tuned.py` (law Q oracle, no cleverly import) and `tests/unit/test_mtp_tuned_caps.py` (62 tests) |
| `3415e14` | the fold-output stitch reads a five-entry output as a node with no probes (the cross-fitted MSM mutation control returns that shape) |

| id | witness | mutation |
| --- | --- | --- |
| T-e1 | LTMLE and SDR, two copies of the exact grid law (fold = copy), fold caps fixed at 2 and 3 by monkeypatch: each fold estimate equals its functional (1e-12), its curve the complex-step Gateaux derivative (1e-10), the estimate their mean; fold means differ by 0.065 | M-e1 (fold 1's map in both folds): caught |
| T-e2 | instrumented tuner: each fold cap is the median of its own training rows; each fold fit reads exactly a training mask | M-e2 (full-sample fold tuner): caught |
| T-e3 | each fold's mean score at each node < 1e-10; three distinct ε per node | M-e3 (one pooled ε): fold score > 1e-4 |
| T-e4 | (i) law Q, `DoseQuantile(0.5)`, LQR correct and misspecified (`["W"]` at node 2): pathwise derivative along tilts of W, A1, L2, A2 equals `E[D_Ψ s]` to 1e-6 (residuals about 1e-13); SD ratios 0.75 (quantile), 0.32 (regression), 0.43 (misspecified); (ii) the reported curve equals the TMLE/SDR curve plus the term written longhand (sklearn `QuantileRegressor`, Silverman, Powell), 6 fits | M-e4 oracle (term dropped): gap ≥ 0.027 on the dose paths; M-e4 library (`tuning_term` patched out): caught |
| T-e5 | kernel `∂Φ_n` with oracle m and θ_0, n = 2k to 128k: log-RMSE slope in [−0.6, −0.25] | M-e5 (bandwidth 1.0): slope > −0.1 |
| T-e6 | R-e1 to R-e4 pinned by exact text on LTMLE and SDR with raising learners; R-e2 absent for LQR and on the fold average | |
| T-e7 | instrumented regression, tuner, `branch_ratio`, `classifier_ratio`, SDR `_recursion`: fold k carries θ^(−k), the plan reads θ_n, node 1 regresses node 2's carry marginal; density branches at θ_n; classifier stacks `d_{θ^(−k)}` | M-e7 (training recursion at θ_n), M-e9 (density ratio at θ^(−k)): caught |
| T-e8 | full-refit bootstrap (4 replicates) refits θ in each replicate | M-e8 (θ frozen): caught |

Deviations, with reasons:

1. **Point TMLE is not built.** (e1) and (e2) on the point fit need a resolved policy set threaded through `TMLE.fit` (estimand names, preflight, `fit_nuisances`), outcome probes in `fit_nuisances`, and the term in `targets/base.py` beside `policy_means`, with refusals for `cv_evaluation`, `targeting_scheme="fold"`, strata and DRTMLE. `TMLE(policies=...)` refuses a tuned cap at construction instead ("... does not resolve a tuned cap in this release ...", tested). This is the open item of step E.
2. R-e1 and R-e2 fire when the `DynamicRegimen` is built (as an undeclared `policy_kind` does); R-e3 and R-e4 at the fit, before any learner.
3. T-e5 averages 32 seeds, not 8: over five disjoint 8-seed sets the slope ranged from −0.17 to −0.63; over three 32-seed sets from −0.38 to −0.51. M-e5 keeps 8.
4. T-e3 reads each fold's mean score (sum / fold size), because the solver tolerance leaves sums near 2e-8 at n = 1,500.
5. T-e7's nonzero witness reads the largest gap over folds: a fold whose training median equals the full-sample median has no gap.
6. The oracle check of `∂Φ/∂θ` against a difference of Φ holds 1e-6 (the difference step leaves 1e-8 where a quadrature split moves with θ).
7. A `JointPolicy` component with a tuned cap raises `CapabilityError` (step H). `msm=` and `n_bootstrap` refuse the fold average.
8. The fold-average target is in LTMLE and SDR only.

Checks:

- `ruff format` and `ruff check` over the tree: clean. `mypy`: no issues in 115 files.
- `tests/unit/test_mtp_tuned_caps.py`: 62 passed (about 20 s at `-n 3`).
- The 31 modules matching `*mtp*`, `*policy*`, `*density_ratio*`, `*vector*`, `*mixed_node*`, `*atoms*`, `*declared_support*`, `*classifier_ratio*`: 778 passed (`-n 3`, 6.5 min), before the typing-only edits of `6d966b8`.
- Full fast suite, `-n 2`, on a worktree of `e6a3a30`: 46 failed, 19,775 passed, 307 skipped, 34 errors (52 min). One was new: `test_cross_fitted_longitudinal_msm.py::test_m3_a_fold_targeted_carry_moves_the_stitched_initial_fit`, fixed by `3415e14` (104 passed with the tuned-cap module). The rest carry no X40 text: `test_method_evidence.py` and `test_red_cell_ledger.py` (`vector-mtp` has no artifacts), `test_study_provenance.py[vector-mtp]`, `test_canonical_runner_parity.py`, `test_harness_failures.py[lmtp_vector_adapter.R]` (no file under `tests/canonical` changed), and `test_no_provenance_revision_outlives_the_manifest_it_explains` (in the step B/C baseline).
- `nox -s docs` not run. The prose check has no unjudged finding on `docs/api/interventions.md`, and `--update` changed no ledger row.

## Step E (point)

Commit `dd296c1` "Fit a tuned cap on the point TMLE (X40 part (e))". `TMLE(policies=...)` accepts a `Shift`/`Scale` with a tuned cap; the construction refusal is gone, and so is its test (`test_the_point_fit_refuses_a_tuned_cap` in `tests/unit/test_mtp_tuned_caps.py`), which the task replaces.

| piece | where |
| --- | --- |
| resolution, expansion, curve term, composition refusals | new `src/cleverly/estimators/_tuned_policies.py` (`resolve_point_policies`, `PointTunedPolicies.finish`, `refuse_tuned_compositions`) |
| `PolicySet.component_rows` (n, C), `PolicySet.curve_terms` (n, S); `evaluate_by_classifier(by_fold=)` | `interventions/policy.py` |
| `policy_means(rows=, terms=)`: a component reads only its rows; the term is added per policy | `inference/influence.py`, `TargetContext.policy_rows/policy_terms` |
| outcome probes at `c` and `e` | `fit_nuisances(probe_doses=, policy_by_fold=)` |

Tests: `tests/unit/test_point_tuned_caps.py` (40) on the new oracle `tests/law_q_point.py` (node 1 of law Q, Beta outcome, quadrature). T-e4(i) identity on the W and A paths to 1e-8 (quantile and regression), SD shares 0.71 and 0.43, M-e4; T-e4(ii) longhand term equals `curve_terms` to 1e-8 on five (folds, tuner, route) cases, and dropping it moves only the curve; T-e1/M-e1 exact UNIT grid law; T-e2/M-e2, T-e3/M-e3 (fold scores < 1e-10, three ε), T-e7/M-e7 (classifier stacks per fold, density reads θ_n), T-e8/M-e8, T-e6 (R-e1 to R-e4), and every composition refusal by exact text.

Deviations:

1. (e1) on the point fit is pooled cross-fitting with fold-masked components, not the fold-evaluated route of plan 3.1: `cv_evaluation=True` and `targeting_scheme="fold"` are refused with a tuned cap. The curve on fold k is (W/W_k) w (D − ψ_k), the variance of Hubbard et al. Theorem 1.
2. `∂Φ_n` reads the initial cross-fitted outcome regression at the probes, not the targeted one (first-order equivalent; the longitudinal fits do the same).
3. No `type(estimator) is TMLE` guard: DRTMLE and CTMLE already refuse `policies=` by their own text (tested).
4. A vector treatment, strata, an intermediate, missing data, and resampling on the fold average are refused, not built.

## Step F

Commit `bac504b` "Refuse an undeclared outcome scale under a longitudinal policy (R-f1)". `policy_scale_refusal(outcome)` in `utils/bounds.py` holds the m4 text; `_refuse_undeclared_policy_scale` in `longitudinal/estimator.py` raises `LongitudinalError` before the cross-fitted scale refusal, in sample and cross-fitted. `tests/unit/test_mtp_outcome_bounds.py` (7): R-f1 by exact text on LTMLE and SDR at 1 and 3 folds with raising learners; a binary outcome fits; T-f1 (outcome 1.25 with `q_bounds=(0, 1)` raises in LTMLE, SDR, point in sample and point cross-fitted); M-f1 (clipping scaler) makes all four fit.

**Blocked: the point `TMLE` half of R-f1 is not committed.** Enforced, it failed about 300 tests in 25 modules (full fast suite at `-n 3`: 125 failed, 259 errors, of which all but the `vector-mtp` set carry the R-f1 text). The callers fit `Shift` on `make_shift_dose`, whose outcome is Gaussian (`noise_scale=0.8`) with no known support: `test_shift_fit.py` (16), `test_capability_row_sweep.py` (34), `test_capability_row_predicates.py` (99 errors), `test_intervention_load_diagnostics.py` (45 errors), `test_simulated_confounding*.py`, `test_omitted_variable_refusals.py` (7), `test_oracle_shift.py`, `test_policy_fit.py`, `test_public_api_parity.py`, `test_sensitivity_and_validation.py`, `test_documentation_runtime.py` (`results-assessment.md`, `docs/examples/interventions.ipynb`), and others. `test_shift_fit.py:68-71` already records that this outcome has no support it can truthfully declare. Declaring the sample range plus a margin would contradict the refusal's own sentence, and changing the shipped dataset moves every documented shift result. The longitudinal half broke no test. The removed method is kept at `/tmp/claude-0/x40-impl-f/point-r-f1.py.txt` (condition: policies, scalar continuous dose, not vector, non-binomial outcome, `q_bounds is None` → `CapabilityError(policy_scale_refusal(...))`, called before `_refuse_unbounded_cross_fitted_scale`). Decision needed: a bounded outcome for `make_shift_dose` (and regenerate dependent docs and notebook), or a narrower point rule.

## Step G

Commits `1444133` (code) and `5907cbc` (docs).

- `Interpretation(label, meaning, assumptions, references)` and `Identification.interpretations`, documented under `Parameters`, exported from `cleverly.targets`. `meaning` is an extra field the plan's signature lacks; the summary needs it to say what each number is.
- The point (`ey_policy`, `ate_policy`) and longitudinal MTP records carry "modified treatment policy effect" (strong sequential randomization, Theorem 1 (ii), Assumption 3, Williams & Díaz 2025) and "stochastic intervention (LMTP-SI)" (standard, Theorem 1 (i), Assumption 2). The point readings say the two coincide at one node. `summary()` and `summary_lines()` print both.
- Deviation: each shared `assumptions` tuple keeps one exchangeability line (point: the unchanged "no unmeasured confounding" line; longitudinal: a line that names both forms and points to the readings). Removing it broke `test_t11_a_study_identifies_and_estimates_a_contrast_of_policies` (asserts "Assumption 3" and "LMTP-SI" in the assumptions), and `NO_CONFOUNDING_PREFIX` readers rely on the point line.
- T-d1: `tests/unit/test_mtp_interpretations.py` (6).
- `docs/references.md`: the erratum entry is rewritten per plan 2.6, with the relayed-read note. `python -m tests.prose`: 3 findings, all pre-existing and judged; `--update` changed no ledger row.
- X31's vector-node text is left for step H (plan section 7).

## Checks (steps E point, F, G)

- `ruff format --check` (1125 files) and `ruff check`: clean. `mypy`: no issues in 116 files.
- 37 policy-related modules (`-n 3`, before F/G): 1243 passed.
- Full fast suite (`-n 3`, with the point R-f1 still in): see Step F. Rerun of the 25 failing modules after its removal: 45 failed, 6538 passed, 34 errors, all from `vector-mtp` (no artifacts on this branch; the same set as the step E baseline).
- New modules: `test_point_tuned_caps.py` 40, `test_mtp_outcome_bounds.py` 7, `test_mtp_interpretations.py` 6, all passed.
- `nox -s docs`: 154 warnings, all unresolved intersphinx targets (`python:`, `numpy:`, sklearn glossary), which points to inventories that did not load in this container. None in a docstring this work added.

Next: step H.

## Point R-f1 (task 1 of the step H prompt)

**Stopped, not committed: a registered study uses the shift law.** The work is in `/tmp/claude-0/x40-impl-h/point-r-f1-attempt2.patch` (reverted from the tree). It holds:

- a bounded `make_shift_dose`: `Y` in `SHIFT_DOSE_OUTCOME_SUPPORT = (-2.5, 7.5)`, the same confounding, and exact truths by `scipy` quadrature (`ate` +0.5 capped at 5 = 0.38411816436767743);
- the point R-f1 method with `CapabilityError`, restored from `/tmp/claude-0/point-r-f1.py.txt`;
- dataset tests (`TestTheBoundedShiftDose`: a Gauss-Legendre check to 1e-10, a Monte Carlo check, support and confounding), with the fingerprint `Y` and the truth re-captured (a fixture change from the deliberate API change);
- `q_bounds=SHIFT_DOSE_OUTCOME_SUPPORT` at 10 callers.

`make_shift_dose` itself appears in no registered study. Point R-f1, though, refuses the registered study `shift-policies`: `tests/studies/canonical_shift_policies.py` and `shift_policy_properties.py` fit a point `Shift` on `shift_dgp`'s Gaussian `Y` with no `q_bounds`. `test_oracle_shift.py` fails too (22 tests). The targeted run with R-f1 gave 75 failed and 225 errors, and 299 of them carry the R-f1 text. The dose section of the notebook also cites 120-seed probe results (`reviews/notebook-review/probes/interventions-final/sweep_dose.py`), and those would need a re-run.

Decision needed:

| option | effect |
| --- | --- |
| (a) a bounded `shift_dgp`, then regenerate `shift-policies` | the study's results move. Its R comparator `lmtp_shift` runs locally |
| (b) a narrower point R-f1 | the refusal does not cover the study |
| (c) keep point R-f1 out | the current state |

Not started, because each one depends on the decision: the remaining callers (`test_shift_fit`, `_simulated_confounding_support`, `test_assessment_contract`, `test_causal_study`, `test_intervention_kind_refusals`, `test_shift_ratio_mean`, `test_capability_row_*`), the notebook re-execution and the `results-assessment.md` example. Known issue in the patch: the Gaussian latent perturbation of simulated confounding pushes a bounded `Y` outside `q_bounds`.

## Step H

Commits:

- `8683a5f`: the study spine carries the declared dose support and atoms. `PointTreatment`, `TimeToEvent` and `LongPanel` gain `treatment_support` and `dose_atoms`. `LongitudinalTreatment` takes the mapping form of `continuous_treatment` and gains a `dose_atoms` mapping. Tests: `tests/unit/test_mtp_spine_declarations.py` (8).
- `6f49bb0`: the vector-node identification text, with the two readings of part (d), in `point-treatment-tmle.md` and `longitudinal-tmle.md`. T-d1 gains the point-vector and mixed-node parametrizations (`test_mtp_interpretations.py`, 10).
- `67df464`: a declared support for each continuous component of a vector node. This lifts the `CapabilityError` in `with_dose_declarations` (point and longitudinal) for supports. The support reads the chain-rule conditioning set: the history, the categorical components, and the earlier doses in column order. R-a2 checks the natural values. R-a1 checks each branch at the components that branch assigns (Díaz et al. 2023, Assumption 1, on the vector). The point fit checks before any learner (`preflight_vector_policies`), and the longitudinal fit checks in `_resolve_mtp_node`. Tests: `tests/unit/test_mtp_vector_support.py` (12). Witness (i): set the flag on and shift the dose; it passes. Witness (ii): set the flag off; it is refused at node `D`. Mutation M reads the support at the natural flag and reverses both witnesses, at the point vector and at the mixed node. A non-binding support gives bit-identical estimates on both exact mixed laws. The tests also cover the spine and the declaration refusals. Docs: a row each in `point-treatment-tmle.md`, `longitudinal-tmle.md` and `scope-and-refusals.md`.

Not done (remaining):

- Atoms on a component: still `CapabilityError`, with the reason in the text. The joint density evaluator builds each dose factor against Lebesgue measure only.
- The atom-image and tie checks on every counterfactual frame.
- Tuned caps inside `JointPolicy` components: the existing refusal stays (`policy.py`, about line 986).
- `ModelSpec.ratio` and the remaining study spine fields.
- T-r1 `vector-mtp`: this branch has no `vector-mtp` artifacts.

Deviation: mypy found argument-type errors in `8683a5f`'s spine helpers. The component commit fixes them.

## Checks (step H)

- `ruff format` (1133 files, unchanged) and `ruff check`: clean. `mypy`: no issues in 117 files.
- 43 MTP, policy, vector, mixed-node, density-ratio, atoms, shift, dataset and spine modules (`-n 3`): 1208 passed, 1 failed. The failure is the known worker crash (OOM) in `test_longitudinal_mtp_design.py::test_the_continuous_efficiency_bound_has_mean_zero_influence`.
- Full fast suite (`-n 3 --dist loadgroup`, after `67df464`): 38 failed, 34 errors, 20069 passed, 310 skipped. None is caused by step H:
  - `vector-mtp` has no artifacts on this branch: `test_method_evidence` and `test_red_cell_ledger` (all errors and failures), `test_study_provenance[vector-mtp]`, `test_canonical_runner_parity[vector_mtp_runner.R]` and `test_harness_failures[lmtp_vector_adapter.R]`.
  - `test_package_metadata`: the environment's installed metadata says 0.1.2, but the runtime is 0.1.3.
  - `test_point_tuned_caps[CTMLE]` (from `dd296c1`): the merge `c2c80a9` brought in an earlier CTMLE refusal ("CTMLE and policies= are not combined", `ctmle.py:500`, from `e9a5ad8`). The step H commits do not touch `ctmle.py`. The test's expected text needs updating (not done here).
- `python -m tests.prose`: 3 findings, all pre-existing. `--update` changed no ledger row.
- `nox -s docs`: 170 warnings, all unresolved intersphinx labels and glossary terms (`python:`, `numpy:`). The inventories do not load in this container. The count was 154 before; the new `Parameters` entries (`mapping`, `sequence`) add the rest.

## Pending decision: point R-f1 (2026-10-15)

The coordinator sent the decision to Eric. Until he answers, the work follows the recommended option. A point MTP fit keeps the shipped sample-range scale, which the `shift-policies` study validates, and point R-f1 does not ship. `make_shift_dose` and `shift_dgp` stay unchanged. The saved patch is at `reviews/x40/impl/` in this repo. The longitudinal R-f1 (`bac504b`) stays.

## Step H, part 2

Commits: `f3429bb` (the CTMLE test text) and `77e0e6d` (vector R-b4, the spine witness, docs).

| item | outcome | evidence |
| --- | --- | --- |
| R-b4 at each dose of a vector | shipped. The point preflight (`preflight_vector_policies`) and the longitudinal preflight (`preflight_declared_doses`, mixed nodes) run `refuse_component_atoms` wherever some policy moves any component (`joint_policy_moves`). A moved flag counts, because it evaluates each dose factor at a counterfactual cell. The refusal names the categorical coding as the remedy | `tests/unit/test_mtp_vector_support.py`: a gridded dose is refused under a dose move and under a flag move, at a point vector and at a mixed node. The controls: the natural course, an unrounded dose, and the mutation `_ATOM_CHECK = False` each reach the learners |
| declared atoms at a dose of a vector | stays refused (`CapabilityError`), with the reason in the text | The plan lists this item (X40-plan.md:925-926: "the factor `g_k` becomes mixed on the density route; the stacked design gains component indicators"). Section 2.3 derives the mixed law for a dose of one column only, and `joint_density._enumerate` has no atom terms. **Deviation, for the parent**: building it needs mixed factors in the chain-rule evaluator, atom indicators for each component in the stacked design, and R-b1/R-b2/R-b3 for each component. That is a part of its own, not a re-sync |
| atom-image check on counterfactual frames | moot while atoms at a vector are refused: no declared atom exists to check | (above) |
| tie check on counterfactual frames | already covered. On the observed frame, `_continuous_component` runs `check_continuous_policy`, which includes `_check_ties`. On each counterfactual frame, `_check_monotone(note=_COUNTERFACTUAL_FRAMES)` refuses a flat map. The tie rule counts observed doses, so a counterfactual frame, which holds none, cannot apply it | `test_vector_density_route.py::test_a_map_flat_only_on_a_counterfactual_frame_names_the_conservative_reading` (X31) |
| declared support on counterfactual frames | no refusal needed, with the reason in the `check_component_supports` docstring. The formula evaluates the observed vector there, and R-a2 puts that vector inside its support. A preimage outside its frame's support has true density zero | (docstring) |
| tuned caps inside `JointPolicy` | the refusal stays (`policy.py`, in the `JointPolicy` branch of `refuse_policy_declarations`) | The plan lists the item (X40-plan.md:927), but sections 2.4 and 2.5 derive the derivative term `∂Φ/∂θ` for a node of one dose only (`g(e | W)`, `Q̄(c, W)`). A component's cap reads the component's law given the others and the assigned cell, and the plan gives no curve for that. Missing theory blocks this claim only |
| `ModelSpec.ratio` and the spine | `ModelSpec.ratio` came with X31 (`methods.py:166`). The plan adds nothing to `ModelSpec` (X40-plan.md:471). The spine fields shipped in `8683a5f` and `67df464` | new `test_the_spine_routes_ratio_and_the_component_checks[classifier, density]`: R-a1 and R-b4 through `CausalStudy.estimate(ratio=...)`, before any learner |
| `test_point_tuned_caps[CTMLE]` | expected text updated to "CTMLE and policies= are not combined". This refusal is the right one to fire first, not a masking bug. `ctmle.py` checks `policies=` before the dose refusal on purpose (the `_POLICIES_REFUSAL` comment): the dose refusal would give the wrong reason for a shift on a binary column. A tuned-cap fit always declares `policies=` | `f3429bb` |
| T-r1 `vector-mtp` | pending. `origin/claude/project-thread-11hqi6` (head `beb4fff`) is already merged into this branch, and it holds no `vector-mtp` results or manifest, only the scaffold (`tests/canonical/vector_mtp/regenerate.py`, the runners and the study modules) | `git ls-tree` of that branch |

Fixture change (deliberate API change): eleven X31 test modules on the grid mixed laws (doses on {0, 1, 2}) now set `pytest.mark.usefixtures("exact_grid_law")` module-wide, as the scalar exact tests do (X40-plan.md:515). Those modules are `test_point_vector_{treatment,mutations,coarsened,assessment}`, `test_longitudinal_mixed_node{,_mutations}`, `test_vector_{density_route,density_mutations,component_randomizer,simulated_confounding,study_spine}`. Two bit-identity tests in `test_mtp_vector_support.py` also set it. The fixture turns off R-b4 only. No assertion changed.

Checks (part 2): `ruff format` (1133 files, unchanged) and `ruff check`: clean. `mypy`: no issues in 117 files. The 44 MTP, policy, vector, mixed-node, density-ratio, atoms, shift, dataset, spine and tuned-cap modules at `-n 3`: 1253 passed, 1 failed. The failure is the known worker crash (out of memory) in `test_longitudinal_mtp_design`. `test_documentation_runtime`, `test_documentation_api`, `test_vector_mtp_design` and `test_mtp_atoms`: 318 passed. `python -m tests.prose`: the 3 old findings, no ledger change.

## Decision (Eric, 2026-10-15 05:07)

Point R-f1 stays out: point MTP fits keep the sample-range scale validated by the shift-policies study. The docs say point fits use the sample range and that a revenue-like outcome should declare q_bounds. The saved attempt is reviews/x40/impl/.

## Review remediation 1

Findings B1, M1, M2, M3 and minors m1 to m6 of `X40-impl-review.md`. M4 and M5 are not in this
round. Branch `claude/project-thread-r322db`; reviewer probes in `reviews/x40/impl-review/`.

| finding | commit | fix | test | before / after |
| --- | --- | --- | --- | --- |
| B1 | `48807eaf` | **Derived, not refused.** The projection's estimating equation is stacked over cells, so its curve is linear in each cell's curve. Each cell's weighted tuner term (`tuning_term`) joins the bracket, on the targeted (`_influence`) and SDR (`project_sdr_cells`) paths. The stacked fluctuation now carries each tuned cell's probes (`_stacked_arms`). Other consumers that rebuild a curve: `_cell_fit` (now stores the term); `validation/longitudinal.py:721` is a remainder diagnostic, left | `test_b1_*` in `test_mtp_tuned_caps.py`: intercept MSM equals the plain fit's estimate and curve (LTMLE, SDR, both tuners); curve moves when the term is dropped; SE against `LawQ.efficient_sd` (new, `tests/law_q_tuned.py`) with HGB regressions at n = 8,000 | `msm_probe.py` SE 0.0088 (term dropped) to 0.0109 (= plain fit). Oracle SE 0.00591; MSM SE 0.00602 |
| M1 | `79aa6b65` | Oracles take a `factor` (edge `c/f`, induced density `g(a/f)/f`, slope `1/f`) in `law_q_tuned.py` and `law_q_point.py`. Tuned `Scale(0.5)` at the 0.3 quantile and at a linear quantile fit | T-e4 (i) pathwise vs pairing, M-e4, longhand (ii) with its own slope, library `tuning_derivatives` and SE vs oracle, point term spread vs oracle; fit-level derivative check for the Shift too (m3) | plugin `slope`: 101 passed to 9 failed (5 longitudinal, 4 point) |
| M2 | `2889535a` | New `test_mtp_tuned_compositions.py` (22 tests), longhand with written-out weighted quantile and bandwidth, at-risk share, at-risk rows. All compositions work; none needed a library change. Weights, censoring (pi about 0.7), clusters (grouped training folds, cluster-robust variance with the term), survival horizon before a tuned node (`step is None`), competing risks, truncation replay (with and without an atom node), `dumps`/`loads` with `Support` and atoms. Linear-program tie rows (residual 0 to rounding) are excluded from the regression comparisons | as listed | plugin `share`: old modules 101 passed; with the new module 7 failed. Dropping weights from the tuner fails the weighted longhand |
| M3 | `6b83f20c` | Refused, both targets, point and longitudinal, before any learner: `tuning.tuned_cap_at_atoms` names the missing step (quantile locally constant inside an atom's jump, not differentiable at its edge, no density at the cap). The plan derives the mixed law for a known map only | `test_m3_*` in both tuned modules, exact text; an atom at another node does not refuse | `atom_tuned_probe.py`: fit ran, se 0.0029 to CapabilityError |
| m1 | `56a03fb4` | Witness only | `test_m1_*` in `test_mtp_atoms.py`: logistic learner, 40% atom at 3 | atom ratio 1.495 with the indicator (truth 1.512), 1.149 without; plugin `noind` 81 passed to 1 failed |
| m2 | `91a98cf7`, `705157d2` | `_fit_nuisances` runs `preflight_point_policies` on the expanded policies and each fold's policies after the tuners resolve | `test_m2_*` in `test_point_tuned_caps.py` | fold cap 50 against support 3: learner reached to R-a1 refusal before any learner. **Deviation**: a quantile cap stays in the recorded range, so a data-driven fold-only violation needs an extrapolating boundary and I could not build one deterministically; the test fixes the fold's cap by monkeypatch |
| m3 | `9074a8ee` | Condition (consistent outcome regression near the boundary) in `Shift.target` and the `tuning` module docstring. Docs page left to the docs step | fit-level derivative check is in M1 | |
| m4 | `8d0b4fff` | (B) oracle comparison added with a policy moving [5.0, 5.4) by 0.2 (images all recorded); (D) keeps its exemption | `test_m_b6_without_its_rule_the_fit_misses_its_declared_atom_oracle[B]` | about 9 s |
| m5 | `110c7d9a` | All `X40-plan.md` / "X40 plan section" citations removed from `src`; `scope-and-refusals.md` no longer says "R-b4" | `git grep` finds none | 25 lines to 0 |
| m6 | `342ab324` | `Support` and `Interpretation` on `docs/api/interventions.md`, `estimands.md`, `object-index.rst` | `test_documentation_api.py` 147 passed | |

Not run: `nox -s docs` (no Sphinx build after the API-page edit; the autosummary entries are the
only risk).

## Review remediation 2

Findings M4 and M5 of `X40-impl-review.md`. Branch `claude/project-thread-r322db`, commits
`279f29a8` and `162f692c` (M4), and `87b081eb` and `e51302d8` (M5). Nothing pushed.

| finding | fix | tests | before / after |
| --- | --- | --- | --- |
| M4 | `dose_atoms={component: (...)}` on a point vector and on a mixed node (`CausalData`, `LongitudinalData`, `PointTreatment`, the spine). `joint_density`: each dose with atoms has a mixed factor, `p_kj` (a multinomial "which atom, or none" on the chain-rule design) at an atom and `(1 - sum p) f_k` elsewhere, with `f_k` fitted on the non-atom rows. The enumeration adds one path per atom (`_atom_paths`, Jacobian 1); at an atom value, smooth and identity pieces add no mass. R-b3 on the observed frame (`check_continuous_policy(atoms=)`) and on every counterfactual frame (`_atom_paths`, conservative text). R-b2 overall, per training fold, and on the density route per categorical cell (`check_component_atoms`). R-b4 excludes declared atoms, and its remedy now names `dose_atoms={'D': (...)}`. `atom_block` is the one source of atom indicators in every design (outcome, history, stacked classifier, joint-density conditioning) | `tests/unit/test_mtp_component_atoms.py` (39), oracle `tests/discrete_law_vector_atoms.py`: T-b1 exact (≤1e-10) on both routes for TMLE, LTMLE, SDR, six plans, with nonzero witnesses (atom ratio 3, flag-gated atom move); every grid dose declared an atom is exact for all six geometric plans; a collapse to an atom is exact on the classifier route; M-b1 (no atom paths) and M-b2 (continuous density at atoms) each move the fit by more than 1e-3; R-b3 observed, R-b3 counterfactual (frame `W=1, F=0` held by no row) with its mutation; R-b2 overall, per fold and per cell; designs; spine; T-b6 pins at rtol 1e-12 (18 fits recorded before the change) | M-b1, M-b2: exact to caught. Counterfactual R-b3 mutation: refused to learner reached |
| M5 | `tuned_component` and `component_source` (policy), `_tuner_source` (regimen): the tuner of a dose component fits its natural dose on the frame its map reads, in sample, per fold, and as fold maps. Probes are the full assigned vector with the component set to `c` and `e` (`outcome_design(component=)`), and the kernel reads the component's natural dose (`tuned_dose`). The classifier route stacks fold maps at a mixed node. The fold-average density route stitches each fold's joint density. SDR refits a fold's joint density under the map at `theta_n` (`_mixed_numerator`). Refused with texts: a randomizer with a tuned component, two tuned components at a node, a tuned component with atoms (M3 kept), a tuner feature the map may not read, and a point vector (the message names LTMLE at one mixed node) | `tests/unit/test_mtp_tuned_components.py` (43), oracle `tests/law_q_vector.py` (law Q with a flag `F2` at node 2, set to 1 by the policy): oracle derivative vs finite difference (1e-6); T-e4 (i) on five tilts, quantile and regression, plus Scale (1e-6); M-e4 (no term, or a natural-flag derivative) fails; T-e4 (ii) longhand for LTMLE and SDR, both routes, Shift and Scale; probes equal the observed design with flag 1 and the dose set, and a natural-flag probe mutation fails and moves the derivative; HGB derivative at n = 8,000 within 0.15 relative (measured 0.056, 0.058); T-e7 and M-e7 on both routes; SDR fold density at `theta_n`; T-e1 exact fold average at two mixed nodes of the grid law (LTMLE, SDR, both routes) and M-e1 | M-e4 at the oracle: the a2 path gap 1.3e-3 to 5e-3 with the natural flag; probe mutation: check fails, derivative moves |

Not built, with the reason (updated by the follow-up below):

- `Piece(..., to_atom=)` at a vector dose other than the last, on the density route, stays refused (`collapse_refusal`). The mass the piece sends to an atom integrates every later factor over the interval, because each later factor conditions on the collapsed dose. That is an integral of a learned regression over a continuous conditioning variable, not a finite sum over preimages, so the route would need quadrature (an approximation). The classifier route fits it (T-b1 above). The last-dose case is built (follow-up, row 4).

Deliberate test updates (API changes): the old refusals of vector atoms in `test_mtp_atoms.py` and `test_mtp_vector_support.py` now test acceptance; the R-b4 remedy assertion names `dose_atoms={'D': (`; the source-text mutations M10 (`test_vector_density_mutations.py`) and M7 (`test_longitudinal_mixed_node_mutations.py`) match the renamed source, with the same mutation.

Checks: `ruff format` (1138 files unchanged) and `ruff check`: clean. `mypy`: no issues in 117 files. The 36 MTP, vector, mixed-node, atom, tuned, classifier-ratio, density-ratio and serialization modules plus `test_documentation_api` and `test_study_provenance` at `-n 3` with the OOM test deselected: 1178 passed, 2 failed. One was the M7 text mutation, fixed and rerun. The other, `test_study_provenance[vector-mtp]`, fails at the base commit too: `tests/canonical/vector_mtp/manifest.json` does not exist (T-r1 pending). `python -m tests.prose`: no ledger change.

Docs build: `sphinx-build -W --keep-going` from the venv. It exits 1 with 171 warnings, and
every one is an unresolved intersphinx reference (`python:`, `numpy:array_like`, sklearn
glossary terms), because the inventories are unreachable from this container. No numpydoc or
autodoc warning appeared.

### Follow-up: the refused compositions, built

Commits `2e38bfc1`, `b38025e8`, `aa396939`, `5bb4c6b5` on the same branch. Not pushed.

| item | fix | tests | before / after |
| --- | --- | --- | --- |
| two tuned components at one node | `tuned_components` (policy) returns one `TunedSlot` per branch and component; `tuned_maps` groups them by component and object, one tuner per map. The regimen fits each map on its component frame; `with_resolved_component` replaces cumulatively, in every branch. A node regression predicts two probes per slot (`_probe_slots`; keys `probe_{2i}`, `probe_{2i+1}`; fluctuation keys `_probe_arms(width)`). SDR blanks and stitches `2S` columns and refits a node once; MSM stacks the widest set. `tuning_term` sums one Leibniz term per slot (linearity) | `tests/law_v_joint.py` (law V, one node `(F, A, B)`, B's law and tuner read the natural A). `tests/unit/test_mtp_joint_tuning.py`: oracle derivative vs finite difference in theta (1e-6); T-e4 (i) four tilts, quantile and regression (1e-6); each term norm > 1e-2; dropping A's term fails path a, B's fails path b. T-e4 (ii) longhand on LTMLE and SDR, both routes; each dose's probes read the other dose as assigned (mutation: the natural other dose fails the check and moves the derivative); dropping either slot in the library fails the longhand; each fold's plan holds both maps at its training median, on both targets | dropped term: identity gap > 1e-4 (measured about 2e-2 on paths a and b); library slot drop: caught |
| randomizer with a tuned component | the randomizer refusal removed; a map that several branches share is one tuner with one slot per branch, weight `p_b`, probes at branch `b`'s assigned vector (`outcome_design(arm=b)`) | law V branches x (0.6, F=1) and y (0.4, F=0): T-e4 (i) four tilts, both tuners; each branch term nonzero; skip x, skip y and unweighted each fail path a. Library: longhand weighted terms on five routes; the mutations (unweighted, drop x, drop y) fail it; branch probes read flags 1 and 0 (mutation: every slot at branch 0 fails); fold maps in both branches. HGB at n = 8,000: estimated terms within 0.15 of the oracle (measured 0.036 to 0.087 for two doses, 0.014 to 0.034 randomized); the mutated randomizer terms differ by > 0.3 (measured 0.47 to 2.0) | each mutation: exact to caught |
| tuned cap at a point vector | `resolve_point_policies` and `in_sample_policies` resolve the JointPolicy tuned maps on the component frame (`_source`; `_fitted` refuses a forbidden read), cumulatively per fold. `PointTuning` gains `key`, `column` and `slots` (each branch's assigned vector at theta_n); `probe_values` sets the component; `finish` sums the weighted slot terms. `refuse_tuned_compositions` admits a vector and refuses a tuned categorical component, atoms on the tuned dose, and two targets in one policy. `PolicySet._evaluate_vector` stacks fold maps (`by_fold`). `point_tuned_component_refusal` removed | `tests/unit/test_point_tuned_components.py` (26): T-e4 (i) on law V's point policy, four tilts; M-e4 (no term, natural flag) fails. T-e4 (ii) longhand on five route, fold and tuner cases, and the kept-minus-dropped curve equals the term; the probes are the natural vector with F=1 and A set (mutation: the natural flag fails and, with a quadratic outcome model, moves the term); HGB n = 8,000 term within 0.15 (measured 0.059, 0.032); T-e7: the classifier stacks the fold medians, and M-e7 (`by_fold=None`) fails; T-e2 fold-average components; two doses and a randomizer at the point, longhand; the refusals | M-e7: check passes to fails |
| last-dose collapse on the density route | exact, so built. At the last dose in column and policy order, `_collapse_paths` adds one path per bin with weight the overlap length of `I(h)` and the bin, read at an interior non-atom point: the integral of the piecewise-constant density, a finite sum. Atoms inside `I` reach the atom by `_atom_paths`. Refused: a collapse at an earlier dose (the text now names the last-dose case) and a categorical map that reads the collapsed dose (`_collapsed_image`) | geometric atom law, label "collapse last dose" (`[1.5, 6)` of D2 to the atom 8; the interval is the union of two bins): exact (1e-10) for TMLE, LTMLE and SDR on both routes; the truth differs from natural by > 1e-3; the mutations (no interval mass, density read as a mass) each move the fit by > 1e-4; both refusals | mutations: exact to caught |

Deliberate test updates: the M5 refusal tests for a randomizer, two tuned components and a point vector are removed (the compositions are built); the M5 probe keys are `probe_0` and `probe_1`; the M14 source-text anchors (`test_vector_density_mutations.py`) follow the four-element path tuple, with the same mutation.

Still refused: the density-route collapse at a dose that later factors condition on (quadrature would approximate).


## Sync with X31 at cd0ce9a9 (main a80087b5, RM42a), 2026-10-15

Merge 6b109d51; refusal codes e8566a40. Open for step K: tuned cap with declared atoms (3 sites), strata, missing data and an intermediate are coded IMPLEMENTATION_GAP with roadmap="X40". They need a durable roadmap row (F or X id) before X40 leaves docs/roadmap.md, or test_refusal_codes fails. R-e2 is coded INFERENCE_GAP.
