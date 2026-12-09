# X168-F4 fix plan: at-risk positivity on hazard fits

Rev 1, 2026-12-09. Finding: [X168-F4](../../../../external-review/library-audit-2026-12-06/findings/X168-F4.md).
Base: cleverly-tmle `main` @ `7f92b9e292`. Builds on X163-F4 (cleverly-tmle #1009; plan and review
archived in this repo at `3b8df954^:rows/X163/fixes/F4/`). Probes: scratch scripts in
`/tmp/x168f4-scratch/` (`proto.py`, `proto2.py`, `proto3.py`, `ident.py`, `studies_probe.py`).
Nothing in the library has changed yet.

## Defect

X163-F4 added `at_risk_positivity` (`longitudinal/sequential.py:921`). It returns `None` on any fit
with `hazard_clever` set, so the `PositivityWarning`, the `share_at_risk_below_bound` column, the
per-draw maximum and the `assess()` flag all skip hazard fits. A hazard fit's only node rows are
`RegimenFit.scored_nodes` (`sequential.py:1147`), which sets `at_risk = trained_on =
hazard_clever != 0`: the units at risk with `q_r(A) > 0`, which are the followers. Those rows are
also uncensored *through* node k (`HazardInputs.at_risk`), so they leave out the units censored at
k, which are the very units a censoring hole removes. `_warn_on_truncation` and `share_truncated`
read these same rows. As X163-F4 already decided, they keep reading only the followers.

Measured on `main` (`p03_sep.py`: `make_point_survival(n=1500, seed=1, n_times=4)`, `A = W1`,
logistic learners):

| fit | ATE @ t=4 | label | PositivityWarning | at-risk share below threshold (t=1) |
| --- | --- | --- | --- | --- |
| iterated mean (X163-F4 path) | 0.0926 | supported | yes: arm1 50.1%, arm0 49.9% | 0.501 / 0.499 |
| hazard one step, in sample | 0.0793 [0.052, 0.106] | experimental | none | column `NaN` at every node |
| hazard one step, cross-fitted | 0.0780 | experimental | none | `NaN` |
| `SurvivalDRTMLE` (`DRTMLEMethod`) | -0.0255 | | none | `NaN` |

The fitted P(A = arm | W) for the units that cannot follow is 0.01186 (arm1) and 0.01173 (arm0) in
sample, and 0.0122 and 0.0125 cross-fitted. All four sit above the fixed `g_bounds` lower limit of
0.01 and below `at_risk_threshold(0.01, 1500)` = max(0.01, 5/(sqrt(n) log n)) = **0.01765**. So the
X163-F4 rule fires on this repro once it reads the right rows. No new rule is needed.

## Change

1. **Rows for a hazard fit (`sequential.py`).** Give `at_risk_positivity(fit, mechanism, lower,
   data)` a `data: LongitudinalData` argument. All three callers already have one: the call in
   `LTMLE.fit` (`estimator.py:7501`, `prepared`), `support_rows` (`validation/longitudinal.py:945`,
   `result.data`) and `_max_share_at_risk` (`:1050`, called at `:1020` beside `result.data`).
   - Replace `if fit.hazard_clever is not None or not fit.steps: return None` with a branch for
     hazard fits. At each node t = 1..`fit.horizon`, the rows are `data.at_risk(fit.assignment, t)`
     (`data.py:3304`): uncensored, plan-consistent and event-free through t-1. That is the
     definition the iterated-mean `step.at_risk` uses, so both routes read one population.
   - Read the factors as the iterated branch does: `mechanism.treatment[t-1][label]` and
     `mechanism.censoring[t-1][label]` on those rows. The censoring factor already includes an
     eliminated competing factor.
   - Factor the shared counting (the skip rules, the `nan` guard, the two shares, the `known`
     flags) into one private helper, `_node_records(fit, mechanism, lower, rows_at)`, that both
     branches call. Name the hazard row reader `_hazard_rows(fit, data, t)` so the mutation test
     can swap it.
   - The rows depend only on the plan, but a hazard fit files one `RegimenFit` per (label, cause,
     horizon). So build the masks once per regimen with `data.regimen_masks(assignment)`. Do not
     call `at_risk(t)` per node per fit, which costs O(T²n) for each horizon.
   - Keep `None` for a separable fit (`separable.py:1347`). Its `assignment` is the observed arm
     and its spec label is not a mechanism key, so it stays X165's residual. Detect it by the
     regimen type, not by `steps=()`. Policy, MTP and tilt nodes stay skipped by
     `_skips_positivity`.
   - Do not change `scored_nodes`. Its rows feed `share_assigned_*`, `max_weight`,
     `effective_n`, the summary's "followed" count, and riesz, msm and baselines code.
2. **Why these factors are the right ones.** On every hazard fit the factor product at the
   plan's label reproduces the mechanism the fit divides by: on follower rows,
   `fit.cumulative_unbounded[:, t-1] == prod_{s<=t} treatment[s-1][label] * censoring[s-1][label]`
   bitwise. Measured max |difference| = 0.0 on p03 in sample and cross-fitted, and on a
   three-node path-engine law and a time-varying (`hazard_backward`) law, both cross-fitted. On a
   cross-fitted fit `draw.mechanism` is therefore the out-of-fold mechanism.
   - **Several treatment nodes.** The path engine (`hazard._path_inputs`) and the backward engine
     (`hazard_backward._regimen_fits`) both evaluate the mechanism at the plan's label along each
     unit's history. On rows consistent through t-1 that history is the plan's own prefix, so
     the factor read is g_t(d_t | H_t) of the plan's sequence. The per-path slot factors of other
     sequences enter only through policy nodes, and those are skipped.
3. **Routes the one change covers.** Each route builds its `RegimenFit` with `regimen=plan.regimen`
   and a `Mechanism` evaluated at the plan's label, and each draw passes through
   `_warn_on_at_risk_positivity` (`estimator.py:10281`). The covered routes are:
   - hazard `LTMLE`, `targeting="iterative"` and `"one_step"`, held (`hazard.py:4473`);
   - the path engine for a treatment at several nodes;
   - `hazard_backward` with covariates after baseline (`:1656`);
   - competing causes, and `eliminate=` (the text already says "free of the eliminated events");
   - hazard MSM cells (`_cell_fits`);
   - `ratio_trim=` (raw factors, since a trim does not change a factor);
   - `SurvivalDRTMLE` (`drift.run_drift`; its `_hazard_block` override returns into the shared
     fit loop);
   - `SurvivalCTMLE` (`collaborative.assemble_mechanism`, which holds the selected candidates' factors).
4. **What it warns and reports.** The existing `PositivityWarning`, with its text unchanged
   ("Of the units still following a plan at a node, many have almost no chance of doing what the
   plan asks there: plan 'arm1' at t=1: 50.1% have an estimated probability of the plan's
   treatment below 0.0177; ..."), now fires on hazard fits. `support().to_frame()` fills
   `share_at_risk_below_bound` on hazard rows. `draw_max_share_at_risk_below_bound` fills too, so
   `assess()` marks the overlap row through the code X163-F4 already added (`assessment.py:6387`).
   No label moves. The p03 hazard fit stays `experimental` because no study covers its options.
   Whether a structural violation should change a label belongs to X182-F5, as in X163-F4.
5. **Docstrings.** `at_risk_positivity`: drop "Returns None on ... a hazard fit" and state where
   hazard rows come from. `AtRiskPositivity`: "one per checked node of an iterated-mean fit"
   becomes "of a fit". `LongitudinalDiagnostics` (`validation/longitudinal.py:260`) and the
   `support_rows` note (`:898`): say that the share reads the panel's at-risk rows on a hazard fit.

## Measured with the prototype (the planned reader, post hoc on fitted results)

| law and fit | at-risk share (rows) | follower-only share (rows) | warns once fixed |
| --- | --- | --- | --- |
| p03, hazard, in sample | t=1: arm1 0.5013, arm0 0.4987 (1500) | 0.0 (748, 752) | yes |
| p03, hazard, cross-fitted | same 0.5013 / 0.4987 | 0.0 | yes |
| p03, two causes, hazard | 0.5013 / 0.4987 | 0.0 | yes |
| p03, `SurvivalDRTMLE` | 0.5013 / 0.4987 (min g 0.0124) | 0.0 | yes |
| p03, `SurvivalCTMLE` | 0.0 (selected g is intercept-only, about 0.499) | 0.0 | no |
| p03 with A as generated (overlap), hazard, in sample and cross-fitted, and DRTMLE | 0.0 at every node (min g 0.30) | 0.0 | no |
| 3 nodes, A2 = W2, path engine, n=3000, in sample and 5 folds | t=2: always 0.500 (1356), never 0.505 (1287); min g 0.007 | 0.0 (638, 603) | yes |
| same law, `hazard_backward` (L2, L3 after baseline) | t=2: 0.500 / 0.505 | 0.0 | yes |
| 3 nodes, retention 0 at node 2 for W3 = 1, both engines | t=2 censoring: 0.513 / 0.500 | 0.0 | yes |
| one draw of the hazard_multinode (base, four, onestep), point_survival_hazard (survival, competing) and hazard_time_varying_multinode studies | 0.0 everywhere | | no |

## Tests

Add these to `tests/unit/test_longitudinal_at_risk_positivity.py`, which already sits in its tier.
Replace `test_a_hazard_fit_is_out_of_scope` with the separable scope pin.

- **Regression on p03** (in sample and `cross_fit=True`). One `PositivityWarning` names arm1 and
  arm0 at t=1. The record's treatment share equals `mean(W1 != arm)` over the 1500 rows, a count
  from the data and not from the implementation's formula. It also equals the iterated-mean
  fit's share on the same data with the same learners, which gives a cross-route witness.
  `support()` holds no `NaN` on hazard rows, and `assess()` marks overlap.
- **Deliberate-mutation witness.** Monkeypatch `_hazard_rows` to return the followers
  (`fit.scored_nodes[t-1].trained_on`). The p03 share then drops to 0.0 and the warning
  disappears, so assert that the mutated run differs from the real one. A second mutation that
  returns all rows must fail the exact witness below at node 2. A third that drops the censoring
  factor must miss the censoring line.
- **Exact witness, declared mechanism, held design** (hazard admits declared baseline treatment
  and retention: `test_hazard_time_varying.py:521`, `test_simulated_confounding_survival.py:813`).
  - Declared P(A=1 | W) = 0.004 where W < -1, and nobody there is treated. Declared retention
    0.003 at node 2 where W3 = 1, and everybody there is censored at node 2.
  - Assert three things exactly: the t=1 treatment share = `mean(W < -1)`, the t=2 censoring
    share = a hand count over `data.at_risk(plan, 2)`, and both differ from the follower and
    all-row shares. Here all rows ≠ at risk ≠ followers at node 2.
  - The text says "a known".
- **Several treatment nodes, both engines, in sample and 5 folds.** On the A2 = W2 law, the
  `always` t=2 share = `mean(W2 == 0)` over the rows at risk at node 2. Repeat on the censoring-hole
  law. Add a dynamic-rule regimen, d_2 = 1{W2 = 1}, whose share reads the planned arm. A mutation
  that reads the observed arm gives a different, hand-computed share.
- **Quiet controls.** No warning and share 0 on p03 with A as generated, in sample and
  cross-fitted, and on `make_longitudinal_survival` under hazard. A declared mechanism with
  overlap stays quiet.
- **Other estimators.** `SurvivalDRTMLE` on p03 warns, and stays quiet on the overlap law.
  `SurvivalCTMLE` fills the column from its selected mechanism (see the open question).
- **Estimates unchanged.** The change adds a reader and touches no fit code. In implementation,
  diff `psi`, the standard error and the influence curve of p03 (hazard, `SurvivalDRTMLE`) and of
  both multinode laws between `main` and the branch with a scratch run. Expect a max |Δ| of 0, and
  report it in the PR.
- **Targeted runs.** The module above; `test_longitudinal_support_frame.py`;
  `test_assessment_contract.py`; `test_hazard_*.py` (several run under `simplefilter("error")`);
  `test_survival_dr_tmle*`; the collaborative survival tests; summary snapshot tests; and
  `pytest -m slow tests/unit/test_documentation_runtime.py -k survival` for the survival
  tutorials. CI runs the full fast suite.

## Docs

- `docs/technical-reference/longitudinal-tmle.md` (lines 128-150): drop "on a hazard fit" from the
  `nan` list. Say that a hazard fit reads the panel's at-risk rows (its scored rows are the
  followers) and that `SurvivalCTMLE` reads its selected mechanism.
- `docs/user-guide/survival.md` (overlap section, line 98): one sentence saying the fit also
  warns and fills `share_at_risk_below_bound` when many units at risk fall below the threshold.
- `docs/user-guide/assessment.md:660`: no change is expected. Its wording already covers the
  case. Confirm with `python -m tests.docs_impact`.
- The `SurvivalDRTMLE` reference page, if `docs_impact` lists it.

## Studies

No estimate, interval or label changes, so no study regenerates. The hazard studies record
`unexpected_warnings` per fit (`canonical_hazard_mtp`, `canonical_hazard_multinode`,
`canonical_hazard_time_varying(_multinode)` pilots). `test_hazard_time_varying_multinode_study_design.py:827, 1147`
assert that this count is zero on the committed pilot rows. Committed artifacts do not change, so
those tests stay green, and a later regeneration would count the new warning only where a law
violates positivity. One draw of each of the hazard_multinode, point_survival_hazard and
hazard_time_varying_multinode laws reads share 0. Before the PR, the implementation runs the same
probe on one draw of every remaining hazard study fit label (hazard_mtp, hazard_msm,
hazard_time_varying, option_ratio_trim_hazard, survival_dr_tmle, survival_node_bounds,
boundary_node) and records the result in the PR. MTP and policy nodes are skipped by construction.

## Risks

- **Noise.** The share is unweighted and noisy on small at-risk sets at late nodes, as on the
  iterated-mean route.
- **Warnings under `error`.** A hazard test law near separation now raises under
  `simplefilter("error")`. The targeted hazard modules above find such laws.
- **Masks.** `data.at_risk` on a held design: a missing treatment after censoring compares false,
  and those rows are not at risk anyway. Pin the t=1 count = n (measured 1500).
- **Cost.** Without per-regimen mask reuse the check is O(R·H·T²·n) on 20-node curves.
  Per-regimen reuse makes it O(R·T·n).
- **`SurvivalCTMLE`.** It reads what the search selected, so on p03 it stays silent while the
  sibling hazard fit warns.

## Open questions

1. **`SurvivalCTMLE`.** Should the check read the selected mechanism (silent on p03, consistent
   with C-TMLE's design, which drops a covariate it judges unneeded), or the most adjusted
   candidate (warns on p03, but reports a factor the fit does not use)? The plan proposes the
   selected mechanism, documented. The other option is a follow-up row.
2. Leave hazard `scored_nodes` (follower rows) unchanged. Proposed: yes.
