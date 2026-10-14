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
