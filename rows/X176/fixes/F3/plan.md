# X176-F3 fix plan (with F7): tipping_gamma searches the parameter's own null

Rev 2, 2026-12-07 (findings review: ey_obs is a level, MSM 0, explicit thresholds, report prints the null). Findings: [X176-F3](../../../../external-review/library-audit-2026-12-06/findings/X176-F3.md)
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
2. `estimand=None` resolves as the facade does (`_default_estimand_candidates` over
   `_tilt_target_names`): one candidate is taken; several, or none, raise `CapabilityError`
   (`INVALID_DECLARATION`) naming them, the deferred state the capability row reports. The facade
   keeps passing its resolved name, so the two paths agree. Whether the facade's preference for
   `ate` among several is kept is settled by the plan review; the docs sentence (validation-methods
   "A bare tipping_gamma() ... reads deferred") states the rule the code implements.
3. `null_hypothesis=None` resolves from the `_TiltTarget`:
   - `ratio` (`rr`, `or`): 1;
   - a contrast (`arm` with `versus`, `regime` with `versus`), `par`, `paf`, an MSM coefficient
     (no effect of its term): 0;
   - a level (`arm` without `versus`, `ey_obs` (the natural-course mean), a regime mean): no null.
     Only when `null_hypothesis` is unset does the call raise `CapabilityError`
     (`INVALID_DECLARATION`) asking for it; an explicit value is always used as given (a threshold
     on a level, such as `ey1` against 0.5, keeps working).
   `_tipping_item` (combined report) reads the same resolution through the call and prints the
   null it searched ("tipping gamma 0.985 (null 1)", "no crossing of 1 in [-8, 8]").
4. The capability row of `tipping_gamma` (argument-aware predicate) reports `deferred` for a bare
   call whose default parameter is a level or MSM coefficient, quoting the same sentence.
5. Docs: docstring, validation-methods "Missingness tilt and tipping gamma", user guide "When
   outcomes are missing" (one sentence: the search uses the estimate's own null, 1 for a ratio).

## Tests

- Regression (p11 law, n = 3,000, GLMs): `tipping_gamma(fit, "rr", arm_gamma=d)` equals the `ate`
  crossing within 1e-3; deliberate mutation: forcing the null to 0 for ratios returns `None` and
  fails. `use_ci=True` variant against `null_hypothesis=1`.
- A level without `null_hypothesis` refuses; with it, answers.
- Free function and facade agree on a bare call over the p09 `point-missing-y` compositions
  (att, atc, rr, or, mean, ey_obs, par, paf).
- Existing: `test_missingness_tilt*.py`, `test_attributable_mar_capabilities.py`,
  `test_capability_row_predicates.py`, `test_post_fit_assessment_battery.py`.

## Study

Study moved: none. `missingness-tilt-inference` measures the tilt's intervals, not the tipping
search.
