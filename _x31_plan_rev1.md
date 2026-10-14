# X31 plan: continuous vector components at a node (rev 1)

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
