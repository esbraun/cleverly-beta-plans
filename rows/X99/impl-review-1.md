# X99 implementation review 1 (PR 1 of plan section 8)

**Verdict: merge after fixes.**

Counts: blocker 1, major 1, minor 9, nit 5.

Scope reviewed: `git diff ea85583f 59028907` (ea85583f is the origin/main merge base, so this is the
row's own diff, 53 files; the eight row commits 009295c8..68e25c36 plus the merge 59028907). Plan
rev 6.1, sections 1-4, 6, 7 and 8 (PR 1).

## What I ran

- The six new modules, plus `test_plotting_result_matrix.py`, `test_sweep_coverage.py`,
  `test_structural_nested_mean.py`, `test_influence_gateaux_longitudinal_msm.py`,
  `test_summary_contract.py`, `test_summary_coverage.py`, `test_assessment_contract.py` and
  `test_refusal_codes.py`: **5288 passed** (14 min, `-n 4`). The study.py:7276 refusal-code
  failure noted in progress.md no longer reproduces on this head.
- `python -m tests.docs_impact --worktree --body-file rows/X99/pr-body-1.md`: **PASS** (6 waivers).
- Mutation runs. I mutated functions in memory through `tests/unit/_source_mutation.mutate` or a
  pytest plugin, and edited no repo file:
  - `cell_terms` residual on `step.initial` instead of `step.targeted`. It survives
    `test_b2_the_curve_is_the_derivative_of_the_functional[P]`,
    `test_b2_a_wrong_initial_fit_is_targeted_to_the_truth` and `test_b9[1]`. Under the shifted
    fit the curve's mean moves from 6e-16 to 0.022. The shipped
    `test_cross_fitted_longitudinal_msm.py::test_a_saturated_model_is_the_cross_fitted_per_regimen_report`
    catches it in 3 of 3 cases, so the fast suite as a whole sees it (minor m1).
  - The stage-A fluctuation loss weight set cell-specific (one on the reference cell), or set
    to one everywhere, in `_fit_node.projection_weight`. Both survive B1 (in sample and five
    folds), B2 and B6. Both fail `test_b11_one_right_nuisance_is_enough_after_the_node[wrong outcome]`.
    The weight therefore has a witness, B11.
- I rendered the `longitudinal_records:blip_projection` summary. Every rule and table line is 79
  columns against `Summary.WIDTH = 78`.

## Verified, no finding

- **Check 1, plan conformance.** Every PR 1 item is built: `from_node`, `full_history_design` and
  `full_history_names`, `KnownNodeMechanisms.from_node`, `cell_terms`, `keep_first` /
  `fold_first` / `_fold_first`, the `_influence` index note, `blip.py`, `_blip_summary.py`, the
  exports, `blip_key` / `classify_blip_fit`, the `blip` family and its rows, the plot redirects,
  the refusals, B1-B7, B9-B17 (B13 stage A) and B20, and the docs. The `_blip_features.py` move is
  a pure move: every line removed from `structural.py` reappears there. Nothing outside the plan
  changed. The `MSM.design` / `weights` annotations widen to `Callable[..., Any]`, which is needed
  for the three-argument closures.
- **Check 2, correctness**, traced on law P and on `make_longitudinal`:
  - The sub-panel baseline is `[W, L_1..L_t, A_1..A_{t-1}]`, unwindowed. Stage-A regressions
    read all of it, and M3 shows they must. φ is evaluated on the full panel at the sub-panel rows
    and reaches only the MSM design.
  - The two-cell design `_node_design` puts φ in the reference block for every cell and in the
    cell's own block, with the same `weight` returned for every label. `_read_node` gives
    β = M⁻¹ P_n w_obs w φ (Q*_a − Q*_r), and its curve is
    M⁻¹ w_obs w φ (effect − φᵀβ + R_a − R_r) with the residuals from `cell_terms`. Signs, the
    index and the observation weight match plan 2.4/2.5.
  - The projection weight reaches only the stacked fluctuation loss (`msm.py` backward_pass:
    `weights * model.weights[:, k] * counterfactual`). The learners get `sub.weights` alone. No
    estimated weight exists in PR 1.
  - Folds: each node's split is the full split restricted (`_fit_node`, `restricted`), which B13
    pins. One split serves every node, and the curves stack on n rows. The covariance is
    `estimate_covariance` over the stack with `cluster=`, which B12 pins.
  - `fold_first` is stacked in fold order, and `untargeted_fold_recursions` reads `node.initial`
    on every row at node 1.
  - Clusters: `random_partition(cluster=)`, `check_integrity` and the cluster-summed variance.
  - In PR 1 the sub-panel holds every row, because `_declare` refuses any unit censored before a
    declared node. So `subset`'s weight renormalisation is the identity and n_t = n.
- **Check 2, refusals.** Every refusal in plan 1.2 is present with its code and text, and each is
  raised before any learner except the pinned cell. A test with a fit-counting learner checks
  this.
- **Implementer decisions** (progress.md items 1-14):
  - Accepted: M2 on P0, M8 setting later nodes to the other level, blip-engine rows only in the
    support search, X82 part L now, the refusal table in scope-and-refusals.md, the
    natural-extension verdict (av) and its conditions row, and the deferral of the e2e test and
    the tutorial.
  - M7 on `_read_node`: accepted for the estimate formula. The inner loss-weight version is
    witnessed by B11, as the mutation runs show.
  - B2 at a nonzero fluctuation: the reasoning is right (Q* ≠ Q0, so the pointwise identity
    cannot hold), but the replacement check is weaker. See m1.
  - B10 at the last node only: see m2.
  - The WIDER_THAN_WIDTH exemption: needed. The table is 79 columns against 78, and the
    exemption is pinned to one fixture at two details, like the SNMM entry. No threshold is
    lowered.
- **Check 5, project rules.** No compatibility code. The new docstrings are numpydoc, with frozen
  dataclass fields under Parameters. The diff uses no syntax beyond 3.11. The exact checks use
  rtol=0 with atol 1e-9 / 1e-10, and the reductions use `REDUCTION_TOL` (rtol 1e-10, atol 1e-12).
  The new modules import no study code, so no tier entry is needed.
- **Check 7, plots and assessment.**
  - The `FAMILIES` / `EXPECTED` entry `blip_projection` and `KINDS["blip_projection"]` exist and
    both shared sweeps pass. `KINDS["blip_projection_censored"]` belongs with stage B in PR 2.
  - The shared-test edits are each needed and none weakens a gate:
    - `test_assessment_contract` and `test_summary_coverage` each add a family or class entry.
    - `test_structural_nested_mean` M3 re-points at the moved `_encode`.
    - `test_influence_gateaux_longitudinal_msm` adds M6 for the shipped curve, as the plan asks.
    - `test_summary_contract` adds the pinned width exemption.
- **Check 8, docs impact.** Five of the six waivers are true. See m4 for `docs/api/plotting.md`.

## Findings

### B1 (blocker): the guide says a misspecified structural model is "biased for any summary", which B10 contradicts

`docs/user-guide/longitudinal-estimators.md:298`, comparison table, row "when it is not",
`StructuralNestedMean` column.

- Failing state: `test_b10_at_the_last_node_of_p0_the_structural_limit_is_a_projection` asserts
  that on P0, where the blip is not linear, the structural limit at the last node is the
  projection with weight g(1 − g). That is a summary.
- The claim is therefore unsupported, and it is contradicted by the row's own test.
- Pattern search: no other instance in `docs/` or `src/`.
- Smallest fix: write "a weighted summary whose weight is set by the treatment mechanism (at the
  last node, the projection with weight g(1 − g)), not one you choose", or "not the declared
  projection".

### M1 (major): the coverage claims state no conditions

Every instance:
- `docs/user-guide/longitudinal-estimators.md:261`: "The intervals cover that summary whatever
  the true effect is."
- `docs/technical-reference/blip-projections.md:9-10`: "the intervals cover the summary whatever
  the blip is."
- `src/cleverly/_summary/vocabulary.py:5343-5346`, `BLIP_PROJECTION_RESTRICTION`: "...not whether
  the intervals cover it".
- `src/cleverly/_summary/vocabulary.py:5360-5366`, `BLIP_NOTE_TEXTS["blip_projection"]`: "they
  cover the summary". This note prints in every summary.

The theory supports a narrower statement: no linearity assumption is needed. Coverage itself
holds only asymptotically, under the identification conditions, positivity, and the rate
condition of (av). No study measures it, and every row reads `experimental`.

Smallest fix: "do not assume the blip is linear in the features; under the identification and
rate conditions of [the technical page], they target the summary". Drop "cover" from the printed
note, or add "asymptotically".

### Minor

- **m1. The curve at a nonzero fluctuation has no blip-local witness.**
  `tests/unit/test_blip_projection_exact.py:190-201`.
  - Plan B2's nonzero-ε variant exists to see a component that vanishes at ε = 0. The
    replacement checks exactness, the scores and ε, but not the curve.
  - A residual taken on `step.initial` survives every blip test (shown above). Only the shipped
    cross-fitted MSM test catches it.
  - Fix: in the shifted test, assert `max |P_n IC| < 1e-10` for every coefficient (0.022 under
    the mutation), and add that mutation as a control.
- **m2. B10's closed form is checked at the last node only.**
  `tests/unit/test_blip_projection_exact.py:500-533`.
  - Plan B10 also asks that "on P0 the two fits differ by the law module's closed form to 1e-9"
    at every node. Only the last node, and a "differs by > 1e-3" check, are built.
  - The docs describe exactly what is built, so no claim is wrong.
  - Fix: enumerate the P0 structural limit at nodes 1-2 by solving the population g-estimation
    equations in `discrete_law_blip.py`, and assert the gap. Or record in the plan that B10 is
    partial and that the PR 4 study carries the rest.
- **m3. Refusals the implementation added are neither tested nor listed.**
  - `blip.py:873-880` (a feature that reads a mixed node) and `blip.py:892-897` (levels that
    print alike) have no test. `_resolve_nodes` and `_resolve_references` (`blip.py:305-362`)
    have no test of their errors. The `weights_kind` without `weights=` refusal
    (`blip.py:648-651`) has no test either.
  - The "continuous or mixed node" row is tested for a continuous node only (refusals test
    lines 99-108).
  - The mixed-feature refusal is missing from the table in `scope-and-refusals.md`.
  - Fix: add the rows and parametrised B16 cases.
- **m4. The `docs/api/plotting.md` waiver reason is beside the point.**
  - `docs/api/plotting.md:105-125` ("Fits over time and with external data") lists, fit kind by
    fit kind, what `overlap`, `learners` and `calibration` do, including another fit kind's
    refusal. "The plot signatures are unchanged" does not cover that section.
  - Fix: add one bullet, "A blip projection refuses and names `result.node_fit(t)`", or reword
    the waiver to say the redirect is listed in plots.md.
- **m5. The truncation-curve test does not show the bound reaches the refit.**
  `tests/unit/test_blip_projection_record.py:123-133`.
  - Only the row at the fit's own bound is checked. A refit that ignored `g_bounds` would pass.
  - Fix: assert that the 0.05 row's refit node fits carry `g_bounds[0] == 0.05`, or that some
    `delta_from_fitted` is nonzero on a fit where 0.05 binds.
- **m6. The cluster standard error is checked at a 5% tolerance.**
  `tests/unit/test_blip_projection_stack.py:208`.
  - `rtol=0.05` against a formula the code computes deterministically. A centring or
    G/(G − 1) slip of under 5% passes.
  - Fix: reproduce `make_estimate`'s cluster formula exactly, at rtol 1e-10.
- **m7. The `from_node` field-rule test is weaker than its comment claims.**
  - `test_every_per_node_field_is_sliced` (`tests/unit/test_blip_subpanel.py:51-65`) detects a
    per-node field only when it is populated on one K = 2 uncensored panel. `event`,
    `cause_event`, `retained`, `repeated` and `censoring_names` are empty there.
  - The comment at `src/cleverly/longitudinal/data.py:201-204` ("a new one without a rule
    fails") overstates this.
  - Fix: run the check also on a censored survival panel with repeated outcomes, or keep an
    explicit partition `_FROM_NODE_FIELDS ∪ _FROM_NODE_HISTORY ∪ <subset-rule fields> == fields`.
- **m8. `score_report` zips with `strict=False`.** `blip.py:1610`.
  - `zip(msm_fit.model.terms, scores, strict=False)` silently drops rows if the score vector and
    the terms ever differ in length. The assessment then reads "passed" over fewer rows.
  - Fix: `strict=True`.
- **m9. `q_bounds` passes through to each sub-panel (decision 7).** `blip.py:974`.
  - Each sub-panel's `OutcomeScaler` then comes from its own rows. This is harmless in PR 1,
    because every sub-panel holds every row.
  - In PR 2 plan 2.5 step 6 needs the full-panel scaler bounds, so that `fold_first` and stage
    B's component ranges share a scale.
  - Fix: record this in progress.md as a PR 2 precondition, or pass the full panel's scaler
    range now.

### Nit

- `docs/user-guide/longitudinal-estimators.md:288` writes `weights(node, history)`. The
  docstring and the plan say `weights(node, frame)`.
- `BlipProjectionResult` is a plain `@dataclass` (`blip.py:1187`). Plan 3.5 says frozen.
- `refuse_blip_projection` and `_NODE_PLOTS` sit after `__all__` at the end of
  `plotting/_core.py:1855-1893`. Move them above `__all__`, or into `_overlap.py`.
- A `reference=` key for a node before the first declared node is accepted and ignored
  (`_resolve_references`). Refuse it, or say so in the docstring.
- In the summary table the coefficient name breaks after `blip_projection[`, as in
  `blip_projection[` / `A1:1.0:intercept]`. A shorter display name in the estimate table, such
  as `A1:1.0:intercept`, would fit 78 columns and remove the exemption.

## Remediation

Branch `claude/project-thread-dg0dco`, on top of 59028907.

| finding | action | commit |
| --- | --- | --- |
| B1 | The comparison table's `StructuralNestedMean` cell now reads "a weighted summary whose weight the treatment mechanism sets (at the last node, the projection with weight g(1 − g)), not one you choose". | 8aa150fc |
| M1 | Every instance reworded: the guide and the technical page say the intervals do not assume a linear blip and target the summary asymptotically under identification, positivity and the rate condition, and that no study has measured coverage. The technical page's influence-curve section now states the o_P(n^-1/2) remainder (Díaz et al. 2023, Theorem 3) and links the (av) conditions row. `BLIP_PROJECTION_RESTRICTION` and the printed note drop "cover" and say "target ... asymptotically, under identification, positivity and the estimator's rate conditions". | 8aa150fc |
| m1 | The shifted-initial B2 test asserts max over coefficients of the curve's sum < 1e-10 (1e-13 on the shipped code); a new control puts the `cell_terms` residual on `step.initial` and requires > 1e-3. | 81d68737 |
| m2 | `discrete_law_blip.structural_limit` solves the population g-estimation equations at every node of an uncensored binary-treatment law (equal to `structural_last_node` at K). New B10 test: on P0, at nodes 1-3, the SNMM fit equals the closed form to 1e-9, the gap blip − SNMM equals projection − limit to 1e-9, and each gap exceeds 1e-3. Technical page row updated. | 81d68737 |
| m3 | Tests added for a mixed node at/after the first node (different_estimand), a mixed node before it as history (now fits), a feature reading a mixed node, levels that print alike (prepared panel edited, since the data layer cannot produce such a pair), five malformed `nodes=` cases, five malformed `reference=` cases, and `weights_kind` without `weights=`. Testing showed a real defect: the mixed-feature refusal in `blip.py` was dead, because the shared parser crashed on a mixed node first (and on any earlier mixed node, even unread). The parser now gives a mixed node no levels and raises the mixed-feature refusal in `_atoms`; the dead check is removed. The refusal table lists the added rows. | d2ddc09a |
| m4 | Added the bullet to `docs/api/plotting.md` ("Fits over time and with external data") and removed that waiver from `pr-body-1.md`; docs_impact PASS with 5 waivers. | c3bb6b9d |
| m5 | The truncation test spies on `refit`: the 0.05 refit's node fits all carry `g_bounds == (0.05, 1.0)`, and some `delta_from_fitted` exceeds 1e-4 (0.05 binds at node 1, delta −8.6e-4). | efdb5ff6 |
| m6 | The cluster SE is checked against G·var(sums, ddof=1)/n², the shipped `influence_variance` rule, at rtol 1e-10. | efdb5ff6 |
| m7 | New `_FROM_NODE_KEPT`: the sliced, rebuilt and kept tuples must partition the fields (disjoint, complete); the per-node check also runs on a censored survival panel (fills `event`, `event_names`, `censoring_names`) and a repeated-outcome panel (`repeated`, `repeated_names`). The data.py comment now describes the partition. | 55d3057f, c33825b5 |
| m8 | `strict=True`. | 57d4bfd8 |
| m9 | Decision: keep the pass-through in PR 1. Every PR 1 sub-panel holds every row (`_declare` refuses pre-node censoring), so each sub-panel's scaler range is the full panel's. Recorded in progress.md as a PR 2 precondition: before stage B, pass the full panel's scaler range to each node fit so `fold_first` and stage B share a scale. | progress.md |
| nit 1 | `weights(node, frame)` in the guide. | 098517c9 |
| nit 2 | `BlipProjectionResult` is `@dataclass(frozen=True)`. | 098517c9 |
| nit 3 | `_NODE_PLOTS` and `refuse_blip_projection` moved above `__all__`. | c3bb6b9d |
| nit 4 | A `reference=` key for a node before the first declared node is refused (invalid_declaration), and the docstring says so. References are resolved once per fit, with `None` for history nodes, which also lets a dose or mixed history node carry no levels. | d2ddc09a |
| nit 5 | Declined. The row name is the key users pass to `result[...]` and `contrast`, and it maps by prefix to the SNMM's `blip[...]` names. A shortened display name would break that link to save one column, and the pinned exemption follows the SNMM precedent the review accepted. | none |
