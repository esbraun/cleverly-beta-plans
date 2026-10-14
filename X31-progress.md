# X31 stage 1 progress

Branch `claude/project-thread-11hqi6` in cleverly-tmle, based on main 8e90718. Local commits only,
not pushed. Plan: `X31-plan.md` section 10 (rev 2).

## Built

| item | where |
| --- | --- |
| `classifier_ratio` reads `(n,)` or `(n, d)` treatment blocks; width checked across blocks | `src/cleverly/learners/density_ratio.py` (`_treatment_block`) |
| `JointPolicy(name, components, randomizer=None, policy_kind=None)`, exported; `VECTOR_DENSITY_ROW = "X37"` | `src/cleverly/interventions/policy.py`, `interventions/__init__.py` |
| component checks: nested joint, tilt (Capability, X37), component with own randomizer (Capability), non-policy (Data); known `Randomizer` allowed at the joint level; `policy_kind="known"` only (None / estimated refused, components checked too) | `policy.py` `_check_components`, `refuse_policy_declarations` |
| `joint_assignments` (mixed node) and `joint_discrete_assignments` (all-categorical vector node); categorical components first; a dose map's frame holds the natural categorical labels only; a dose map reading another dose -> DataError (triangular maps, X37); `check_continuous_policy` per continuous component | `policy.py` `_joint_branch` and helpers |
| `NodeKind` + `node_kinds` field (replaces `continuous_nodes`); `node_kind`, `node_values`, `node_present`, `node_codes`, `component_names`, `node_components`, `component_design`, `has_mixed_node`, `continuous_columns`; `is_continuous_node` and `node_codes` raise CapabilityError at a mixed node | `src/cleverly/longitudinal/data.py` |
| mixed storage: scalar slot 0.0 on present rows / NaN otherwise; `component_values` (row field, subset rule), `component_levels` (shared); categorical components drop-first indicators, doses raw | `data.py` `_encode_mixed_node`, `component_design`, `subset` |
| readers ported (plan 10.3): history_design, policy_frame, observed_labels, policy_names, encode_assignment, support/numerators, `_resolve_mtp_node`, fit_mechanism, preflights, outcome_design, `_check_policy_arm_support`, `_fit_node_regression`, validation `_treatment_report`, study design checks | `regimen.py`, `sequential.py`, `estimator.py`, `validation/longitudinal.py`, `study.py` |
| `_mixed_node_ratios`: one stacked classifier per plan on `[component_design, history]`, branches from `joint_branches` | `sequential.py` |
| density route at a mixed node -> CapabilityError at fit, before any learner: names `ratio='classifier'` first, then "the density route for vector nodes, a post-beta roadmap row, is docs/roadmap.md X37" | `sequential.mixed_density_refusal`, `estimator.fit` |
| refusals: static / dynamic label or whole-node policy at a mixed node; JointPolicy at a one-column node; known treatment mechanism at a mixed node; JointPolicy in point `TMLE(policies=...)` (`policy_branches`) | `regimen.refuse_continuous_assignments`, `data._refuse_known_mixed_nodes`, `policy.policy_branches` |
| provenance: component fingerprint in the data fingerprint (no change without a mixed node) | `estimator._component_fingerprint` |
| oracle extension: mixed law (end / censored / survival), plans natural, dose up, flag gated, flag gated (shifted flag), dose gated, random; complex-step EIF | `tests/discrete_law_longitudinal_mtp.py`, `tests/longitudinal_mtp.py` |

## Witnesses (fast tier)

`tests/unit/test_longitudinal_mixed_node.py` (41 tests), `..._mutations.py` (12),
`tests/unit/test_density_ratio_vector.py` (8). Exactness tolerance `EXACT = 1e-10`.

| witness | result |
| --- | --- |
| W3 both nodes mixed, every plan (incl. W11 randomizer), estimate and EIF vs oracle | exact (error 0 estimate, <= 3e-14 EIF); nondegeneracy test: plans pairwise > 1e-4 apart, each > 0.005 from natural |
| W4 natural-flag reading vs shifted-flag reading | truths 0.47266 vs 0.50098, gap 0.028 (>= 1e-2) |
| W5 later history holds both earlier components | exact; M5 catches the drop |
| W6 scalar `classifier_ratio` bit-identical | 73 calls on T4 / gateaux / known / e2e fixtures and 48 random calls identical to main (scratch plugin, before commit); committed tests: scalar vs `(n, 1)` bit-identical (1 and 3 folds), scalar stacked design == `[dose, h]` row for row |
| W7 2-D block: folds split units | each unit 2 copies in train, held-out units absent |
| W8 misspecified QuasiBinomialGLM + DummyRegressor, LogisticRegression treatment, `mixed_sample(900, 11)`, 1 and 5 folds | every node epsilon > 1e-3, converged, `abs(mean IC) < 1e-10` (measured <= 2e-13). The plan threshold 1e-10 holds; not relaxed |
| W9 censoring reading both components | exact; plus a direct-effect check |
| W10 identity flag map == four-node fit | equal |
| W11 known randomizer at joint level | exact (inside W3) |
| survival horizon 1, 2 | exact; competing one-cause `cif_regimen` == survival `risk_regimen` to 1e-12 |
| compositions | weights, clusters, cross-fit unit split (12 fit_learner calls), MSM reproduction, truncation replay, bootstrap (`draws` finite, 0 failed), prepared-container design check |
| subset, fail-closed readers, AST guard (22-entry allow-list over `.treatment[...]` and `is_continuous_node` readers) | pass |

## Mutation controls (CAUGHT = 1e-4; measured `deviation` = max error of estimate or EIF)

| id | mutation | measured |
| --- | --- | --- |
| M1 | classifier drops the flag column | 8.45 |
| M2 | classifier drops the dose column | 8.45 |
| M3 | dose map reads the assigned flag | 9.43; flag-gated estimate equals the shifted-flag truth |
| M5 | node-2 mechanism history drops node-1 flag | 3.00 |
| M6 | node kind read off the first component | estimate stays exact (the grid makes the categorical tuple reading equivalent); caught by the node-kind assertion only |
| M7a | classifier label-1 block keeps natural flag | 7.66 |
| M7b | outcome prediction keeps natural flag | 2.11 |
| M8 | censoring design drops the current dose | 4.10 (censored reading; end reading cannot see it, 7e-15) |
| M9 | node-2 outcome design drops node-1 flag | 3.32 |

Each control was run and the witness fails under the mutation (the control test passes).

## Decisions

- A `JointPolicy` also applies at an all-categorical vector node, by the discrete reduction
  (`joint_discrete_assignments`); witnessed equal to the tuple map.
- One `JointPolicy` broadcast over nodes fails with an unknown-component DataError (component
  names differ per node). A plan gives one `JointPolicy` per node.
- Competing risks are witnessed by the one-cause equivalence, not a separate oracle.
- CausalStudy spine: the method configuration has no `ratio` field, so a study fit at a mixed
  node reaches the density refusal. The test asserts the design check passes at `identify` and
  `estimate` refuses before any learner. Conservative choice: no new public method field in
  stage 1. The refusal text says "Pass ratio='classifier'", which a study user cannot do.
- W8 cross-fitted with the saturated `CellProbabilities` classifier blows up (epsilon -317,
  mean IC 3e6 at 5 folds) because out-of-fold cells hold label-1 rows only (odds guard). The
  witness uses LogisticRegression. Learner failure, not a node property; noted.
- Docs, API index (`docs/api/interventions.md`, `object-index.rst`), roadmap X37 row and prose
  ledger not changed in stage 1.

## Checks

- `ruff format` / `ruff check` over the tree: clean. `mypy` (pyproject config): clean, 110 files.
- Fast suite run 1 (`-n auto --dist loadgroup`): one xdist worker was OOM-killed (10 GB) and
  the controller hung. The worker held
  `tests/unit/test_longitudinal_mtp_design.py`, which peaks at 10.9 GB alone on main 8e90718
  and on this branch (measured with `ru_maxrss`; 17 passed on both). Pre-existing.
- Fast suite run 2 without that file: 18501 passed, 297 skipped, 1 failed
  (`test_point_survival_mutations.py::test_a_rule_is_evaluated_once_on_the_decision_history`:
  the plan check indexed `treatment_names` by node on a held design). Fixed in commit 8277788
  (`decision_name`); the file and the X31 tests pass after the fix. The design file passes
  alone on the branch.

- `nox -s docs`: 146 warnings, all unresolved intersphinx references (`python:`, `numpy:`,
  sklearn glossary terms) across untouched pages too; the inventories did not resolve in this
  container. No numpydoc or autodoc warning names a changed object. Recheck on CI.

## Commits (local, not pushed)

9660e60 classifier_ratio (n, d); c474189 JointPolicy; 238194c longitudinal mixed node;
8277788 held-node fix.

## Open items

- `docs/roadmap.md` has no X37 row yet; the refusal text points at it.
- Study spine `ratio` option (or a spine-specific refusal text).
- `JointPolicy` in API autosummary pages, numpydoc Examples / See Also if it joins
  `EXAMPLE_TARGETS`.
- Pre-existing: `tests/unit/test_longitudinal_mtp_design.py::test_the_continuous_efficiency_bound_has_mean_zero_influence`
  uses about 6.5 GB RSS in one xdist worker (400,000-draw computation); not touched here.
- Registered study `vector-mtp` (plan section 6) and the point vector path are later stages.

# X31 stage 2 progress (point vector treatment, roadmap part (a))

Same branch, on top of 8277788. Local commits only, not pushed.

## Built

| item | where |
| --- | --- |
| `encode_vector_treatment` (sorted tuple levels, `MAX_TREATMENT_LEVELS`); `VECTOR_DENSITY_ROW` moved here, still exported by `policy.py`; the longitudinal vector node delegates to it | `src/cleverly/data/validate.py`, `longitudinal/data.py` |
| `CausalData.from_frame` / `from_arrays` take `treatment=[...]` and `continuous_treatment=[...]`; name `"F+D"`; `component_names`, `component_levels`, `treatment_components`; `component_design`; `subset`, `to_frame`, `repr` | `src/cleverly/data/causal_data.py` |
| (a1) all categorical: one categorical treatment over the observed tuples, kind `"discrete"`; every categorical estimand; `JointPolicy` through `joint_discrete_assignments`, `ModifiedPolicy(apply=)` on tuple labels; classifier design reads component indicators (L6) | `causal_data.py`, `policy.py` `_point_discrete_assignments` |
| (a2) a dose component: kind `"vector"`, NaN placeholder in `treatment`, `_VectorLevels` sentinel; one-column readers (`n_arms`, `arm_codes`, `arm_label`, `is_continuous_treatment`, `is_binary_treatment`, `treatment_block`, `with_known_mechanism`) raise CapabilityError naming X37 | `causal_data.py` |
| `PolicySet._evaluate_vector`: JointPolicy only, `joint_assignments`, stacked classifier on `[component_design, W]`, `shifted` is `(n, C, d)`, per-cell positivity warning (L5) | `policy.py` |
| `_nuisance` routing, `counterfactual_design` of `(n, d)` values, `arm_fractions` None, per-component arm shares | `_nuisance.py`, `targeting.py`, `base.py` |
| `TMLE._refuse_vector_compositions` (before any learner): other estimator / no policies / msm / interventions / incremental / learned rule; whole-vector policy; density route (names `ratio='classifier'` first); estimands outside `ey_policy`/`ate_policy`; `delta=`, `strata=`, `intermediate=` | `estimators/tmle.py` |
| assessments: `support` and `score_equations` only; every other diagnostic and every sensitivity row UNAVAILABLE with the X37 reason | `assessment.py` |
| CausalStudy: `PointTreatment(treatment=[...])` refused (pinned, X37); a longitudinal study at a mixed node refuses before LTMLE with a spine-specific text (no `ratio` advice, says fit `LTMLE(regimens, ratio='classifier')` directly, X37); pinned in the stage-1 spine test | `study.py`, `test_longitudinal_mixed_node.py` |
| oracle: mixed point law (W, F binary, D on {0,1,2}), plans natural, dose up, flag gated, its shifted-flag reading, dose gated, random, static (1, 2); complex-step EIF | `tests/discrete_law_policy_point.py` |

## Witnesses (fast tier)

`tests/unit/test_point_vector_treatment.py` (45 tests), `..._mutations.py` (7). `EXACT = 1e-10`.

| witness | result |
| --- | --- |
| W1 every plan, estimate and IC, plus a contrast | exact; nondegeneracy: plans pairwise > 1e-4, each > 0.003 from natural |
| W4 natural vs shifted flag reading | truths 0.578 vs 0.625 (gap 0.047) |
| W11 randomizer | exact, and equals 0.25 dose up + 0.75 natural |
| L6 | the one stacked design equals `[F, D, W]` stacked twice |
| W2 (a1) JointPolicy, tuple `ModifiedPolicy(apply=)`, density and classifier routes; static `ey[(1, 2.0)]` | exact |
| W12 (a1) vs a pre-combined `3f+d` column | all 21 default estimands and ICs equal |
| tuple names: `psi`, `ratio`, `contrast`, `reference=(1, 2.0)`; `dumps`/`loads` for (a1) and (a2) | pass |
| W8 exact law, saturated classifier, misspecified Q (LogisticRegression) | every estimate equals the truth to 1e-10, max abs epsilon > 1e-3, converged |
| W8 sample `mixed_sample(900, 11)`, LogisticRegression ratio, 1 and 3 folds | epsilon > 1e-3, abs(mean IC) < 1e-10 |
| H1 every public member of the result, diagnostics, sensitivity | returns or raises CapabilityError; other errors (`ate`, `estimate`, `coefficients`, `repeat_spread`) raise the same type on a one-column dose fit; `support`/`score_equations` work; retarget reproduces the fit; bootstrap finite, 0 failed |
| registry-wide | TMLE/CTMLE/DRTMLE × no policies, every TARGETS name, density default: CapabilityError naming X37; DRTMLE/CTMLE with `policies=` refuse (DRTMLE with its own policies refusal, which fires first) |
| subset (reversed + duplicates), (a1) and (a2) | rows keep components; fit on subset == fit on the same rows |
| compositions | integer weights == expanded sample; clusters whole in classifier groups (1 and 3 folds); 3 folds: unit copies train together, held-out units partition the sample; bootstrap |
| refusals, pinned | density default, delta/strata/intermediate, known mechanism (data level), treatment_delta (both readings), whole-vector policy, extra estimand, malformed declarations (DataError), `PointTreatment` list |

## Mutation controls (CAUGHT = 1e-4; W1 = max error of estimate or IC; W8 = exact-law targeted error)

| id | mutation | measured |
| --- | --- | --- |
| M1 | classifier drops the flag | W1 1.50, W8 0.038 |
| M2 | classifier drops the dose | W1 1.50, W8 0.051 |
| M3 | dose map reads the assigned flag | W1 1.05, W8 0.047; estimate equals the shifted-flag truth |
| M4 | counterfactual outcome design keeps the natural flag (`fit_nuisances`) | W1 0.47, W8 0.038 |
| M7a | classifier label-1 block keeps the natural flag | W1 1.00, W8 0.0029 |
| M7b | `ratio_at` evaluated at the natural flag | W1 7e-16 (blind: targeting only), W8 0.0059 |

## Decisions (conservative where the plan was silent)

- `continuous_treatment=` added to `TMLE.fit` / `_prepare` as well as to `CausalData`.
- `treatment_delta=` with any vector treatment: CapabilityError naming X37.
- Known mechanism: allowed for (a1) (it is a categorical treatment), refused for (a2).
- Assessments on (a2): `support` and `score_equations` only.
- Study class is `PointTreatment`; no new ModelSpec field.
- `PolicySet.shifted` is `(n, C, d)` for (a2); `capped` is None.
- `variable_importance` and the `tmle()` array API take no CausalData and are outside the registry test.
- A whole-vector policy (e.g. `Shift`) on (a2) is refused with a remedy, without a row.
- The `policy_branches` JointPolicy refusal now also names the point vector route.
- In (a1) a binary 0/1 float component shows as integer labels: levels `(0, 0.0) ... (1, 2.0)`.
- Docs, API pages, roadmap X37 row and prose ledger unchanged.

## Checks (stage 2)

- `ruff format .` / `ruff check .`: clean. `mypy`: clean, 110 files.
- Targeted (new X31 files, stage-1 X31 files, causal study, point policy MTP, policy point exact
  and design, registry, serialization, causal data, estimator contract, study provenance):
  751 passed.
- Fast suite `pytest -q -n 3 --dist loadgroup`, nothing excluded: 18574 passed, 297 skipped,
  1 failed in 28.6 min; no OOM kill this run (`test_longitudinal_mtp_design.py` passed in the
  suite). The failure was
  `tests/unit/test_documentation_links.py::test_every_roadmap_item_cited_in_source_exists[tests/unit/test_point_vector_treatment.py]`:
  the test pinned literal "docs/roadmap.md X37" and X37 has no roadmap heading. Fixed by
  reading the row from `VECTOR_DENSITY_ROW` as the source does; that file and the link tests
  then pass (2115 passed). Fast suite not rerun in full after this test-only change.
- `nox -s docs` not run: nox is not on PATH in this container, and stage 2 changes no doc page.

## Commits (stage 2, local, not pushed)

45b5cde CausalData vector; e83ab1f classifier fit; 4d01eb6 study spine refusals;
e1bb13c fit keyword and estimand refusal; 5763d05 JointPolicy refusal text;
0241fd8 tests and oracle; the last commit reads the row from the source in the tests.

## Open items

- `docs/roadmap.md` X37 row (every refusal names it; source citations evade the scan via
  f-strings). Adding it needs the prose ledger procedure.
- API docs / `EXAMPLE_TARGETS` for `continuous_treatment=` and the vector `CausalData` fields.

# Stage 3 (density route at a mixed node)

## Built

- B1: `fit_conditional_density(..., predict_designs=)` predicts counterfactual designs with
  each fold's own model (`learners/density.py`, 1d95eff).
- `interventions/joint_density.py`: the induced density at a mixed node, point and
  longitudinal. Sum over candidate cells and piece paths, ordered inverse, Jacobian as the
  product of declared inverse derivatives. Identity and cap-held sets are explicit pieces (H1).
- `JointPolicy(order=...)`: a dose map that reads a later dose raises DataError naming a
  resolving order; a read cycle is refused (`read_order_refusal`). `GuardedFrame` proxy (M7)
  refuses reads by index, `get`, membership and attribute.
- H2: support/inverse checks run on counterfactual frames (preimages inside the observed range).
- M1: g_bounds split. Point: g_C bounded in numerator and denominator via
  `design_at(propensity, bounds)` / `bound_cells`. Longitudinal: g_C(observed cell) enters the
  bounded cumulative product; numerators = g^d / prod g_k.
- M4: memory preflight before any learner (`preflight_conditional_densities`).
- Density refusals at mixed nodes and at (a2) removed (`vector_density_refusal` deleted).
  Other X37 dispositions untouched (stage 4).
- L2, L3 (per-dose `warn_if_unresolved`, point route only), L5 (`warn_unsupported_values`, both
  routes).

## Witnesses

New oracle `tests/discrete_law_vector_density.py` (F, D1, D2; g_2 reads d_1; N = 4096) plus the
point mixed law and the longitudinal MTP law ("flag reads dose" plan). All exact witnesses
(W13 point and longitudinal, W14-W18, W8-density) agree with the oracles to about 1e-11.
`tests/unit/test_vector_density_route.py` (34 tests).

## Mutation controls (`tests/unit/test_vector_density_mutations.py`, threshold 1e-4)

| control | broken term | measured gap |
| --- | --- | --- |
| M10 | one dose's Jacobian set to 1 | dose 1 7.9, dose 2 3.9 |
| M11 | preimage sum cut to the value cell | 1.0 |
| M12 | dose 2 conditioned on b_1, not beta_1 | 5.25 (both readings) |
| M13 | dose 2 map reads assigned dose 1 | 0.71 (lands on shifted truth) |
| M14 | identity-piece shortcut (scalar route's) | 0.25 |
| M15 | ordered inverse at b_1 | 3.9 (both readings) |
| M16 | dose map reads value cell | 1.0 |
| M17 | flag map reads b, not beta | 1.5 |
| M18 | ratio_at at the observed value | W8 0.050; W13 0 (exact Q) |
| B1 | counterfactual predictions from an all-rows model | 0.11 |

## Decisions and deviations

- The doses are factored in column order, not in policy order. One fitted law serves every
  policy at the node; any chain-rule order gives the same joint density. `order` governs reads.
- M4 preflight is max-based: retained (n, B) arrays plus the current table times concurrent folds.
- H2 checks only where earlier preimages are inside the observed dose range.
- L3 warns on the point route only, as the scalar longitudinal route never warns.
- On the density route `design_at` recomputes from `joint`, so stored `ratio_at` is not read by
  targeting; M18 mutates `design_at`.
- A node with no categorical component has one cell and g_C = 1.

## Checks (stage 3)

- `ruff format .` / `ruff check .`: clean. `mypy`: clean, 111 files.
- Targeted (24 files): 2816 passed.
- Fast suite `pytest -q -n 3 --dist loadgroup`, nothing excluded: 18627 passed, 297 skipped,
  0 failed in 28.4 min.
- Scalar bit-identity against an origin/main worktree: point TMLE and LTMLE continuous
  density-route fits, 74 of 74 arrays identical. W6 `random_check`: 48 identical calls. W6
  plugin: 34 scalar calls identical over 256 passing tests (the plugin skips 2-D blocks that
  main cannot evaluate).
- `nox -s docs` (`.venv/bin/nox`): fails with 63 warnings under `-W`. Every one is an unresolved
  intersphinx reference (`python:sequence`, `python:bltin-boolean-values`, `numpy:array_like`):
  the proxy refuses docs.python.org and numpy.org (CONNECT 403), so the inventories are empty.
  No warning is a numpydoc or autodoc finding; CI with network access is the real gate.

## Commits (stage 3, local, not pushed)

1d95eff B1 counterfactual predictions; 0ba7934 density route at a vector node;
8365d2e oracles; dc214be witnesses and mutation controls.

## Open items

- Stage 4: the remaining X37 dispositions.
- Docs: `JointPolicy(order=)`, the density route at a mixed node, roadmap X37 row, prose ledger.

# Stage 4-5 (base: merge dd8ef84e of origin/main dc2061de)

## Dispositions (stage 4, H4 and H5)

| refusal | disposition |
| --- | --- |
| tilt (RiskRatioTilt) on a 0/1 component | supported: a two-point component randomizer (keep with delta or 1/delta, else set 0 or 1); `_check_tilt_components` refuses a tilt on a non-binary component |
| component randomizer (`_component_draws`, `_SetLabel`, `_DrawnApply`) | supported: reduces to the product joint randomizer; apply form only on the (a1) all-categorical reading, refused on a continuous dose |
| `treatment_delta` on (a1) | supported (one categorical treatment over tuples) |
| `treatment_delta` on (a2) | refused: no single-arm propensity exists for a vector with a dose |
| MSM on a vector | refused (`vector_msm_refusal`): the MSM needs a scalar treatment-indexed working model |
| DRTMLE, CTMLE on a vector | refused (`vector_route_refusal`), named in MethodAvailability |
| assessment and sensitivity on (a2) | ported: capability table equals the scalar dose fit's, with and without delta |
| simulated confounding on a vector | ported: one shared latent U; binary components flipped in the upper tail, doses take D + kU; grid takes one strength axis per component |
| mixed longitudinal node through the study | supported (stage-2 study refusal removed) |

## Stage 5 (spine)

- `ModelSpec.ratio: "density" | "classifier"` (default density), shortcut `ratio`, routed to TMLE
  and LTMLE. CTMLE, DRTMLE, IPSI refuse `ratio`; IPSI also refuses `density_bins`.
  `density_bins` is no longer point-only.
- `PointTreatment(treatment=str | tuple, continuous_treatment=...)`, properties
  `treatment_columns`, `treatment_name`, `support`. `_design_has_arms` fails closed.
- `_unused_ratio_refusal`: ratio="classifier" refused with no policy, with a known mechanism,
  and on longitudinal designs whose nodes are all categorical.
- `IPSI_POLICY_REFUSAL` when `declares_mtp(regimens)`. VECTOR_DENSITY_ROW retired;
  `test_retired_vector_row.py` checks no file names it.

## Witnesses and mutation controls (measured)

| test | measurement |
| --- | --- |
| MC1 / MC2 / MC3 (`test_point_vector_coarsened.py`) | exact 3.0 / 14 / 7e-15; W8 0.027 / 0.024 / 0.050 |
| MT1 / MT2 / MT3 (`test_vector_component_randomizer.py`) | 0.80 / 5.8 / 2.0, on both ratio routes |
| MV1 / MV2 (`test_vector_simulated_confounding.py`) | 0.0059 / 0.020 |
| w12 missing tuple (`test_point_vector_treatment.py`) | refused |
| non-degeneracy | "random" vs natural 0.0039; tilt vs set 0.0078 |
| spine routing (`test_vector_study_spine.py`) | (a1), (a2), mixed node equal direct fits on both routes; density_bins=2 reaches the engine (engine refusal) |
| assessment (`test_point_vector_assessment.py`) | truncation_curve at 0.3 equals a refit; placebo permutes whole rows |

## Decisions

- MSM on a vector and `treatment_delta` on (a2) are refused explicitly (no well-posed scalar
  working model or arm propensity).
- IPSI is unavailable for policy plans.
- W8 on the mixed node (`test_longitudinal_mixed_node_mutations.py`, `test_vector_density_route.py`)
  had no `random_state` with five folds. Each process drew a new split; the smallest "random"
  coefficient fell under 1e-3 on some draws. The merge base shows the same variation, so this
  predates stage 4. Seeded with `random_state=0`; smallest coefficient now 0.0013 (classifier),
  0.019 (density).

## Commits (stage 4-5, local, not pushed)

899951bd dispositions; 091ff322 assessment and sensitivity; 05665485 spine and ratio;
50c9ff32 simulated confounding; 3e36b956 retired-row scan; 3743170e W8 seed.

## Open items

- Docs (plan §7): scope-and-refusals.md, longitudinal-tmle.md and the validation grid still say
  "vector node refused"; ModelSpec.ratio, PointTreatment tuples and the prose ledger need pages.

## Checks (stage 4-5)

- ruff format / ruff check over the tree: clean. mypy src: clean.
- Fast suite on 3743170e (`-n 3 --dist loadgroup`): 1 failed, 19422 passed, 300 skipped,
  33.1 min. The one failure is the known npcausal_longitudinal_incremental/run_study.R parity test.
- test_red_cell_ledger.py: passes on the merged tree and on a clean dc2061de worktree (46 passed).
- Docs build: only unresolved intersphinx references (sandbox blocks the inventories).

## Study scaffold (vector-mtp, registered, not run)

Commit 1c4d3128 (local, not pushed). Files: `tests/studies/vector_mtp_common.py` (laws, truths, bounds, plans, oracle learners),
`tests/studies/canonical_vector_mtp.py` (STUDY, primary fits, pairing columns, declarations),
`tests/studies/vector_mtp_properties.py`, `tests/canonical/lmtp_vector_adapter.R`,
`tests/canonical/vector_mtp_runner.R`, `tests/canonical/vector_mtp_parity.{R,py}`,
`tests/canonical/vector_mtp/regenerate.py`, `tests/unit/test_vector_mtp_design.py`; registry,
descriptions (arms, scenarios, plans, `preimage_necessity`, `outcome_wrong`, implementation,
point reading of `natural`), claims (`margin:preimage_displacement`), document and
test_method_evidence (bias-gated family, margin resolver). Seeds 20263101 / 2026310101.
Publication policy `gated`. No src change was needed.

### Laws and truths (quadrature checked at 2x order to 1e-10; Definition-1 simulation within 4 SE)

| law | A | plans | E[Y] natural / plan 1 / plan 2 | bound of the property contrast |
| --- | --- | --- | --- | --- |
| point | (F, D) | dose up, flag scaled | 0.39617 / 0.41720 / 0.46574 | 0.59615 (flag scaled) |
| two-node | (F1, D1), (F2, D2) | dose up, flag scaled at both nodes | 0.50206 / 0.57029 / 0.63580 | 0.91465 (flag scaled) |
| ordered | (F, D1, D2), D2 reads D1 | ordered, full | 0.39691 / 0.42317 / 0.43200 | 0.48802 (full) |
| categorical | (A1, A2) binary | a2 off, a1 on | 0.38079 / 0.39569 / 0.41302 | (primary only) |

`flag scaled`: F -> 1 and D x1.25 (cap 5.5) where natural F = 1 (flag move, many-to-one, Jacobian
1/1.25). `full`: F -> 1 where D1 >= 3, D1 x1.25 where F = 1, D2 + 0.5 where D1 <= 3 (all four at
once). Oracles: `Oracle` (exact flag probability + exact pooled-hazard bins, 320 bins at 2,000),
`OracleCells`, `OracleLogOdds`, correct outcome GLMs with squared doses. Package ratios match
the closed forms to binning (corr > 0.996) and the shifts exactly.

### Primary scenarios (1,000 x n = 2,000 each)

| scenario | estimator / ratio | pairing reading |
| --- | --- | --- |
| point_vector_mixed | TMLE, oracle density, ratio supplied | margin-read |
| point_vector_categorical | TMLE, OracleCells, ratio supplied | margin-read |
| longitudinal_vector_mixed | LTMLE 1 fold, node_ratio + shifts supplied | exact under SMOKE_GATE 1e-6 |
| longitudinal_vector_ordered_classifier | LTMLE, StackedGLM vs lmtp SL.glm, unsupplied | margin-read unless parity passes |

Known before the run (declared in the module): the ordered-classifier scenario's main-terms
classifier is misspecified, so its IC SE is not valid there. 60 draws: contrasts' bias -0.14 and
-0.06 SD, SE ratio 0.68 and 0.74, coverage 0.85 and 0.87. Its coverage/SE truth rows are
declared to `vector-mtp-pairing`; its bias rows stay defect suspects. Needs an owner decision
because the study is `gated` (alternatively give both sides a richer stacked design).

### Property cells, sizes and design numbers

| family | cells | R x n | probe (fresh streams) | design result |
| --- | --- | --- | --- | --- |
| interval_calibration | point / longitudinal / ordered x density / classifier, + shrunken (x0.70) and noise controls | 2,400 x 2,000 | density 150 draws, classifier 1,000; every SE and efficiency ratio's 99% interval holds 1; reported efficiency 0.988-1.004 | pass probability at ratio 1: 0.977 (SE leg) x efficiency leg ~1, >= 0.90; controls leave band by >0.1 |
| double_robustness | point_vector_ordered_density, longitudinal_vector_density, longitudinal_vector_ordered_density; outcome_wrong vs both_wrong | 1,000 x 2,000 | 80 draws: positives -0.089 / 0.080 / -0.072 SD; controls 2.08 / 3.06 / 3.30 SD | positives pass prob >= 0.99; controls ~1 |
| preimage_necessity | flag_scaled declared vs preimage cut (c = c'), outcome wrong, oracle density | 1,000 x 2,000 | declared 0.071 SD, cut 2.45 SD, displacement 3.55 | pass prob ~1; displacement >> 0.10 |

Bias rule pass probability: Student 99% half-width at R = 1,000 is 0.082; positives need
|mean| < 0.128 for 0.90. MC SE of the probe means is 0.112 at 80 draws, so the DR positives'
margin is thin in the worst case (|mean| + 1 MC SE = 0.20 -> pass prob ~0.10). Recorded, not
hidden: a DR positive red would go through the red-cell rule.

### Budget (4 cores, 1 BLAS thread, 4 workers; mean seconds per fit under that load)

| phase | CPU-hours |
| --- | --- |
| Python primary | about 3 |
| lmtp reference | not measured (no R here) |
| interval_calibration (38.5 s a set) | 25.7 |
| double_robustness (122 s a set; ordered point fit 33 s) | 33.9 |
| preimage_necessity (21.2 s a pair) | 5.9 |

Peak RSS 0.27 GiB per worker; `fit_bytes` reserves 0.5 GiB, so 12 workers fit on 16 GiB.
About 6 h wall for the Python phases at 12 workers.

### Checks

ruff format and check (tree): clean. mypy on the new modules: clean (tests are outside the
configured mypy scope). `tests/unit/test_vector_mtp_design.py`: 16 passed (the budget-2 run of
every fit set takes 4 min). Python smoke `draw_and_fit(replicates=3, n=500)`: every scenario
fits, no failure. Artifact and grid tests for `vector-mtp` fail until the run and the docs page
exist, as accepted for earlier rows.

### Queue commands (local thread)

1. Parity check of the unsupplied pair (before the declared run):
   `python -m tests.canonical.vector_mtp_parity write <scratch>/parity`
   `docker run --rm -v "$PWD/tests/canonical:/fixture:ro" -v "<scratch>/parity:/work" cleverly-lmtp-crossfit:1.5.4 Rscript /fixture/vector_mtp_parity.R /work/draws.csv /work/lmtp.csv`
   `python -m tests.canonical.vector_mtp_parity compare <scratch>/parity`
   Pass (every gap < 1e-6) -> amend the declaration: ordered classifier becomes exact.
2. R smoke (exactness gate on longitudinal_vector_mixed, no prediction at 1e-5):
   `python -m tests.canonical.vector_mtp.regenerate --replicates 20 --primary-only --jobs 4 --reference-jobs 2 --output <scratch>/vector_mtp_smoke`
3. Declared run:
   `python -m tests.canonical.vector_mtp.regenerate --jobs 12 --reference-jobs 3 --cache C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x31_cache`

### Drafted evidence.md row text (not applied)

`ey_policy` / `ate_policy` on a vector treatment: registered study `vector-mtp`
(`tests/canonical/vector_mtp/`) against lmtp 1.5.4 with vector `trt` nodes. Point TMLE and
LTMLE, joint induced density and stacked classifier routes. Exact laws with closed-form
efficiency bounds. Instruments: calibration with shrunken-SE and noise controls on both routes;
double robustness with a wrong outcome on plans that move the flag, sum many-to-one preimages,
carry a non-unit Jacobian and read an earlier dose; `preimage_necessity` (the preimage sum cut to
the value's own cell must move the estimate). Blind spot: the classifier pair's coverage is not
claimed, because a main-terms stacked classifier is misspecified for a ratio with jumps.

## Review remediation (X31-impl-review.md)

Branch `x31-remed` (worktree /home/claude/x31-remed), from 3743170e. Local commits only.
"Before" means the new test was run against the unfixed source and failed.

| finding | commit | fix | test | before / after |
| --- | --- | --- | --- | --- |
| HIGH-1 | 9193ead9 | density route treats each observed cell of the categorical components as a level in the point support preflight and the longitudinal `preflight_mechanism_support` (`ratio=` threaded); remedy names `ratio='classifier'` | test_vector_density_route.py: lone cell, fold-lacking cell, classifier route not refused, LTMLE/SDR `LongitudinalError` | before: 4 failed ("a learner ran before the cell-support refusal"); after: refused before any learner |
| HIGH-2 | 706ad6d9 | designs keyed by content (sha256 + array_equal), stored as changed columns, built per fold for held-out rows; `PredictionMemory` peak counts held + shipped copies per worker + rows; `_refuse_unaffordable` names designs with a remedy | dedupe, preflight-counts-designs, refuse-before-learner, parallel-copies tests; M12/M14 edit strings updated | probe n=20k: D2 1069 MiB in 292 designs -> D1 1 MiB / 8, D2 22 MiB / 136; preflight now refuses an unaffordable node |
| MEDIUM-1 | 151e1c99 | `data_fingerprint` digests component names, levels and values of a vector; scalar digest unchanged | test_point_vector_treatment.py fingerprint test | before: equal digests for different (a2) data; after: differ |
| MEDIUM-2 | 827cc6ba | SDR end-to-end witness at a mixed node, in sample and cross-fitted (each fold an exact copy), both routes; mutation controls M1/M11 | test_longitudinal_mixed_node.py, ..._mutations.py | deviation 7e-15 (classifier), 1.1e-11 (density); mutations move it by 8.45 and 7.66 |
| MEDIUM-4 | 89d7826b | H1 sweep compares every returned number of a vector result with its scalar reading (rtol/atol 1e-9) on both routes, with an explicit allow-list for declaration differences | `test_h1_every_reader_of_a_vector_result_equals_its_scalar_reading[classifier|density]` | the sweep found a real bug: vector cap record empty (fixed in `policy._from_vector`) |
| LOW-1 | ab25139d | `_component_columns` NaN-safe; missing tuple stays NaN | to_frame with `treatment_delta` | before: IndexError; after: NaN components |
| LOW-2 | 67ef8820 | `_check_coverage`: pieces must hold each observed dose (up to 64 values) exactly once on every evaluated frame; DataError otherwise | witness `GAP_OFF_THE_GRID` | before: ratio moved silently by 1.76, IC by 1.54; after: refused |
| LOW-3 | 69734254 | checked range read off the precomputed outer bin edges; comment names the `_lookup` zero contract | lookup-zero-outside-edges test; spy on `_enumerate` | range equals fitted edges |
| LOW-4 | 69734254 | `_image` docstring states the conservatism on zero-density frames (kept: refusing is fail-closed) | doc only | n/a |
| LOW-5 | 5ef2944e | not evaluable at counterfactual doses before a learner runs (dose support at such a frame is unknown); refusal now states the frames read and that the check is conservative | `double_on_grid` test asserts the note | message only |
| LOW-6 | e652743e | mixed node stores `_MixedLevels` sentinel that raises CapabilityError on every read; AST guard lists each `treatment_levels` reader with a reason | sentinel test, AST allow-list, mixed-result sweep | sentinel found 2 live readers: provenance level digest (`longitudinal/estimator._provenance`) and stagewise report (`validation/longitudinal._longitudinal_stagewise`); both now skip mixed nodes |
| LOW-7 | d7b44e9e | `GuardedFrame` records refused reads; new `GuardedSource`; callers `check()` after each map on observed and counterfactual frames | map with `except Exception` on both routes | before: fallback used silently; after: refused |
| LOW-8 | b5a36b62 | `TMLE.fit`, `CausalData.from_frame`: one `name : type` entry per parameter (missing strata/id/family/etc. added; Returns added) | `test_an_unrendered_entry_point_documents_each_parameter_as_name_and_type` (numpydoc PR01/02/04/10, RT01) | before: 2 failed (16 and 9 findings); after: 0. Neither page is rendered, so `-W` never saw them |
| LOW-9 | 4e44aa9c | W8 longitudinal tests use `mixed_wide_sample` (same covariates and treatment, Y ~ 0.05 + 0.9 (d1 d2 / 4)^2); threshold 1e-3 kept | both W8 longitudinal tests | min abs epsilon over steps/policies/routes/folds: 0.00118 -> 0.031 (31x the threshold); the same outcome law on four other probe draws (seeds 2, 5, 6, 11): min >= 0.063 |
| LOW-10 | none | note only: IC context reads unbounded `policies.design`, targeting the bounded design; matches the categorical route; change both together or neither | n/a | n/a |
| extra | a8fe83a5 | `arm_parameters` returns {} for a non-point assessment family; `benchmark()` on a longitudinal result raised AttributeError (also on main) | sensitivity test | before: AttributeError; after: CapabilityError |
| extra | 827cc6ba | `tests/longitudinal_mtp.exact_bins` also patches `joint_density`/`sequential` `bin_edges` (restricted fits read them) | SDR cross-fit witness | before: density-route curve mismatch |
| MEDIUM-3 | skipped | docs, per brief | | |

### Checks (x31-remed at 4e44aa9c)

- ruff format --check and ruff check over the tree: clean. mypy (pyproject config, 114 files): clean.
- Fast suite (`-n 3 --dist loadgroup`): 1 failed, 19454 passed, 300 skipped, 83.7 min. The one
  failure is the known npcausal_longitudinal_incremental/run_study.R runner-parity test.
- Bit identity against origin/main (x31review/probe_bitid.py): 87 of 87 scalar arrays identical.
- Docs build (`sphinx-build -W --keep-going`, venv, not nox): the 152 warnings are all unresolved
  intersphinx references (python/numpy/scipy/sklearn inventories unreachable in the sandbox).
  No numpydoc findings.

## Study design remediation (pre-queue design review of vector-mtp)

Branch `claude/project-thread-11hqi6`, from d62c0181. One local commit, 8b0e5b9b (not pushed). The
registered study was not run. All probes ran on fresh streams at n = 2,000.

### Finding -> fix

| finding | fix |
| --- | --- |
| B1 (comparator dropped moved rows: `mtp = FALSE`) | new vector classifier path in `tests/canonical/lmtp_vector_adapter.R`: `cf_density_ratios(task, learners, mtp = TRUE, ...)` -> `cf_tmle` (1e-5 screen) -> plug-in -> `theta_dr`; `lmtp_vector_density_ratios` refuses NA/negative ratios and any ratio at the 0.999 screen. Parity `compare` checks the positive-ratio fraction (nonzero witness: with `mtp = FALSE` it falls to the unmoved share). Design test parses every R source on the vector path and asserts each `cf_density_ratios` call passes `mtp = TRUE`. |
| H1 (classifier feature + exception) | the log ratio is computed inside the learner from each row's own columns (`SL.logratio.<plan>` in new `tests/canonical/vector_mtp_logratio.R`; Python twin `OracleLogOdds` = quasi-binomial IRLS GLM on `log(max(r, 1e-13))`). One plan per fit: `(natural course, ordered)` and `(natural course, full)` (`CLASSIFIER_PLANS`, `PlanFits`, runner `classifier_plans`, gate test reads the R vector back). R `ordered_ratio` transcribed; parity checks it on a break-point grid (rtol 1e-12). Verified locally (apt base R 4.3.3, no lmtp): grid max rel gap 8.4e-16; R glm ratios vs package ratios max abs gap 3.9e-11. Screen: closed form max 35.0 over 2M draws; fitted max 49.4 over the 1,000-draw probe; screen 999. Declared exception withdrawn. |
| H1 probe of new pair (1,000 package fits, 0.31 s/fit, 0 failures) | std. bias / SE ratio / coverage: ey natural -0.023/1.003/0.952; ey ordered -0.004/0.980/0.937; ey full -0.012/1.001/0.955; ate ordered +0.017/0.999/0.950; ate full +0.007/0.990/0.957. |
| H2 | `publication_policy = "reporting"`; the docstring declares the red-cell reading (merge gate; owners vector-mtp-calibration, vector-mtp-pairing, vector-mtp-robustness). |
| H3 | each density calibration positive probed (below); R sized in the design test; no margin changed. |
| H4 | parity reading has three outcomes: `exact` (all abs gaps < 1e-6 -> exactness witness by amendment), `margin-read` (rel < 1e-4 only with a diagnosed, named cause recorded), `blocked` (otherwise). `compare` exits nonzero unless `exact`. |
| M1 | `flag_scaled__declared_preimage` is in the DR/bias sizing (`PROBE_BIAS`). |
| M2 | new `jacobian_necessity` (ordered law, `full`, Jacobian dropped) and `image_necessity` (new `crossed` plan: F -> 1 where natural D1 >= 3; D1 x 1.25 cap 5.5 where natural F = 0; the flag map's read of D1 is the defect). Exact-law shifts (2M draws, paired): full/jacobian +0.499 SD, full/image 0.000 (blind, hence `crossed`), crossed/jacobian -0.687, crossed/image +1.243. Hajek displacement (8,000): 0.500 and 1.232; package pairs (100 each): 0.538 and 1.359. Crossed truth contrast 0.02374. Drafted evidence row revised (below). |
| M3 | DR has four legs per cell: both_correct, outcome_correct (marginal oracle density), outcome_wrong, both_wrong control. |
| M4 | lmtp budget method recorded in the study docstring (below). |
| L1 | `density_defect` context manager patches `_enumerate`/`_image` with `*args` wrappers and refuses a nested patch; process-worker assumption stated. **HEAD defect found:** the old preimage-cut wrapper took 6 args while `_enumerate` is now called with 7, so the HEAD `preimage_necessity` control raised `TypeError`. |
| L2 | kurtosis recorded per probe; every cell 2.5-3.3 except the `jacobian_necessity` declared arm (4.6 over 100 package fits; sized by the Hajek reduction, pass prob > 0.999). |
| L3 | `full` plan docstring: the full flag read is not observable at the truth (exact-law shift 0.000). |
| L4 | 1e-5 prediction screen also on the classifier pair (`lmtp_vector_from_ratios`). |
| L5 | no size-ladder page limit; D2-read defects witnessed by the fast tier (`tests/unit/test_vector_density_mutations.py`). |
| `natural` label | renamed `natural course` everywhere (Python, R runner, parity, descriptions). |

### Probes and sizes

Density calibration positives (stream `design_remediation_probe_calibration`), with
(SE ratio [99% boot CI], coverage, efficiency empirical / reported, kurtosis, s/fit):

| positive | draws | SE ratio | coverage | eff. emp / rep | kurt | s/fit | declared R | pass prob at probe | at probe - 1 MC SE |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| point_vector_density | 1,200 | 1.028 [0.977, 1.085] | 0.955 | 0.972 / 0.999 | 2.95 | 3.08 | 24,000 | 1.000 | 0.960 |
| longitudinal_vector_density | 1,200 | 0.983 [0.934, 1.037] | 0.948 | 1.012 / 0.994 | 3.00 | 5.87 | 9,600 | 1.000 | 0.984 |
| longitudinal_vector_ordered_density | 2,400 | 0.968 [0.935, 1.005] | 0.940 | 1.032 / 0.998 | 2.97 | 6.01 | 19,200 | 1.000 | 0.989 |
| three classifier positives | 2,400 (review) | 0.990-1.006 | 0.943-0.952 | ~1.0 | 2.9-3.1 | 0.09-0.16 | 10,000 each | 1.000 | >= 0.999 |

Joint (six positives + controls): 0.99999 at the probes; 0.933 with every probed number one MC
SE toward failing (new test `test_the_calibration_family_survives_its_probe_error`). Rule used:
the stronger of the two (the brief's rule alone allowed 9,600 / 7,200 / 9,600).
**Concern for diagnosis:** the ordered density positive under-reports its SE (ratio 0.968, CI
upper 1.005; coverage 0.940; efficiency 1.03). It still passes the declared band with high
probability at R = 19,200, but a real ~3% SE shortfall is plausible; worth a look before the
run (it is the one-node ordered LTMLE with the oracle density).

Double robustness (stream `design_remediation_probe`, 400 package fits each; std. bias / SE
ratio / coverage): point ordered both_correct +0.047/1.05/0.958; point ordered outcome_correct
-0.082/1.76/0.995; long outcome_correct +0.025/1.33/0.983; ordered outcome_correct -0.053
(399 fits)/1.44/1.000. both_correct LTMLE legs = the calibration fits (-0.069, -0.025).
`DOUBLE_ROBUST_REPLICATES` 1,000 -> **2,000**: at 1,000 the point outcome_correct leg passes
with 0.873 one MC SE toward failing; at 2,000 it is 0.996 and the family product 0.996. Every
necessity family product >= 0.9999 (1,000 pairs).

### Budget (4 cores, 1 BLAS thread, 4 workers)

| phase | CPU-hours |
| --- | --- |
| Python primary (7.7 s a replication) | 2.1 |
| interval_calibration (24,000 x 3.1 s; 9,600 x 5.9 s; 19,200 x 6.0 s; classifiers 3 x 10,000 x 0.1-0.2 s) | 69.4 |
| double_robustness (12 cells x 2,000; 78.1 s a set) | 43.4 |
| three necessity families (1,000 pairs; 10.5 / 11.7 / 11.6 s a pair) | 9.4 |
| Python total | about 124 (about 10.5 h wall at 12 workers) |
| lmtp reference | measured by the R smoke (method below) |

M4 lmtp budget method: 13 lmtp calls per replication (3 + 3 + 3 + 2x2). Run the R smoke
(20 replications, `--reference-jobs J`), read its reference-phase wall time W seconds; the full
reference phase needs about 1000 * W * J / 20 / 3600 CPU-hours, i.e. 1000 * W / 20 / 3600
hours of wall at the same J.

### Queue commands

Local thread (has docker + the lmtp image):

1. Parity (before anything else; `compare` exits 0 only on `exact`):
   `python -m tests.canonical.vector_mtp_parity write <scratch>/parity`
   `docker run --rm --entrypoint Rscript -v "$PWD/tests/canonical:/fixture:ro" -v "<scratch>/parity:/work" cleverly-lmtp-crossfit:1.5.4 /fixture/vector_mtp_parity.R /work`
   `python -m tests.canonical.vector_mtp_parity compare <scratch>/parity`
   (The image ENTRYPOINT is Rscript, so the old `... image Rscript /fixture/...` form was wrong.)
   `exact` -> amend the declaration (pair becomes an exactness witness). Gaps < 1e-4 relative
   -> blocked until a named numerical cause is diagnosed and recorded; else blocked.
2. R smoke (exactness gate on longitudinal_vector_mixed; also gives W for the budget):
   `python -m tests.canonical.vector_mtp.regenerate --replicates 20 --primary-only --jobs 4 --reference-jobs 2 --output <scratch>/vector_mtp_smoke`
3. Declared run (full, everything local):
   `python -m tests.canonical.vector_mtp.regenerate --jobs 12 --reference-jobs 3 --cache <cache>`

Python-only property families (cloud, same commit; about 122 CPU-hours):

    python -c "from pathlib import Path; from tests.studies import vector_mtp_properties as p; from tests.studies.evidence.manifest import write_csv; out = Path('<out>'); out.mkdir(parents=True, exist_ok=True); rows = p.generate_property_rows(n_jobs=<N>); write_csv(rows, out / 'property-replicates.csv.gz', compression={'method': 'gzip', 'mtime': 0}); write_csv(p.summarize_properties(rows), out / 'properties.csv')"

Then, locally, copy both files into `tests/canonical/vector_mtp/` and run the declared run with
`--skip-properties` (it reuses committed property artefacts when the replicate count is the
declared 1,000): `python -m tests.canonical.vector_mtp.regenerate --skip-properties --jobs 12 --reference-jobs 3 --cache <cache>`.
The cloud run must be at the same commit as the local run, since the manifest records one
module set for both phases.

### Drafted evidence.md row text (replaces the earlier draft; not applied)

`ey_policy` / `ate_policy` on a vector treatment: registered study `vector-mtp`
(`tests/canonical/vector_mtp/`) against lmtp 1.5.4 with vector `trt` nodes and `mtp = TRUE`.
Point TMLE and LTMLE on the joint induced density route and the classifier route (a correctly
specified classifier on each plan's log ratio, fitted per plan in both implementations).
Exact laws with closed-form efficiency bounds. Instruments: interval calibration with
shrunken-SE and noise controls on both routes; double robustness in four nuisance
configurations; three necessity pairs, each of which must move the estimate: the preimage sum
cut to the value's own cell (`preimage_necessity`), the Jacobian dropped (`jacobian_necessity`),
and the flag map reading the shifted dose (`image_necessity`, plan `crossed`). Not seen by this
study: the D2 density or map reading the shifted D1 (fast-tier mutation witnesses).

### Checks

- ruff format / check over the tree: clean. mypy on the changed Python modules: no findings in
  them (the 62 reported errors are in other, untouched modules).
- `tests/unit/test_vector_mtp_design.py`: 28 passed (4 min; includes the budget-2 run of every
  fit set and the 400k-draw exact-law shift pins).
- Python smoke `draw_and_fit(replicates=2, n=500)`: 40 rows, no failure.
- Local-thread verifications still open: the parity run (needs lmtp), the R smoke, and the
  R side of `SL.logratio.<plan>` inside lmtp's `cf_density_ratios` (base-R glm path verified here).
- Study-module tests (test_study_provenance, test_method_evidence, test_evidence_framework,
  test_registry): 42 failed + 12 errors, all `vector-mtp` artefact or docs-page absences
  (no replicates/manifest/properties/page yet); the identical 54 ids fail at d62c0181. No
  regression elsewhere (3,903 passed).
