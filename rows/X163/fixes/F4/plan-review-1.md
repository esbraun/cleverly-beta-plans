# Review of X163-F4 fix plan (positivity over the units at risk)

Plan: `rows/X163/fixes/F4/plan.md`. Code: cleverly-tmle `7fec4e78`. Repro `r06_separation.py`
reproduced exactly (ATE 0.167 / 0.179, `supported`, no warnings). `r07_point_separation.py`
reproduced the point warning (69.6%) with the point label still `supported`.

**Verdict: revise, then approve.** The core idea is right: a node-level factor of the plan's
arm over the rows at risk, compared with the lower `g_bounds`, with a `PositivityWarning`. The
formula checks out on the static iterated-mean route. Three gaps are major. The plan says the
check covers the hazard and survival routes, and there it is blind. `assess()` keeps saying
"nothing needs attention". The tests do not exercise the at-risk mask at a node where it
matters. No blockers.

## What I verified

- `Mechanism.cumulative_with_unbounded` (`sequential.py:470-546`) multiplies
  `treatment[t][label] * censoring[t][label]` per node, both evaluated at the plan's arm per
  unit (rule nodes select each row's assigned column; `fit_mechanism`). It skips tilt nodes.
  `censoring[t]` is `P(C_t = 1 | H_t, Abar_t)`, so censoring at node t comes after A_t. That
  makes `f_t = cu[:, t-1] / cu[:, t-2]` the node factor `g_t(d_t|H_t) c_t`. On r06 in sample
  it matches `mechanism.treatment[t-1]["always"] * mechanism.censoring[t-1]["always"]` on the
  at-risk rows to 2e-16 at t = 1 and t = 2. The same function already exists as
  `longitudinal/sdr.py:153 node_factors(data, plan, mechanism)`.
- `step.at_risk` is the previous node's `trained_on`: observed, and consistent with the plan
  through t-1. On r06 `always`: t = 1 has 2000 at risk and 929 trained, with an at-risk share
  below 0.01 of 0.335 in sample and 0.2965 cross-fitted. The trained share is 0. At t = 2 both
  shares are 0. Canonical `make_longitudinal(n=2000, seed=3)`: 0 at every node of `always`,
  `never` and `early`, in sample and cross-fitted, so the canonical law raises no false alarm.
- Cross-fitted: `cumulative_unbounded` is the out-of-fold prefix that the fit divides by
  (`RegimenFit.cumulative` docstring), so the retained pair is the right one. Repeated draws:
  `_warn_on_truncation` already receives `[repeat.fits for repeat in repeats]`
  (`estimator.py:7377`), and each draw also holds `draw.mechanism`.
- Point family (`estimators/tmle.py:7184 _warn_on_positivity`):
  - Treatment: the unweighted share of units, counted per unit, with any arm outside
    `g_bounds` (lower *or* upper, via `Propensity.truncate`). The threshold is 5%, and the
    text says "an estimated" or "a known".
  - Missingness and intermediate factors: a *separate* warning against `nuisance_bound`.
  - The point label stays `supported`, so not moving the LTMLE label is consistent.

## Findings

### Major

**M1. The hazard and separable routes stay blind, and the plan says they are covered.**
Plan item 4 says "Hazard and survival routes use the same `RegimenFit`; the check applies
where `scored_nodes` and `at_risk` exist." On a hazard fit (`survival_model="hazard"`,
`hazard.py:4446`, `hazard_backward.py:1663`), `RegimenFit.scored_nodes` (`sequential.py:1015`)
returns `at_risk = trained_on = hazard_clever != 0`. Those are the followers, so the new share
is the old blind share. Also, `cumulative` / `cumulative_unbounded` there hold
`g(A) G_k(A)` *at the observed level* (`sequential.py:966`), not at the plan's arm, so the
ratio is not the plan's factor at all. Separable fits (`separable.py:1354`,
`cumulative_unbounded=observed_cumulative[0]`, `steps=()`) have the same problem. The fix has
two options:
- compute those routes from `draw.mechanism` with the data's own at-risk masks (no event, no
  censoring, plan-consistent before t); or
- exclude them explicitly, with a test that pins the exclusion and a follow-up row.

It must not claim coverage. Collaborative, MSM, SDR, drift, IPSI and baselines also build
their own `RegimenFit` (grep `cumulative_unbounded=`). The plan should say route by route
which ones the formula is valid for.

**M2. `assess()` and the support grading ignore the new share, so the default health check
still reads clean.** On r06, `r.assess()` prints "nothing needs attention", and the overlap
row reports only the follower ESS. The longitudinal branch of `_support_warning`
(`assessment.py:~6303`) grades only `draw_max_share_truncated > 0.05`. `_support_facts`
(`assessment.py:5135`) reads only `share_truncated`. The point family's `assess` is driven by
`PositivityReport.severity`, which does see the 69.6% outside the bounds. So "match the point
family" needs these changes:
- `LongitudinalDiagnostics` carries a per-draw maximum of the new share (alongside
  `draw_max_share_truncated`);
- `_support_warning` raises a reason on it;
- `_support_facts` reports it.

Otherwise the warning and the assessment contradict each other, which is the
"aggregate row re-derived its own thresholds" failure the code's comments warn about.

**M3. The tests do not exercise the at-risk mask.**
- At t = 1, `at_risk` is every row. So the t = 1 separation test passes with `at_risk`, and
  it also passes with a mutation that reads all rows (`np.ones`). The "hand-computed share
  from the retained arrays" is the implementation's own formula recomputed, so it is
  tautological.
- The proposed "deliberate-mutation control" (assert the trained-on share is 0 and the
  at-risk share is above 0.3) is a fact about the law. It is not a mutation of the code. It
  stays green if the implementation reads the wrong mask.

Needed instead:
- **A witness at node 2, where `all rows ≠ at_risk ≠ trained_on`.** For example, A2
  deterministic in L2 for the units with A1 = 1, under `always`. Assert the share there
  exactly, and assert that a mask mutation to `trained_on` *and* to all rows changes the
  warning or the column. A mutation that is a real swap (monkeypatch the mask accessor, or
  parametrize the private helper by mask) is better than a property assertion.
- **An exact witness that does not depend on a learner.** Declare `treatment_probabilities`
  as known and deterministic at node 1 or 2. The share is then an exact count from the data,
  for example `mean(W1 <= 0)` among the at-risk rows.
- **A witness that the censoring factor is included.** Use retention near 0 for a subgroup
  with good treatment overlap. A mutation that drops `c_t` must fail it.
- **A witness on a dynamic rule** (`treat then continue if l2 positive`). A mutation that
  reads the observed arm instead of the plan's arm must fail it.

### Minor

**m1. The zero-denominator claim is false, and dividing the full column trips the suite.**
"A zero denominator cannot occur on at-risk rows" does not hold:
- A saturated learner gives `g = 1 - 1.0 = 0` exactly. In r06 the `never` prefix has exact
  zeros: my probe's full-column divide raised `RuntimeWarning: invalid value encountered in
  divide`, and `pyproject.toml` sets `error::RuntimeWarning`.
- In cross-fitting, a follower's out-of-fold factor can be exactly 0 (trees, saturated
  logistic), and then `f_{t+1}` is undefined. Counting that row as "share 1" reports a
  factor nobody estimated.

Read the factor directly: `node_factors(data, plan, draw.mechanism)` (`sdr.py:153`), or
`mechanism.treatment[t-1][label] * mechanism.censoring[t-1][label]`. That needs only `data`,
`plans` and each draw's `mechanism`, which are in scope at `estimator.py:7377`. If the plan
keeps the division, mask it with `np.divide(..., where=den > 0)` and say so.

**m2. The censoring and competing factors are merged into one message.**
- The point family warns separately on treatment (`g_bounds`) and on missingness
  (`nuisance_bound`), because the remedies differ.
- On fits that eliminate a competing cause, `mechanism.censoring` already includes the
  competing factor (`Mechanism.competing`). "Staying observed" is then the wrong description.

Report which component is below the bound (treatment, censoring or competing), at least in the
column (for example `share_at_risk_below_bound` plus a component split, or the warning naming
it). Use "a known" or "an estimated", as the point text does.

**m3. The known-mechanism test bullet has the wrong expectation.** "A known-mechanism fit …
raise[s] nothing new" holds only when the declared mechanism has overlap. The point family
warns on a *known* deterministic mechanism ("a known treatment probability"). Write two cases:
- a known mechanism with overlap raises nothing;
- a known deterministic mechanism warns, and the text says "known".

**m4. Skipping whole plans that have a policy node.** A plan with a policy, MTP or tilt at one
node and labels at the others loses the check at its label nodes. Skip per node, using
`plan.is_tilt_node` and the policy-node predicate, not per plan.

**m5. The threshold semantics need stating.** Using the cumulative lower bound at node level
is defensible, and I agree with node level over the prefix. `f_t < lower` implies the prefix
would be clipped had the unit followed. That links the column cleanly to `share_truncated`,
and depth alone cannot fire it. Two things should be documented:
- With small cumulative bounds (users pass `1e-12`; see `tests/e2e/test_ltmle.py:480-505`),
  the node check effectively disappears.
- The share is unweighted (like the point family) on weighted or clustered fits, and noisy
  on small at-risk sets.

**m6. "Warnings are not study outputs" is inaccurate.** `tests/studies/deep_ltmle_crossfit.py`
records warning counts per arm (`WARNING_COLUMNS`). It classifies a `PositivityWarning` as
"bound" only if the message contains "truncation", so the new text lands in
`positivity_warnings`. No verdict is gated on these counts, so nothing needs regenerating.
The plan should:
- correct the claim;
- choose the wording knowing about that classifier;
- record that the next regeneration of that study may change its counts.

Several longitudinal unit and e2e modules run under `simplefilter("error")`:
`test_continuous_longitudinal`, `test_cross_fitted_longitudinal_msm`, `test_split_plan`,
`test_step_bound`, `test_serialization`, `e2e/test_ltmle_msm`, the summary-contract tests,
and others. Run the whole fast suite, not only the truncation and support tests. Also run the
longitudinal tutorial notebooks' slow tests: a tutorial law with separation would gain a
visible warning.

**m7. Summary and docs.**
- The new message does not contain any `RESTATED_WARNINGS["weights_capped"]` phrase
  (`_summary/vocabulary.py:512`), so it prints in the Warnings block. That is good; pin it in
  a summary test.
- The `LongitudinalDiagnostics` docstring (`validation/longitudinal.py:250-300`) explains each
  column. Add the new one there, with its population (at risk, not followers), as well as in
  the TR and the user guide.
- `_max_truncated` is named in the Defect, but the Change leaves the summary's "What each plan
  assigns" table and the `weights_capped` note untouched. Say so explicitly, or add a fact.

**m8. G-computation is out of scope by omission.** `_warn_on_truncation` is skipped for
`gcomp` and `parametric_gformula` (`estimator.py:7375`). Their estimate is the same outcome
model extrapolation under a structural violation. Not required here, but the plan should
state the scope (or open a row) rather than leave it implicit.

## On questions 2 and 5

- Node level versus prefix: node level is right, for the reason above.
- 5%: matches `_TRUNCATION_WARN_FRACTION` and the point family; fine.
- Designs I checked for false alarms:
  - deterministic rules where the plan's arm equals the protocol: factor 1, no alarm;
  - held baseline treatment: later factors are 1 on at-risk rows;
  - absorbing treatment under `early`: P(stop) = 0, which is a true violation and should warn;
  - the canonical law: 0 at every node.
- Refusal versus warning: a warning is correct. Positivity is a property of the data, and the
  point family warns while keeping `supported`. The label should not move.
