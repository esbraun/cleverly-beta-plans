# X75 implementation review 2 (narrow re-check)

Diff `4acd4a9...63e771e` on `claude/project-thread-8g37jr` (one commit, "X75: remediate
implementation review 1"), read against `impl-review.md` and plan rev 5, sections 3 and 6.

**Verdict: clean.** The one new finding is a minor test gap and does not block merge.

Counts: blocker 0, major 0, minor 1, nit 0.

## Checks run

- These test files pass, 991 tests: the changed and new unit files (`test_tuned_support_keys`,
  `test_support_rows`, `test_fitted_policy`, `test_hazard_refusals`, `test_mtp_tuned_caps`,
  `test_mtp_tuned_components`, `test_simulated_confounding_tuned`), and the hand-built key files
  `test_support_key` and `test_known_node_support_keys`.
- The sweep tests pass, 287 tests: `test_capability_row_sweep` and `test_plotting_result_matrix`
  with `-k "tuned or fitted or coverage"`, and `test_sweep_coverage`.
- Ruff check and format pass on the touched files, and mypy passes on the three touched source
  modules.

## Per-finding check

| finding | fix correct and complete | new defect |
| --- | --- | --- |
| IR1-1 | Yes. `estimator.py:6641-6645` passes `tuned_cap=any(plan.tuning ...)`, `tuned_atoms=...` and `fitted_policy=declares_fitted(...)`. `plan.tuning` holds the tuned `NodeTuning`s on both the population and the stitched fold-average plans (`regimen.py:1694`, `1865`). A `FittedPolicy` node adds none, so a fitted-only regimen keys `tuned_cap=False`. Probe: `ltmle_fitted` gives `{tuned_cap: False, fitted_policy: True}` and reads `experimental`. The IR1-1 input (a fitted node at node 1 only, 3 folds) reads `experimental` too, and so does `SDR` with fitted nodes. `test_tuned_support_keys.py` reads the key the fit itself builds, so the gate that passed for the wrong reason is closed. | no finding |
| IR1-2 | Yes. The point key (`_support.py:1327-1335`) checks the moved map's dose atoms, or its component's atoms at a vector. The longitudinal key (`_support.py:1557`) and `_x33_options` (`_support_rows.py:4318`, `4339`) list `tuned_atoms` in the same order as `longitudinal_key`. The support-row control gains it. The value comes from `NodeTuning.atoms` (`_tuned_atoms(data, time, component)`), so it is set per tuned dose or component. | no finding (see the support-label checks below) |
| IR1-3 | Yes. T75-a7 now asserts `(atom, image) == (0, 1)`, the dose column, `moved - held > 0` on every atom row, and the term longhand at `rtol=1e-8`. Mutation, applied to a copy of `src` loaded through `PYTHONPATH`: swapping `moved`/`held` at `sequential.py:4877-4878` fails both the LTMLE and SDR cases on the `jump > 0` assertion. Swapping `atom=`/`image=` at `4875-4876` fails both on the materiality assertion. The clean tree passes both. | no finding |
| IR1-4 | Mostly. The stratum cells (the two strata and `stratum caps`) are each compared with an independent complete refit, at `abs=1e-12`. The F12 refusal without `observation_reads=` is pinned before any draw. The missing-outcome cell asserts only `complete`, cell 0 and a nonzero displacement, not equality with a refit (IR2-1). I checked by hand that its cells do equal complete refits (difference 0.0 on all three moved cells). | IR2-1 (minor) |
| IR1-5 | Yes. `longitudinal-tmle.md:911` now says that boundary shares are reported without a warning. | no finding |
| IR1-6 | Yes. The R75-3 row is added, and the lead sentence names the `DataError`. The row's text matches `_refuse_index_atom` (`tuning.py:655-671`): more touching rows than coefficients, with the same three alternatives. | no finding |
| IR1-7 | Yes. `tuning.py:1306-1310` names `FittedPolicy(name, fit=..., target='fold_average')`, the pinned `R_E3` text follows, and the scope row follows. | no finding |
| IR1-8 | Yes. `_moved_atom_columns` (`_simulated_confounding_request.py:1662-1669`) refuses only a moved component that declares atoms at a vector, and the scalar dose keeps its old behaviour. The unit test covers a grid that moves `B` only and one that moves both components. | no finding |
| IR1-9 | Yes. H16 with a fitted node pins its full text and `API_REDIRECTION`. The fitted node under `msm=` pins `DIFFERENT_ESTIMAND`. Both use `_Raises` learners, so both run before any learner. | no finding |
| IR1-10 | Yes. The longitudinal R75-4 alternative (`estimator.py:7090-7095`) branches on `tuned_maps`. The `msm=` alternative (`9608`) branches on `plan.tuning`; it runs on the resolved plans (`7117`), so `plan.tuning` is populated there. The point bootstrap alternative (`_tuned_policies.py:238-240`) branches on `has_tuned`. Probe: a tuned fold-average regimen still offers `target='population'` under both `msm=` and `repeats=2`, and a fitted policy is not offered it. | no finding |
| IR1-11 | Not changed. This was an optional nit, and leaving it is acceptable. | no finding |
| IR1-12 | Yes. `omitted_variable.py:544` now reads "fitted". | no finding |

## Support labels (targeted re-check)

The probe scripts are in
`/tmp/claude-0/-home-user/3edfca6e-3a55-538c-b164-d8ff4bc69bd8/scratchpad/review2/`
(`probe_g41.py`, `probe_kinds.py`).

1. **Every G41 row still matches its own mtp-tuning fits: no finding.** Each of the 8 mtp-tuning
   configurations was run through `support_cases.capture` with the study's own fit functions:
   the 2 scenarios and the 6 `CALIBRATION_LABELS`, which include the two fold-average cells that
   `support_cases` does not list. Each keys `tuned_cap=True, tuned_atoms=False,
   fitted_policy=False`, and each classifies to its own row as `supported`:
   - `population_quantile_ltmle`, `population_dose_quantile_tau2` and
     `population_quantile_regression_tau2` go to `G41.ltmle`.
   - `population_quantile_sdr` goes to `G41.sdr`.
   - `population_dose_quantile_crossfit_tau2`, `fold_average_dose_quantile_tau2` and
     `fold_average_quantile_regression_tau2` go to `G41.ltmle_cross_fitted`.
   - The classifier cell goes to `G41.ltmle_cross_fitted_classifier`.
2. **No unmeasured X75 composition reads `supported`: no finding.** All 10 kinds in
   `_tuned_sweep_kinds.FITS` read only `experimental`. The point kinds key `tuned_cap`, plus
   `tuned_atoms` at atoms and `fitted_policy` alone for `shift+fitted`. `ltmle_tuned_atoms` keys
   `tuned_atoms=True`, and `ltmle_fitted` keys `fitted_policy=True, tuned_cap=False`.
   `ltmle_fold_average_stopping` and `ltmle_tuned_repeats` keep the G41 options but leave G41 on
   the stopping and repeats axes. Further compositions also read `experimental`:
   - `SDR` with a tuned cap at atoms.
   - Cross-fitted fold-average LTMLE at atoms.
   - A regimen that mixes a tuned node and a fitted node (keys both options).
   - A fitted node at node 1 only.
   - `SDR` with fitted nodes.
3. **A point tuned cap with no atoms and one with atoms differ on `tuned_atoms`: no finding.**
   The Q1-shaped fit (`shift+tuned`, `DoseQuantile(0.5)`, one fold) and the Q5-shaped fit
   (`shift+tuned+atoms`, law Q2A, `dose_atoms=(0, 1)`) differ only on the options axis. Q5's key
   with `tuned_atoms` removed has no differing axis from Q1's key. So `tuned_atoms` is what
   separates them, and a future S2 Q1 row keyed without it cannot cover Q5. The same law with its
   atoms undeclared is refused (a `DataError` on the recorded mass), so Q5 cannot reach a Q1 key
   by dropping the declaration.

**Other callers of `classify_longitudinal_fit` and `longitudinal_key`: none needs the new
arguments.**

- The only production call is `estimator.py:6627`, which is updated.
  `_support.classify_longitudinal_fit` forwards the arguments.
- `support_cases.capture` and the hazard study-design spies (`test_hazard_*_study_design.py`,
  `test_hazard_time_varying.py`, `test_longitudinal_repeats.py`) forward `**settings`, so they
  pass the new arguments on.
- `test_support_key.py:343` and `test_known_node_support_keys.py:313` build keys for fits with no
  tuned cap, so their defaults are correct.
- `structural.py` classifies through `classify_structural_fit` and refuses non-static regimens.
- `hazard.py` refuses tuned and fitted regimens (`declares_data_dependent`, `:4863`) before it
  classifies.
- The point key reads `estimator.policies`, so the point classifier calls need no new argument.

## New findings

### IR2-1 minor: the T75-s1 missing-outcome cell is not compared with a complete refit

- Where: `tests/unit/test_simulated_confounding_tuned.py:326`
  (`test_t75_s1_a_missing_outcome_replays_under_its_declared_response`).
- Plan 4.1 T75-s1 requires that "each cell equals an independent complete refit". This test
  asserts only `surface.complete`, cell 0 and a displacement above 1e-3. If a replay reused the
  fitted tuner or the response fit across cells (M75-s1b) on the missing-outcome path, this test
  would still pass.
- Input: `_fit("population", missing=True)` with `observation_reads=("W2",)`. By hand, each
  moved cell equals `result.estimator.refit(_replacement(...), random_state=31)` exactly, so the
  behaviour is correct now. The test simply does not pin it.
- Smallest fix: in that test, add the same per-cell refit loop as the stratum test.

## Outside the diff (not scored, for routing)

The longitudinal key has no axis for declared atoms at a node that is not tuned. A regimen that
tunes `A1` (no atoms) and moves a declared atom at `A2` with a numeric cap reads
`supported` from `G41.ltmle`, although mtp-tuning has no atoms:
`(Shift(1.0, cap=DoseQuantile(0.5), target="population"), Shift(1.0, cap=1.0))` on
`atoms_panel()` with `dose_atoms={"A2": (0, 1)}`. The same plan with two declared caps reads
`experimental`, and its nearest row is `G10.continuous`, which differs only on outcome. So the
same gap exists for declared caps, before X75. X75's `tuned_atoms` follows the plan (atoms at
the tuned dose), so this is not a defect of this row. It belongs in a separate roadmap item: a
support-key axis for declared atoms on longitudinal fits.
