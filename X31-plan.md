# X31 plan: continuous vector components at a node (rev 3.1)

Rev 3.1 (section 12) adopts every finding of `X31-plan-review-rev3.md` (1 BLOCKER, 6 HIGH,
7 MEDIUM, 8 LOW) and supersedes section 11 where they conflict.

Rev 3 (section 11) follows the user's rule of 2026-10-14: choose the option that is best on
theoretical and statistical merits, never one picked to save study time, and do not defer work to
new roadmap rows to avoid cost. It brings the density route, ordered (triangular) maps and the
CausalStudy spine back into X31 and **supersedes every earlier section that defers them** (section
1's table, 10.1's Q4 scope limit, 10.2's `PointTreatmentDesign` refusal, 10.8). Rev 2 is
`_x31_plan_rev2.md`.

Rev 2 adopts every finding of `X31-plan-review.md` (0 BLOCKER, 4 HIGH, 10 MEDIUM, 7 LOW). Section 10
states each change and **supersedes the earlier sections where they conflict**. Rev 1 is
`_x31_plan_rev1.md`.

Row: TRACKER 14c, roadmap `docs/roadmap.md` "X31. Continuous vector components at a node".
Owner: cloud session 11hqi6. Branch: `claude/project-thread-11hqi6` in both repos.
Base: cleverly-tmle main 8e90718.

## 0. Sources read

| source | locator read | what it gives |
| --- | --- | --- |
| Díaz, Williams, Hoffman and Schenck (2023), arXiv:2006.01366v4 | Section 2 ("A_t denotes a vector of intervention variables"); Section 3, Assumptions 1 to 3 and the two-component example; Section 4, Assumption 4 and Equation (3); Section 5.4 (classification) | identification with a vector `A_t`; the change-of-variables ratio; the classifier route: duplicate rows, the label, `r = u/(1-u)`, cross-fitting by unit |
| Hoffman et al. (2024), arXiv:2304.09460v3 (published *Epidemiology* 35(5)) | Introduction ("interventions involving multiple treatments ... delaying intubation by one day *and* increasing fluid intake"); eAppendix IPW, TMLE and SDR algorithms; "Technical requirements" | multiple exposures are in scope; `r_t` is the classification trick at every node; "the exposure must be discrete or, if it is continuous, piecewise smooth invertible" |

Gaps, stated before review:
- The JASA (DOI) version of Díaz et al. (2023) was not reachable from the cloud (arxiv.org and the
  paper hosts return proxy 403; WebFetch reached arXiv only). AGENT-BRIEF records that published
  section 5 is arXiv section 4, so the published locator of the classifier section is **5.4 in
  the arXiv v4 numbering** and must be re-read in the DOI version before any doc cites a section
  number. Action: the implementation cites "Section 5.4 of arXiv:2006.01366v4" only if the DOI
  read stays unavailable, and the local thread is asked (queue note) to confirm the published
  number. The roadmap row already cites "Section 5.4"; that citation is checked, not copied.
- Hoffman et al. give no formula for a multivariate ratio. They only state that the method
  covers multiple exposures. So the theory for part (b) is Díaz et al. with a vector `A_t`.
- `lmtp` 1.5.4 sources were not re-read in this session (CRAN unreachable). The pinned image
  `tests/canonical/lmtp_*` already holds them; step 6 reads `R/density_ratios.R` and the `trt`
  list handling in that image before the adapter is written.

## 1. Scope decision

| part | ships | route |
| --- | --- | --- |
| (a1) point vector treatment, all components categorical | yes | joint levels and the discrete formula, as the longitudinal categorical vector node does today |
| (a2) point vector treatment with a continuous component | yes | `ratio="classifier"` only |
| (b) longitudinal vector node with a continuous component | yes | `ratio="classifier"` only |
| density route for a vector with a continuous component | **no**: explicit `CapabilityError` | moves to a new post-beta roadmap row (next free ID after the reservations in TRACKER; tentatively X37) |

Why the density route is out: the roadmap's acceptance list does not require it, `lmtp` 1.5.4 has
no density route at all (parity is met by the classifier), and a joint density needs a chain-rule
factorization `g(c | h) * prod_k g(a_k | a_<k, c, h)` with a preimage sum per categorical cell. Each
step is standard, but it is a second nuisance architecture with its own witnesses and study. The
refusal names the new row. **Decision for the reviewer**: confirm the deferral, or require it in
X31 (it would roughly double the row).

## 2. Identification and the new policy class

A vector node `A_t = (C_t, D_t)`: `C_t` the categorical components (finite), `D_t` the continuous
components. A joint policy `d(a, h) = (d^C(c, dvals, h), d^D(c, dvals, h))`.

The ratio exists (the law of `d(A_t, H_t)` given `H_t` is dominated by that of `A_t`) when, for
each fixed `(c, h)`, the map `dvals -> d^D(c, dvals, h)` is piecewise smooth invertible (Díaz et
al., Assumption 4, applied conditionally on `C_t = c`) and the categorical part maps into the
finite level set. Then `g^d(c', b | h) = sum_c sum_j 1{...} g(c, b_j(c, b) | h) |J_j(c, b)|`: a
finite sum over categorical preimages (an indicator reduction) times a change of variables. With
one map per continuous component that reads only `(c, its own dose, h)`, `J` is diagonal and its
determinant is the product of the component derivatives. Every step is on the brief's list of
standard steps (finite partition, change of variables per component, chain rule), so this is a
natural extension and qualifies.

The classifier route needs only that the ratio exists and is bounded; it never evaluates the
formula above. So the declaration exists to **check Assumption 4 before any learner**, as the
scalar route does today (`check_continuous_policy`, `policy.py:1102`).

New class `JointPolicy` in `src/cleverly/interventions/policy.py`:

```python
JointPolicy(
    "raise dose when flagged",
    components={"dose": Piecewise(...)/Shift/Scale/ModifiedPolicy(pieces=...),
                "flag": ModifiedPolicy(apply=..., policy_kind="known")},
    policy_kind="known",
)
```

| rule | why |
| --- | --- |
| a component missing from `components` keeps its natural value | the common case shifts one column |
| a continuous component takes `Shift`, `Scale`, `Piecewise` or a pieces `ModifiedPolicy`; `check_continuous_policy` runs on it per node, on the rows that hold a value | Assumption 4 per component |
| a continuous component's pieces read the policy frame plus the **natural** values of the node's categorical components, by column name | the conditional Assumption 4 above; a map that reads another continuous component's natural value would make `J` triangular-with-cross-terms or non-invertible, so the frame does not carry it, and a lookup of it raises `DataError` naming the rule |
| a categorical component takes `ModifiedPolicy(apply=...)`; its `h` holds the policy frame plus the natural values of every other component of the node | a categorical map may read any natural value: the preimage set stays finite |
| no `Randomizer`, no `RiskRatioTilt` inside a `JointPolicy` (v1) | refused with `CapabilityError`; randomized joint policies are a follow-up on the same new row |
| `policy_kind="known"` only | Hoffman et al., Table 1 note d |
| on an all-categorical vector, `JointPolicy` reduces to a tuple map and goes through `discrete_assignments` | one declaration for both cases |
| `ModifiedPolicy(apply=)`, `Shift`, `Scale` or `Piecewise` declared on a mixed vector node as a whole | `CapabilityError`: a mixed node needs per-component declarations |

## 3. Data layer

### 3.1 Longitudinal (`src/cleverly/longitudinal/data.py`)

Today `treatment` is `(n, T)` with one scalar per node (map section 1). Plan:

- Per-node kind: `node_kinds: tuple[Literal["categorical", "continuous", "mixed"], ...]`, replacing
  the `continuous_nodes` bool tuple (no compatibility shims; update every caller). Fix
  `data.py:502`, which reads only `node_block[0]`; that is a latent bug class, and a test pins
  that the flag reads every component.
- A mixed node stores its components in `node_values[t]`: an `(n, d_t)` float array, with each
  categorical component encoded as its level code and a per-component `component_kinds` and
  `component_levels`. The scalar slot `treatment[:, t-1]` holds `0.0` on rows with every
  component present and `NaN` otherwise, so `support()` and at-risk masks keep working. Every
  reader of `treatment[:, t-1]` dispatches on `node_kinds[t-1]`; a unit test greps the module
  for `treatment[` reads and asserts each sits in a dispatching function (or lists the
  exceptions), so a new reader cannot silently read the marker.
- Readers updated for `"mixed"`: `history_design` (continuous components as dose columns,
  categorical components as their own drop-first indicators, not joint levels),
  `encode_assignment` (refuses static or dynamic assignments at a mixed node with
  `CapabilityError`: only `JointPolicy` nodes), `observed_labels`, `policy_frame` (a mixed node
  contributes one column per component, named by the component), `_node_column`.
- Remove the refusal at `data.py:392-401`; keep a `CapabilityError` for a mixed node under
  `ratio="density"`, raised at fit (the data layer does not know the route).

### 3.2 Point (`src/cleverly/data/causal_data.py`)

- `CausalData.from_frame(treatment=["A1", "A2"])` and `from_arrays(treatment=(n, d) array,
  treatment_name=[...])`.
- All components categorical (a1): `treatment` holds the joint level code over the observed tuples
  (reuse `_encode_vector_node` semantics and `MAX_TREATMENT_LEVELS`), `treatment_kind` is the
  categorical kind, `treatment_levels` are tuples, and `treatment_components` keeps the names.
  Every categorical estimand then works on joint levels, as the longitudinal vector node does.
  Static `treatment_value=` takes a tuple.
- A continuous component (a2): `treatment_kind = "vector"`, `treatment` is `(n, d)` float, plus
  `component_kinds` and `component_levels`. `treatment_block`, `counterfactual_design` and
  `treatment_design` gain the `(n, d)` form (continuous columns as doses, categorical
  components as drop-first indicators).
- One guard, `require_scalar_treatment(data, what)`, called from the shared estimator entry
  (`_check_data` or its equivalent) and from every other public consumer that reads `treatment`
  as `(n,)`. The only route that accepts kind `"vector"` is `TMLE(policies=..., ratio="classifier")`
  for the policy means and contrasts. A registry-wide test fits every public estimator and
  estimand (from the method registry) on a mixed-vector `CausalData` and asserts
  `CapabilityError` naming X31's follow-up row, except the one supported route.

## 4. Estimation

### 4.1 `classifier_ratio` (`src/cleverly/learners/density_ratio.py:49-137`)

Accept `observed` of shape `(n,)` or `(n, d)` and each target likewise. The stacked design becomes
`column_stack([A_block, h])` with `A_block` the component design (doses plus categorical
indicators). Remove the `reshape(-1)` calls in favour of an explicit 2-D normalization. Unit-level
groups and cross-fitting are unchanged. A test pins that a scalar call is bit-identical to main
(the existing classifier studies must not move; no study regeneration needed for scalar paths).

### 4.2 Point TMLE

`_nuisance.py` 1216-1228 routes kind `"vector"` to `PolicySet.evaluate_by_classifier`.
`PolicySet.shifted` becomes `(n, C)` for scalar and `(n, C, d)` for vector (or a parallel
`shifted_components`; implementer picks the smaller diff and states it). `moved`,
`_warn_outside_support`, `design`/`design_at` and `counterfactual_design(policy value)` take the
vector form. Known mechanism plus kind `"vector"`: refused (it already refuses the classifier).

### 4.3 Longitudinal

`fit_mechanism` (`sequential.py:768-949`): a mixed node takes the `_continuous_node_ratios`
classifier branch with `dose = node_values[t]` and `targets = carry_targets` of shape `(n, d)`.
The treatment factor is one and the ratio sits in the numerator, as for a scalar continuous node.
`outcome_design` (1512-1565) adds the component design and predicts at the policy's component
values. `_resolve_mtp_node` (`regimen.py:899-934`) gets a mixed branch that applies the
`JointPolicy` component by component with the frame rules of section 2. Estimator kinds: whatever
the scalar classifier route supports on main at implementation time; any other kind (for
example SDR if X4 has merged, or X32's repeated container) refuses a mixed node with
`CapabilityError` naming the new row, unless the scalar continuous code path carries it with no
new code, in which case a witness covers it.

### 4.4 Linear-remainder check

Not exposed. The classifier learns `u(a, h)` on `(A_t, H_t)` directly. No regression is refitted
on an estimated index such as `g_n` or `Qbar_n`. The TMLE remainder is the product of the ratio
error and the outcome-regression error at each node (Díaz et al. 2023, Theorem 2's remainder),
the same form the scalar classifier route ships with. Intervals ship with the same status as the
scalar classifier route.

## 5. Witnesses and mutation controls (fast tier)

Oracles: extend `tests/discrete_law_policy_point.py` and `tests/discrete_law_longitudinal_mtp.py`
with a coarse mixed law: one binary component and one "continuous" component on a small numeric
grid (3 to 4 values), so the saturated classifier (`CellProbabilities` over the `(A, H)` cells,
`n_folds=1`) returns the exact ratio, as `test_t4_a_saturated_classifier_returns_the_ratio...`
does today. The joint functional and its EIF come from the existing complex-step `gateaux_at`.

| id | test | what it pins |
| --- | --- | --- |
| W1 | point (a2): estimate and influence curve equal the exact functional and EIF at `law.first_row_of()` rows | part (a2) |
| W2 | point (a1): all-categorical vector equals the discrete formula over joint levels and the exact EIF; a static tuple `treatment_value` equals the exact `E[Y(a1,a2)]` | part (a1) |
| W3 | longitudinal (b): vector node at time 1 and time 2, each with a dose component; estimate and IC equal the exact law | part (b) |
| W4 | nonzero witness: the dose map reads the categorical component's natural value (`Shift` only when `flag == 1`); the law is built so this term moves the truth by at least `1e-2` | the cross term cannot vanish at the truth |
| W5 | the later node's history holds both components of the earlier vector node | history design |
| W6 | scalar `classifier_ratio` calls are bit-identical to main on the existing T4 fixtures | no drift on shipped routes |
| W7 | cross-fitting splits units, not stacked rows, for a 2-D design (extend `test_t4_the_classifier_folds_split_units...`) | the unit grouping |

Mutation controls (each must move the exact-law gap above `CAUGHT = 1e-4`; template
`tests/unit/test_longitudinal_mtp_targeting.py:206-300` and `tests/unit/_source_mutation.py`):

| id | mutation | expected |
| --- | --- | --- |
| M1 | the classifier design drops the categorical component column (the roadmap's "drops one component's ratio": the classifier route has no per-component ratio, so the analogue is a component the classifier cannot see) | W1 and W3 fail |
| M2 | the classifier design drops the dose component | W1 and W3 fail |
| M3 | the dose map reads the **shifted** categorical value instead of the natural one | W4 fails |
| M4 | the outcome prediction keeps one component at its natural value | W1 fails |
| M5 | the later node's history omits one component of the earlier vector node | W5 fails |
| M6 | `data.py` kind flag reads `node_block[0]` only (the current bug shape) on a node whose first component is categorical | the refusal or the W3 fit fails |

Refusal tests (`tests/unit/test_longitudinal_mtp_compositions.py`, and a new point file): density
route on a mixed node; `ModifiedPolicy(apply=)`, `Shift`, `Scale` or `Piecewise` on a mixed node as
a whole; a randomizer or tilt inside `JointPolicy`; a dose map that reads another continuous
component; known mechanism plus kind `"vector"`; static assignment at a mixed node; the
registry-wide point refusal of section 3.2. The old `test_r13_a_vector_node_with_a_continuous_component`
becomes the density-route refusal.

## 6. Registered study `vector-mtp` (new), against `lmtp` 1.5.4

A new study rather than new scenarios in `longitudinal-mtp` and `policy-point-mtp`: adding
scenarios there would regenerate two long studies whose shipped verdicts this row does not move.

Primary (paired, the ratio and the shifted draws supplied to both sides, as `longitudinal-mtp`
does; one fold, so these are exactness pairs with the existing `SMOKE_GATE`):

| scenario | node shape | plans |
| --- | --- | --- |
| `point_vector_mixed` | `A = (flag, dose)`, `flag` binary, `dose` continuous | natural; `Shift(0.5, cap)` on `dose`; the flag-gated dose shift of W4 |
| `point_vector_categorical` | `A = (A1, A2)`, both binary | a tuple map like `tests/longitudinal_mtp.py:_vector_map` |
| `longitudinal_vector_mixed` | two nodes, each `(flag_t, dose_t)` | natural; dose up at both nodes; flag-gated |

Adapter work: `lmtp_policy_adapter.R:112-113` assumes one column per node. Extend it so a node of
`trt` is a character vector and `draws[[node]]` is a list of per-component draw matrices. Read the
pinned `lmtp` 1.5.4 `LmtpTask` handling of a list `trt` first (inside the existing image). The
adapter edit changes R-runner bytes, so it is a gated hash change: the existing studies that use
`lmtp_policy_adapter.R` either keep a byte-identical adapter (put the vector branch in a new
`lmtp_vector_adapter.R` that sources the old one) or get a provenance row. **Default: a new
adapter file**, so no shipped manifest moves.

Properties (classifier route, with a correctly specified logistic classifier on the true log
ratio, as `classifier_route` does in `longitudinal-mtp`):

| cell | kind | rule |
| --- | --- | --- |
| `interval_calibration/point_vector__correctly_specified` | positive | SE-ratio and coverage rules; R sized for pass probability >= 0.90 (R = 2,400 under the brief's table), computed in the design test |
| `interval_calibration/longitudinal_vector__correctly_specified` | positive | the same |
| `..._noise_control`, `..._shrunken_se_control` | controls | as `longitudinal-mtp` |
| `component_necessity/longitudinal_vector` | control | the M1 classifier (blind to `flag`) is biased on the W4 law at the declared `n`; exact-law bias computed in the design test, power >= the declared floor |

Budget: estimated in the design test before declaration (logistic classifiers at n of about
1,000; expect well under the X12 budget). The declared run goes to the Study queue for the local
thread. Red-cell reading declared per AGENT-BRIEF ("Reading a red calibration row").

Grid row, evidence page `method-evidence/vector-modified-treatment-policies.md`, registry entry.

## 7. Docs and roadmap

- `docs/technical-reference/longitudinal-tmle.md` node-kind table: add the mixed vector row; drop
  the refusal sentence; state the density-route refusal and the new row.
- `docs/technical-reference/point-treatment-tmle.md`: a vector treatment subsection.
- `scope-and-refusals.md:59` and `:419`; evidence page `:291`.
- `docs/roadmap.md`: X31 leaves; add the new post-beta row (density route, randomized joint
  policies) and renumber cross-references; check X26's text for any X31 dependency.
- Prose ledger, `nox -s docs`, numpydoc for `JointPolicy` (Examples and See Also only if it joins
  `EXAMPLE_TARGETS`; it should, as a public policy class, if siblings are there).

## 8. Order of work

1. `JointPolicy`, `classifier_ratio` 2-D, W6 and W7.
2. Point (a1) and (a2), W1, W2, W4, M1 to M4, refusals, registry-wide guard test.
3. Longitudinal (b), W3, W5, M5, M6, refusals.
4. Implementation review (Opus; high only if a non-obvious blocker appears), remediation.
5. Study scaffold, R adapter, design test, R smoke via the Study queue, declaration, full run via
   the queue.
6. Grid row, page, docs, roadmap, PR, CI, merge.

## 9. Open questions for the plan review

Q1. Density-route deferral (section 1).
Q2. Point mixed vector: `treatment` as `(n, d)` with one guard, versus a separate
`treatment_components` array and a placeholder `treatment`. The plan picks `(n, d)` plus the guard
and the registry-wide test, because a placeholder can be read silently.
Q3. Longitudinal marker value in the scalar slot (section 3.1) versus widening `treatment` to a
ragged structure.
Q4. Whether a continuous component's map may read another continuous component's natural value
(triangular maps). The plan refuses it.
Q5. New study versus new scenarios in the two existing studies.

## 10. Rev 2 remediation (supersedes sections 0 to 9 where they conflict)

### 10.1 Sources and eligibility (M1, L1, L2)

- Locators come from the first-hand published read recorded in `docs/references.md:661-667` and
  `:783-786`: Section 2 (page 849, vector `A_t`), Theorem 1, Equation (3), **Section 5.4** (the
  classifier), **Theorem 3, page 853** (the TMLE limit and its product remainder). arXiv v3/v4
  match the published numbering, so the rev 1 "gap" about Section 5.4 is closed. Hoffman et al.
  (2024) is cited only for "multiple exposures are in scope", with the published locator read
  before a doc cites it; otherwise the docs cite the arXiv v3 Introduction by name.
- Framing: the classifier route on a vector node is **published support** (Section 2 + Theorem 1 +
  Section 5.4 + Theorem 3). The per-component Assumption-4 rule is a **sufficient pre-fit guard**,
  not a claimed natural extension, so no `natural-extension-verdicts.md` row is needed. The docs
  state that triangular maps (a dose map reading another dose) are valid in theory and refused
  here as a scope limit (Q4).
- Positivity, stated in the contract and the support warning: when the categorical map moves
  `c -> c'`, the support of `D | C = c, H` (after the dose map) must lie inside the support of
  `D | C = c', H`. `_warn_outside_support` compares the shifted dose with the observed range
  **inside the target categorical cell** (L5).

### 10.2 Point storage and fail-closed dispatch (H1, Q2, M2, L6)

- `CausalData.from_frame(treatment=["flag", "dose"], continuous_treatment=["dose"])`, the same
  keyword as `LongitudinalData`. A list `treatment` with no continuous component is (a1); with one
  it is (a2). `treatment_kind=` stays for a scalar treatment only; passing it with a list raises
  `DataError`. `from_arrays` mirrors this.
- (a2) storage: `treatment_components` `(n, d)` float in its own field, with `component_names`,
  `component_kinds`, `component_levels`. `treatment` is a NaN `(n,)` placeholder.
  `treatment_kind == "vector"`.
- Fail closed: on kind `"vector"`, `is_continuous_treatment`, `is_binary_treatment`, `arm_codes`,
  `n_arms`, `treatment_levels`, `treatment_block`, `arm_label` raise `CapabilityError` naming the
  follow-up row. Only code that first asks `treatment_kind == "vector"` reads the components.
- Test (enumerated from the class, not by hand): build the supported (a2) result, call every
  public method and property of the result, its `diagnostics`, `sensitivity`, `retarget`,
  `truncation_curve` and bootstrap paths. Each returns a value or raises `CapabilityError`. A
  registry-wide test fits every public estimator and estimand on an (a2) `CausalData` and asserts
  `CapabilityError` except `TMLE(policies=..., ratio="classifier")`. `dumps`/`loads` round trip of
  the (a2) result.
- Classifier design uses component indicators for categorical components and raw doses, for (a1)
  under `ratio="classifier"` and (a2), never the joint level code (L6).
- CausalStudy: `PointTreatmentDesign` refuses a list `treatment` with a pinned `CapabilityError`
  naming the follow-up row. `LongitudinalDesign` supports mixed nodes: its declaration check
  (`study.py:861-866`) compares `continuous_treatment` with **component** names. Spine witness on
  the template `test_t11_a_study_identifies_and_estimates_a_contrast_of_policies`.

### 10.3 Longitudinal fail-closed dispatch (H2, Q3, M5, L4)

- Keep the scalar presence slot. `is_continuous_node(t)` and a new `node_codes(t)` **raise** at a
  mixed node. New `node_kind(t)` and `node_values(t)` (`(n, d_t)` for every node, `d_t = 1` for a
  scalar node).
- Port each reader explicitly: `regimen.py:721,797,917-918,928,956-960`;
  `sequential.py:749,755,830,849,1016,1028,1248,1284,1450,1552,1613`;
  `validation/longitudinal.py:702-719`; `study.py:861-866`; `known_mechanism.py:423,542` (known
  mechanism at a mixed node: refused pre-fit, pinned message).
- Package-wide AST test over `src/cleverly/`: any `.treatment[` subscript or
  `is_continuous_node` call outside an allow-list of dispatching functions fails.
- `subset`: a non-identity subset test (reversed rows plus duplicates) on a mixed container that
  compares `node_values(t)` with the parent rows; the same for `CausalData.subset` on (a1) and (a2).

### 10.4 Point paired cells are margin-read (H3, L7)

`point_vector_mixed` and `point_vector_categorical` are **margin-read pairs**, as
`policy-point-mtp` reads its pairs (`canonical_policy_point_mtp.py:22-31`). Outcome designs match
column for column (flag included; quadratic dose term as `SL.glm.quadratic`). The initial
estimates are recorded as the nonzero targeting witness (`method-benchmarking.md:36-38`). Only
`longitudinal_vector_mixed` is an exactness pair under `SMOKE_GATE`. The budget and the
`evidence.md` row are written in the design test and the plan before declaration.

### 10.5 Witnesses rebuilt (H4, M10, M7)

| id | change |
| --- | --- |
| W4 | the policy **moves the flag** (sets it to 1) **and** gates the dose shift on the **natural** flag. The oracle computes both this estimand and the M3 (shifted-flag) estimand; the law makes them differ by at least `1e-2` |
| W8 (new) | misspecified outcome regression on a sample: after targeting, `abs(mean(IC)) < 1e-10` at point and longitudinal mixed nodes; mutation M7: `ratio_at` / the fluctuation weight evaluated with one component at its natural value, caught above `CAUGHT` |
| W9 (new) | censored coarse law whose retention depends on both components of the earlier mixed node, and a law where `A_1` enters `Qbar_2` directly; mutations M8 (censoring design drops a component) and M9 (earlier-node outcome block drops a component) |
| W10 (new) | equivalence: with an identity flag map, a `JointPolicy` fit equals the two-node fit of the same columns (flag node then dose node) on the exact law. The docs state that `JointPolicy` reads the natural flag, as `lmtp`'s vector shift does, while two consecutive nodes read the intervened flag |
| W11 (new) | a known `Randomizer` at the `JointPolicy` level (M7: no refusal), exact-law witness. `RiskRatioTilt` stays refused |
| W12 (new, M3) | (a1) equivalence: every default estimand of `treatment=["A1", "A2"]` equals the same fit on a pre-combined column, label map aside; tuple-label name parsing and `dumps`/`loads` round trips |

Coarse-law exactness conditions, stated in the oracle docstring: `Folds.single`, unit weights,
integer-count frames; every policy stays on the grid (a `cap` at the grid maximum) so no stacked
cell is label-1 only (`_ODDS_GUARD`, `density_ratio.py:46`); `CellMeans` over distinct design
rows.

### 10.6 Composition matrix (M4)

To be pinned in the implementation, one test per row:

| composition | point (a2) | longitudinal mixed node |
| --- | --- | --- |
| weights | witness | witness |
| clusters / `id=` | witness (unit groups in the stack) | witness |
| `n_folds > 1` | witness (folds split units) | witness |
| censoring | n/a | W9 |
| survival / competing risks | n/a | witness if the scalar classifier path carries it unchanged, else refusal test |
| `msm=` | n/a | refusal test unless the scalar path carries it unchanged |
| bootstrap | witness (subset rule) | witness (subset rule) |
| `delta=` / `strata=` / `intermediate=` | refusal tests | n/a |
| known mechanism | refusal test | refusal test |
| truncation replay | witness or refusal (pick by what the scalar path supports) | same |
| SDR (if X4 merged) / repeated container (X32) | n/a | refusal test |

### 10.7 Study changes (M6, M8, L3, Q5)

- Drop `component_necessity`; the fast-tier M1/M2 carry it.
- New `tests/canonical/lmtp_vector_adapter.R` **redefines** the policy TMLE function for vector
  nodes (it cannot reuse `lmtp_policy_tmle` by sourcing); the shared adapter stays byte-identical,
  so no shipped manifest moves. Keep vector categorical components binary (`as_label`).
- Its own `replicate_seed` record.
- Replay check: `python -m tests.canonical.replay_committed replay` on `longitudinal-mtp`,
  `policy-point-mtp`, `stochastic-categorical-ltmle`, `point-survival-policies` and the
  categorical LTMLE studies, recorded in the PR; filed in the Study queue if it exceeds the cloud
  limits.

### 10.8 Density route and the new row (M9, Q1)

The refusal on a mixed node under `ratio="density"` (the default) reads: pass
`ratio="classifier"`; the density route is roadmap row <new ID>. The new post-beta row carries a
readiness label, eligibility reading and details section: a restricted density route (categorical
map reads categorical values only, product of per-component Jacobians, `fit_conditional_density`
on `(c, h)`), triangular maps, and the point CausalStudy spine for vectors.

## 11. Rev 3: the density route, ordered maps and the spine (supersedes the deferrals)

### 11.1 Re-decision on the merits

| item | rev 2 | rev 3 | reason on the merits |
| --- | --- | --- | --- |
| density route at a mixed node | refused, row X37 | **ships** | `ratio="density"` is the package default and the only route with a fitted, checkable conditional density (support report, `min_density`, unsupported rows). A refusal of the default route on a valid estimand is a gap, not a scope choice. Every step is standard: chain rule, finite sum over categorical preimages, change of variables per component (Díaz et al. 2023, Equation (3) and the discrete formula of Section 4, applied factor by factor) |
| ordered (triangular) maps | refused | **ships** | Assumption 4 conditional on the earlier components: with a declared component order, the map of dose `k` may read the natural values of the categorical components and of the doses before it. The Jacobian is triangular, so its determinant is the product of the declared per-component derivatives. The shipped checker runs per component with the earlier natural values in its frame, so the check stays per component |
| CausalStudy spine | point design refuses a list; longitudinal spine has no `ratio` option | **both ship** | parity of the task spine with the direct fit |
| row X37 | new post-beta row | **not created**; `VECTOR_DENSITY_ROW` and every refusal that names it are removed | nothing is deferred |

What stays refused, each for a stated theoretical reason, with no follow-up row:
- `RiskRatioTilt` inside `JointPolicy`: the tilt is defined through `g(c | h)` (it depends on
  `P`), and the efficiency theory covers regimes that do not depend on `P` (Díaz et al. 2023,
  page 850). This is the same refusal the scalar route has.
- A dose map that reads the natural value of a **later** dose, or a cycle: the joint map is then
  not invertible component by component, and no per-component check exists. The order is the
  declaration, so this is a declaration error (`DataError`), not a capability gap.
- An `apply=`-only map on a dose (no declared inverse or derivative): refused on both routes, as
  for a scalar dose (Section 4, page 850: a map that collapses an interval is not pathwise
  differentiable).

### 11.2 `JointPolicy` order

`JointPolicy(name, components={...}, order=("flag", "dose1", "dose2"), policy_kind="known")`.
`order` defaults to the node's column order. The frame of component `k` holds the policy frame,
the natural values of every categorical component, and the natural values of the doses before
`k` in `order`. A categorical map still reads every natural value. A lookup outside these
columns raises `DataError` naming the rule.

### 11.3 The density at a mixed node

Factor the node's law by the chain rule in the declared order:
`g(c, d | h) = g_C(c | h) * prod_k g_k(d_k | d_<k, c, h)`, with `C` the joint categorical
components and `d_<k` the earlier doses.

| factor | fit | design |
| --- | --- | --- |
| `g_C(c | h)` | the existing categorical node fit (multinomial over the joint categorical levels, `_categorical_node`), or one Bernoulli for one binary flag | `history_design(t)` |
| `g_k(d_k | d_<k, c, h)` | one pooled-hazard density per dose (`fit_conditional_density`), `density_bins` bins, same folds and `fit_mask` | `history_design(t)` plus the categorical components' indicators plus the earlier doses |

The policy density at an observed value `(c', b)`:

`g^d(c', b | h) = sum_c sum_{j_1..j_K} 1{d^C(c, beta(c, b), h) = c'} 1{pieces j valid}
g_C(c | h) prod_k g_k(beta_k | beta_<k, c, h) |dbeta_k/db_k|`,

where `beta(c, b)` inverts the ordered dose maps one component at a time (`beta_1` from `b_1`
given `c`; `beta_k` from `b_k` given `c` and `beta_<k`), and the piece indicators sum over the
declared pieces as `_PieceBranch` does. A randomizer mixes branches with their known
probabilities. The node ratio is `g^d / g` at the observed value. As at a scalar continuous node,
the treatment factor is one and the whole ratio sits in the numerator, so `g_bounds` does not
apply to it. The support report reads each fitted density and the categorical probabilities.

The cost grows with the number of categorical preimages times the piece combinations. A
`JointPolicy` with more than `MAX_TREATMENT_LEVELS` categorical cells is refused by the existing
level cap, so the sum stays bounded.

Point treatment: the same factorization with `h = W`, in `PolicySet.evaluate`. `ratio_at` for the
targeting step evaluates the same formula at each branch's shifted value.

### 11.4 Witnesses and mutations added

| id | test |
| --- | --- |
| W13 | density route, point and longitudinal mixed node, on the coarse law with `exact_bins()` (the existing context manager): estimate and IC equal the exact functional and EIF |
| W14 | density route equals the classifier route with a saturated classifier on the coarse law (both exact) |
| W15 | ordered map: dose 2 shifted by an amount that reads the natural dose 1; exact on both routes; the truth under the "reads shifted dose 1" estimand differs by at least `1e-2` |
| W16 | categorical preimage sum: a flag map that is many-to-one (both levels to 1), so the sum over `c` has two nonzero terms |
| M10 | the Jacobian of one dose dropped (density route) |
| M11 | the categorical preimage sum keeps only `c = c'` |
| M12 | the dose-2 density conditions on the shifted dose 1 instead of the natural one |
| M13 | dose 2's map reads the shifted dose 1 (the ordered-map analogue of M3) |

Refusal tests: a later-dose read or a cycle in `order` (`DataError`); `RiskRatioTilt` in a
`JointPolicy`; an `apply=` map on a dose.

### 11.5 Spine

- `ModelSpec.ratio: Literal["density", "classifier"] = "density"`, routed to `TMLE` and `LTMLE`,
  with the method configuration's existing shortcut and longitudinal translation tables updated
  (it is no longer point-only, since `LTMLE` takes `ratio`).
- `PointTreatmentDesign(treatment=[...], continuous_treatment=[...])` supports a vector, as
  `LongitudinalDesign` does. Spine witnesses for both on the template
  `test_t11_a_study_identifies_and_estimates_a_contrast_of_policies`.

### 11.6 Study `vector-mtp` additions

Property cells for the density route, with the oracle binned density
(`OracleDoseHazard` pattern, oracle bins growing with `n` as in `longitudinal-mtp`):

| cell | kind |
| --- | --- |
| `interval_calibration/point_vector_density__correctly_specified` | positive, R sized for pass probability >= 0.90 |
| `interval_calibration/longitudinal_vector_density__correctly_specified` | positive, the same |
| `..._noise_control`, `..._shrunken_se_control` for each | controls |
| `interval_calibration/longitudinal_vector_ordered__correctly_specified` | positive: an ordered two-dose node, classifier route |

The paired `lmtp` scenarios keep the ratio supplied to both sides, so they hold one route each;
the primary pairs use the density route's ratio for `point_vector_mixed` and
`longitudinal_vector_mixed`, and the classifier route's ratio for a second longitudinal scenario
`longitudinal_vector_mixed_classifier`. The budget is computed in the design test; no cell or R is
cut for time.

### 11.7 Order of work (replaces section 8 from stage 3 on)

Stage 3: the density route (11.3), ordered maps (11.2), W13 to W16, M10 to M13, removal of
`VECTOR_DENSITY_ROW` and X37 references. Stage 4: the spine (11.5). Then the implementation
review, then the study (scaffold, design test, R smoke and declared run through the Study queue),
then docs, the grid row, the evidence page and the roadmap (X31 leaves; no new row), then the PR
once the study results are committed.

## 12. Rev 3.1: remediation of the rev 3 review (supersedes section 11 where they conflict)

The review verified the 11.3 formula (proof sketch and an 8M-draw numeric check). Every finding is
adopted as the review states it, with these decisions:

| finding | decision |
| --- | --- |
| B1 counterfactual designs | `fit_conditional_density(..., predict_designs={key: design})`, out-of-fold per design (the `cross_fit_predictions(predict_designs=...)` pattern); design enumeration as the review lists; per-row factor values stored, not `(n, B)` matrices; observed-design `ConditionalDensity` kept per dose for the support report; `Mechanism.densities` keyed by `(node, component)`; witness that each counterfactual prediction comes from the held-out fold, plus the all-rows mutation; `dumps`/`loads`, `subset` and `retarget` round trips |
| H1 identity shortcut | every identity piece and cap-held set becomes an explicit piece (identity inverse, derivative 1) in the joint evaluator; W17 and M14 |
| H2 counterfactual frames | partition, monotone, inverse, derivative checks of each dose, and the categorical map's level check, run on every frame the ratio evaluation reads (each candidate cell, each `beta_<k`, and the point shifted values); refusal test for pieces that partition at the observed `D1` and overlap at a `beta_1` |
| H3 blind witnesses | W15 moves dose 1 with `g_2` depending on `d_1`; `Scale` maps on a geometric grid `{1, 2, 4, 8}` for M10 (per dose); M15 (ordered inverse at observed `b_1`); W4 plan on the density route in W13 plus M16; W18 + M17 (categorical map reading a natural dose); W8-density + M18 |
| H4 X37 references | every X37 reference gets a disposition (table below); a test asserts `X37` and `VECTOR_DENSITY_ROW` occur nowhere under `src/` or `docs/` |
| H5 `RiskRatioTilt` | ships on a binary categorical component by desugaring to the two-point joint randomizer (product with any joint randomizer); exact-law witness on both routes; still refused on a dose and on a non-binary component, with the scalar route's reasons |
| H6 study | adds `double_robustness/{point,longitudinal}_vector_density__outcome_wrong` (plan with a flag move, many-to-one preimage, non-unit Jacobian and an ordered read), the ordered cell on the density route beside the classifier cell, and an `inverse_necessity`-style control (preimage sum cut to `c = c'`, outcome wrong); R and controls sized by the brief's rules |
| M1 `g_bounds` | longitudinal: `g_C(C | H)` goes into the bounded cumulative denominator and the numerator is `g^d / prod_k g_k`; point: `g_C` bounded in numerator and denominator as `design_at` does; the classifier route cannot split, documented; W14 on a law where no bound binds; witness: a flag-only `JointPolicy` at a mixed node equals the categorical-node fit with the bound binding |
| M2 spine | `ModelSpec.ratio` with shortcut `ratio`; route `ratio` and `density_bins` in both branches of `TMLEMethod.estimator_kwargs`; remove `density_bins` from `_LONGITUDINAL_POINT_ONLY`; refuse `ratio="classifier"` where it would be unused (no `policies=`), on CTMLE/DRTMLE methods unless routed, and with a known mechanism, all before any learner; class names `PointTreatment`, `LongitudinalTreatment`; fail-closed `treatment_kind` at the spine axis checks; spine witness for a categorical point policy with `ratio="classifier"` |
| M3 eligibility | a `natural-extension-verdicts.md` row (base: Equation (3) and the Section 4 discrete formula; steps: chain rule, finite partition over categorical preimages, Equation (3) per conditional factor; objection search; inherited conditions); remainder statement: not exposed, `beta` is a known function of observed values; the Theorem 3 product condition applies to the combined ratio and the dose-`k` rate degrades with `k` |
| M4 memory | `_refuse_unaffordable` sums a node's doses and `n_jobs` folds; the design test records peak RSS per worker and the worker count |
| M5 pairing | `longitudinal_vector_mixed_classifier` becomes an **unsupplied** classifier pair (each side fits its own stacked ratio, one fold, matched unpenalized GLM, `trim = 1`), with an ordered-map plan; stacked-design parity checked against the pinned `R/density_ratios.R` before declaration; margin-read with a stated reason if exactness cannot hold |
| M6 non-triangular maps | **option B on the merits**: local determinant checks on a grid cannot establish global injectivity of a multivariate map, so no checkable declaration exists. A later-dose read is a `DataError` that names the `order` resolving it (any acyclic read graph can be ordered); a cycle is refused with that reason. `order` governs reads only; the factorization is categorical first, then doses in `order` |
| M7 frame rule | a frame proxy that raises `DataError` on any access (`get` included) outside the readable set; pinned test |
| L1 to L8 | adopted as written (L4: `order` may list categorical components and their position has no effect; L7: a local-thread note confirms the published Assumption 4 and Equation (3) are scalar) |

Disposition of each X37 refusal (H4):

| refusal | disposition |
| --- | --- |
| `delta=`, `strata=`, `intermediate=` on (a2) | ship, with witnesses (vector adds component columns to the missingness, intermediate and stratum designs) |
| assessments other than `support` and `score_equations`; sensitivity rows | port each the scalar continuous policy fit supports, with a witness; each remaining row refuses with the theoretical reason the scalar route already records in `scope-and-refusals.md` |
| a randomizer on one component | ship by reduction to the product joint randomizer |
| `RiskRatioTilt` in a component | H5 |
| triangular map | replaced by `order` |
| known mechanism, `treatment_delta=` | refuse with the general reason (`scope-and-refusals.md:52`, `:50`) |
| other estimands / estimators / spine | estimands: "a policy fit reports `ey_policy` and `ate_policy`"; CTMLE and DRTMLE: the scalar policy route's reason; spine: M2 |

Order of work (replaces 11.7): stage 3 = B1, density route, ordered maps, H1, H2, M1, M7, W13 to
W18, M10 to M18; stage 4 = H4 dispositions and H5; stage 5 = spine (M2); then the implementation
review, the study (H6, M5), docs (M3 verdict row), PR after the study results are committed.
