# X94 part (b) implementation review 1: `HazardNetwork`

Reviewed: `git -C /home/user/x94-b diff 142443ccc..a218cb75a` (branch `x94-part-b`, one commit
a218cb75a on part (a)), against plan rev 2.2 (section 1 (b), the supported compositions, the
`HazardNetwork` refusal rows, 2.4, 3.4, 3.6, section 4 "Part (b)" and "Torch sweep kinds", 6.1, 7)
and the part (b) findings of the plan reviews (M2, M4, M6, N1).

**Verdict: fix then merge.** Counts: **0 B, 1 M, 6 m, 4 N.**

The core is correct. The loss matches `walk_loss` to 1e-12, the column convention is consistent,
the fold masking follows plan 2.4, the folds hold out correctly, every caller of `fit_hazards` is
covered, and the classifier path is bitwise unchanged. The one major is a test that claims to be a
mutation control but cannot detect its mutation, which leaves the weighted path untested.

## What I ran

- `CLEVERLY_REQUIRE_TORCH=1 pytest tests/unit/test_torch_hazard_network.py
  tests/unit/test_hazard_network_composition.py`: 44 passed (31 s).
- The composition file with `torch` blocked by a `sys.meta_path` finder: 22 passed. It needs no
  PyTorch, as its docstring says.
- The torch sweep, the plot matrix and the planned-fits test, `-m torch -k hazard_network`: 3 passed.
- `test_documentation_api.py -k torch/hazard`: the `HazardNetwork` example passes (marked `torch`, as
  in PR A).
- `test_docs_map.py`, `test_docs_impact.py`: 44 passed. Ruff check and format on the changed files:
  clean. Mypy on the five main changed modules: clean.
- Probes in `/tmp/claude-0/x94-b-review/`:
  - `pin.py`: `fit_hazards` with `LogisticRegression` (node and pooled, 3 folds) and a full hazard
    `LTMLE`, run against an untouched copy of 142443ccc's `src` and against a218cb75a. All three
    arrays are `np.array_equal`. **The classifier path is bitwise unchanged.**
  - `probe2.py`: weights plus clusters run, and the outer folds are whole-cluster. A node-1 block with
    no `markov_order` runs. `markov_order=0` with a node-1 block is refused before any learner.
    `markov_order=3` at T = 4 is refused by `DataError` for both learners.
  - `probe3.py`: the weight mutation (below), and the lookup-table errors: 0.041 fitted, 0.152
    blind.
  - `notorch.py`: with torch blocked, `cleverly.longitudinal.hazard` and
    `cleverly.validation.longitudinal` import, a pickled fitted network unpickles and predicts
    bitwise equal, `torch` stays out of `sys.modules`, and `fit_hazards` raises the install text.
  - `probe4.py`, `probe5.py`: every point estimator refuses the network at construction. `LTMLE`
    (default iterated mean), `SDR`, `IPSI`, `SequentialGComputation` and `ParametricGFormula`
    refuse it at the preflight. `StructuralNestedMean` refuses it at construction.
    `SurvivalDRTMLE` and `SurvivalCTMLE` fit.
  - `probe7.py`: `refit_plan` against counted `fit_hazards` calls on a refit. `SurvivalDRTMLE`
    with 3 folds: 3 = 3. `SurvivalCTMLE`: 1 = 1. `LTMLE` with 3 folds: 3 = 3.
  - `probe8.py`: the sweep kind's available assessments are `support`, `nuisance_models`,
    `score_equations`, `truncation_curve` and `refute`. `_READ + _POINT` asks all five.

## Checks of the points the brief named

- **Multinomial NLL** (`learners/torch/hazard.py:56-90`). It is a log-softmax over
  `[no event, causes]` with masked cells at −∞, masked to 0 after the log so that `0·(−∞)` never
  arises. The no-event count is `1 − Σ counted`, and the sum runs over at-risk nodes. Correct. The
  test compares it with a per-cell closed form and with `walk_loss` at `alpha=0.9999` on Dirichlet
  hazards and non-unit weights, to 1e-12. Mutation control: dropping the risk set moves it by more
  than 1. Both have power.
- **Column convention and output.** Column 0 is no event in `hazard_nll`, and `predict_hazards`
  drops column 0 (`hazard.py:363-365`). The output is `(m, T, J)`. The no-event column is never
  masked, so every row's maximum is finite. Consistent.
- **Empty cells** (`longitudinal/hazard.py:1659-1670`, `:1709-1711`, `:1739-1745`). The per-fold
  mask is "no weighted event among the fold's training rows". The listing is the intersection over
  folds. With K ≥ 2 every event row trains some fold, so the intersection is the full-sample rule
  of `:1454` (classifier path, `rows & ~earlier`, which removes no event of the current cause
  because events are exclusive per unit and node). With `n_folds=1` it is the rule itself.
  - A held-out row never gets a positive hazard in a cell its fold never saw an event in.
    `predict_hazards` writes an exact 0 there.
  - That row then gets a clipped finite logit downstream (`hazard.py:1066`, `nan_to_num`, then
    `clip_logits`). A constant fold on the classifier path behaves the same way (`clip=(0, 1)`
    gives 0).
  - So `clip_logits` is applied in `HazardState.from_hazards`, as for every initial hazard. It is
    not applied in `_fit_joint_hazards`, and neither path applies it there. Correct.
  - Test power is good. Removing the mask makes the held-out hazard positive. Computing the mask on
    the full sample would make it positive too. A union in place of the intersection would list
    `(3, 1)`.
- **Out-of-fold integrity.** `fit_hazards` receives `design[train_rows]` only, and the
  standardisation and validation split run inside it on those rows. So no held-out row reaches the
  training or the validation of its fold. The flip test has a witness: the other fold moves.
- **Level plans and slots.** Predictions are made at `history_design(T, treatment=plan.values)` for
  each plan, and at `_slot_predictions(data, T, ...)` for each slot. Slot 0 is observed, as on the
  classifier path. A guard asserts that every node's design equals node T's. `observed` is `None`
  without slots, matching the classifier path (`observes = bool(slots) or is_multinode`; multinode
  is refused).
- **`diagnostics` shape.** `()` repeated T × J times, which matches the per-(node, cause) indexing
  of `validation/longitudinal.py`. Pinned by the integration test.
  `network_diagnostics` is one record per fold, fold ids 1..K, or 0 in sample.
- **Refusal placement.**
  - `refuse_hazard_network` sits in the `_SequentialEstimator` preflight before
    `refuse_hazard_design` (`estimator.py:7034-7046`).
  - Slots are also refused at construction through `_validate_learner`. Every refusal test uses
    learners that fail when fitted, plus `Counted.fits == 0`.
  - Callers of `fit_hazards`:
    - `estimator.py:8029`: preflight.
    - `drift.py:1986` and `collaborative.py:2021`: baseline-only, no `fit_rows`. They inherit the
      preflight and fit in the tests. `SurvivalCTMLE` never refits hazards per candidate with
      `fit_rows`. Its `fit_rows` names at `collaborative.py:808-921` are its own logistic
      mechanism fits.
    - `hazard_backward.py:1243` and `:1406`: reached only with `later_covariates` or
      `is_multinode`, both of which H33 refuses first.
- **`plan_hazards`** (`hazard.py:1792-1799`): K counts, or 1 in sample. It matches the refit for
  `LTMLE`, `SurvivalDRTMLE` (guard path) and `SurvivalCTMLE` (`probe7.py`).
- **In-sample support label.** Pinned in `TestSupport.test_an_in_sample_network_fit_reads_experimental`:
  - the qualifier is present on the network fit and absent on the plain fit;
  - `network.row is None` and `plain.row is not None`;
  - the nearest row is the plain fit's row, missed on `("qualifiers",)`;
  - the label is experimental, with `IN_SAMPLE_NETWORK_REASON`.

  This is the PR A N1 remediation carried to the network. A cross-fitted fit keeps the plain fit's
  row.
- **Stub seam test.** Present (`test_hazard_network_composition.py:358-386`) under both targeting
  algorithms. It checks the hazards bitwise, `no_event_nodes`, the diagnostics length,
  `network_diagnostics == ()`, estimates and influence curves to `rtol=1e-12`. Witness: a 10 %
  hazard shift moves an estimate by more than 1e-6. It tests what a seam test should: everything
  downstream of `InitialHazards` reads the joint path's object as it reads the classifier path's.
  The stub ignores its fold, so per-fold stitching is not tested here; the flip test covers that.
- **Classifier path.** Bitwise unchanged (`pin.py`, above). See m3 on the test that pins it.
- **Without torch.** Confirmed by probe. See m4 on the missing test.

## Findings

### M1 (major). The weight path has no test with power; "a zero weight moves the fit" passes with weights dropped from the loss

`tests/unit/test_torch_hazard_network.py:385-391` (`test_a_zero_weight_moves_the_fit`) fits with
and without `weights[:250] = 0` and asserts that the predictions differ. The weights also enter
`standardize(matrix, w)` and `validation_split(..., weights=w)` (`learners/torch/hazard.py:276-280`).
So the two fits differ even when the loss ignores the weights.

**Failure scenario.** `probe3.py` replaces the `train` call's weights with `torch.ones_like`, which
drops the weights from the loss. The two fits still differ (max 0.022), so the test passes.

No test fits a weighted estimator with the network, so a weighting mistake would ship silently:
- `_fit_joint_hazards` passing `None`, or the full-length `weights` in place of
  `weights[train_rows]`;
- `HazardNetwork.fit_hazards` passing ones to `train`.

Weighted hazard fits are a supported composition of `LTMLE`. `weights=` is documented on
`fit_hazards`. CLAUDE.md asks for a mutation control that fails when the component is wrong.

**Remediation.**
- Replace the test with the PR A pattern: integer weights equal row duplication, with
  `validation_fraction=0`, `batch_size ≥ n` (full batch, so batch order cannot differ), a fixed
  `max_epochs` and `patience ≥ max_epochs`, compared to a tolerance. Keep a mutation control:
  monkeypatch the `train` weights to ones and assert that the equality fails.
- Add one `fit_hazards`-level check that the fold networks receive `weights[train_rows]`. For
  example, a `TableHazards`-style spy records the `weights` argument, and the test asserts
  `np.array_equal(recorded, data.weights[train])` for each fold on a weighted panel.

### m1 (minor). Lookup-table bound has an 18 % margin

At `test_torch_hazard_network.py:263-264`, `_error(blind=False)` is 0.041 against the bound 0.05.
Versions float (CLAUDE.md). A change in torch's AdamW, its initialisation or the float32 kernels
could push the maximum over 24 cells past the bound without any real regression.

The blind control is robust (0.152 against 0.1). The docstring's "about three standard errors of
the smallest cells" fits the realised 0.041 (the node-3 cells hold about 1,125 units at hazard
0.30, so one SE is 0.0137) rather than the bound.

**Remediation.** Set the bound to 0.06 or 0.065. That is still well under half the blind error,
and the blind > 0.1 control keeps its power. Or assert a mean-absolute error with a wider margin,
beside the max.

### m2 (minor). The network's loss figure is never drawn when the mechanism learners are left at their default

`plotting/_diagnostics.py:965-972` draws `network_learners` only when no report row has Super
Learner risks. `treatment_learner=None` and `censoring_learner=None` resolve to the default Super
Learner. So the common call `LTMLE(..., survival_model="hazard", outcome_learner=HazardNetwork())`
never shows the network's training in `learners`. Plan 6.1 says the plot "draws the training and
validation loss per fold".

The page `docs/technical-reference/longitudinal-tmle.md` (the "diagnostics" row of the new table)
states the plot draws each fold's losses, with no condition. `validation-methods.md` and the plot
docstring do state the condition, so the docs disagree with each other.

**Remediation.** Either draw the network panel beside the Super Learner panels, as an extra row or
figure, or give `learners` a selector (`role="hazard"`) that reaches it. At minimum, make
`longitudinal-tmle.md` state the condition, and test the mixed case (an SL mechanism and the
network), asserting that the report still holds `networks`.

### m3 (minor). The classifier-path pin re-derives the code instead of pinning values

`test_the_classifier_path_is_its_per_node_composition`
(`test_hazard_network_composition.py:405-445`) recomposes `fit_hazards` from the same
`cross_fit_predictions` calls the function makes. It catches a change to the loop's composition,
but not a change in `cross_fit_predictions`' behaviour on this path or in its arguments (the test
passes no `groups=` and no `n_jobs`). Plan section 4 asks for a pin "on a fixed panel".

I confirmed the path is bitwise unchanged for this commit (`pin.py`). The test does not protect it
going forward.

**Remediation.** Keep the recomposition and add a pin, version-tolerant as CLAUDE.md requires: for
example `np.testing.assert_allclose` of a few summary values (sum, a handful of cells) against
constants recorded at 142443ccc, with `rtol=1e-8`.

### m4 (minor). No test that a fitted `HazardNetwork` unpickles and predicts without torch

The module docstring (`learners/torch/hazard.py:25-26`) claims this. It holds (`notorch.py`), but no
test pins it. PR A's MLP has one. A later edit that imports torch in `predict_hazards`, or that
keeps a tensor on the fitted object, would break saved results on machines without the extra.

**Remediation.** Add the PR A pattern: pickle a fitted network, hide torch with `monkeypatch` of
`sys.modules`, unpickle, and assert that the predictions are bitwise equal.

### m5 (minor). The `markov_order=` refusal of H33 is untested

`hazard_network_design_reasons` adds a third reason (`longitudinal/hazard.py:1534-1538`), and
`scope-and-refusals.md` lists it under H33. No test reaches it.

Without it, the `RuntimeError` guard in `_fit_joint_hazards` (`:1689-1692`) fires after the
mechanism has been fitted, with no reason text.

**Remediation.** Add a refusal test with `LongitudinalData.from_frame(..., time_varying=[["L1"], [], [], []])`,
then `.with_markov_order(0)` and the `Refuse`/`Counted` learners. Pin the message, and pin
`Counted.fits == 0`.

### m6 (minor). `resolve_learner` accepts a joint hazard learner from every caller; the comment that it "reaches here only from a slot its estimator checked" is not true

`learners/super_learner.py:858-859` passes `hazard_slot=True` unconditionally. Callers that never
ran `_validate_learner` therefore accept the network:
- `interventions/_rule_learners.py`;
- `sensitivity/_outcome_moments.py`;
- `sensitivity/omitted_variable.py`.

The continuous-time engine's `treatment_learner` (`survival/engine.py:542`) is not validated at all,
which predates this PR. In each case the network fails at `fit` with a `TypeError` carrying the H32
text, possibly after other learners have run.

H32 in `scope-and-refusals.md` says "any learner of a point fit … refused … before any learner",
and that holds only for the estimators' own slots.

**Remediation.** Choose one:
- Let `resolve_learner` take `hazard_slot` from its caller, default `False`. Pass `True` only from
  the hazard learner resolution in `estimator.py`, `drift.py` and `collaborative.py`.
- Keep `True` and correct the comment, and narrow H32's wording to "any learner slot of an
  estimator; elsewhere `fit` raises `TypeError` with the same text".

### N1 (nit). The early-stopping split inside a fold ignores clusters

`validation_split(n, …, weights=w)` (`learners/torch/hazard.py:278`) splits units. A cluster can
then straddle the training and validation rows of a fold's network. This affects only the stopping
epoch, not out-of-fold integrity, since the outer folds are whole-cluster (`probe2.py`). Worth one
sentence in `nuisance-learners.md`, or pass the groups to the split.

### N2 (nit). The two-cause-order test is equal by construction

`test_two_cause_orders_give_the_same_initial_hazards` (`:464-479`) holds trivially, because the
network never reads `cause_order`. As a "separable fit runs" check it is fine. Its docstring or
comment could say so, or it could assert that the classifier path's two orders differ, which shows
why the property matters.

### N3 (nit). `_fold_empty_cells` takes an `at_risk` it deletes

`longitudinal/hazard.py:1659-1670` takes `at_risk` only to `del` it. Drop the parameter and update
the one caller and the mutation helper at `test_torch_hazard_network.py:277`.

### N4 (nit). `_fit_joint_hazards` keeps an `n_jobs` parameter it deletes

`longitudinal/hazard.py:1699`. This is consistent with the deviation below, and is documented.
Dropping the parameter, or naming it `_n_jobs`, would make the signature honest. Optional.

## Shared-test edits

- `tests/unit/_capability_sweep_support.py` (`fit_ltmle_hazard_network`, `TORCH_KINDS
  "ltmle_hazard_network"`): **confirmed.** `KINDS` is unchanged. The kind mirrors the shipped
  `ltmle_hazard` kind's rows (`_READ, _POINT`), which are exactly the five assessments the fit
  offers (`probe8.py`). It is built only through `TORCH_KINDS`. Sweep, plot matrix and planned
  fits pass.
- `tests/unit/test_planned_fits_refit.py` (`_torch_estimators` adds `HazardNetwork`,
  `_fit_method` picks `fit_hazards`): **confirmed.** `HazardNetwork` defines both `fit` (which
  refuses) and `fit_hazards`, and `vars(cls)` picks the real fit. The wrapper restores the same
  attribute. Nothing changes for the MLP classes or for any `KINDS` entry.
- `tests/docs_map.py` (new area "hazard network"): **confirmed.** It maps
  `src/cleverly/learners/torch/hazard.py` to `longitudinal-tmle.md` and `nuisance-learners.md`,
  with `api/learners.md` and `scope-and-refusals.md` as see-also. `test_docs_map.py` passes.
  `longitudinal/hazard.py` stays in its existing area.

## Reported deviations

1. **`RefusalReason.API_REDIRECTION` in place of `UNSUPPORTED_COMPOSITION`: accept.** The enum
   (`_refusal.py:49-53`) has no `UNSUPPORTED_COMPOSITION`. The comparable composition refusals all
   use `API_REDIRECTION` and name the supported route:
   - pooled plus MTP, `pooled_hazards.py:129`;
   - the hazard-path refusals at `hazard.py:194-301`;
   - the backward-pass refusals at `hazard_backward.py:201-309`.

   Each new refusal names its route, so `API_REDIRECTION` is the right code. Amend plan section 1,
   and the part (c) rows too, which carry the same nonexistent code.
2. **Folds fitted sequentially, `n_jobs` unused: accept.** Each fold's fit already runs at the
   package thread limit (`fit_threads`). Running folds in parallel would oversubscribe or need a
   thread split, and would complicate reproducibility. It is documented in the docstring. See N4.
3. **Refusal ids H32–H35 and their order: accept.** H31 was the last id used. The code order (slot
   check, then pooled, then design, in `refuse_hazard_network`) matches the stated "H32, then H34,
   then H33". H35 is a direct-call guard that H33 makes unreachable from any estimator, and the
   doc says so.
4. **Lookup tolerance 0.05 at n = 12,000, blind > 0.1: accept with m1.** The witness has power: the
   blind error is 0.152. The bound on the fit side is tight (realised 0.041).
5. **`learners` draws the loss figure only when no row has Super Learner risks: accept the
   mechanism, not as it stands.** See m2. With default mechanism learners the figure never draws,
   and one docs page says it always does.
6. **Extra refusal for a node-1 block that `markov_order=` leaves out: accept, add a test (m5).**
   It is exact. Any `markov_order` the data layer accepts with T nodes restricts the history, so
   L1 leaves node T's window. `markov_order ≥ T − 1` is already a `DataError` for every learner
   (`probe2.py`). Without the refusal, the node-design guard would raise a bare `RuntimeError`
   after the mechanism had been fitted. A node-1 block without `markov_order` is supported and
   runs.

## Remediation

Commit `4d4d19d05` on `x94-part-b` (on a218cb75a), not pushed.

| finding | change | test |
| --- | --- | --- |
| M1 | `test_a_zero_weight_moves_the_fit` removed. A `TestWeights` class fits with integer weights 1, 2, 3 at full batch (`batch_size=10_000`), `validation_fraction=0`, `max_epochs=40`, `patience=40`, against the duplicated rows. A spy checks the fold weights in the estimator fit path. | `test_torch_hazard_network.py::TestWeights`: duplication matches to `atol=1e-5` (realised 1e-8). Controls: a fit without the weights (all ones) and a loss without them (`train`'s weights patched to ones) each miss by more than 1e-2 (realised 0.056 and 0.058). `test_hazard_network_composition.py::test_each_fold_s_learner_receives_its_training_rows_weights`: on a weighted panel with 3 folds, each fold's learner receives `data.weights[train]` exactly. Checked by mutation: passing `None` in `_fit_joint_hazards` fails the spy test, and passing ones to `train` in `HazardNetwork.fit_hazards` fails the duplication test |
| m1 | Bound 0.065 on the largest error plus 0.025 on the mean. Blind floors 0.1 (largest) and 0.04 (mean). Margins are in the test comments | `TestTheLookupTableLaw`. Fitted: largest 0.041 against 0.065, mean 0.014 against 0.025. Blind: largest 0.152 against 0.1, mean 0.067 against 0.04. Across four data and network seeds the fitted largest error was 0.022 to 0.041 |
| m2 | The "diagnostics" row of `longitudinal-tmle.md` now says the figure is drawn only when no other model is a Super Learner. It adds that the default treatment and censoring learners are Super Learners, so such a fit draws their panels and keeps the records in `nuisance_models().networks`. This matches `validation-methods.md` and the plot docstring. The plot mechanism is unchanged | `TestReadings::test_beside_a_super_learner_the_plot_draws_its_panels`: with a two-member `SuperLearner` treatment learner, `report.networks` holds both fold records, and `learners()` draws no network loss line and no network title |
| m3 | The recomposition is kept. Added a pin of `fit_hazards` with `LogisticRegression(tol=1e-10, max_iter=10_000)` on the fixed panel: the sum and four cells, values recorded at 142443ccc, `rtol=1e-8`. At the default `tol=1e-4` the cells move by about 1e-4 relative between solver tolerances, so a pin there would trip on a scipy or sklearn change. At 1e-10 and 1e-13 the bits are equal | `test_the_classifier_path_is_its_per_node_composition` |
| m4 | New test. It pickles a fitted network, sets every `torch` and `torch.*` entry of `sys.modules` to `None` with `monkeypatch` (PR A's mechanism, extended to the submodules so that a pickled tensor cannot rebuild), and checks that `import torch` raises. It then unpickles and predicts | `TestTheLearner::test_a_fitted_network_unpickles_and_predicts_without_torch`: bitwise equal. Mutation check: an `import torch` added to `predict_hazards` fails the test |
| m5 | New refusal test. `from_frame(..., time_varying=[["L1"], [], [], []])` with `.with_markov_order(0)`, and the `Refuse` and `Counted` learners. The message is pinned, the reason is `API_REDIRECTION`, and `Counted.fits == 0`. Witness: without the window, `hazard_network_design_reasons(data) == ()` | `TestRefusals::test_a_node_1_block_outside_a_markov_window` |
| m6 | The first option. `resolve_learner(..., hazard_slot=False)` is the default, and the comment is corrected. `hazard_slot=True` is passed only where `estimator.py` resolves the hazard (outcome) learner, which covers `_plan_learners` and `_fit_draw` and through them `SurvivalDRTMLE` and `SurvivalCTMLE`. The pseudo-learner resolution passes it only when it falls back to the outcome learner. Every other caller now refuses a joint hazard learner with the H32 text when it resolves the learner, before it fits; `omitted_variable`'s `mechanism_learner=` is one. `ContinuousSurvivalTMLE` also refuses one as `treatment_learner` at construction. H32 in `scope-and-refusals.md` and the `treatment_learner` row of `continuous-time-survival.md` say so | `TestRefusals::test_any_other_caller_of_resolve_learner` (refused by default, accepted with `hazard_slot=True`) and `TestRefusals::test_the_continuous_time_treatment_learner` |
| N1 | `nuisance-learners.md` says the early-stopping split ignores clusters, that this moves only the stopping epoch, and that the outer folds keep whole clusters | docs only |
| N2 | A comment says the cause-order equality holds by construction and that the test checks that a separable fit runs | n/a |
| N3 | `_fold_empty_cells(events, weights, rows)`. Its caller and the mutation helper are updated | `TestFolds` (mask mutation still fails as intended) |
| N4 | The `n_jobs` parameter is removed from `_fit_joint_hazards`. The `n_jobs` entry of `fit_hazards` says the joint learner runs its folds one after another | existing tests |

Checks run:
- `CLEVERLY_REQUIRE_TORCH=1 pytest -n 2` on `test_torch_hazard_network.py` and `test_hazard_network_composition.py`: 52 passed. The composition file with torch blocked by a `sys.meta_path` finder: 26 passed.
- The torch rows of `test_capability_row_sweep.py`, `test_plotting_result_matrix.py` and `test_planned_fits_refit.py` (`-m torch`): 6 passed.
- `test_docs_map.py` and `test_docs_impact.py`: 44 passed. `test_documentation_api.py`: 333 passed. `test_documentation_prose.py`: passed, and `test_documentation_links.py` with `test_continuous_survival_settings_table.py`: 5746 passed. The prose ledger is unchanged, with no new finding.
- `docs_impact --worktree`: PASS with one waiver added to the draft body, for `survival-exact-times.md`.
- Ruff format and check over the tree: clean. Mypy on the four touched `src` modules: clean.
- `nox -s docs` was not run.

The plan amendment (`API_REDIRECTION` in place of `UNSUPPORTED_COMPOSITION`, section 1 rows 79-90) is not made here and is left to the plan owner.

# Review 2

Reviewed: the remediation `git -C /home/user/x94-b diff a218cb75a 4d4d19d05`, each review-1
finding against the code at 4d4d19d05, and the items review 1 left unchecked (`nox -s docs`, the
plan section 7 pages, the reach of the m6 change). Plan rev 2.3.

**Verdict: clean.** Counts: **0 B, 0 M, 1 m, 3 N.** Every review-1 finding is fixed, and each new
test fails under the mutation it claims to catch.

## What I ran

Every mutation was made in a copy of `src` in the scratchpad and run with `PYTHONPATH` pointed at the
copy. The worktree was not edited; `git status` shows only the untracked `.pr-b-body-waivers.txt`.

- Baseline: `CLEVERLY_REQUIRE_TORCH=1 pytest -n 2` on `test_torch_hazard_network.py` and
  `test_hazard_network_composition.py`: 52 passed. The composition file with `torch` blocked by a
  `sys.meta_path` finder: 26 passed, and `torch` stayed out of `sys.modules`.
- `-m torch -k "hazard_network or HazardNetwork"` on the sweep, the plot matrix and the planned
  fits: 3 passed. `test_docs_map.py` and `test_docs_impact.py`: 44 passed. Ruff check on the
  touched files and `ruff format --check src tests docs`: clean.
- Mutations, each against both files:

| mutation | where | result |
| --- | --- | --- |
| A: `train` gets `torch.ones(len(w))` in place of the weights | `learners/torch/hazard.py:315` | only `TestWeights::test_integer_weights_equal_duplicated_rows` fails |
| B: `_fit_joint_hazards` passes `None` in place of `weights[train_rows]` | `longitudinal/hazard.py:1716` | only `test_each_fold_s_learner_receives_its_training_rows_weights` fails |
| B2: it passes `np.ones(train_rows.size)` | same | only the spy test fails |
| C: the weights are dropped from the standardisation, `standardize(matrix, np.ones(n))` | `learners/torch/hazard.py:285` | the duplication test fails. The duplication test therefore also covers the weighted centre and scale, not only the loss |
| D: `import torch` at the top of `predict_hazards` | `learners/torch/hazard.py:355` | `test_a_fitted_network_unpickles_and_predicts_without_torch` fails |

  No mutation can reach the weights of `validation_split`, because `TestWeights` uses
  `validation_fraction=0`. That split only picks the stopping epoch, so this is acceptable.

  One kind of mutation the duplication test cannot catch: normalising the loss by `n` in place of
  `Σw`. Under duplication, `n_dup = Σw`, so the two losses differ only by a constant factor, and
  AdamW is invariant to that up to its ε. The same invariance makes this mutation
  result-neutral, so this is not a gap.
- m6 reach: I listed every `resolve_learner(` caller in `src`.
  - The longitudinal hazard learner is resolved in three places, and each passes `hazard_slot=True`:
    - `_plan_learners`, `estimator.py:7339`;
    - `_fit_draw`, `:8153`;
    - `_pseudo_learner`, `:6319`, but only when it falls back to the outcome learner.
  - `drift.py` and `collaborative.py` receive their learners from `_fit_draw`, and their
    integration tests pass.
  - No other caller can legitimately receive a joint hazard learner:
    - `structural.py:629`: the estimator refuses the network at construction;
    - `_rule_learners.py:425`: a `LearnedRegimen` with `survival_model="hazard"` is refused at
      `learned.py:404`;
    - the point estimators: they refuse the network at construction;
    - `omitted_variable.py:1204`: its `mechanism_learner` is a treatment model;
    - the tilt check at `estimator.py:6211`: treatment and censoring only.
  - `hazard_slot=True` in `_plan_learners` and `_fit_draw` does not depend on the survival model.
    This behaves as before the change, because the `_SequentialEstimator` preflight
    (`estimator.py:7038`) refuses the network outside `survival_model="hazard"` before either one
    runs. The change refuses nothing legitimate.
- `sphinx-build -W --keep-going` with the docs configuration (the body of `nox -s docs`), with output
  in the scratchpad: see the result at the end.

## Review-1 findings

| finding | status |
| --- | --- |
| M1 | **Fixed.** The duplication test catches a loss without the weights (A) and weights missing from the standardisation (C). The spy catches the fold weights replaced by `None` or by ones (B, B2). The two controls, a fit without the weights and a patched `train`, give power on this panel. The full-batch settings make the equality exact up to float32 rounding (1e-8 against `atol=1e-5`). |
| m1 | **Fixed.** Bounds of 0.065 on the largest error and 0.025 on the mean. Each is under half the blind error, and the blind floors (0.1 and 0.04) sit between the two. |
| m2 | **Fixed as review 1's minimum.** The docs are consistent and the mixed case is tested. The test's `fig.texts` clause is weak on its own, because it reads only the first text. The gid assertion carries the test, and the network-only test is its witness that the gid exists. See N2 for the plan text. |
| m3 | **Fixed.** The pin uses `tol=1e-10`, `rtol=1e-8`. The smallest pinned cell is 0.0041, and the relative error of a probability is about the logit error, so the pin tolerates a solver change at the optimum. |
| m4 | **Fixed.** Mutation D fails it. |
| m5 | **Fixed.** The message is pinned and has a witness: without the window there is no reason. |
| m6 | **Fixed (first option).** See "What I ran". `ContinuousSurvivalTMLE(treatment_learner=)` is now refused at construction. See m1 below for the remaining continuous-time slots. |
| N1–N4 | **Fixed.** The parameters are gone and the one caller and the mutation helper are updated. The mask mutation still fails as intended. |

## Findings

### m1 (minor). The continuous-time hazard libraries still take a `HazardNetwork` at construction; H32 now reads as if every other slot refuses it early

`survival/engine.py:621-624` (`hazard_library`, `censoring_library`) and
`survival/longitudinal.py:608` (`hazard_library`, `visit_library`, `censoring_library`) are not
checked. `docs/technical-reference/scope-and-refusals.md` H32, as amended, does two things:
- it lists `ContinuousSurvivalTMLE`'s treatment learner as refused at construction;
- it says "any other caller that resolves a learner … refuses it when it resolves the learner,
  before that learner fits".

These library members never go through `resolve_learner`.

**Failure scenario.** `ContinuousSurvivalTMLE([1.0], n_folds=2,
hazard_library=[HazardNetwork()]).fit(df, ...)` builds without error. It then raises `TypeError` with
the H32 text from inside the fit, after the setup and any earlier nuisance work. A user reading H32
expects a construction-time `CapabilityError`, as for `treatment_learner` beside it.

**Fix.** Do one of these:
- In both constructors, refuse any `JointHazardLearner` member of the libraries with
  `misplaced_hazard_learner`, next to the new `treatment_learner` check, and add one line to
  `test_the_continuous_time_treatment_learner`;
- or add "a continuous-time hazard, visit or censoring library member, which raises `TypeError` when
  fitted" to H32's trigger list.

The first is three lines and matches the rest of the remediation.

### N1 (nit). Plan 6.1 still says the `learners` plot draws the network losses

Plan rev 2.3, section 6.1, says "the plot draws the training and validation loss per fold", with no
condition. The code and both docs pages now say the plot draws them only when no other model is a
Super Learner, and so not with the default treatment and censoring learners. This is for the plan
owner: amend 6.1 to the condition, or open a follow-up to draw the network panel beside the Super
Learner panels.

### N2 (nit). The m2 test's title check is weak on its own

`test_torch_hazard_network.py:659` reads only `fig.texts[0]`. A second figure-level text would slip
past it. The gid assertion on the next lines carries the test, so this is cosmetic. It could check
`all(t.get_text() != ... for t in fig.texts)`.

### N3 (nit). `run-time-and-memory.md` does not say that the network's folds ignore `n_jobs`

`docs/user-guide/run-time-and-memory.md:96-99` covers the thread limit and the cost of refits. It
does not say that a `HazardNetwork` hazard fit runs its outer folds one after another whatever
`n_jobs` is. The `fit_hazards` docstring and the deviation accepted in review 1 both say so. One
sentence there would tell users why `n_jobs` does not speed up the hazard step.

## Remediation diff: new defects

None besides m1. Notes on the diff:
- `resolve_learner`'s `hazard_slot` defaults to `False` and is keyword-only in use. Every caller
  that relied on the old unconditional `True` is one of the three hazard resolutions above.
- `_fold_empty_cells(events, weights, rows)`: dropping `at_risk` is sound, because
  `event_indicators` zeroes events off the risk set, and the docstring now says so.
- `fit_hazards`' `n_jobs` docstring and `_fit_joint_hazards`' docstring agree.
- The `ContinuousSurvivalTMLE` check runs before `_gap`'s cross-fit check, so a network with
  `cross_fit=False` gets the H32 text, not the cross-fit text. This is the better message.
- The pseudo-learner comment at `estimator.py:6325` is accurate. An explicit network as
  `pseudo_learner=` is refused at construction (`methods.py:600`), and also at resolution, because
  `hazard_slot` is `False` for it.

## Docs build

`sphinx-build -W --keep-going -b html docs <scratchpad>`, which is `nox -s docs` without the
install, run with `PYTHONPATH` set to the worktree's `src`: exit 0, no warnings. The worktree is
unchanged.

# Review 2 remediation

| finding | change |
| --- | --- |
| m1 | `ContinuousSurvivalTMLE` (`survival/engine.py`) now checks `treatment_learner` and every member of `hazard_library` and `censoring_library` in one loop, and `ContinuousLongitudinalTMLE` (`survival/longitudinal.py`) every member of `hazard_library`, `visit_library` and `censoring_library`: a `JointHazardLearner` raises `CapabilityError.from_refusal(misplaced_hazard_learner(...))`, the H32 text, at construction. New tests in `test_hazard_network_composition.py` (`test_a_continuous_time_survival_library_member`, `test_a_continuous_time_longitudinal_library_member`, parametrized over the slots) put a network beside a `CoxHazard`, pin the text, check no network fit ran, and witness that the same library without the network constructs. H32 in `scope-and-refusals.md` now lists these library members; the parameter table of `continuous-time-survival.md` and the refusal table of `continuous-time-longitudinal.md` say the same. The `survival-exact-times.md` waiver is updated. |
| N1 | Not touched: for the plan owner. |
| N2 | The title check reads every figure text: `all(text.get_text() != "Hazard network training" for text in fig.texts)`. |
| N3 | `run-time-and-memory.md` says a `HazardNetwork` hazard learner fits its outer folds one after another whatever `n_jobs` is. |

Checks: `CLEVERLY_REQUIRE_TORCH=1 pytest -n 2` on the two hazard-network files, 57 passed; the composition file with `torch` blocked, 31 passed, `torch` absent from `sys.modules`; `test_docs_map.py` and `test_docs_impact.py`, 44 passed; `test_documentation_links.py`, passed; `ruff format --check` and `ruff check` over the tree, clean; mypy on the two touched modules, clean; `tests.docs_impact --worktree --body-file .pr-b-body-waivers.txt`, PASS.

# Review 3 (default retune)

Scope: `git show d7e7e0fcb` (the `activation` parameter, the defaults `hidden=(64, 64, 64, 64)`,
`activation="silu"`, `lr=1e-3`, `patience=20`, the docstrings, `longitudinal-tmle.md`,
`nuisance-learners.md`, three tests), and the merge 814486688 of part A's head 230e07b67. The
tuning evidence is `rows/X94/hazard-tuning/`.

**Verdict: fix then merge.** Findings: 0 blockers, 1 major, 2 minors, 6 nits. The code is
correct and the choice is sound. The major is a stale study record, not a code defect.

## What I ran

- `CLEVERLY_REQUIRE_TORCH=1 pytest -q -n 0 tests/unit/test_torch_hazard_network.py
  tests/unit/test_hazard_network_composition.py tests/unit/test_torch_mlp.py` (torch venv,
  `PYTHONPATH=src`, one thread): 102 passed.
- `python -m sphinx -W --keep-going -b html docs <scratch>` (the `nox -s docs` command, built
  into a scratch directory): build succeeded, no warnings.
- Mutants, each reverted with `git checkout`, and the file checked byte-identical with `cmp`
  afterwards:
  1. `predict_hazards` always ReLU (`np.maximum` in place of `_activate(..., self.activation_)`):
     **survives `test_predictions_use_the_fitted_activation`**. Only
     `test_the_fit_approaches_the_table` fails, through its accuracy bound (R3-m1).
  2. `predict_hazards` reads `self.activation` instead of `self.activation_`: fails
     `test_predictions_use_the_fitted_activation`.
  3. The torch module always ReLU, with the numpy pass still SiLU: only the lookup-table
     accuracy bound fails (R3-m1).
- Tuning tables recomputed with the agent's `an.py` and `table.py`, plus a paired script of my own
  for the single comparisons the prose quotes.

## Checked and correct

- **Activation.** `fit_hazards` checks `activation` with part A's `_check_activation`, builds
  `torch.nn.SiLU` or `torch.nn.ReLU` between the linear blocks (none after the output layer), and
  stores `activation_` after training. `predict_hazards` applies part A's `_activate` with
  `activation_`, and part A's review 4 checked that function against `torch.nn.SiLU` and at
  extreme values. `set_params(activation="relu")` after a SiLU fit leaves the predictions
  bit-identical. `clone` carries `activation`. A pickled ReLU fit restores `activation_` and
  predicts identically. The no-torch test passes at the SiLU default, so `_activate` and its
  `expit` need no torch. `"tanh"`, `"SiLU"`, `" silu"`, `None`, `["silu"]` and `1` each raise
  `ValueError`. Seeding is unchanged: the same seed gives bitwise-equal fits.
- **Lookup-table bound at SiLU.** Over seeds 0 to 5, SiLU's largest error runs 0.016 to 0.046 and
  ReLU's 0.024 to 0.047, both under 0.065. The mean error is at most 0.013, under 0.025. The
  comment's figures (0.046 and 0.012, blind 0.154 and 0.067) match.
- **Selection hygiene.** The screens s1 to s4 use seeds 0 to 5, and the confirmation uses seeds
  6 to 13. `confirm.json` was written at 16:36:53, after s4 ended at 16:36:29, and it holds only
  `old` and `new`. `sb_quick.jsonl` (S-b pilot draws 0 to 19) and `sb_cpu.jsonl` hold only
  `old` and `new` and were written after `confirm.json`. `devlaws.py` imports nothing from the
  S-b law. So neither the confirmation seeds nor S-b chose anything. For the record, on S-b the
  new network lowers the arm-1 hazard RMSE by about 27% (ratio 0.73, better on 20 of 20 draws)
  and the arm-0 RMSE by about 10% (0.90, 16 of 20). One five-fold network-arm LTMLE fit costs
  about 1.24 times as much (three draws). These figures reached no doc.
- **Old defaults.** Every `old` row has `epochs - best = 20`, and the most epochs any run took
  is 95, so `max_epochs=500` never binds.
- **Confirmation table, recomputed** (`table.py confirm.jsonl`, 8 paired seeds a cell):

  | law | n = 500 | n = 2,000 | n = 10,000 | law |
  | --- | --- | --- | --- | --- |
  | RMSE, modifier | 0.971 | 0.781 | 0.948 | 0.896 |
  | RMSE, smooth | 0.906 | 0.879 | 0.849 | 0.878 |
  | RMSE, many nodes | 0.829 | 0.736 | 0.745 | 0.769 |
  | excess NLL, overall | | | | 0.659 |
  | CPU, overall | | | | 1.509 |

  Every claim in the docs matches: 0.85 overall (0.846), 0.90, 0.88 and 0.77 by law, 0.66, no
  cell worse (all RMSE and excess-NLL ratios below 1), 0.97 and 0.95 for the modifier law at
  n = 500 and 10,000, CPU 1.5 on average, and about 2 in exactly two cells (2.04 and 2.04).
- **Screening figures, recomputed** (`an.py s1..s4 old`, ratios against `old`, pooled seeds):
  two SiLU layers 0.942, three 0.904, four 0.863, five 0.857, four ReLU layers 0.927, `2e-3` at
  four layers 0.878, `1e-1` decay at four layers 0.854, (128, 128) at `3e-3` 1.058. On seeds 0 to
  2, `silu_3e-3` (patience 40) is 1.006 and `silu_1e-3` 0.964. Patience 40 against 20 at `1e-3`
  is 0.993. The treated-arm RMSE in the scarce region at n = 2,000 with the treatment products is
  0.75 against `old` (0.72 at `3e-3`). The overall products ratios are 0.945 and 0.966. All match
  the prose to its rounding.
- **The choice.** Four layers beats three and two by more than two standard errors. Five layers,
  a decay of `1e-1`, and four layers of 32 (`silu_1e-3_d4w32`: 0.98 of four of 64, at 1.10 times
  its CPU) are within noise of the chosen network and cost no less. The choice is sound.
- **lr and patience differ from part A.** The difference is justified. On the hazard laws, a
  higher rate did not help: `relu_3e-3` scored 1.018, `silu_3e-3` 1.006 and `silu_1e-2` 1.029,
  against 0.942 for SiLU at `1e-3`, and `2e-3` at four layers scored 1.017 of `1e-3`. A patience
  of 40 at `1e-3` bought 0.7% at 1.54 times the CPU. The `lr` docstring and the table's
  `lr` row both say "unlike the perceptrons", and `nuisance-learners.md:211-213` states the hazard
  network's own defaults and links to the reasons.
- **Merge.** 814486688 has parents 8fd9dcf2b and 230e07b67, and their merge base is 142443ccc.
  `git diff 8fd9dcf2b 814486688` is byte-identical to `git diff 142443ccc 230e07b67` except for the
  blob index line of `nuisance-learners.md`, the one file both sides touched. `git diff 230e07b67
  814486688` is identical to `git diff 142443ccc 8fd9dcf2b` except for that index line and two
  hunk offsets in the same file. So the merge is a clean union: it brought only part A's 11 files
  and lost nothing of part B's 41.
- **Docs.** `git grep` finds no page that still gives the hazard network ReLU or `(64, 64)`. The
  Farrell sentence (`longitudinal-tmle.md:1556-1558`) now excludes SiLU. The development-law
  descriptions match `devlaws.py`: P(A = 1 | W2 > 0.4) is 0.044 in the modifier law ("about 4%").

## Findings

**R3-M1 (major): the S-b declaration and pilot describe networks that no longer run.**
`tests/studies/torch_hazard_network.py:146-152` (`CONFIGURATION["network"]`) says the network arm
runs `HazardNetwork()` and `TorchMLPClassifier()` with "every other parameter at its default
(hidden=(64, 64), lr=1e-3, ... patience=20, ...)". After this commit the hazard network is four
SiLU layers. After the merge, both MLP slots are SiLU at `3e-3` with a patience of 40. The
committed pilot (`torch_hazard_network_pilot.csv`, `_noise.csv`, last written at 8fd9dcf2b), the
sizing pinned in `tests/unit/test_torch_hazard_network_design.py`, and its CPU projection were all
measured at the old defaults of both learners. `sb_cpu.jsonl` puts a new network-arm fit at 1.24
times the old cost, and `sb_quick.jsonl` shows the arm-1 hazard error moving by 27%, so the pilot's
SE ratios and its targeted bias (`progress.md`: about 0.5 SD on the arm-1 risks) no longer describe
the arm. The new test's comment ("the torch-hazard-network study measures it",
`tests/unit/test_torch_hazard_network.py:353-355`) holds only after a re-pilot. This is part A's
R4-m7 again, graded higher here because the `CONFIGURATION` string itself is now wrong.
*Fix:*
- Rewrite `CONFIGURATION["network"]` to name each learner's defaults, for example
  `HazardNetwork: hidden=(64, 64, 64, 64), activation='silu', lr=1e-3, patience=20, ...;
  TorchMLPClassifier: hidden=(64, 64), activation='silu', lr=3e-3, patience=40, ...`.
- Until the re-pilot, add one sentence to `torch_hazard_network_pilot.py:1-20` naming the defaults
  the pilot ran at.
- Record the S-b re-pilot, then the design test's re-pinning, as the next step in `progress.md`,
  before the S-b design review and the bias diagnosis.

**R3-m1 (minor): no test ties the numpy forward pass to the trained module.** Part A has
`test_the_numpy_forward_pass_is_the_trained_module` (`tests/unit/test_torch_mlp.py:368-390`). The
hazard network has no counterpart. `test_predictions_use_the_fitted_activation`
(`tests/unit/test_torch_hazard_network.py:369-384`) catches a predict that reads `activation`
instead of `activation_` (mutant 2). It passes when predict is always ReLU (mutant 1), because
its ReLU witness is predicted through the same path. A module that is always ReLU (mutant 3) also
passes it. Both mutants are caught only by the lookup-table accuracy bound, which has a 30% margin
at SiLU (0.046 against 0.065) and would miss a smaller mismatch. *Fix:* in `TestTheLearner`, port
part A's test, parametrized over `("silu", "SiLU")` and `("relu", "ReLU")`. Monkeypatch
`cleverly.learners.torch.hazard.train` to capture `args[1]` (the module) and assert its block
types. Push `(design - x_centre_) / x_scale_` through the module in float32, reshape to
`(n, T, J + 1)`, apply the `empty_cells_` mask and the softmax, drop column 0, and compare with
`predict_hazards` at `rtol=1e-5, atol=1e-6`. Show that mutants 1 and 3 fail it.

**R3-m2 (minor): the treatment-product figure "1.07 to 1.16" does not reproduce.**
`src/cleverly/learners/torch/hazard.py:45` says the products "raised the error on the eight-node
law at n = 500 (1.07 to 1.16)". The overall RMSE ratios of the two product arms at that cell are
1.011 (`1e-3`) and 1.070 (`3e-3`) against `old`, or 1.113 and 1.077 against the same network
without the products. Their treated-arm ratios are 1.153 and 1.139 against `old`, or 1.218 and
1.060 against their counterparts. No pairing gives 1.07 to 1.16. The page
(`longitudinal-tmle.md:1531-1533`) gives no figure and is right as written. *Fix:* "raised it on the
eight-node law at n = 500 (1.08 to 1.11 against the same network without the products)", or drop
the figure as the page does.

**Nits.**
1. The cost figures use the earlier network as their reference where the decision needs the
   nearest alternative. Five layers is 1.78 times `old` but 1.17 times four layers
   (`hazard.py:160`, `longitudinal-tmle.md:1521`). A patience of 40 is 1.66 times `old` but 1.54
   times a patience of 20 (`hazard.py:179-181`, `longitudinal-tmle.md:1525`), so "about 1.6" should
   be "about 1.5". Rates of `5e-4` and `3e-4` are 2.09 and 2.78 times `old` but 1.26 and 1.68
   times `1e-3` at the same patience of 40 (`hazard.py:169-170`, `longitudinal-tmle.md:1523`).
   *Fix:* quote the cost against the alternative compared, or say "against the earlier network".
2. `hazard.py:175`: "256 units did no better (0.943 against 0.942)". `silu_1e-3_b256` ran at a
   patience of 40, so the like-for-like reference is `silu_1e-3_p40` (0.936), with a paired ratio
   of 1.008. The conclusion holds. *Fix:* "0.943 against 0.936 at the same patience of 40".
3. `longitudinal-tmle.md:1523`: "`3e-3` gave 1.01 at two SiLU layers against 0.96 at `1e-3`"
   omits that the `3e-3` arm ran at a patience of 40 and the `1e-3` one at 20, which the docstring
   (`hazard.py:166-168`) states. *Fix:* add "with a patience of 40", or "(the `3e-3` arm at a
   patience of 40)".
4. "Rare events" for the eight-node law (`hazard.py:34`, `longitudinal-tmle.md:1517`): its
   per-node event rate among those at risk is 0.11, against 0.14 and 0.15 for the other two laws.
   The events are rarer, not rare. *Fix:* "eight nodes with fewer events per node", or give the
   rate.
5. A decay of `1e-1` at four layers moves the RMSE ratio by 0.989 (2 SE 0.012), so "less than its
   noise" is right. It also lowers the excess NLL by 3.4% (0.966), which the docs leave out. *Fix
   (optional):* add "and the held-out likelihood by about 3%" to the `weight_decay` entry, so the
   reader sees what keeping the light decay gives up.
6. `activation_` is set and read but is not listed under Attributes (`hazard.py:188-199`). Part
   A's estimators also omit it. *Fix:* add `activation_ : str` ("the activation the fit used,
   which prediction reads") in both modules.

# Review 3 remediation

Commits 3e2046010 (the fixes) and b0d2baa03 (the test tables of `longitudinal-tmle.md` and
`nuisance-learners.md` name the new forward-pass test). Targeted tests (`test_torch_hazard_network.py`, `test_hazard_network_composition.py`,
`test_torch_mlp.py`, one worker, `CLEVERLY_REQUIRE_TORCH=1`): 104 passed. Ruff format and check
over the tree and mypy on both modules clean.

| finding | change |
| --- | --- |
| R3-M1 | `CONFIGURATION["network"]` names each learner's defaults: `HazardNetwork` (64, 64, 64, 64), SiLU, `1e-3`, patience 20; `TorchMLPClassifier` (64, 64), SiLU, `3e-3`, patience 40; both with decay `1e-4`, batch 128, 500 epochs, validation 0.2. The pilot docstring says the committed summaries ran at the earlier defaults of both learners. `progress.md` records the S-b re-pilot and the design test's re-pinning as the next S-b step, before the design review and the bias diagnosis. |
| R3-m1 | `TestTheLearner::test_the_numpy_forward_pass_is_the_trained_module`, parametrized over SiLU and ReLU: captures the module from `hazard.train`, checks its block types (two activations at `hidden=(8, 8)`), pushes the standardized design through it in float32, masks one empty cell, takes the softmax and drops the no-event column, and compares with `predict_hazards` at `rtol=1e-5, atol=1e-6`; the empty cell is exactly zero. Mutant 1 (predict always ReLU) and mutant 3 (module always ReLU) each fail its SiLU case; the file was restored and checked with `cmp`. |
| R3-m2 | "1.08 to 1.11 against the same network without the products". |
| nit 1 | Five layers "about 1.2 times the cost of four"; a patience of 40 "about 1.5 times as much"; rates of `5e-4` and `3e-4` "about 1.3 and 1.7 times as much as `1e-3`" at the same patience of 40, in the docstring and the page's table. |
| nit 2 | "0.943 against 0.936 at the same patience of 40"; the page says "at the same patience of 40". |
| nit 3 | The page's `lr` row says "`3e-3` with a patience of 40". |
| nit 4 | "eight nodes with fewer events per node (0.11 among those at risk, against 0.14 and 0.15)" in the module docstring and the page. |
| nit 5 | The `weight_decay` entry and the page's row add that `1e-1` lowered the excess held-out negative log-likelihood by about 3%. |
| nit 6 | `activation_ : str` under Attributes in `HazardNetwork`, `TorchMLPRegressor` and `TorchMLPClassifier`. |

The docs build (`python -m sphinx -W --keep-going -b html docs <scratch>`) at 3e2046010 succeeded with no
warnings.
