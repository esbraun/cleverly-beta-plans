# X99 implementation review 1b (narrow re-review of the review 1 remediation)

**Verdict: merge after one fix (M1b).** The remediation is otherwise real and complete.

Counts: blocker 0, major 1, minor 1, nit 3.

Scope: `git diff 59028907..c33825b5` on `claude/project-thread-dg0dco` (9 commits, 15 files),
checked against the `## Remediation` table of `impl-review-1.md`. I edited nothing in
cleverly-tmle, and every mutation below was made in memory through a pytest plugin in the
scratchpad.

## What I ran

- `tests/unit/test_blip_projection_{exact,record,refusals,stack}.py`, `test_blip_subpanel.py`,
  `test_structural_nested_mean{,_design,_comparator}.py`, `test_summary_contract.py` and
  `test_refusal_codes.py`, with `PYTHONPATH=src`: **3829 passed** (90 s, `-n 4`).
- Mutations. Each was applied in memory, and each one failed the test that names it:

| mutation | caught by |
| --- | --- |
| drop the mixed-feature refusal in `_atoms` | `test_a_feature_that_reads_a_mixed_node_is_refused`. The data layer's `node_codes` error surfaces instead. |
| `_node_levels` gives a mixed node levels | `test_a_mixed_node_before_the_first_declared_node_is_history`, which crashes in `node_codes` |
| drop the `time < first` reference refusal | `test_a_malformed_reference_is_refused[history by *]`, which does not raise |
| the old reference rule (`levels[0] if levels`) | the history test, which crashes in `treatment_levels` on the mixed node. The new rule is needed. |
| `refit` ignores `g_bounds` | `test_the_truncation_curve_at_the_fit_bound_reproduces_the_fit` (m5) |
| `event`, or `repeated`, moved from `_FROM_NODE_FIELDS` to `_FROM_NODE_KEPT` (the partition still holds) | `test_every_per_node_field_is_sliced[survival]` and `[repeated]` (m7) |
| the cluster variance with `G - 1` in place of `G` | `test_b14_the_variance_sums_the_curve_within_clusters` at rtol 1e-10 (m6) |
| the `cell_terms` residual on `step.initial` | the new control itself, which requires the curve mean to exceed 1e-3 (m1) |

- History path, a scratch equivalence check (scratchpad `hist.py`). On `_mixed_frame()`:
  - `BlipProjection(nodes=[2], features={2: ["W1"]})` fits with the mixed node `(A1, D1)` as
    history. Its sub-panel baseline is `(W1, W2, L2, A1, D1)`.
  - It equals, to 3e-17 in ψ and 1e-17 in the SE, a one-node fit with `A1` and `D1` declared as
    baseline columns and `L2` as the node's covariate.
  - Dropping `D1` from that baseline moves ψ from 0.1434 to 0.1373, so the continuous component
    does enter the history.
  - The new path is therefore the same estimand, the blip at node 2 given `H_2` with node 1
    observed, and not a silent approximation.
- P0 closed forms, scratchpad `b1.py`. I compared `structural_limit` with the g(1 − g)-weighted
  projection of each node's own blip; the table is under M1b.

## Verified, no finding

- **B1.** The comparison-table cell is reworded, and at the last node the wording is right. At
  earlier nodes it is not. See M1b.
- **M1.** Every listed instance is reworded:
  - In the guide, the technical page intro, `BLIP_PROJECTION_RESTRICTION` and the printed note,
    the intervals "target" the summary "asymptotically", under identification, positivity and
    the rate condition. "Cover" survives nowhere as a claim; the remaining hits say that no
    study covers the method.
  - The technical page states the o_P(n^-1/2) remainder (Díaz et al. 2023, Theorem 3).
  - Both anchors resolve: `#the-influence-curve`, and `natural-extension-verdicts.md#the-conditions-each-part-inherits`, whose (av) row lists those conditions.
  - The pages say that no study has measured coverage.
- **m1-m9.** Each is done as the table says:
  - m2's `structural_limit` is an independent enumeration, and the new B10 test checks nodes 1-3
    on P0.
  - m3: every added refusal has a test that also asserts that no learner ran, and
    scope-and-refusals.md lists the new rows.
  - m4: the bullet is added to `docs/api/plotting.md`, and the waiver is removed from the PR body.
  - m8: `strict=True`.
  - m9: the PR 2 precondition is recorded in progress.md (entry of 2026-11-29, decision 7).
- **Nits 1-4.** Done. Nit 4 is refused with `invalid_declaration` and tested by column and by
  node.
- **Nit 5, declined.** The decline is reasonable. The row name is the key users pass to
  `result[...]` and `contrast`, and it maps to the SNMM's `blip[...]`. The exemption is pinned
  like the SNMM one.
- **The shared parser: StructuralNestedMean behaviour is unchanged.**
  - `_is_mixed` adds two branches that run only when the panel has a mixed node:
    `_node_levels` returns `()`, and `_atoms` raises the mixed-feature refusal.
  - Every SNMM call of `_parse_blip_features` runs after `_refuse_design`, which refuses
    `data.has_mixed_node` at structural.py:1357. The three calls are `fit` (structural.py:1243-1244), the declaration check (1437-1438) and `_plan_prepared` (1620-1621). SNMM therefore never reaches the new branches.
  - `test_w7_a_mixed_node_is_refused_before_any_learner` and the three SNMM modules pass.
- **The refusals are explicit.**
  - A mixed or dose node at or after the first declared node is refused (`different_estimand`)
    in `_declare` before the parser runs.
  - A feature that reads a mixed node is refused with `invalid_declaration` before any learner,
    where before this change the parser crashed.
  - A history reference is refused. `references[t-1]` is `None` only for t < first, and
    `_fit_node` reads only `references[node.time:]`, so no `None` reaches a regimen.

## Findings

### M1b (major): the new B1 wording describes the SNMM limit as a weighted summary of the blip at every node, which holds at the last node only

`docs/user-guide/longitudinal-estimators.md:301`, comparison table, row "when it is not", the
`StructuralNestedMean` cell: "a weighted summary whose weight the treatment mechanism sets (at
the last node, the projection with weight g(1 − g)), not one you choose".

- Failing state, enumerated on P0 with the row's own `structural_limit` and `projection`:

  | node | SNMM limit | g(1 − g)-weighted projection of that node's blip | max gap |
  | --- | --- | --- | --- |
  | 1 | (0.155, 0.040) | (0.090, 0.207) | 0.168 |
  | 2 | (0.178, −0.040, −0.033) | (0.194, −0.035, −0.024) | 0.017 |
  | 3 | equal | equal | 2e-17 |

- Before the last node, the g-estimation limit solves
  E[g(1 − g)φ(γ_t + C_t − φᵀψ)] = 0. In that equation C_t is the carry-back term
  E[Σ_{s>t} A_s(γ_s − φ_sᵀψ_s) | A_t = 1, H] − E[· | A_t = 0, H], which is nonzero when the later
  blips are misspecified.
- So the SNMM coefficient at an earlier node is not a summary of that node's blip under any
  weight. It is the projection of the blip plus the error that the later nodes' misspecified
  models carry back.
- The main clause of the cell claims a summary at every node, and the parenthetical does not
  limit that claim. This repeats the B1 pattern: a docs claim that the row's own closed forms
  contradict. It is less severe than B1, because the last-node statement is now correct.
- The technical page's B10 row ("differ at every node by the projection less the enumerated
  g-estimation limit, which at the last node is the projection with weight g(1−g)") is right.
  The `structural_limit` docstring is right too.
- Pattern search: no other instance in `docs/` or `src/`.
- Fix: "at the last node, the projection with weight $g(1 - g)$. At an earlier node, that kind
  of projection plus the error the later nodes' misspecified models carry back. Neither weight
  is one you choose."
- Optional witness: in the new B10 test, assert that the gap between `structural_limit` and the
  g(1 − g)-weighted projection exceeds 1e-3 at node 1. The gap is 0.168. This pins the "earlier
  node" half of the sentence.

### Minor

- **m1b. The history-path test checks only the coefficient names.**
  `tests/unit/test_blip_projection_refusals.py:265-270`
  (`test_a_mixed_node_before_the_first_declared_node_is_history`).
  - The test would pass if the mixed node's continuous component were dropped from `H_2`, or
    encoded wrongly. The fit would still run, with a different ψ (0.1373 against 0.1434 on this
    frame).
  - This is the one new estimand-bearing path in the remediation, so it needs a value witness.
  - Fix: assert that every estimate equals, at atol 1e-10, the one-node fit
    `nodes=[1], features={1: ["W1"]}` on `treatment=["A2"]`,
    `baseline=["W1", "W2", "A1", "D1"]`, `time_varying=[["L2"]]`. They agree to 3e-17 on the
    shipped code.

### Nit

- The mixed-feature text names the atom twice: "the feature 'A1+D1' of node 2 reads the mixed
  node 'A1+D1'" (`_blip_features.py:214`).
  - The removed blip.py check named the feature, which for a product is the product label
    (`'A1+D1*W1'`).
  - Fix: pass the term label, or write "the feature of node {time} names the mixed node {name!r}".
- `_survival_panel`'s docstring says that `retained` is filled (`tests/unit/test_blip_subpanel.py:54`).
  - It is `None` on that panel. Across the three panels, `cause_event`, `node_kinds`,
    `component_values`, `dose_supports` and `known_mechanisms` are not exercised as per-node
    either. The partition test still forces every field to be placed.
  - Fix: drop `retained` from the docstring. A competing-risk panel would also exercise
    `cause_event`.
- The remediation row for nit 4 says that references are "resolved once per fit".
  `_resolve_references` runs twice per fit, in `_declare` (blip.py:884) and in `fit`
  (blip.py:827).
  - This is harmless, because both calls are deterministic.
  - Fix: return `references` from `_declare`, or reword the row.

## Remediation

Branch `claude/project-thread-dg0dco`, on top of c33825b5.

| finding | action | commit |
| --- | --- | --- |
| M1b | The guide cell now reads "at the last node, the projection with weight $g(1 - g)$; at an earlier node, that kind of projection plus the error the later nodes' misspecified models carry back; neither weight is one you choose". The new B10 test asserts that at node 1 of P0 the `structural_limit` and the g(1 − g)-weighted projection differ by more than 0.1 (0.168). | 9e158415 |
| m1b | The history test also fits the one-node equivalent (`treatment=["A2"]`, `baseline=["W1", "W2", "A1", "D1"]`, `time_varying=[["L2"]]`) and asserts that every ψ and SE are equal at atol 1e-10. | 6e56b0f0 |
| nit 1 | The text is now "a feature of node {time} reads the mixed node {name!r}, which has no single coding". | 38180c13 |
| nit 2 | The `_survival_panel` docstring lists `event`, `event_names` and `censoring_names`. | 38180c13 |
| nit 3 | `_declare` returns the references and `fit` uses them, so `_resolve_references` runs once per fit, as the review 1 table says. | 38180c13 |
