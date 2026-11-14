# P1 PR 1 implementation review

Verdict: **merge after fixes** (the code paths are right; two tests pass for the wrong reason and
three doc sentences are false or drop a condition; none needs a redesign).

Counts: blocker 3, major 2, minor 5, nit 1.

Reviewed: `git diff 80895cf...347267b` on `claude/project-thread-p7j75p` against plan rev 2.1 and
`rows/P1/progress.md`. Studies, pilots, T49/T50 variants, T51, EP3 and the evidence pages are out of
scope (known state).

## Runs

- `tests/unit/test_sweep_coverage.py` + `tests/unit/test_plotting_result_matrix.py`: 266 passed.
- `test_projection_compositions.py`, `test_projection_composition_operations.py`,
  `test_conditional_contrast.py`, `test_learned_rule_ep.py`, both design tests: 329 passed.
- `test_study_provenance.py`, `test_refusal_codes.py`, `test_support_rows.py`: 752 passed.
- Mutation, in a scratch worktree (removed): deleting the `check_stratified_projection_rank` call
  from `_fit_nuisances` leaves BT6 **passing**; ST6 fails (as it should).
- Probe: RP7's mutated draw with a real withheld status (`stack_failure_plugin`) instead of the
  invalid string `"no_inference"`: `covariance(keys)`, `covariance([key])`, `heterogeneity_test()`
  and `effect_curve().predict(interval=True)` all return numbers.

## Verified, no finding

- Missing treatment: composite route reaches the projection (`missing_treatment_design_refusal`
  admits `effect_modification`; `_SUPPORTED_COMPOSITIONS` text matches plan 1.3); the IC reads
  `submodel.observed` of the composite view and the plug-in/Gram over all rows. MT1 to MT6 are exact
  and the MT2/MT3/MT4/MT6 mutations have computed limits. MT7 cross-fit text, X53 code and
  alternative match plan 1.3.
- Difference-scale strata: generic `_stratified_submodel` blocks `I(S=s)H/P_n(S=s)`; `H` is free of
  `beta`, so the marginal score is the weighted block sum; ST2 exact at a wrong `Qbar`; one group
  (`list(fit.fluctuations) == ["effect_modification"]`).
- Log-ratio strata: `_groups` inserts `effect_modification_ratio_strata` after the unstratified group
  only with strata; the stratified covariate reads block `s` at `beta_s` (stratum-major), the
  per-stratum projection runs on the stratum's rows; the unstratified group emits marginal names
  only and skips `_stratum_estimates`; `_claim_names` raises on a duplicate. Stratum IC: unscaled
  block `s` + `effect_modification_coefficients` on the stratum subset + `n/n_s` embedding. ST1
  (interacted basis, common-`beta` mutation), ST2b (bit-equal to unstratified, cross-group
  covariance nonzero), ST2c, duplicate-group mutation all present. `solve_with_projection` asserts
  `index is None`, which fold targeting's strata refusal guarantees.
- Repeats: `RepeatFit.projection` per draw; `covariance()` uses `median_covariance` only when every
  name is a projection name (RP9 keeps the shipped refusal); heterogeneity test passes the matrix
  rule over the tested names; curve uses the per-point median rule; band = median of per-draw
  critical values times the median-rule SE, the same construction as `median_bands`; RP2/RP4/RP5/RP6
  each have a witness. RP8 round trip.
- Bootstrap: refusal lifted; F2 reason only when the key's splitting is not `in_sample`; BT1/BT2,
  BT4, BT5, BT7 sound. Cited range: the cross-fitted cells of the full-refit study read 1.1663-1.3066
  (`boot_ey_crossfit`) and 1.2019-1.3336 (`boot_ate_crossfit`) (but see minor 3).
- EP: `effect_modification_ep_refusal` is raised in `EPEstimator.check` and in
  `available_methods`, texts and codes as plan 1.3; EP1 nonzero witness (projection != effect) and
  five mutations; EP2 spy with the all-rows mutation; EP4.
- Plots and operations (check 7): every new kind in the sweep and the plot matrix; exemptions
  deleted: `family:P13`, `family:P14`, `estimand:cate_projection`, `estimand:log_crr_projection`,
  `splitting:repeated`; none added; no plot-matrix exemption touched. Every refute/sensitivity row
  refuses with the shipped P1 working-model text and alternative; support, nuisance_models,
  score_equations, truncation_curve available; each plot draws or raises with its message.
- Project rules: no compatibility code; numpydoc forms correct (`ProjectionDraw` fields under
  Parameters; `se_without_displacement` property documented); no 3.11-3.13 hazard; exact-equality
  pins are same-path comparisons.
- Decisions (progress.md):
  1. `ParameterEstimate` mappings instead of `DrawProjection`: accept. Same memory order (`n p` per
     draw), reuses `median_covariance`/`with_precedent_status` unchanged.
  2. Rank check in `_fit_nuisances` and `identify` rather than `check_stratified_targets`: accept;
     it runs before any learner on both routes (ST6) and per replicate. The test that should prove
     the per-replicate half does not (blocker 1).
  3. `assess_score` refusing `strata=` under X98: accept; strata were unreachable before, so an
     explicit refusal is required. It has no test (minor 1).
  4. RP3 non-strict `<=` plus "strict for at least one": accept; `median(s^2+d^2) >= median(s^2)`
     elementwise, and equality is possible.
  5. Strata learner RMS check (ratio 1.002 <= 1.01): accept for the design; the factor `g` is
     correctly specified in those arms, so outcome misspecification does not bias the target.
  6. EP1 nine-level population: accept; the three-level population saturates every member and
     the witness `max|projection - effect| > 1e-2` proves the new one does not.
  7. EP kinds in M1/M8 `fails_on`: accept; both mutations hit the learned-rule code path that these
     kinds take (the operations test pins row-for-row equality with `learned_rule`).

## Pattern search

Pattern search (check 6) for B2 (a test that matches a broad `Exception` with a regex a wrong error can
   satisfy): `test_projection_composition_operations.py::test_each_plot_draws_or_names_what_it_needs`
   uses `pytest.raises(Exception, match=...)` but then checks the type name, so it is safe. No other
   instance in the diff. Pattern search for B1 (a dropped-replicate count used as proof of a
   specific refusal): none other in the diff.

## Findings

### B1 (blocker) BT6 passes with the per-replicate rank check deleted
`tests/unit/test_projection_compositions.py:1085`. With the `check_stratified_projection_rank` call
removed from `tmle.py` `_fit_nuisances` (so only `identify` checks), the singular replicate still
fails, through `np.linalg.solve` on the singular stratum Gram, and `_run_draws` catches every
`Exception`, so `n_failed == 1` holds. The trailing direct call checks the function, not that the
fit called it. The plan's mutation control ("the check moved back to the preflight lets the
replicate through and the test fails") does not fail. Fix: wrap
`tmle_module.check_stratified_projection_rank` with a spy that records each `DataError` it raises,
and assert exactly one raise, with the `inside baseline stratum S=1.0` text, on the replicate's rows.

### B2 (blocker) RP7 passes on a `KeyError`, and the claim it guards is false
`tests/unit/test_projection_compositions.py:926-937`; claim at
`docs/technical-reference/conditional-effects.md:518`. `inference="no_inference"` is not a status;
`precedent_status` raises `KeyError: 'no_inference'`, which matches `r"inference|interval"`. Only
the first statement in the `raises` block runs. With a real withheld status
(`stack_failure_plugin`), `covariance(keys)` and `effect_curve().predict(interval=True)` return
numbers: `median_covariance` stamps the status but `estimate_covariance` never refuses. The doc
sentence "withholds it ... in `covariance()`" is therefore false. Fix: either (a) in the repeated
branch of `TMLEResult.covariance` and in `effect_curve`, call `refuse_inference` on the stamped
draws' (or the reported) status of each chosen name, or (b) drop "and in `covariance()`" from the
doc. In both cases rewrite RP7 with `STACK_FAILURE_STATUS`, one `pytest.raises` per call, and a
check that the median report carries the status through a real repeated fit.

### B3 (blocker) "Every stratum fits its own nuisances" is false
`docs/technical-reference/conditional-effects.md:485`. The fit runs one nuisance fit on all rows
(`_fit_nuisances` once; plan 2.2 "on the same initial nuisances"). Only the score blocks are per
stratum. Fix: "The nuisances are fitted once on every row; each stratum gets its own score block."

### M1 (major) The bootstrap paragraph drops the condition its claim needs
`docs/technical-reference/conditional-effects.md:523-528`. "For an in-sample fit with a fixed basis
the coefficients are a finite-dimensional Z-estimator ... the full-refit bootstrap then has the Wald
interval's limit." That holds only with parametric (finite-dimensional) nuisances (plan 2.4: "with
parametric nuisances"). An in-sample Super Learner fit is not such a Z-estimator. The paragraph
also names an unread locator (Tang and Westling, Theorem 3.4), which plan section 0 lists as not
read. Fix: state "with parametric nuisances", and keep only the roadmap X55 link, without the
theorem.

### M2 (major) `se_without_displacement` is not printed in the summary
Plan 2.3 and 3.4 ("the summary table prints it on repeated projection fits"). It exists only as a
`TMLEResult` property (`base.py`); no summary or vocabulary code reads it. The user guide says it
"gives it ... for comparison", which is true only through the attribute. Fix: add the column to the
repeated projection summary with a test, or record the deviation in the plan and say "the attribute
`se_without_displacement`" in the docs.

### Minor
1. `SCORE_STRATA_REFUSAL` (`src/cleverly/study.py:4288`, raised at `:5514`) has no test. Add a
   pre-fit test beside MT7's `test_assess_score` with `strata=("S",)`, asserting X98 and
   `NeverFit.calls == 0`.
2. MT7 omits three refusals that plan 4.1 lists: a declared mechanism, `randomized=True`, and an
   intermediate, each with a missing treatment. Add them to `TestMT7RefusalsBeforeAnyLearner`.
3. `CROSS_FITTED_BOOTSTRAP_REASON` (`tmle.py:591`) says "the cross-fitted ATE's percentile interval
   with SE ratios of 1.17 to 1.33". The cells are longitudinal `LTMLE` cells. The contrast cell reads
   1.2019-1.3336, and 1.17 is the always-mean cell (1.1663-1.3066). Fix: "the cross-fitted
   longitudinal arm mean and contrast, with SE-ratio intervals from 1.17 to 1.33".
4. `docs/technical-reference/conditional-effects.md:516`: "the median over repeats of the
   per-repeat bands" is wrong. The band is the median critical value around the median-rule
   curve and SE. Reword.
5. Refusals table, `method="ep"` with `strata=`: "fit one curve per stratum" is not the refusal's
   alternative (`EP_STRATA_REFUSAL` offers only "declare the stratum column as a modifier"). Make
   them match.
### Nits
1. User guide "Each group needs every basis column to vary inside it": the intercept does not vary.
   Say "needs the basis columns to be not redundant inside it".

## Resolution (implementer, 2026-11-14)

Branch `claude/project-thread-p7j75p`. Every finding fixed; none rejected. Each fix has a test that
fails before it (BT6 by deleting the rank call at `tmle.py:4486`, file restored by hash).

| finding | resolution |
| --- | --- |
| B1 BT6 passes with the rank check deleted | fixed, c0fad5a: BT6 spies `check_stratified_projection_rank` per replicate |
| B2 RP7 passes on a `KeyError` | fixed, c0fad5a: `covariance()`, `effect_curve()`'s SE and band, and `heterogeneity_test()` refuse when a draw carries a withheld status; two RP7 tests (a stack-failure draw, a constant-arm-cell draw) |
| B3 "every stratum fits its own nuisances" | fixed, c0fad5a: the sentence states the pooled fit with the stratum column |
| M1 bootstrap paragraph drops its condition | fixed, c0fad5a: parametric-nuisance condition stated; Tang & Westling citation removed; the argument is the package's own (X55) |
| M2 `se_without_displacement` not in the summary | fixed, c0fad5a: column "std. error without split spread" in the estimates table; test rp10 |
| minor 1 `SCORE_STRATA_REFUSAL` untested | fixed, c0fad5a: `test_assess_score_with_strata` (X98, no learner call) |
| minor 2 MT7 omits three refusals | fixed, c0fad5a: declared mechanism, `randomized=True` (through `DRTMLEMethod`), intermediate |
| minor 3 bootstrap reason text | fixed, c0fad5a |
| minor 4 band wording | fixed, c0fad5a |
| minor 5 EP strata alternative | fixed, c0fad5a: the row now gives the refusal's alternative |
| nit 1 "every basis column to vary" | fixed, c0fad5a |
