# X301 Verify Riesz sieve growth
Rev 1, 2026-12-23

## 0. Sources read and verification

Plans base 55e108407932. Read `rows/X301/scope.md`, EFA-118 in
`external-review/external-follow-up-audit-findings.md`, and under
`external-review/external-follow-up-audit/` the independent review
`reviews/R-sieve-growth-challenge.md` (cleaner counterexample and contract) and
`R-recovered-effects-results.md` (X155-F4 and R-126). The archived point line 7 is the
original schedule, keys line 12 uses a missing-field fallback and the panel adds L2.
None measures coverage or fits the equivalent bounded pair.

All library anchors below refer to e4fbbc29054e. Read the implementation and tests
cited below, `CLAUDE.md`, roadmap Eligibility and Definition of done,
architecture invariants on theory and comparators, contributing and testing guidance
on choosing checks, method benchmarking on reruns, and plans guides on science
and study sizing. The existing argument in `docs/technical-reference/riesz-tmle.md:173-185,259-287`
specifies the projection condition. This correction uses an elementary counterexample
and narrows inference. It makes no new claim from a paper.

**Confirmed by exact derivation.** In `src/cleverly/riesz/dictionary.py:68-71,201-263`,
the size rule returning 3 through 1,023 and 4 thereafter passes at 1,000 and
one billion. The equivalent mapping `{1: 3, 1024: 4}` becomes a tuple and fails.
For two size-four cosines on W1 and W2 crossed with binary Z indicators, both
give 51 columns at 1,080 training rows, including the cell column. Only the
callable gets kind `sieve`. On a solved point fit absent other withholding, that
opens ordinary inference. Both are experimental. Worse, with size-three factors,
`_grown` replaces the sizes and still gives 51 while ordinary truncation gives
33. The decision can change the fit itself. No numerical bias or undercoverage
was measured.

## 1. Scope

Apply the declared largest-member contract to every user `Sieve` in direct Riesz
point and regimen fits. Keep fitting, withhold ordinary inference under
`riesz_fixed_dictionary_plugin` and retain diagnostics. Use this explanation in the
status reason and reflect it in the shorter messages.

> The dictionary may fail to approximate the required weights. A declared sieve
> stops at its basis limits, even when its size rule keeps growing. The point
> estimate remains available. Use plugin_std_error and plugin_interval only as
> diagnostics. A standard error, confidence interval and p-value are unavailable.

Retain the general fixed-span explanation and R2 ownership. Keep the existing
CV-size refusal, default construction, bare saturated categorical case, tuning,
analytic route, target set and 4,096-column refusal. No new assertion flag.
An assertion about a function cannot remove a finite basis maximum. A genuinely
expanding family would need a separate construction and rate justification.

## 2. Theory

Keep identification under the existing consistency, conditional exchangeability,
observation and positivity conditions. The target remains the mean under the
specified intervention or regimen and the existing contrasts thereof. For a point
arm a, the curve is the intervention regression minus its mean plus the arm
representer times the outcome residual. For a regimen use the baseline value
minus its mean plus the existing sum of cumulative-weighted stage residuals.
Neither the targeting equations nor contrast derivatives change.

The direct remainder contains
$\sum_j E_0[(\bar\omega_{p,j}-\omega_{0,j})(\tilde Q_{n,j}-Q^*_{n,j})]$.
A persistent projection error makes this **linear in regression error**.
For independent uniform W1 and W2 on [-1,1] and independent binary Z, the fifth
cosine of the rescaled W1 is orthogonal to every column of the bounded pair
and has positive squared norm. A residual in that direction has nonzero inner
product with a projection error in the same direction. No finite probe set
can distinguish a growing rule from its continuation held constant after the
last probe. Even unbounded raw size gives no approximation rate.

This is a projection issue, outside the estimated-index H1/H2 pattern. No new
interval ships. Keep the existing default under its rate assumptions and the
exact saturated case where projection error vanishes. The default rebuilds its
maximum at each fit and refuses excessive width instead of silently flattening
the schedule. No known-mechanism exception for a declared direct fit.

## 3. Code

Paths here are under `src/cleverly/`.

1. In `riesz/dictionary.py:27-30,68-71,201-274,401,580-653` remove the probes,
   growth predicate and uncapped replacement. Return `fixed` for every supplied
   Sieve, including wrapped indicators where a size rule could select zero.
   Preserve `None -> sieve` and the existing bare saturation test. Remove the
   unreachable `sieve_unbounded` kind, including `riesz/diagnostics.py:369`.
   Simplify factor helpers only where unused. In both metadata and actual
   construction use `dictionary.at(n_train)` for every declared Sieve.
   `bases.py:927-946,1039-1054,1344-1361,1672-1759` already implements zero
   as Constant, positive sizes capped recursively by each factor, whole
   indicators, cosine counts and interior-knot counts. Keep raw values and
   the cell column (`riesz/dictionary.py:476-523`). No global Sieve change.
2. Separate provenance from kind in `riesz/representers.py:79-91,214-233`.
   Have `support_dictionary` return `declared_sieve` for a Sieve with a
   callable or normalized mapping schedule, including partial and spline
   schedules. Integer-size sieves and bare fixed tensors remain `fixed`.
   Keep `saturated` for the bare saturated case and reserve `sieve` for the
   default. Document the broadened declared key, which records a scheduled
   user declaration and says nothing about density. No schedule evaluation
   for keys. Remove obsolete `sieve_unbounded` from `_support.py:3655-3662`
   and the dense-spline reason in `riesz/_refusals.py:567-573`. Check all
   readers and generated option inventories. No new support value or row.
3. Keep the shared translation at `riesz/engine.py:279-311` and
   `riesz/longitudinal.py:983-1006`. The fitted kind drives withholding
   (`riesz/direct.py:318-320`, `riesz/engine.py:714-732`,
   `riesz/longitudinal.py:1290-1325`). All folds of any declared sieve now
   agree regardless of history flags. Preserve unsolved precedence and
   any-fixed-stage withholding. Update `_inference_status.py:2047-2077`
   to describe unestablished approximation. Keep field access rules in
   `inference/influence.py:2921-3013` intact.

## 4. Tests

- Extend `tests/unit/test_riesz_direct.py:1055-1185,2249-2267`. Replace stale
  growing and spline expectations, retaining the raw-value matrix test and
  X155-F4 row isolation. Compare step and mapping at 1,023 and 1,024 and
  at 1,080 using masks on the same history. Require widths 33, 51, 51,
  equal matrices and metadata widths, and fixed kind. Repeat at maximum
  three (33 throughout), unequal maxima three and four (41 at the step),
  and check spline knot cap, zero and integer sizes. Independently form the
  crossed columns. On a uniform midpoint grid of 32 points per continuous
  variable crossed with both Z levels, check fifth-mode orthogonality and
  nonzero self-product. Adding that mode must break orthogonality.
- A spy raising at both former probes must see no calls from classification
  and only real outer training counts during planning and fitting. Include
  `1 + int(m).bit_length() // 32` and the existing increasing power rule.
  Check the slow rule increases at 2^31 by scalar evaluation alone. Both
  remain fixed. Pin default J at 3,124 and 3,125 to 4 and 5. Keep partial,
  additive, bare continuous tensor and declared-level saturation controls.
- Run paired solved fits on a seeded point ATE and a two-node regimen with
  identical W1,W2 baseline history names at both nodes (omit L2 and dropout
  for this control, fix folds and learners, choose training counts above
  1,023). Adapt `tests/unit/test_riesz_longitudinal.py:480-522`. Keep the
  original changing-history panel separately. In **each** engine compare
  the step, table, slow rule, growing callable, bare fixed cosine tensor
  and default. Check every fold and stage kind, effective width, diagnostics
  and full support key. Require matching estimates and positive finite
  diagnostic SE and interval endpoints for equivalent declarations within
  numerical tolerance. Require solved fits, fixed status, false
  `supplies_inference`, and CapabilityError on ordinary SE, CI and p-value
  for each fixed case. Verify experimental with no matched row, including
  at default tuning. An unsolved fit or missing-column NaN cannot pass.
- Default witnesses must show ordinary inference and default keys. Pin RZ01
  by classification separately from the live point arm status, where a
  sparse-arm qualification may still allow inference. Keep the RZ05 panel
  positive control and verify no default row borrowing with
  `tests/unit/test_riesz_support.py:160-182`. Check the spline fit now
  withholds. Exercise metadata, replay and existing width refusal via
  targeted Riesz memory guard and persistence tests. Run status registry
  and affected capability checks. No threshold, exemption or floor change.

## 5. Studies

None, 0 CPU-hours. The defect is deterministic. The point and direct study
dictionary menu (`tests/studies/riesz_study_tools.py:14-22,209-213,293`)
uses the default and two fixed UserBasis controls. The regimen direct route
uses the default (`tests/studies/riesz_regimen.py:332`). No registered Riesz
study exercises a scheduled user Sieve. No measured statistic moves, no
Recorded before entry, rerun, comparator, new calibration or red-cell decision.

## 6. Plots and assessment

No added class, kind, fitted method, engine, target family, estimand, option
or support-key value. Existing plots, refutations, validation and sensitivity
operations inherit the fixed result's access rules. Run the existing fixed
case in `tests/unit/_riesz_kinds.py:105` through the capability and plot
matrix checks and compare a scheduled fit's withholding and diagnostic
display against that case. No new KINDS entry, matrix row or exemption.

## 7. Documentation

Update `docs/technical-reference/riesz-tmle.md:173-185,259-287,382`,
`docs/technical-reference/inference.md:946`,
`docs/technical-reference/natural-extension-verdicts.md:90`,
`docs/user-guide/capabilities.md` under weights learned without a treatment
model, and the docstrings above. Explain deterministic nonnegative integer
callables defined at every required training count, possible repeated calls,
mapping lookup, caps and the 33 versus 51 example. Distinguish experimental
support from access to inference. Warn that formerly oversized fits can
change numerically. Run docs impact, prose and docs build. No X301 entry
in the pinned library roadmap. Keep R2.

## 8. Order and dependencies

No prerequisite row. Review this plan, land failing witnesses on the work
branch, correct construction and keys together, update messages and docs,
run targeted tests, lint, formatting and typing, then review implementation
and shared test edits before the merge-ready PR. Leave the full suite to CI.
Recheck overlapping Riesz changes against the implementation base.

## 9. Open questions

None. Recommend enforcing the existing largest-member contract uniformly.
