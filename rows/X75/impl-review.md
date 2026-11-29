# X75 implementation review 1

Diff `305c37ce3b...4acd4a9` on `claude/project-thread-8g37jr`, read against plan rev 5.

**Verdict: merge after fixes** (fix the two blockers and the majors, then one targeted re-check of the
support labels; a full second review is not needed.)

Counts: blocker 2, major 3, minor 5, nit 2.

## Verified, no finding

- Part (a) point and longitudinal math. `tuner_influence` A2 (zero), A1 `f̂_c` = kernel over non-atom
  at-risk rows divided by all at-risk weight, Silverman scale on non-atom doses; `cap_derivative`
  drops atom rows and keeps the `/n` normalisation; `atom_cap_derivative` sign
  (`m(b_k) − m(a_k)`, kernel at `c − b_k`, zero for a constant boundary); `atom_moves` (Shift and
  Scale images, the identity image excluded). The point longhand pins all of it to `rtol=1e-8`
  (`test_the_reported_curve_adds_the_tuning_term_longhand`). I mutated the atom term's sign and the
  `f_c` normalisation, and both make that test fail.
- Part (b) prefactor. The stratum tuner reads the stratum's rows, so the influence is
  `I(S=s) IF_s / P_n(S=s)` and the kernel average is `P_n(S=s) ∂Φ_s`. Their product is the
  stratum-scale term, and the embedding divides it by the share once. The longhand
  (`_stratum_term`) and M75-b1/b2 pin it. The fold-average stratum tuners read `rows & train`
  (T75-b2, M75-b3).
- Part (c): the tuner reads every row, and M75-c1 moves the estimate.
- Part (d): the per-level probes `_probe_key`, `outcome_probes_by_level` and `policies_by_level`
  are swapped in by `at_level`. The longhand per level holds, and M75-d1 is caught.
- Part (e), point: `resolve_point_policies` calls `fit_policy(policy, data.to_frame(train), k+1)`
  on boolean training masks, and the returned policies are preflighted over every row in
  `_tuned_policies` before any learner.
- Part (e), longitudinal: `_fitted_frame` reads `reachable & train` rows (T75-e2, M75-e3).
- The one-target rule; R75-1, R75-2, R75-6 and R75-4 (codes and texts); the `FITTED_ONE_FOLD`
  wording.
- Part (f): the all-rows `stop` and the rule are passed to each fold's `_fluctuate_node`, with the
  longhand `|P_{n,v}S_v| ≤ 1/n_v` and the `scaled_var` threshold. The options refusal is removed.
- Part (g): `draw_plans` re-resolves the tuned plans per draw. T75-g1 holds, and M75-g1 fails it on
  the classifier route.
- `PolicySet.fold_policies` and its readers: `_evaluated_maps` in refute.py, and
  `_validate_continuous_policy_state` with `_reported_label`, including the stratum suffix order.
  The metadata check runs on loaded results (`test_the_metadata_check_runs_on_a_loaded_result`).
- The deviation: simulated_confounding at atoms. The longitudinal check refuses only a moved node
  that declares atoms, and it runs in `validate_longitudinal_request` before any draw. The point
  check runs in `_validate_request` before reads and refits. Outcome-axis cells replay. The test
  uses `forbid_draw_and_refit`. Correct and well placed. One over-broad edge is IR1-8.
- Tests run. The 13 new or changed unit files pass (957 tests). The 306 plot-matrix and
  capability-row-sweep node ids for the 10 new kinds pass. `test_sweep_coverage.py` passes.
- Plot matrix and kinds: all 10 kinds of plan section 6 exist in `_tuned_sweep_kinds.FITS`,
  `KINDS` and `EXPECTED`. The diff adds no sweep-coverage exemption. The only list addition that
  acts as an exemption is `DECLINED_TILT_KINDS += "shift+tuned+missing"` (tilt rows read
  `available` before RM23, as for `shift+missing`); it is justified. The mutation M3 applicability
  set gains the new kinds, as other policy kinds do.
- Python 3.11 to 3.13: no 3.12-only constructs in the diff.

## Findings

### IR1-1 blocker: a longitudinal FittedPolicy fit reads `supported` from the mtp-tuning row

- Where: `src/cleverly/longitudinal/estimator.py:6640`. `classify_longitudinal_fit(...,
  tuned_cap=tuned_folds is not None, ...)` never passes `fitted_policy=`, so the new key option
  (`_support.py:1543`) is always False on a real fit.
- Input: `LTMLE([DynamicRegimen("fitted", (FittedPolicy("n1", fit=..., target="fold_average"),
  Shift(0.0, cap=None)))], n_folds=3)` on `law_q_tuned.sample(1500, 11)`.
- Result: `ey_regimen[fitted, fold average]` reads `Support(label='supported',
  row='G41.ltmle_cross_fitted', evidence=('mtp-tuning',))`. The sweep kind `ltmle_fitted` reads
  the same.
- Second defect on the same line: a fitted-only regimen also sets `tuned_cap=True`.
- Gate that passes for the wrong reason: `test_support_rows.py::TestLongitudinalControls` sets
  `fitted_policy=True` on a hand-built key and passes, while the fit path never produces that key.
- Fix: pass `tuned_cap=any(tuned_maps(node) for regimen nodes)` and
  `fitted_policy=declares_fitted(nodes)`. Add a test that the `ltmle_fitted` fit's estimates are
  not labelled `supported` until S1 P5 has a row.
- Pattern search: the point key sets `fitted_policy` correctly (`_support.py:1327`; the probe
  reads `experimental`). `hazard.py` refuses before it classifies. No other site.

### IR1-2 blocker: the `tuned_atoms` option value is missing, so a tuned cap at atoms reads `supported` from mtp-tuning

- Where: `_support.py` `point_key` and `longitudinal_key`, and `_support_rows.py`. Plan section 3
  (`_support_rows.py` row) and section 6 name `tuned_atoms` beside `fitted_policy`. No key sets
  it (no `tuned_atoms` anywhere in `src/`).
- Input: the sweep kind `ltmle_tuned_atoms` (node-2 `DoseQuantile(0.9)`, `dose_atoms={"A2": (0, 1)}`,
  one fold).
- Result: every estimate reads `supported`, `row='G41.ltmle'`. mtp-tuning has no atoms, so this
  claims evidence the study never produced.
- The point key has the same gap. It is latent now, because point tuned caps read `experimental`,
  but it turns live once S2's Q1 row (no atoms) lands: Q5's configuration would match Q1.
- Fix: add `("tuned_atoms", bool)` to both keys, set when a tuned map's dose or component declares
  atoms (`_atoms` / `_tuned_atoms` non-empty). Add it to `_x33_options` and to the controls in
  `test_support_rows.py`. Add a fit-level test that `ltmle_tuned_atoms` leaves G41.

### IR1-3 major: no test checks the longitudinal atom term's value, sign or probe pairing

- Where: `src/cleverly/longitudinal/sequential.py:3628-3635` (probe designs from
  `tuning.moves[move][::-1]`) and `4868-4882` (`atom_cap_derivative` with `moved=step.probes[:,
  at_image]`, `held=...at_atom`).
- State that fails: I swapped `moved` and `held` in `atom_cap_derivative`, patching only the copy
  that `sequential.py` imports lazily. That flips the atom term's sign on the LTMLE and SDR paths.
  Run serially over `test_mtp_tuned_components.py`, `test_mtp_tuned_caps.py`,
  `test_tuned_caps_atoms.py`, `test_tuning_diagnostics.py` and `test_simulated_confounding_tuned.py`,
  201 of 202 tests still pass. The one failure is `test_t75_a3`, which calls the function directly
  on a point sample and does not reach the sequential path. T75-a7 (a spy) asserts only that the
  term is nonzero and that dropping it moves the curve. So a sign error, or an image/atom column
  swap at the node, ships green.
- Accepted: T75-a7 may stay a spy rather than an exact-law check. This finding asks only for one
  value check.
- Fix: in T75-a7, compute the node-2 atom term longhand from `step.probes` (or from the recorded
  kwargs: `prefix`, `boundary`, the probes at 1 and 0), as the point longhand does, and assert
  equality at `rtol=1e-8`. Assert also that the image column equals the regression at dose 1.

### IR1-4 major: T75-s1 omits the strata and missing-outcome cells the plan lists

- Where: `tests/unit/test_simulated_confounding_tuned.py` (`KINDS = ["population", "fold_average",
  "fitted"]`). Plan 4.1 T75-s1 and section 6 list `shift+tuned+strata` and `shift+tuned+missing`
  (with `observation_reads=`; F12 without it).
- Why it matters: the `stratified` branch of `_reported_label` (`_simulated_confounding_request.py:840-853`)
  and the stratum-map assignment from `fold_policies` have no test. The sweep kinds are direct fits,
  so their `simulated_confounding` rows read `unavailable` and exercise nothing. The docs and the
  plan's operation table claim both compositions are supported.
- Fix: add the two cells, each equal to an independent complete refit, and the F12 refusal without
  `observation_reads=`. Or narrow the claim if either fails.

### IR1-5 major: the docs claim a boundary share above 5% raises TuningEdgeWarning; the code never warns on a share

- Where: `docs/technical-reference/longitudinal-tmle.md` ("A distance below 2 or a share above 5%
  raises `TuningEdgeWarning`").
- Code: `tuning_record`'s boundary branch sets no `conditions`, so `warn_tuning_edges` never fires
  for a boundary. `test_a_boundary_reports_its_shares_near_the_atoms_and_images` asserts a share
  above 0.05 with no warning.
- Accepted: the behaviour itself. The doc sentence, however, is an unsupported claim.
- Fix: delete "or a share above 5%", and say that boundary shares are reported without a warning.

### IR1-6 minor: R75-3 is missing from the scope-and-refusals tables

- Where: `docs/technical-reference/scope-and-refusals.md` "Data-tuned caps". Plan section 7 asks for
  R75-1 to R75-6. The table has R75-1, R75-2 and R75-4 to R75-6, but no row for a linear boundary
  through an atom (R75-3, a `DataError`, not a `CapabilityError` as the table's lead sentence says).
- Fix: add the row and note that its type is `DataError`.

### IR1-7 minor: R-e3's alternative does not name FittedPolicy

- Where: `src/cleverly/interventions/tuning.py:1306-1309`. Plan section 3 (policy.py row) and
  table 1.1 "kept": "R-e3's alternative now also names `FittedPolicy(..., target='fold_average')`".
- Fix: append "or pass the choice as FittedPolicy(name, fit=..., target='fold_average')".

### IR1-8 minor: the point dose-atom refusal of simulated_confounding is over-broad on a vector

- Where: `src/cleverly/sensitivity/_simulated_confounding_request.py:1254`.
  `result.data.dose_atoms` is the non-empty tuple of `(component, atoms)` pairs at a vector, so a
  grid that moves only component `B` is refused when only component `A` declares atoms. The
  longitudinal check is per node and does not have this problem.
- Fix: refuse only when a moved column (`_moved_treatment_columns` names) has declared atoms
  (`data.component_atoms.get(name)` at a vector).

### IR1-9 minor: the R75-5 tests miss `msm=` and `survival_model="hazard"` for a fitted policy

- Where: `tests/unit/test_fitted_policy.py` `R75_5` and `LONG_R75_5`. The new text
  `hazard_tuned_cap_refusal(..., fitted=True)` (`hazard.py:228-235`) is never asserted.
- Fix: add a fitted node on a survival panel under `survival_model="hazard"`, and a fitted node
  with an `MSM`. Pin the code and text before any learner.

### IR1-10 minor: refusal alternatives offer the population target to a fitted policy

- Where: `longitudinal/estimator.py:7082-7085` (R75-4: "or declare target='population' with a
  finite-dimensional tuner") and `_tuned_policies.py` bootstrap refusal. With
  `subject="a point-treatment fitted policy"` these offer an option that R75-1 refuses.
- Fix: drop that clause when only fitted policies are declared.

### IR1-11 nit: R75-2 text omits the policy name

- Where: `interventions/policy.py:230-238`. The plan text starts "policy {name!r} is declared as
  estimated". The shipped `FunctionDeclaration` has no name slot.
- Fix: optional.

### IR1-12 nit: the omitted-variable refusal text does not say "fitted"

- Where: `sensitivity/omitted_variable.py:540` ("a randomized, fold-tuned or joint policy set").
  A fitted policy is refused through `component_rows`, which is correct, but the text does not name
  it, while the scope page now does.
- Fix: optional.

Scratch scripts and logs:
`/tmp/claude-0/-home-user/3edfca6e-3a55-538c-b164-d8ff4bc69bd8/scratchpad/review1/` (probes
`probe_class.py`, `probe_kinds.py`, mutation `mut2.py`). They are cited above; delete them after
the fixes.

## Remediation (cleverly-tmle `63e771e`)

| finding | outcome | note |
| --- | --- | --- |
| IR1-1 | fixed | the longitudinal fit passes `tuned_cap` from the resolved tuned maps and `fitted_policy=declares_fitted(...)`; `tests/unit/test_tuned_support_keys.py` reads the key each fit builds and asserts `ltmle_fitted` does not read `supported` |
| IR1-2 | fixed | `tuned_atoms` on the point and longitudinal keys and `_x33_options`; the support-row control list gains it; fit-level tests for `ltmle_tuned_atoms` and `shift+tuned+atoms` |
| IR1-3 | fixed | T75-a7 asserts atom 0 onto image 1, the dose column, `moved - held > 0` on every atom row (the law's outcome rises with the dose), and the term longhand at `rtol=1e-8`; swapping the probes in `sequential.py` fails both LTMLE and SDR cases |
| IR1-4 | fixed | T75-s1 adds the stratum rows and the `stratum caps` marginal (each cell equals a complete refit), the missing outcome under `observation_reads=`, and its F12 refusal without it |
| IR1-5 | fixed | the boundary shares are reported without a warning |
| IR1-6 | fixed | R75-3 row added, with its `DataError` type stated in the lead sentence |
| IR1-7 | fixed | R-e3's alternative names `FittedPolicy`; the pinned text and the scope row follow |
| IR1-8 | fixed | `_moved_atom_columns` refuses only a moved column that declares atoms; unit test on a two-component vector |
| IR1-9 | fixed | H16 with a fitted node pins its text and code; the fitted node under `msm=` pins its refusal |
| IR1-10 | fixed | the repeats, bootstrap and `msm=` alternatives offer the population target only when a tuned map is declared; the R75-5 tests assert no alternative offers it to a fitted policy |
| IR1-11 | not changed | nit; the shipped `FunctionDeclaration` has no name slot |
| IR1-12 | fixed | the omitted-variable text names a fitted policy set |
