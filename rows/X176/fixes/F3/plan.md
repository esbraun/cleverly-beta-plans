# X176-F3 fix plan (with F7): tipping_gamma searches the parameter's own null

Rev 5, 2026-12-07, approved with changes by plan review 3, which are folded in (findings review: ey_obs is a level, explicit thresholds, report prints the null;
plan review 1: MSM terms, arm contrast read from the parameter, facade's estimand rule kept, one
shared null resolver, report never raises, resolution order; plan review 2: facade routing of the
new default, custom MSM designs, deferral in the capability gate, fall-through refusals, import,
tests, docs; plan review 3: untiltable names fall through, availability before choice, gate
guards, design kind by `reads_numeric_levels`, estimand-free resolver, `needs_estimand`). Findings: [X176-F3](../../../../external-review/library-audit-2026-12-06/findings/X176-F3.md)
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
   single candidate is taken; several raise `CapabilityError` (`INVALID_DECLARATION`) naming
   them. `needs_estimand` of the row becomes False (the facade fills the estimand by keyword);
   the assertion at `test_assessment_contract.py:1151` and the `SensitivityRoute` docstring
   (`assessment.py:1338`) follow. Zero candidates, or an estimand the tilt does not cover, fall through to the existing
   refusals (`_refuse_untiltable_parameters`, the known-score `att`/`atc` refusal, the "no tiltable
   estimands requested" list), not to a new error. The helper moves out of `assessment.py` to a
   neutral module (or is imported lazily) to avoid an import cycle.
   Facade: `SensitivityFacade._estimand_candidates` (`assessment.py:7801`) returns `()` unless the
   operation's signature defaults to `"ate"` (`_defaults_to_ambiguous_estimand`); `tipping_gamma`
   is routed before that check, as `marginal_bounds` is, so the facade keeps filling a sole
   candidate and the multi-arm row keeps deferring. Updated with it: the `"ate"` fallback at
   `assessment.py:7743`, the `_default_estimand_candidates` docstring ("Eight operations declare
   `estimand='ate'`"), `tests/unit/test_assessment_contract.py:1151` (`needs_estimand`) and its
   note at 564, and the validation-methods default-estimand table (line 1121), whose sentence
   states the `ate` preference. `test_sensitivity_multi_arm.py::TestTheTippingSearchDefersItsChoiceBeforeItsCost`
   stays green unchanged.
3. One resolver, `_tipping_null(result, estimand, null_hypothesis) -> float | None`, used by the
   function, the capability gate and `_tipping_item`, so the report cannot re-derive a different
   null. It accepts `estimand=None` and resolves it by the shared rule (the report and
   `tipping_interval_reading(_result, None)` see the caller's arguments). An explicit
   `null_hypothesis` is always returned as given. A name that is not a `_TiltTarget` returns
   `None` without raising, leaving the answer to the request refusals in `_tilt_payload` (stratum
   alias, known-score `att`/`atc`, "no tiltable estimands requested"), as
   `tipping_interval_refusal` treats unknown names (`missingness.py:1207`). Unset, it reads the `_TiltTarget`:
   - `ratio` (`rr`, `or`): 1;
   - kind `arm`: a contrast when `target.parameter.versus` is set (`ate`, `att`, `atc`, a
     multi-arm contrast): 0; a level when it is not (`ey1`, an arm mean). `_TiltTarget.versus` is
     always None for this kind (`missingness.py:329`), so it is not read;
   - a regime contrast (`regime` with `versus`), `par`, `paf`: 0;
   - an MSM coefficient of a `MSM.linear` design: 0 only for the treatment term `a` and its
     interactions `a:*` (`src/cleverly/msm.py:847`); the intercept and modifier main effects are
     levels. `MSMSet` records whether the design reads numeric levels, by `reads_numeric_levels(model)`
     (exact type, `msm.py:898`; `from_linear` can be set on any design); a custom (`design_kind="known"`)
     design may name any term `a`, so every coefficient of it needs an explicit
     `null_hypothesis`;
   - a level (above, `ey_obs`, a regime mean, MSM intercept and modifier terms): no null;
     `CapabilityError` (`INVALID_DECLARATION`) asks for `null_hypothesis` (a threshold such as
     `ey1` against 0.5 keeps working when given).
4. Order inside `tipping_gamma`: `refuse_augmented_trial`, `refuse_continuous_survival` and
   `fit_wide_tilt_refusal` first, as today; then resolve `estimand`; then
   `tipping_interval_refusal` and `refuse_inference` (an availability refusal outranks a choice,
   `assessment.py:3372`); then the null; then the search. `_tipping_interval_gated` keeps the same
   order.
5. The capability gate of `tipping_gamma` defers a call whose resolved parameter is a level and
   whose `arguments.get("null_hypothesis")` is None, quoting the resolver's sentence, before
   `_tipping_interval_gated`'s `if not use_ci: return`. It runs only when `capability.available`
   is true, so it never overwrites the estimand deferral or a fit-wide refusal, and never for a
   non-target name. `null_hypothesis` joins `requires_arguments` on the deferred row only (on the
   declared row `_skipped`'s missing-argument check, `assessment.py:3452`, would refuse every
   bare call). The combined report records the item as deferred and never calls the function.
6. `_tipping_item` (combined report) prints the resolved null ("tipping gamma 0.985 (null 1)",
   "no crossing of 1 in [-8, 8]").
7. Docs: docstring, validation-methods "Missingness tilt and tipping gamma" (and its line on the
   bare call, about 1191), the default-estimand table, user guide "When outcomes are missing"
   (`sensitivity.md` about 440-447: the search uses the estimate's own null, 1 for a ratio); then
   `tests.docs_impact`.

## Tests

- Regression (p11 law, n = 3,000, GLMs): `tipping_gamma(fit, "rr", arm_gamma=d)` equals the `ate`
  crossing within 1e-3; deliberate mutation: forcing the null to 0 for ratios returns `None` and
  fails. `use_ci=True` variant against `null_hypothesis=1`.
- Resolver table over every target kind: arm level (`ey1`) and contrast (`att`, multi-arm
  contrast), ratio, regime mean and contrast, MSM `(intercept)` / `a` / modifier / `a:mod` of a
  linear design and `a` of a custom design, `ey_obs`, `par`, `paf`. Deliberate mutation: reading
  `_TiltTarget.versus` (always None for arm targets) makes `att` a level and fails.
- An explicit `null_hypothesis=0.0` on `rr` is honoured (returns `None` on the p11 law), which
  catches a mutation that overrides explicit values with the default.
- Free function and facade agree on a bare call over the p09 `point-missing-y` compositions
  (att, atc, rr, or, mean, ey_obs, par, paf), including which ones defer.
- Combined report on a fit whose default parameter is a level: the tipping item's status is
  `deferred`, `null_hypothesis` is in its next steps, and the report completes; the printed null
  on an `rr` fit is 1.
- Facade: a sole tiltable candidate is still filled; `test_sensitivity_multi_arm.py`'s deferral
  test passes unchanged.
- Existing: `test_missingness_tilt*.py`, `test_attributable_mar_capabilities.py`,
  `test_capability_row_predicates.py`, `test_post_fit_assessment_battery.py`.

## Study

Study moved: none. `missingness-tilt-inference` measures the tilt's intervals, not the tipping
search.
