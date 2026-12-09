# X168-F4 fix plan: at-risk positivity on hazard fits

Rev 2, 2026-12-09 (rev 1 reviewed: no blocker; majors M1-M3 and minors m1-m4 folded in, see
[Review 1 resolution](#review-1-resolution)). Finding: [X168-F4](../../../../external-review/library-audit-2026-12-06/findings/X168-F4.md).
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
     horizon). Build the masks once per call with `data.regimen_masks(assignment)` and memoize
     them inside the reader on `(id(data), assignment.tobytes())` for the duration of one
     `_warn_on_at_risk_positivity` / `support_rows` pass, so fits sharing a plan share masks
     (O(R·T·n) per pass). Do not call `at_risk(t)` per node per fit, which costs O(T²n) for each
     horizon.
   - **Separable runs (review M1, M2).** Every fit a separable run files (`separable.py:1347`),
     the static `a0`/`a1` arms included, has `assignment` = the observed arm repeated, so
     `fit.assignment` must not drive the rows there. Add a `RegimenFit` field
     `at_risk_levels: tuple[int, ...] | None = None`, set by `separable.py` on every fit it builds
     to the target's levels (`(a,)` for a static arm, `(a_D, a_Y)` for a mixed target), and never
     detect a separable fit by regimen type or by `steps=()`. On such a fit the reader builds the
     rows and factors per level a from the level's own static plan: rows
     `data.at_risk(static plan at a, t)`, factors at `level_label(a)`. The separable positivity
     condition (Stensrud et al. 2020, identification under dismissible components) is positivity
     of each of A = a_D and A = a_Y among the units at risk under that static arm, so a mixed
     target's records are exactly the two static arms' records, and the warning names the level.
     Implementation first confirms that the mechanism a separable fit hands to
     `_warn_on_at_risk_positivity` carries `level_label(a)` keys at both levels. If it does not,
     the reader adds them from the run's fitted factors; it never falls back to `fit.assignment`.
     So no separable exclusion remains, and nothing is routed to X165 (whose F1-F9 hold no
     separable positivity item).
   - Policy, MTP and tilt nodes stay skipped by `_skips_positivity`: there the factor is a density
     ratio and shifts already carry their own support warning.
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
   - `SurvivalCTMLE`, which reads the **full-set candidate** for this check only (review M3).
     Positivity is a condition for identifying E_W S(t | a, W) on the declared adjustment set, not
     a property of the weights the fit chose; X163-F4 settled this by warning on g-computation fits
     too (`estimator.py:7500`), and `collaborative-tmle.md:1259` states positivity on W. On p03,
     C-TMLE selects an intercept-only g1 because A = W1 is collinear with W1 in Q, so its estimate
     rests on Q extrapolating S(t | 1, W1 = 0), which is never observed: exactly what the warning
     describes. Build the full-set mechanism with a sibling of `assemble_mechanism`,
     `full_set_mechanism(data, plans, selector)`, from
     `selector.mechanisms.candidate(<outer branch>, None, covariates, covariates)` for every
     level (cached fits, out of fold on an outer split; with main-term logistic learners it
     reproduces the hazard LTMLE mechanism at rtol=0, `collaborative.py:991`). Carry it on the
     fit's draw as `at_risk_mechanism` and pass it to the at-risk reader only. `share_truncated`,
     `max_weight`, `effective_n` and every other diagnostic keep reading the selected mechanism.
     So CTMLE warns exactly when a plain hazard TMLE with logistic learners warns.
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
| p03, `SurvivalCTMLE`, selected mechanism (rev 1 reading, rejected) | 0.0 (intercept-only g, about 0.499) | 0.0 | no |
| p03, `SurvivalCTMLE`, full-set candidate (rev 2) | equals the hazard LTMLE share, 0.5013 / 0.4987 (rtol=0 mechanism) | 0.0 | yes |
| p03 with A as generated (overlap), hazard, in sample and cross-fitted, and DRTMLE | 0.0 at every node (min g 0.30) | 0.0 | no |
| 3 nodes, A2 = W2, path engine, n=3000, in sample and 5 folds | t=2: always 0.500 (1356), never 0.505 (1287); min g 0.007 | 0.0 (638, 603) | yes |
| same law, `hazard_backward` (L2, L3 after baseline) | t=2: 0.500 / 0.505 | 0.0 | yes |
| 3 nodes, retention 0 at node 2 for W3 = 1, both engines | t=2 censoring: 0.513 / 0.500 | 0.0 | yes |
| one draw of the hazard_multinode (base, four, onestep), point_survival_hazard (survival, competing) and hazard_time_varying_multinode studies | 0.0 everywhere | | no |

## Tests

Add these to `tests/unit/test_longitudinal_at_risk_positivity.py`, which already sits in its tier.
Replace `test_a_hazard_fit_is_out_of_scope` with the separable tests below.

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
- **Separable runs (M1).** On `test_separable_effects_law._fit()` and on a p03 variant run
  separably: every fit of the run, the static `a0`/`a1` arms included, reads rows from its
  level's static plan, never `fit.assignment`. Assert the static arm's t=2 share equals a hand
  count over `data.at_risk(static plan, 2)`, that a mixed target's records equal the union of its
  two levels' records, and a mutation that reads `fit.assignment` gives a different,
  hand-computed share at t=2 (it counts units that left the plan).
- **`SurvivalCTMLE` (M3).** On p03 it warns, and its at-risk records equal the hazard LTMLE fit's
  (logistic learners). Its `share_truncated` and `max_weight` still equal the values computed from
  the selected mechanism. A mutation passing the selected mechanism to the at-risk reader makes the
  p03 warning disappear. Quiet on the overlap law.
- **Hazard MSM cells and `ratio_trim=` (m3).** One smoke each: the share is filled, the label is a
  mechanism key, and the value equals a hand count.
- **Exact witness, declared mechanism, held design** (hazard admits declared baseline treatment
  and retention: `test_hazard_time_varying.py:521`, `test_simulated_confounding_survival.py:813`).
  - Declared P(A=1 | W) = 0.004 where W < -1, and nobody there is treated. Declared retention
    0.003 at node 2 where W3 = 1, and everybody there is censored at node 2.
  - Assert three things exactly: the t=1 treatment share = `mean(W < -1)`, the t=2 censoring
    share = a hand count over `data.at_risk(plan, 2)`, and both differ from the follower and
    all-row shares. Here all rows ≠ at risk ≠ followers at node 2.
  - The text says "a known".
  - (m4) W3 also drives the node-1 event hazard, so the all-rows mutation and the at-risk share
    differ at node 2 by a margin; assert the margin is at least 0.02.
- **Several treatment nodes, both engines, in sample and 5 folds.** On the A2 = W2 law, the
  `always` t=2 share = `mean(W2 == 0)` over the rows at risk at node 2. Repeat on the censoring-hole
  law. Add a dynamic-rule regimen, d_2 = 1{W2 = 1}, whose share reads the planned arm. A mutation
  that reads the observed arm gives a different, hand-computed share.
- **Quiet controls.** No warning and share 0 on p03 with A as generated, in sample and
  cross-fitted, and on `make_longitudinal_survival` under hazard. A declared mechanism with
  overlap stays quiet.
- **Other estimators.** `SurvivalDRTMLE` on p03 warns, and stays quiet on the overlap law.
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
  followers), that a separable run reads each level's static arm, and that `SurvivalCTMLE` reads
  the full-adjustment candidate for this check (positivity is about the data on the declared
  adjustment set, not the selected weights).
- `docs/technical-reference/collaborative-tmle.md`: the same `SurvivalCTMLE` sentence beside the
  positivity paragraph (line 1259).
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
hazard_time_varying, option_ratio_trim_hazard, survival_dr_tmle, survival_ctmle,
survival_node_bounds, boundary_node, eliminated_competing_events, canonical_point_survival_curve
and its crossfit variant, continuous_time_longitudinal, the option-stopping laws) and records the
result in the PR. MTP and policy nodes are skipped by construction.

Only four families count warnings (hazard_mtp, hazard_multinode, hazard_time_varying,
hazard_time_varying_multinode); survival_dr_tmle, survival_ctmle and boundary_node_ltmle run under
`simplefilter("ignore")`. **Rule for a hit (m1):** a law in one of the four counting families that
fires is a real violation. Record it with a reason in that study's `EXPECTED_WARNINGS` in this PR,
or, if it changes what the study claims, put it to Eric on a decision card. A later regeneration
must never count it silently. `_longitudinal_summary._stage_reading` (`:277`) now leads a hazard
summary's stage reading with the at-risk sentence when the share is above 5%; run the summary
snapshot tests and update only snapshots on laws that violate positivity.

## Risks

- **Noise.** The share is unweighted and noisy on small at-risk sets at late nodes, as on the
  iterated-mean route.
- **Warnings under `error`.** A hazard test law near separation now raises under
  `simplefilter("error")`. The targeted hazard modules above find such laws.
- **Masks.** `data.at_risk` on a held design: a missing treatment after censoring compares false,
  and those rows are not at risk anyway. Pin the t=1 count = n (measured 1500).
- **Cost.** The memo above makes the check O(R·T·n) per pass; without it, `regimen_masks` per fit
  is O(R·H·T·n), still fine.
- **Identity check scope (m2).** The bitwise factor identity in §2 is measured on followers, where
  the observed arm equals the plan's arm; it is blind to the off-follower values this check counts.
  Off-follower correctness is pinned by the p03 `mean(W1 != arm)` count, the dynamic-rule mutation
  and the separable `fit.assignment` mutation.

## Scope (for the PR body and the report)

Covered: every hazard route listed in §3, separable runs through their static arms, and
`SurvivalCTMLE` through its full-set candidate. Skipped by construction: policy, MTP and tilt
nodes, where the factor is a density ratio and shifts carry their own support warning. No
exclusion is left unrouted.

## Review 1 resolution

- M1 (separable static arms read units off the plan): fixed by `at_risk_levels` on every separable
  fit and rows from each level's static plan; pinned by the `fit.assignment` mutation.
- M2 (exclusion routed to nothing in X165): removed. The separable condition is positivity of each
  level among that static arm's at-risk units, which the reader now checks.
- M3 (CTMLE selected g is a documented false negative): adopted the full-set candidate, by the
  X163-F4 precedent; no owner decision needed.
- m1 probe list extended and the hit rule stated; m2 stated under Risks; m3 smokes added; m4
  margin added. Nits: memo stated; docs list adds collaborative-tmle.md; scope line added.

## Open questions

None. (Rev 1's question 1 is settled by M3; hazard `scored_nodes` stay the follower rows.)
