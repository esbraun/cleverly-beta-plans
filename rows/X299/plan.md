# X299 Scan intercepts once per Wald test
Rev 1, 2026-12-23

## 0. Sources read

- Plans at 29ecba3cff46, [scope](scope.md) and EFA-116. Under
  `external-review/external-follow-up-audit/`, see
  `reviews/R-projection-result.md` (R-124 warm medians and scan controls),
  `briefs/R-projection-warm.md` (dispatch, frozen cells and R-124) and
  `probes/R/res_early.py` (projectionwarm, diagnostic_hooks, projection_scans, route).
  Historical library e42b72ba6b8a gave 13.1018 s for the interaction test against
  4.8669 s for fitting and 0.2574 against 1.1271 s for Linear. Reusing the tuple
  on the same interaction fit gave an identical result in 0.1244 against 13.2432 s.
- Library anchors below use 8eb4dc1501c890fbe451b5a0058a5f97610a2f55.
  CLAUDE.md, docs/roadmap.md (Eligibility, Definition of done),
  docs/architecture-invariants.md (Parallelism and performance), docs/development/
  contributing.md (Choose the checks), testing-strategy.md (The two checks),
  method-benchmarking.md (What makes a study stale), plans guide/science.md and
  guide/studies.md (Sizing) govern verification. No new scientific premise or paper.

## 1. Scope

Remove redundant design scans from TMLEResult.heterogeneity_test(stratum=None)
for marginal and stratum calls, including repeated fits. Preserve all public
results and exceptions. No new refusal text. Leave effect curves, memory admission
(R-123), fitting, learner choices, inference support and serialization alone.

## 2. Theory

For a fixed fitted contrast the getter is deterministic. With I its ordered
intercept tuple, both paths still test precisely the complement J in basis order.
Use the same reported coefficients and covariance V on J for the quadratic form
beta_J' solve(V, beta_J), df = |J|, residual adjustment and reference distribution.
The projection estimand, identification, influence curves and remainder are unchanged.
No estimated index, linear remainder issue, interval or withholding change arises.

## 3. Code

Under src/cleverly/ at the pin above:

- estimators/base.py:2177-2226 currently reads the property K times for a list and
  once to call the helper. After projection resolution and the existing withheld
  check bind `intercepts = contrast.intercept_columns` once. Initialize covariance
  to None. Only for `self._median_draws > 1` collect names in enumerate(names)
  order excluding those positions. Only if that list is nonempty set covariance
  to np.asarray(self.covariance(tested)). Pass the bound tuple and covariance
  alongside the original full names, terms, scale, estimates and cluster.
  Preserve evaluation of repeated covariance even when I is empty and J nonempty.
  Never slice a full repeated matrix. Selection affects which draw supplies the
  matrix and leverage scaling still applies (base.py:1069-1101).
- Keep effect_modification.py:659-667 intact. Named intercepts short circuit,
  other columns require a nonempty design column allclose to one. No general
  constant test, positional shortcut or cache across calls. For one named
  intercept the count of length-n comparisons falls from K² − 1 to K − 1.
- Leave effect_curves.py:166-304 responsible for validation, selected terms,
  ordinary influence covariance, finite/rank checks, solve, stopping margin and
  chi-square or Hotelling tail. Dense covariance and rank/solve still cost
  O(nK² + K³) overall for the ordinary wide case. No exponent claim.

## 4. Tests

Extend tests/unit/test_projection_compositions.py:893-940 (fit_repeated with
one and three draws, matrix_rule and RP4) and test_conditional_contrast.py:334-389,
495-589 (selection, errors and cluster references).

1. Wrap the real property getter on the fitted model's type, count only that
   instance and restore via monkeypatch. Two consecutive public calls must give
   cumulative counts 1 and 2 for each draw setting. Require zero reads on the
   withheld draw case (test_projection_compositions.py:1008-1024). Count actual
   learner fit and prediction entry points on the fixture classes across clones,
   see positive counts during estimation and zero deltas for each test.
   Reverting the change must expose K + 1 reads per valid call.
2. Outside counting windows precompute expected aliases from the declared basis,
   including two distinguishable slopes with nonzero coefficients and correlated
   curves. Spy while forwarding effect_curves.estimate_covariance on one draw
   and result-class covariance on repeats. Assert ordered aliases and actual
   returned matrices against ordinary selected IC covariance and independent
   matrix_rule on those draw keys respectively. Require no result covariance
   call for one draw. Keep RP4's nonzero separation from central IC covariance.
   Check ordered terms, scale, df, reference_df and residual_margin, and compare
   statistic and p-value with hand quadratic form and chi-square survival on
   an ordinary no-margin example. Use tight floating tolerances as in RP4.
   Retain cluster, stratum and few-cluster witnesses.
3. On isolated fitted-model copies vary the design and labels consistently with
   estimate keys. Exercise a named intercept with a perturbed column and an
   unnamed ones column away from position zero, plus a constant two that must
   remain selected. Check multiple intercept indices and empty-column semantics
   directly on the getter if unfit designs are needed. Exercise numeric exclusion
   through repeated covariance too. Pin INVALID_DECLARATION and existing messages
   for missing and only intercepts, including no covariance([]) on repeats.
   Duplicate tested ICs or inject a rank-one two-slope covariance and a nonfinite
   matrix to pin the respective DataError diagnostics. No clock assertion in CI.

## 5. Evidence and budget

Zero registered study CPU-hours. This leaves study inputs and computed quantities
unchanged, so no rerun, recorded-before entry, R comparator, calibration cells,
power or pass-probability calculation. The required benchmark is fixed-input
performance evidence. X299 owns any discrepancy through resolution.

Prepare a reviewed, pinned X299 replay in plans before dispatch. Use the R-124
portion of the brief above, retaining the archived harness and route blob checks
(data 1ca15c3b195c, X159 route 42bd97e279ee). Replace historical library checks
with verified clean pre-fix parent and candidate SHAs, same locked environment.
Update scan expectations per arm and omit the unrelated projection_budgets calls.
Keep historical receipts immutable. Obtain independent preflight and coordinator
release for a separate run-only GCP thread. Budget one private 8-vCPU 32-GiB
Linux worker for one hour (8 vCPU-hours). Two arms each capped at 480 + 240 s
leave 36 minutes for setup and custody. Use Python 3.13, one job, all six native
thread limits one, 12 GiB address cap, original memory stops and sampling.
Record worker, versions, SHA and harness hashes. Follow the brief's private upload
and verification procedure, push checkpoints and partial results to the designated
branch, poll in foreground every few minutes until finished, resume untouched
cases only from verified checkpoints after restart and clean up the worker.

Run both revisions on the same worker sequentially, fresh process per revision
and cell. Use inter30n10warm (30 main plus pairs, K=466) and linear70n10warm
(70 main, K=71), same archived point binary law n=10000 p=100, seed 0,
n_truth=1000, clipped modifiers, difference contrast, L0, ten folds, by-arm
outcome, no explicit budget. Build and plan once per cell. Fit and run full
report four times, releasing results between pairs. Require 30 fits and 30
probability calls per fit, none in planning, reports or controls. Compare finite
Wald outputs across arms including df 465 and 70. Save cold index 0 separately
and individual warm indices 1-3 and medians for full fit including learners,
learner union and remainder, isolated test, curve, interval and full report.
Report paired test/fit ratios and ratio of medians for each basis and revision.

After native clocks on each last fit separately time forwarding every getter
and reusing its first tuple within one call, restoring in finally. Require exact
complete Wald equality to native and intercept (0,). Baseline reads 467 or 72
in both controls and scans that many versus one. Candidate reads and scans once
in each. This isolates scan cost while retaining covariance and solves. Expect
interaction test to cross from above full fit to below it and Linear to remain
below. Investigate reversals, missing controls, parity failures or incomplete
receipts before acceptance. Withhold unsupported performance claims and retain
all observations. No timing-based retries or universal speed guarantee.

## 6. Plots and assessment

No new class, fitted method, engine, family, estimand, option, support key,
KINDS entry, matrix change or exemption. Every plot, refutation, validation
and sensitivity operation sees the same fit state, results and guards.

## 7. Documentation

No X299 entry in docs/roadmap.md at this pin. Track completion in plans.
No reader-facing contract or page changes expected. Record matched evidence
in plans and summarize it in the implementation PR. Review docs_impact output
and explain unchanged pages individually where required.

## 8. Order

Independent of the budget row. Review and remediate plan, verify anchors on
implementation base, demonstrate failing scan counts, patch, run targeted
pytest on both named modules, Ruff checks and format, mypy, docs impact and
nox docs. Review implementation and replay design, resolve findings, collect
and review both GCP arms, then open the merge-ready PR. Leave full suite to CI.
If another change affects the measured path, match arms on that same base.

## 9. Open questions

None. Use call-local reuse on both branches and keep the original detector.
