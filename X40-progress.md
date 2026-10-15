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
