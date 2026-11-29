# X94 plan review 3 (narrow review of rev 2.1)

**Verdict: implement.**

Plan read: `rows/X94/plan.md` rev 2.1 (`git diff HEAD~1`, commit `8a264a44`). Code read at
cleverly-tmle `305c37ce3`. The PR A code was read in the `/home/user/x94` working tree (commit
`b43b531a9`). Scope: whether rev 2.1 resolves each review 2 finding, and whether the rev 2.1 edits
add a blocker or a major. Unchanged material was not re-reviewed.

Counts: 0 blockers, 0 majors, 3 minors, 4 nits.

None of the new findings touches an estimand or a study law. All three minors can be fixed inside
the PR that owns them (m3-b in PR A now, m3-a in PR C, m3-c in PR A), so they do not hold up the
start of implementation.

Checks run here:

- `pytest -q tests/unit/test_torch_support_labels.py` in `/home/user/x94/.venv`: 10 passed.
- A scratch script (`chk.py`, `chk2.py` in this session's scratchpad) classified the test file's
  own fits. The in-sample *plain* `LTMLE` fit on the test's 3-node panel matches **no** row (nearest
  `G11`, differing on `treatment`). On a 2-node panel it matches `G11`, and on a 4-node panel it
  matches `G11.nodes4`. A cross-fitted point fit with `LogisticRegression` lands on `T02.binary`.

Code claims verified at `305c37ce3`:

| reference | content | holds |
| --- | --- | --- |
| `longitudinal/sequential.py:15-18` | each regression is fitted on followers through `t` and predicts for those through `t − 1` | yes |
| `longitudinal/sequential.py:644-650` | `at_risk` = observed and regimen-consistent rows, `trained_on` = followers through the node | yes |
| `longitudinal/data.py:3081-3103`, `:4029-4039` | `at_risk(t)` = uncensored, followed and event-free through `t − 1` | yes; it matches rev 2.1's "followed `r` through `t − 1`, uncensored and event-free before `t`" |
| `longitudinal/sequential.py:3633-3662` | `task="classification"` only at the horizon with a binomial family and no bound; `constant_folds` recorded only then | yes (N-c) |
| `longitudinal/data.py:620-640` | `"sample"` estimates the tilt with the node's learner *beside non-constant weights*; without them the value is recorded only | yes, with the qualification in m3-a |
| `longitudinal/data.py:548` | `mechanism_law` defaults to `None`, not `"target"` | see m3-a |
| `_support.py:1521-1545` | longitudinal `options` built in a fixed order, jackknife option last | yes (m-a) |
| `_support_rows.py:4480-4496` | `long_row` builds `options` in the same order | yes (m-a) |

## Review 2 findings

| finding | status | note |
| --- | --- | --- |
| M-a | resolved | 2.3 now reads `initial[t]` from the regimen pass on every held-out row at risk at `t`, and the at-risk definition matches `LongitudinalMasks.at_risk` (`data.py:4029-4039`). Section 4 adds the nonzero witness (rows with `A_t ≠ d_t` or `C_t = 0`) and the mutation control (stitching the observed-pass head moves the estimate). The observed-pass head is never read for this field |
| M-b | resolved | `_network_qualifiers` is a separate helper, called beside `_adaptive_qualifiers` at both call sites (`_support.py:1398`, `:1612` in the working tree). It keys on `"in_sample" in key.splitting`, which is the same as `splitting[0]` because every builder puts the scheme first. It reads `SuperLearner` candidates and pipeline steps. `IN_SAMPLE_NETWORK` is not in `SOFT_QUALIFIERS`, so `is_covered_by` refuses every row. The plan does not say "not soft" in words, but the code and the constant's comment do (nit N3-d). The longitudinal pinned test is weaker than the plan states (m3-b), and the detection misses some wrappers (m3-c) |
| m-a | resolved | the option is appended at the end of a joint key, and the docstring is corrected instead of sorting the tuple |
| m-b | resolved | `tuple[str, ...]` of `module.QualName`. `SupportRow.matches` checks every value of the role mapping (`_support.py:1797-1800`). The plan states the one-role reading and the reading for a nested network. The exclusion tests include the deliberate-mutation control (`test_without_the_exclusion_the_pair_double_matches`) |
| m-c | resolved, with a scope error | `"sample"` is refused, and the bitwise test runs under `"target"`. The refusal is broader than the tilt it names, and "the default `"target"`" is wrong (m3-a) |
| m-d | resolved | a unit censored at `t` keeps `L_t`, `A_t`, `C_t` visible, so the regimen pass's `Q̂_t` read at the `C_t` token is not masked. See N3-a on the wording |
| m-e | resolved | G-miss falls under the common control rule |
| N-a | resolved | support `[−4.67, 6.33]` is stated, and `q_bounds = (−5, 6.5)` contains it. The propensity figures were not touched (N3-c) |
| N-b | resolved | O is valid by double robustness through correctly specified `g` and censoring laws |
| N-c | resolved | `sequential.py:3662` is cited. It is exact for a binomial outcome. For a bounded continuous `Y`, no joint-path node is a classification node, so there are no constant folds at all. "As the shipped recursion computes them" already covers that case |
| Q1 | adopted | the smoke reads O's SE ratio at `T = 10` before R is fixed |

## New findings

### m3-a (minor). The `mechanism_law="sample"` refusal is wider than the tilt it names, and `"target"` is not the default

- `mechanism_law` defaults to `None` (`data.py:548`). Without weights, or with constant ones,
  `"sample"` only records the value (`data.py:637-640`). A node whose declared values are all 0 or
  1 is divided by under both readings. In those cases nothing is estimated, so the refusal's reason
  ("estimates a tilt of each declared factor with that node's learner") is false. Refusing them
  would turn away a composition the joint path already handles exactly.
- The supported row in section 1 says "under the default `mechanism_law="target"`", and the
  refusal says "Use the default `mechanism_law="target"`". Beside non-constant weights a declaration
  requires `mechanism_law` explicitly, so neither value is the default there.

Remediation: trigger the refusal on the predicate the key already reads, `tilts_node_declarations(data)`
(`_support.py`, the `tilted_mechanism` qualifier), so that it fires only when a declared node is
actually tilted. Reword the supported row as "declared factors divided by (no `mechanism_law`, or
`"target"`)". Reword the refusal's advice as "declare `mechanism_law="target"` if the declared
probabilities hold in the weighted population, or use `outcome_learner=`". The section 4 test then
covers both cases: `"sample"` beside non-constant weights is refused, and `"sample"` without
weights fits and keeps the declared factor bitwise.

### m3-b (minor). The longitudinal pinned test has no row for its qualifier to take away

3.6 pins this: "the same fits with a `LogisticRegression` keep their rows". In
`tests/unit/test_torch_support_labels.py`, `test_an_in_sample_network_censoring_learner_matches_no_row`
asserts `fit.row is None` on a 3-node panel. On that panel the plain in-sample `LTMLE` fit also
matches no row (nearest `G11`, differing on `treatment`; checked here). The witness
`test_the_witnesses_keep_their_keys` asserts only that the qualifier is absent, not that a row
matches. So the `row is None` assertion is vacuous. If the qualifier were added but treated as
soft, the longitudinal test would still pass. This is the blind-check pattern CLAUDE.md warns
about. The point tests do not have the problem, because their witness asserts `fit.row is not None`.

Remediation (PR A): build both longitudinal fits on `nodes=2`, where the plain in-sample fit matches
`G11`, or on `nodes=4`, where it matches `G11.nodes4`. Assert `plain.row is not None` and
`network.row is None`, and assert that the network fit's nearest row is the plain fit's row,
differing on `qualifiers` only. The in-sample `HazardNetwork` case of the same pin lands in PR B
with that learner. The plan says "extended in B and C", so it is not missing from PR A.

### m3-c (minor). `is_network_learner` misses a network behind sklearn's other wrappers

The detection reads `library` and `steps` only. A `TorchMLPClassifier` inside `GridSearchCV` or
`CalibratedClassifierCV` (attribute `estimator`), or inside `StackingClassifier` or
`VotingClassifier` (`estimators`, `final_estimator`), is not detected. Each of these is an
ordinary sklearn learner a user can pass to any slot. An in-sample fit built that way keeps
`T01.continuous`, `G30.*`, `G31.*` or `G63.held.in_sample`, which is the false claim M-b closed for
`SuperLearner`.

Remediation: walk `get_params(deep=True).values()` when the learner has `get_params`, and recurse
into every value that is an estimator or a list or tuple of `(name, estimator)` pairs, keeping the
module-name test. Add one `TestDetection` assertion each for `GridSearchCV(TorchMLPClassifier(), …)`
and `StackingClassifier([("mlp", TorchMLPClassifier())])`. Alternatively, keep the narrow walk and
say in 3.6 and in the docstring which wrappers are read. The first option is better, because the
label is the safety claim.

### N3-a (nit). Freezing wording

"Freezing starts at the node after an event or censoring" is followed by "its tokens from `Y_t` on
are masked" for a unit censored at `t`. `Y_t` belongs to node `t`, not to the node after it. State
it per token: censored at `t` masks from `Y_t` on, and an event at `t` masks from `L_{t+1}` on.

### N3-b (nit). The longitudinal call site reads `competing_learner` unconditionally

`_support.py:1612` passes `getattr(estimator, "competing_learner", None)` even when the data
eliminate no cause. `_longitudinal_nuisance_learners` adds it only under `data.eliminated`, so
a fit with an unused network competing learner would be labelled in-sample-network. This is
conservative and harmless, but it is inconsistent. Drop the extra item, or say why it is there.

### N3-c (nit). S-a propensity figures

5.1 still says `[0.128, 0.908]` with quantiles 0.163 and 0.852. Review 2's re-run gave
`[0.128, 0.909]`, 0.163 and 0.853. The difference is rounding or seed and changes no claim. Align
the plan with the design test when it lands.

### N3-d (nit). State that `in_sample_network` is not soft

Review 2's M-b asked for this sentence. The code has it (the constant is outside
`SOFT_QUALIFIERS`, and its comment says no row declares it). Add half a sentence to 3.6 so the plan
matches.

## Remediation (plan rev 2.2)

| finding | outcome | plan section | note |
| --- | --- | --- | --- |
| m3-a | adopted | 1, 4 | refusal keyed on `tilts_node_declarations(data)`, text reworded; default is `None` |
| m3-b | adopted | PR A test | 2-node panel: the plain in-sample fit has a row, the network fit has none and names it as nearest |
| m3-c | adopted | 3.6, PR A code | `is_network_learner` walks `get_params(deep=False)`; search, calibration, stacking and voting witnesses |
| N3-a | adopted | 2.3 | censoring and event freezing stated separately |
| N3-b | adopted | 3.6, PR A code | competing learner read only with an eliminated cause |
| N3-c | adopted | 5.1 | 0.909 and 0.853 |
| N3-d | adopted | 3.6 | qualifier stated as not soft |
