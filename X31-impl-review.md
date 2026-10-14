# X31 implementation review

Reviewer: implementation reviewer, adversarial pass.
Scope: `git diff origin/main...HEAD` on branch `claude/project-thread-11hqi6` at `3743170e`. The merge base `d2787504` is the `origin/main` tip.
Inputs read: `CLAUDE.md`, `AGENT-BRIEF.md`, `X31-plan.md` (sections 12, 11, 10), `X31-plan-review.md`, `X31-plan-review-rev3.md`, `X31-progress.md`.
Probes: `/tmp/claude-0/-home-claude/7c09f5ea-5564-5279-a7a1-d481bc5e6d22/scratchpad/x31review/`. All probes ran with the repo `.venv`.

## Summary

| severity | count |
| --- | --- |
| BLOCKER | 0 |
| HIGH | 2 |
| MEDIUM | 4 |
| LOW | 10 |

The core science is correct. The joint enumeration matches an independent Monte Carlo push-forward at every target, for the ordered maps and for a non-column order too. The 87 scalar arrays that the review recomputed are bit-identical to `origin/main`. The two HIGH findings are about failing closed and about memory. Neither one is about the estimator formula.

## What the probes confirmed

| probe | what it checks | result |
| --- | --- | --- |
| `probe_enum.py` (variants `base`, `scale`) | `evaluate_joint_density` induced density against a 20M-draw Monte Carlo push-forward. Analytic factors are patched into `jd.fit_conditional_density` and `nuis.cross_fit_predictions`. The law has F binary, G with 3 levels, D1 and D2 Gaussian. The policy has a flag map reading natural D1, G 2 to 1 when F = 1, a capped D1 shift or scale, and a two-piece D2 map reading D1 and F with overlapping images. | all 10 targets agree, all \|z\| < 2. The observed joint equals the analytic one. |
| `probe_order.py` | the same law with `order=("D2","D1")` and a D1 map that reads D2 | all \|z\| < 2. Ordered maps in non-column order are correct. |
| `probe_bitid.py` | `origin/main` (from `git archive`) against the branch. Fits: binary ATE, a 3-level categorical policy, a RiskRatioTilt, continuous Shift / Scale / Piecewise / ModifiedPolicy on both ratio routes, LTMLE continuous on both routes, LTMLE binary tilt | 87 of 87 arrays (psi, IC, SE) bit-identical |
| `probe_sdr.py` | SDR at a mixed longitudinal node, exact law, `n_folds=1` | deviation 7e-15 (classifier), 1.1e-11 (density) |
| `probe_nan.py` | (a2) diagnostics and sensitivity members on both routes | no NaN. Refusals match the scalar dose fit. |
| `probe_cells.py` | a lone categorical cell under 5-fold cross-fitting on the density route | silent zero ratio (HIGH-1) |
| `probe_mem.py` | counterfactual design memory at n = 20k | 1.07 GB unbudgeted (HIGH-2) |
| `probe_fp.py` | `data_fingerprint` on two different (a2) datasets | same digest (MEDIUM-1) |
| `probe_a1delta.py` | (a1) with `treatment_delta` | `to_frame()` raises `IndexError` (LOW-1) |

## HIGH

### HIGH-1. The density route does not refuse a categorical cell that a training fold lacks

Evidence:

- `src/cleverly/estimators/tmle.py:2714` sets `arms = np.asarray(() if _has_no_arms(data) else data.arm_codes)`. For `treatment_kind == "vector"` the arm list is empty, so `_preflight_training_support` checks no (a2) cell.
- `src/cleverly/longitudinal/sequential.py:794` skips every node where `node_kind(time) != "categorical"`. A mixed node is not categorical, so `preflight_mechanism_support` never checks its cells.
- `probe_cells.py`: (a2) data where cell (F=1, G=1) holds one row, `n_folds=5`, `ratio="density"`. The fit returns. The out-of-fold g_C at that row is 0. `JointDensityParts.ratio` sets its ratio to 0 without a refusal. The only warning is an unrelated `PositivityWarning`.
- Comparison: a scalar categorical fit refuses an arm with fewer than 2 units in `_preflight_training_support`. The longitudinal categorical preflight refuses a missing level. The vector cells bypass both checks. A cell that the policy maps mass into therefore drops out of the numerator silently. This is a silent approximation to a different estimand, which `CLAUDE.md` forbids.

Remediation:

1. In `_preflight_training_support`, treat the (a2) cell codes (or the (a1) tuple codes) as the arm list when the route fits a cell classifier.
2. In `preflight_mechanism_support`, include mixed nodes and check the cell codes of the categorical components.
3. Use every-level semantics on the density route, because g_C is a multiclass classifier over all cells.
4. Add a lone-cell test for the point route and the longitudinal route that expects `CapabilityError` (or the existing support error type) before any learner fits.

### HIGH-2. Counterfactual designs are neither budgeted nor deduplicated (the X12 OOM trap)

Evidence:

- `src/cleverly/interventions/joint_density.py:760` keys each dose request at position 1 or later as `("path", requests.fresh())`. Each term gets a fresh key, so identical designs are not shared.
- `_Requests.ask` (`joint_density.py:627`) calls `design()` eagerly and stores a full (n, p) float array per key.
- `preflight_conditional_densities` in `src/cleverly/learners/density.py` budgets the bin tables (peak = retained bin probabilities + table × concurrent folds). It does not count these designs.
- `probe_mem.py`: n = 20k, p_W = 20, 6 cells, 3 policies with a flag map, a capped D1 and a capped D2. The D2 counterfactual designs hold 1069 MiB in 292 designs. D1 holds 35 MiB. The preflight reports nothing. The size scales linearly with n, so n = 100k needs about 5 GB.
- With `n_jobs`, the loky closure captures the designs again.

The brief names the X12 OOM as a known trap. The plan (M4) promised a budget for this route. HIGH is justified for that reason; MEDIUM is defensible if the team accepts a follow-up row.

Remediation:

1. Key requests by content: (cell, piece path, earlier evaluation identity), or hash the design bytes. Reuse a design whenever two terms condition on the same values.
2. Build designs lazily per fold from the component arrays, rather than storing full (n, p) arrays up front.
3. Add the design bytes to `preflight_conditional_densities` and refuse above the budget with a named message.
4. Pass component arrays, not built designs, into the parallel closure.
5. Add a test that asserts the preflight counts the designs (for example, a small budget that the designs alone exceed).

## MEDIUM

### MEDIUM-1. `data_fingerprint` ignores the (a2) components

Evidence: `src/cleverly/provenance.py:113` returns `fingerprint_array(data.outcome, data.treatment, data.covariates)`. On (a2), `data.treatment` is a NaN placeholder, and the components live in `treatment_components`. `probe_fp.py` builds two (a2) datasets with different F and D values. They get the same digest (`True`). A `with_treatment` copy also gets the same digest (`True`). The longitudinal side gained `_component_fingerprint`; the point side did not. This is a silent scalar read of a vector. It weakens the `SplitPlan` source binding and the `Provenance` digest.

Remediation: include `treatment_components` and the component levels in `data_fingerprint` when `treatment_kind == "vector"`, as the longitudinal `_component_fingerprint` does. Add a test that two (a2) datasets with different components get different digests. Scalar digests stay unchanged, so no artifact moves.

### MEDIUM-2. SDR at a mixed node ships with no end-to-end witness

Evidence: in `tests/unit/test_longitudinal_mixed_node.py`, SDR appears only in the tilt-refusal parametrization and the `fit_rows` mechanism test. No test fits SDR at a mixed node and compares it with the truth. `probe_sdr.py` shows the route is exact (7e-15 and 1.1e-11), so the code is correct, but nothing protects it. SDR reuses `fit_mechanism` and `_fit_node_regression`, so a later change to the mixed ratio path could break SDR alone.

Remediation: parametrize the W3 and W13 exact-law deviation tests over `SDR`, on both ratio routes. Add one case with `n_folds > 1` and `fit_rows`.

### MEDIUM-3. Documentation contradicts the shipped behaviour

Evidence:

- `docs/technical-reference/scope-and-refusals.md:63` says `LongitudinalData.from_frame` refuses a vector node with a continuous component, and that X31 owns it.
- `docs/technical-reference/scope-and-refusals.md:432` says "A vector node with a continuous component is refused".
- `docs/api` has no `JointPolicy` page. `tests/unit/test_documentation_api.py:EXAMPLE_TARGETS` has no entry for it.
- The natural-extension verdict row (plan M3) is missing from the validation grid.

The progress file records the docs as pending. This must land before the pull request, and `nox -s docs` plus `python -m tests.prose` must pass.

Remediation: rewrite both scope rows to name the supported compositions and the remaining refusals. Add the `JointPolicy` API page and an example (decide whether it is on the task spine). Add the M3 grid row. Refresh the prose ledger.

### MEDIUM-4. The H1 enumeration test cannot detect a silent wrong answer

Evidence: the H1 composition enumeration in `tests/unit/test_point_vector_treatment.py` asserts only "returns or raises `CapabilityError`". A path that reads a vector as a scalar and returns a finite but wrong number passes. The probes found no such path, but the test does not guarantee it.

Remediation: for each composition that returns, assert one property that a scalar read breaks. Examples: the estimate is finite and differs from the scalar fit on column 0; or the influence curve has mean zero and the expected length; or the result matches a direct small exact-law computation. For each refusal, assert the message names the missing piece.

## LOW

| id | finding | evidence | remediation |
| --- | --- | --- | --- |
| LOW-1 | (a1) with `treatment_delta` crashes `CausalData.to_frame()` | `src/cleverly/data/causal_data.py:1696` casts `self.treatment` to int64. A NaN for a missing treatment becomes -9223372036854775808 and indexes out of range. `probe_a1delta.py` raises `IndexError` on `to_frame()` and on a fitted result's `.data.to_frame()`. `component_design` returns NaN rows. | mask the missing rows before the cast and emit NaN components for them. Add a test with `treatment_delta`. |
| LOW-2 | `_check_preimages` checks disjointness but not coverage of b at counterfactual frames | `joint_density.py:650`. For a `ModifiedPolicy` with a gap between pieces, the identity mass in the gap drops out. The scalar `ratio_at` shares this. | either check coverage at evaluation frames, or document that pieces must cover the support. Add a gap witness. |
| LOW-3 | H2 check skipped where earlier preimages leave the observed range | `joint_density.py:719` sets `checked = valid & _inside(...)`. Sound, because `_lookup` returns exact 0 outside the global edges. | add a one-line comment that names the `_lookup` zero contract, so a later edit to `_lookup` does not break it silently. |
| LOW-4 | `_image` refuses on frames with zero density | `joint_density.py:793`. Conservative, not wrong. | keep, or skip zero-density rows. Document either way. |
| LOW-5 | `_check_monotone` runs with natural doses on counterfactual frames | `joint_density.py`, called from `_enumerate`. It can refuse a policy that is monotone on the counterfactual support. Conservative. | evaluate monotonicity at the counterfactual doses, or note the conservatism in the refusal message. |
| LOW-6 | The AST guard does not cover `treatment_levels[` reads at a mixed node | `longitudinal/data.py` returns `()` for `treatment_levels` at a mixed node. No live read was found. | extend the guard pattern, or make `treatment_levels` raise at a mixed node. |
| LOW-7 | `GuardedFrame` is defeated by a map that catches `Exception` | `interventions/policy.py`, `GuardedFrame` and `read_order_refusal`. A map with `except Exception` swallows the refusal. | raise a `BaseException` subclass, or record the illegal read on the proxy and check it after the map returns. |
| LOW-8 | Loose `name:` docstring entries | `TMLE.fit` and `CausalData.from_frame` gain `name:` entries. `CLAUDE.md` makes this a build error without napoleon. | convert to `name : type`. Run `nox -s docs`. |
| LOW-9 | W8 nondegeneracy margin is thin | the classifier route clears the 1e-3 threshold by 0.0013. A seed change or a learner update could flip it. | widen the policy effect in the W8 law, or lower the threshold with a stated reason. |
| LOW-10 | IC context reads unbounded `policies.design`; targeting reads the bounded design | `estimators/targeting.py` uses `design_at(propensity, bounds)`. The IC context uses `policies.design`. Pre-existing, and it matches the categorical pattern. | note only. No change unless the categorical route changes too. |

## Decisions in the progress file

| decision | verdict | reason |
| --- | --- | --- |
| Factor doses in column order | sound | any chain-rule order gives the same joint density. `probe_order.py` confirms it with a non-column policy order. |
| H2 checked only inside the observed range | sound | `_lookup` returns exact 0 outside the global edges. The edges come from all at-risk rows. See LOW-3. |
| M4 budget as a peak, not a sum | sound for the tables | correct for concurrent fold tables. Incomplete, because designs are not counted (HIGH-2). |
| L3 warning on the point route only | sound | consistent with the scalar longitudinal route. |
| Seeding in W8 | sound | the seed fixes the learner, not the truth. See LOW-9 for the margin. |
| RiskRatioTilt desugaring to a two-point randomizer | sound | keep with probability delta, else 0 (delta < 1); keep with probability 1/delta, else 1 (delta > 1). This matches the scalar tilt. `joint_branches` forms the product randomizer correctly. |
| Longitudinal numerator unbounded, denominator bounded | sound | matches `_categorical_node`. |
| Point bounding through `bound_cells` in numerator and denominator | sound | matches `Propensity.truncate`, which clips K > 2 without renormalizing. |
| Classifier route on component indicators | sound | the stacked classifier reads the full (n, d) block through `_treatment_block`. |
| B1 out-of-fold predictions at counterfactual designs | sound | each fold's model predicts that fold's test rows of every design. |
| Mutation controls M10 to M18 | sound | each control changes a component that the witness reads, and each fails under its mutation. |
| `test_retired_vector_row.py` | acceptable | it checks the retired refusal is gone without loading old artifacts. |

## Fail-closed audit

| surface | result |
| --- | --- |
| `study.py` raw `design.treatment_kind` reads | none remain |
| IPSI with `ratio` or `density_bins` | forwarded through `**refused`. No silent acceptance. |
| simulated confounding on (a2) | refuses non-binary categorical components |
| diagnostics and sensitivity on (a2) | no NaN (`probe_nan.py`) |
| `data_fingerprint` | silent scalar read (MEDIUM-1) |
| training-fold cell support | silent zero (HIGH-1) |
| `to_frame` on (a1) with missing treatment | crash, not silent (LOW-1) |
