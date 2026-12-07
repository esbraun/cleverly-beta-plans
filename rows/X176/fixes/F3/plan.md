# X176-F3 fix plan (with F7): tipping_gamma searches the parameter's own null

Rev 3, 2026-12-07 (findings review: ey_obs is a level, explicit thresholds, report prints the null;
plan review: MSM terms, arm contrast read from the parameter, facade's estimand rule kept, one
shared null resolver, report never raises, resolution order). Findings: [X176-F3](../../../../external-review/library-audit-2026-12-06/findings/X176-F3.md)
(major) and [X176-F7](../../../../external-review/library-audit-2026-12-06/findings/X176-F7.md)
(minor, same signature). Code at cleverly-tmle main `4e57880a`.

## Problem

`tipping_gamma(result, estimand="ate", *, null_hypothesis=0.0, ...)` (`missingness.py:1234`)
searches every parameter for a crossing of 0. A ratio never reaches 0, so `rr` and `or` report
`None` ("no crossing") where they cross 1. The facade fills a missing estimand from the fit
(`assessment.py:7817`) but not the null; the free function defaults to `"ate"` and refuses on a fit
without one.

## Change

1. Signature: `tipping_gamma(result, estimand=None, *, null_hypothesis=None, ...)`.
2. `estimand=None` resolves by the facade's existing rule, which the free function now calls
   itself (`_default_estimand_candidates` over `_tilt_target_names`, shared by the eight facade
   operations, so it is not changed for `tipping_gamma` alone): a reported `ate` wins; otherwise a
   single candidate is taken; several, or none, raise `CapabilityError` (`INVALID_DECLARATION`)
   naming them. The validation-methods sentence ("A bare tipping_gamma() ... reads deferred") is
   corrected to state the `ate` preference.
3. One resolver, `_tipping_null(result, estimand, null_hypothesis) -> float`, used by the function,
   the capability row and `_tipping_item`, so the report cannot re-derive a different null. An
   explicit `null_hypothesis` is always returned as given. Unset, it reads the `_TiltTarget`:
   - `ratio` (`rr`, `or`): 1;
   - kind `arm`: a contrast when `target.parameter.versus` is set (`ate`, `att`, `atc`, a
     multi-arm contrast): 0; a level when it is not (`ey1`, an arm mean). `_TiltTarget.versus` is
     always None for this kind (`missingness.py:329`), so it is not read;
   - a regime contrast (`regime` with `versus`), `par`, `paf`: 0;
   - an MSM coefficient: 0 only for the treatment term `a` and its interactions `a:*`
     (`msm.py:847`); the intercept and modifier main effects are levels;
   - a level (above, `ey_obs`, a regime mean, MSM intercept and modifier terms): no null;
     `CapabilityError` (`INVALID_DECLARATION`) asks for `null_hypothesis` (a threshold such as
     `ey1` against 0.5 keeps working when given).
4. Order inside `tipping_gamma`: resolve `estimand`, then the null, then
   `tipping_interval_refusal` and `refuse_inference` (both read the estimand), then the search.
5. The capability row of `tipping_gamma` (argument-aware predicate) reports `deferred` for a bare
   call whose resolved parameter is a level, quoting the resolver's sentence, by the same rule as
   item 3.
6. `_tipping_item` (combined report) prints the resolved null ("tipping gamma 0.985 (null 1)",
   "no crossing of 1 in [-8, 8]"), and when the default parameter is a level records the
   item as deferred with the resolver's reason instead of raising.
7. Docs: docstring, validation-methods "Missingness tilt and tipping gamma", user guide "When
   outcomes are missing" (one sentence: the search uses the estimate's own null, 1 for a ratio).

## Tests

- Regression (p11 law, n = 3,000, GLMs): `tipping_gamma(fit, "rr", arm_gamma=d)` equals the `ate`
  crossing within 1e-3; deliberate mutation: forcing the null to 0 for ratios returns `None` and
  fails. `use_ci=True` variant against `null_hypothesis=1`.
- Same kind, both readings: `ey1` (arm level) refuses without `null_hypothesis` and answers with
  0.5; `att` (arm contrast) resolves to 0. MSM: the `a` term resolves to 0, the intercept refuses.
- Free function and facade agree on a bare call over the p09 `point-missing-y` compositions
  (att, atc, rr, or, mean, ey_obs, par, paf), including which ones defer.
- Combined report on a fit whose default parameter is a level: the tipping item is deferred and
  the report completes (no exception); the printed null on an `rr` fit is 1.
- Existing: `test_missingness_tilt*.py`, `test_attributable_mar_capabilities.py`,
  `test_capability_row_predicates.py`, `test_post_fit_assessment_battery.py`.

## Study

Study moved: none. `missingness-tilt-inference` measures the tilt's intervals, not the tipping
search.
