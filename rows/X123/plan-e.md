# X123 part (e): an E-value figure (plan, rev 2)

Row X123, part (e). Findings PL-M5 and PL-S6 in `rows/X118/reviews/ex-plots.md`. Code anchors
are cleverly-tmle main `d30703e`.

## Rev 2 changes

Review: `plan-e-review.md` (2 majors, 4 minors, 2 nits). All open-question answers adopted.

| finding | fix |
| --- | --- |
| 1 major: variable-importance kinds return `CandidateReports` | `confounding(CandidateReports)` whose values are `EValue` refuses with `API_REDIRECTION` and the alternative `confounding(reports[candidate])`; the per-kind test pins that refusal on the four `variable_importance*` kinds and draws each candidate's `EValue`. The false "every kind above 1" sentence is removed (sections 1, 4, 6) |
| 2 major: "explains" overstates the bound | title `Confounding that could explain the estimate away` (48 chars); key "Could explain the estimate away", "Could move the 95% limit to the null"; callback title updated (sections 1, 7) |
| 3 minor: mutation controls patched the guard | fold `_thresholds` split from the check `_check_consistent(data, t, t_limit)`; controls patch only the fold (sections 3, 4) |
| 4 minor: per-arm treatment association undefined | cell-ratio sentence added to the per-arm note (section 1) |
| 5 minor: `nan`/`inf` `max_strength`, `nan` limit | refuse unless `math.isfinite(M) and M > point`; a `nan` limit refuses with the mismatch `ValueError` (section 1) |
| 6 minor: fixture details | `fit_cde(...)[0.0]`; `SKEWED_LAW` L127; real limit-at-null kinds and the DR-TMLE linear-remainder kind used; per-kind test asserts no limit curve where `limit == 1`; witness 2 checks the curve at x = 3 by interpolation (section 4) |
| nit 1 | `sensitivity`/`assessment` imports inside functions in `_evalue.py`; no module-scope matplotlib |
| nit 2 | `test_projection_composition_operations.py:100` pins the `TypeError` prefix; the new text keeps "confounding() takes a SensitivityContour" (section 4) |

## 0. Sources read

- cleverly-tmle `CLAUDE.md`; plans `rows/X123/scope.md`, `guide/science.md`; review
  `rows/X118/reviews/ex-plots.md` (PL-M1, PL-M5, PL-S6, PL-S7).
- `src/cleverly/sensitivity/evalue.py`: module docstring L1-L58; `evalue_from_rr` L195-L210;
  `_evalue_for_limit` L213-L234; `EValue` L237-L372 (fields L289-L303); the branch body and the
  per-arm square root in `_evalue_from_selection` L955-L1124 (side of the null L1092-L1093,
  per-arm L1094-L1105); `_limit_reading` L1127-L1152 (the DR-TMLE linear-remainder sentence,
  L1146-L1151).
- `src/cleverly/sensitivity/_summaries.py` `evalue_summary` L887-L991, `evalue_repr` L994-L1003.
- `src/cleverly/plotting/__init__.py` L1-L66; `_confounding.py` module docstring L1-L17, gids
  L45-L61, `_warnings` L75-L80, `contour` L490-L719 (constant-grid refusal L549-L555),
  `confounding` dispatch L1308-L1394, `__all__` L1397; `_core.py` `labelled` L145-L204,
  `header` L501, `add_notes`/`notes` L616-L659, `figure_for` L380-L399, `level_text` L1445,
  `PALETTE`/inks.
- `src/cleverly/sensitivity/_objects.py` `SensitivityContour.plot` L353 and
  `MissingnessTilt.plot` L526; `marginal.py` L302; `simulated_confounding.py` L750 (the
  `.plot()` convention: a thin method that forwards `**kwargs` to one public plot).
- Tests: `tests/unit/test_plotting_result_matrix.py` (`PLOTS` L77-L88, `OTHER_INPUTS` L91-L99,
  `NOT_FITS` L490-L503, `test_no_plot_crashes_on_a_capability_sweep_kind` L1235-L1243,
  `test_the_module_table_lists_every_plot` L1271-L1273); `tests/unit/_capability_sweep_support.py`
  (`Kind` L2495, `_BOUND` L2574, `KINDS` L2581, `sweep_arguments` L3002);
  `tests/unit/test_plotting_confounding.py` (fixtures L48-L101, structure of `TestContour`);
  `tests/unit/_plotting_checks.py` (`assert_style`, `assert_text_inside`);
  `tests/unit/test_plotting_core.py` (`SHORT_TITLE` L146, `assert_short_title` L149);
  `tests/unit/test_evalue_part_g.py` (finite laws L78-L160, CDE fixtures L212-L224);
  `tests/unit/_direct_effect_support.py` (`binary_cde_frame`, `fit_cde`);
  `tests/unit/test_documentation_api.py` `EXAMPLE_TARGETS` L39-L96.
- Docs: `docs/api/plotting.md` L1-L77; `docs/technical-reference/validation-methods.md` "E-value"
  L2434-L2560; `docs/user-guide/results-assessment.md` L573-L582;
  `docs/development/example-notebooks.md` L205-L230 (code-cell rules), L288-L291, L395-L440
  (execution procedure); `docs/references.md` L2104-L2139.
- Notebook `docs/examples/plots.ipynb` cells `setup` (imports `_core`), `evalue`, `evalue-reading`;
  callback `tests/unit/tutorial_semantics/plots.py` `_check_evalue` L89-L108.
- Probes (venv, d30703e): `make_linear_ate(n=300, seed=1)` ATE fit gives
  `EValue(ate, point=3.07, limit=2.67)`, single factor, supported, notes
  `sensitivity_assumption`, `approximate_scale`; `E²/(2E−1)` equals the stored risk ratio and the
  stored limit to machine precision. The `binary_cde_frame()` CDE fit, `evalue("rr")`, gives
  `EValue(rr, point=2.32, limit=1.72, experimental)`, `bias_factor="per_arm_product"`,
  `limit_descriptive=True`, and `E²/(2E−1) = sqrt(RR) = 1.4788`.

Not read first-hand, so not cited for the figure: VanderWeele and Ding (2017) beyond what
`references.md` records, and Mathur, Ding, Riddell and VanderWeele (2018) / the R `EValue`
package's `bias_plot()`. The plan rests only on Ding and VanderWeele (2016), *Epidemiology*
27(3):368-377, Result 1 and Equation (1) (read first-hand per `references.md` L2125-L2133) and
on the package's existing E-value derivation.

## 1. Scope

### What ships

1. A new private module `src/cleverly/plotting/_evalue.py` with a drawer `evalue_curves(data, *,
   max_strength=None, ax=None)` for an `EValue`.
2. `cleverly.plotting.confounding` dispatches an `EValue` to it, beside `SensitivityContour` and
   `SimulatedConfoundingResult`. The E-value answers the question the plotting table already gives
   `confounding`: "how strong would hidden confounding need to be?". No new public plot name.
3. `EValue.plot(**kwargs)` forwards to `confounding`, like `SensitivityContour.plot()`.
4. `plots.ipynb` draws the E-value with `evalue.plot(...)`, drops the hand-drawn curve,
   `partner_strength` and the private `_core` import (PL-M5, PL-S6).

### What the figure draws

One panel, both axes from 1 to `max_strength`, equal aspect.

- x: the confounder's association with the treatment, `RR_EU`, risk-ratio scale.
  y: its association with the outcome, `RR_UD`, risk-ratio scale.
- **Estimate curve** (palette slot 1): the pairs `(x, y)` with `x y / (x + y − 1) = t_point`,
  drawn as `y = t (x − 1) / (x − t)` for `x` from where `y = max_strength` to `max_strength`.
- **Limit curve** (palette slot 2): the same with `t_limit`, drawn only when `data.limit > 1`.
- A dot at `(E, E)` on each curve, the E-value, labelled directly `E-value 3.07`
  (two decimals, `number_text(value, 2)` as the summary prints).
- The dotted grey diagonal `x = y` ("equal strengths").
- Key: "Could explain the estimate away", "Could move the 95% limit to the null" (level from `data.level`
  through `_core.level_text`), "Equal strengths".
- Title (short, not a question, ≤ 50 characters): `Confounding that could explain the estimate away`.
  Subtitle: `E-values {point} for the estimate and {limit} for the {level} limit; {estimand},
  {scale}` with `, converted` when `data.approximate`, matching the summary's scale wording
  (`_summaries.py` L903).
- Axis words, single factor: `Confounder's association with treatment (risk ratio)` and
  `Confounder's association with outcome (risk ratio)`. Per-arm product:
  `Each arm's treatment association (risk ratio)` and `Each arm's outcome association (risk
  ratio)`. `xlabel=`/`ylabel=` replace them through `labelled`.

The thresholds come from the stored numbers, not from the drawn E-value:

- `r = data.risk_ratio`; nearest limit `l = risk_ratio_ci[0]` if `r >= 1` else `risk_ratio_ci[1]`
  (the side rule of `_evalue_from_selection` L1092-L1093 and the summary L910).
- Fold onto the side above 1: `r* = max(r, 1/r)`, `l* = l` if `r >= 1` else `1/l`.
- Per-arm product (`data.bias_factor == "per_arm_product"`): `t = sqrt(r*)`, `t_limit = sqrt(l*)`
  (L1094-L1102). Single: `t = r*`, `t_limit = l*`.
- Guard: `evalue_from_rr(t)` must equal `data.point` and, when `data.limit > 1`,
  `evalue_from_rr(t_limit)` must equal `data.limit`, to relative 1e-9. So the dot the figure marks
  always lies on the curve it draws.

Default `max_strength`: `max(3, ceil(2 * data.point))` (5 for the notebook's 2.38, 7 for 3.07).

### Notes (`plotting.notes(fig)`), never drawn

In order: the curve definition (single or per-arm text below); every note text of
`data.summary()` (the assumption, the conversion, the truncation, the per-arm conditions, the
experimental reason, the descriptive-limit warning); when `data.limit_descriptive`, also
`data.limit_reading.sentence`, which carries the DR-TMLE linear-remainder sentence
(`evalue.py` L1146-L1151) that the short summary omits; and the limit-not-drawn sentence when it
applies. Exact texts:

- single: "Each curve holds the pairs of confounder associations, on the risk-ratio scale,
  whose bounding factor x·y / (x + y − 1) equals the risk ratio it is named for (Ding and
  VanderWeele, 2016). A confounder inside a curve cannot explain that number away; one on or
  beyond it may. The dot, where the two associations are equal, is the E-value."
- per-arm: "Each curve holds the pairs of associations that, taken by both arms alike, make the
  product of the two arms' bounding factors equal the risk ratio it is named for: the factor of
  one arm equals its square root. Each arm's treatment association is the cell ratio
  sup_u P(u | A = a, Z = z, W) / P(u | W) (its reciprocal for the comparison arm), which mixes the
  confounder's association with the treatment and with the intermediate. A confounder inside a curve cannot explain that number away;
  one on or beyond it may. Arms with unequal associations can trade off, which the curve does not
  show. The dot, where all four associations are equal, is the E-value."
- below the null: "The risk ratio is below 1, so the curves use its reciprocal, as the E-value
  does."
- limit not drawn: "The {level} interval already reaches the null, so no confounding is needed
  to move its limit there and no limit curve is drawn."

### What is refused (exact text)

- Point E-value not above 1 or not finite: `CapabilityError`,
  `reason=RefusalReason.INVALID_DECLARATION` (as the constant contour grid, `_confounding.py`
  L549-L555): "the E-value of this estimate is {point:g}, not above 1: its risk ratio sits at the
  null, so no confounding is needed to explain it away, or it is not a number; there is no curve
  to draw".
- An edited object whose E-value does not match its risk ratio: `ValueError`: "this E-value's
  {which} value, {stored:.4g}, is not the E-value of its risk ratio {t:.4g}{per_arm}; it was
  changed after evalue() built it, so the curve would not pass through it". `{which}` is
  `point` or `limit`; `{per_arm}` is " after the per-arm square root" on a per-arm object.
- `max_strength` not finite or at or below the point E-value: `ValueError`: "max_strength={M:g}
  must be a finite number above the E-value of the estimate, {E:.3g}, so that its
  equal-strength point falls on the figure".
- A `nan` limit E-value on an object with a finite point (an edited object): the mismatch
  `ValueError` with `{which}` = `limit`.
- A `CandidateReports` (variable-importance run) whose values are `EValue`: `CapabilityError`,
  `reason=RefusalReason.API_REDIRECTION`: "confounding() draws the analysis of one estimate, and a
  variable-importance run holds one {operation} report per candidate.", alternative "Call
  cleverly.plotting.confounding(reports[candidate]) for one candidate." (any
  `CandidateReports`, not only E-values) (precedent `_diagnostics.py:1010-1028`).
- A non-`EValue` object keeps `confounding`'s `TypeError`, whose text gains the new type:
  "confounding() takes a SensitivityContour, SimulatedConfoundingResult or EValue; got {name}".
- A contour or surface keyword (`robustness=`, `at=`, `null=` ...) passed with an `EValue` is
  Python's own `TypeError` for an unexpected keyword. The matrix accepts a `TypeError`.

### Out of scope

- A figure from a bare risk ratio (`evalue_from_rr` returns a float, not an object).
- Benchmarks of measured covariates on the E-value axes: `EValue` stores none, and a
  covariate's risk-ratio associations are not computed anywhere in the package.
- A log scale. Linear axes from 1 keep the curve's reading; a reader with a large E-value passes
  `max_strength`.
- PL-M1 (the omitted-variable contour as the main figure of the notebook section) and PL-S7 (the
  `example-notebooks.md` L288-L291 rewording), which belong to the "plots page accuracy" and
  PL-M1 groups. After this part, "`plots` draws ... `evalue()`" in L288-L291 becomes true, so
  this part leaves that line alone.
- The other tutorials that print an E-value without a figure. No sweep (CLAUDE.md: do not sweep
  unrelated pages).

## 2. Theory

- **Estimand.** None new. The figure reads an `EValue` that `evalue()` already built: the risk
  ratio `r`, its interval, and the two E-values.
- **Identification.** Unchanged; the E-value's own conditions, printed in its summary and copied
  to the notes.
- **The curve.** Ding and VanderWeele (2016), Result 1 and Equation (1): for an observed risk
  ratio above 1, the ratio of the observed to the true risk ratio is at most the bounding factor
  `B(RR_EU, RR_UD) = RR_EU·RR_UD / (RR_EU + RR_UD − 1)`. Confounding can explain `r*` away only
  if `B ≥ r*`. The level set `B = t` is `y = t (x − 1) / (x − t)` for `x > t`, decreasing from
  `+∞` to `t`, symmetric under `x ↔ y`, and it meets the diagonal at `E = t + sqrt(t (t − 1))`,
  the E-value (equivalently `t = E² / (2E − 1)`). Below the null the package folds to `1/r`
  (`evalue_from_rr` L207-L208); the figure does the same.
- **Per-arm product.** On a controlled direct effect the bias is a product of one bounding factor
  per arm (`validation-methods.md` L2520-L2545; Ding and VanderWeele 2016, eAppendix Proposition
  A.2). With both arms at the same pair `(x, y)` the bound is `B(x, y)²`, so the level set is
  `B(x, y) = sqrt(r*)`. This is a two-dimensional slice of a four-strength bound, the same slice
  whose diagonal gives the shipped per-arm E-value (four equal strengths). The note states the
  slice and that unequal arms trade off. It is exact under its stated restriction, so it ships.
- **Influence curve, remainder.** None: no estimator, interval or standard error is computed.
  The limit curve reads the stored confidence limit, whose status the existing `limit_reading`
  already records.
- **Linear-remainder verdict.** Not applicable: the part ships no interval. The figure inherits
  the E-value's limit reading, including the DR-TMLE estimated-mechanism sentence
  (`evalue.py` L166-L170, L1146-L1151), which it copies to the notes.

## 3. Code

1. `src/cleverly/plotting/_evalue.py` (new, ~200 lines).
   - Gids: `GID_EVALUE_ESTIMATE = "cleverly-evalue-estimate"`, `GID_EVALUE_LIMIT =
     "cleverly-evalue-limit"`, `GID_EVALUE_MARK = "cleverly-evalue-mark"`, `GID_EVALUE_LABEL =
     "cleverly-evalue-label"`; reuse `_confounding.GID_DIAGONAL` for the diagonal.
   - `_thresholds(data) -> tuple[float, float, bool]` (point threshold, limit threshold, below-null
     flag): the fold and the per-arm root only.
   - `_check_consistent(data, t, t_limit)`: the guard of section 1, separate so a mutation of the
     fold is seen by the guard.
   - `bounding_factor(x, y)` and `partner(t, x)`, module-level, so tests and the notebook callback
     check the drawn vertices against a formula written once in tests, not this one.
   - `evalue_curves(data, *, max_strength=None, ax=None) -> Figure`: `_core.figure_for(ax,
     figsize=(5.6, 5.6))` (near square, so the equal-aspect panel fills the width), `_core.style_axes(axis, grid="none")`, curves in `PALETTE[0]` and
     `PALETTE[1]`, diagonal in `_core.REFERENCE` dotted, marks and direct labels in `_core.INK`
     with a white edge, `axis.set_aspect("equal")`, limits `(1, M)`, `_confounding._header(axis,
     title, subtitle, share)` (it wraps the subtitle and calls `_core.header`), `_core.add_notes`.
   - Curve sampling: 400 points on `x ∈ [t (M − 1) / (M − t), M]`, so every vertex is inside the
     box and `y` is computed, never clipped.
2. `src/cleverly/plotting/_confounding.py`
   - `confounding` L1385-L1394: add `if isinstance(obj, EValue): return evalue_curves(obj,
     **kwargs)` (import `EValue` from `..sensitivity`, as the other two), the `CandidateReports`
     redirect, and the new `TypeError` text (prefix kept).
   - Docstring L1310-L1383: first paragraph adds the E-value sentence; `obj : SensitivityContour,
     SimulatedConfoundingResult or EValue`; `**kwargs` "For an E-value: `max_strength=` and
     `ax=`"; Notes adds what the E-value notes hold; See Also adds `cleverly.sensitivity.evalue :
     Build the E-values of an estimate and its limit.` The doctest stays the contour.
   - Module docstring L1-L17: "Three analyses", with the E-value bullet (the level sets of the
     bounding factor at the stored risk ratio and limit; no sampling error is drawn).
3. `src/cleverly/sensitivity/evalue.py` `EValue`: add `plot(self, **kwargs)` after `summary`
   (L348-L364) forwarding to `cleverly.plotting.confounding(self, **kwargs)` (local import, as
   `_objects.py` L353 does). numpydoc: `**kwargs` "Passed to
   :func:`cleverly.plotting.confounding`: `max_strength=`, `ax=` and the formatting keywords
   `title=`, `subtitle=`, `xlabel=`, `ylabel=`, `legend=` and `figsize=`."; Returns `Figure`; an
   Examples block (fast tier, explicit learners, `make_linear_ate(n=200, seed=0)`,
   `matplotlib.use("Agg")`, check the title, `plt.close(fig)`).
4. `src/cleverly/plotting/__init__.py`: no new name; the module table row for `confounding`
   stays ("how strong would hidden confounding need to be?").

No change to `EValue` fields, `evalue()`, the capability rows, saved artifacts or serialization.

## 4. Tests

New `tests/unit/test_plotting_evalue.py` (`xdist_group("plotting_evalue")`), fixtures: the
`make_linear_ate(n=300, seed=1)` ATE fit and its outcome-negated twin (as
`test_plotting_confounding.py` L48-L78), and the CDE fit `fit_cde(binary_cde_frame(), ("ate",
"rr", "or", "ey1", "ey0"))[0.0]` (a `TMLEResultSet` keyed by level) from `tests/unit/_direct_effect_support.py`. Each test writes its own
`B(x, y) = x y / (x + y − 1)`.

Exact-law witnesses:

1. Every vertex of the estimate curve satisfies `B(x, y) = r*` to relative 1e-9; every vertex of
   the limit curve `B(x, y) = l*`; the marks sit at `(point, point)` and `(limit, limit)`.
2. Trade-off witness independent of the code's formula: an `EValue` with risk ratio 2 (built with
   `dataclasses.replace` on the ATE fit's E-value, `point = evalue_from_rr(2)`, interval
   `(1.5, 2.5)`, `limit = evalue_from_rr(1.5)`): the drawn estimate curve, interpolated between
   its vertices (tolerance 1e-3), passes through `(3, 4)` and `(4, 3)` (`validation-methods.md` L2444-L2445) and the mark at 3.414.
3. Per-arm witness on the CDE fit: vertices satisfy `B(x, y)² = r*`, the marks lie on the curves.
   Finite-law witness: `SKEWED_LAW` of `test_evalue_part_g.py` L127 (observed ratio 0.164 /
   0.0232 ≈ 7.07, pure bias; arm associations 5 and 9, outcome association 9). Build a per-arm
   `EValue` by `replace` on the CDE E-value with `risk_ratio = SKEWED_LAW.bias`,
   `point = evalue_from_rr(sqrt(bias))` and a consistent limit. The law's pair `(9, 9)`, which
   bounds both arms, lies on or beyond the drawn per-arm curve (`B(9, 9) = 4.76 ≥ sqrt(7.07) =
   2.66`), and a single-factor curve at 7.07 would put it inside (`4.76 < 7.07`), so a figure
   without the square root would say this law cannot explain its own ratio away.
4. Below-null witness on the negated fit: `r < 1`, the vertices satisfy `B = 1/r`, the limit reads
   `risk_ratio_ci[1]`, and the below-null note is present.

Guards that can vanish at the truth, each with a nonzero witness or mutation control:

- **Per-arm square root**: mutation control. Monkeypatch `_evalue._thresholds` (the fold only,
  not `_check_consistent`) to drop the square root; the CDE figure must then refuse with the "after the per-arm square root" `ValueError`
  (the guard sees the mismatch). Witness 3 is the positive side.
- **Reciprocal below the null**: mutation control. Drop the fold; the negated fit must refuse with
  the mismatch `ValueError`. Witness 4 is the positive side.
- **Side of the limit**: on the negated fit, a mutation that reads `risk_ratio_ci[0]` refuses
  (mismatch), and the unmutated figure draws.
- **Limit curve omitted at the null**: `replace(e, risk_ratio_ci=(0.9, hi), limit=1.0)` draws no
  `GID_EVALUE_LIMIT` artist and records the limit-not-drawn note; the unmodified E-value
  (limit 2.67) draws one (nonzero witness). Real fits with limit 1 (`constant_fold`,
  `drtmle+constant_pair`, `few_clusters`, ...) are covered by the per-kind matrix test.
- **Consistency guard**: `replace(e, point=e.point + 0.1)` refuses with the exact `ValueError`;
  same for `limit`.
- **Point at the null**: `replace(e, risk_ratio=1.0, risk_ratio_ci=(0.8, 1.2), point=1.0,
  limit=1.0)` refuses with the `CapabilityError` and `refusal.reason is INVALID_DECLARATION`; a
  `nan` point refuses the same way.
- **max_strength**: `max_strength = point − 0.01` refuses; `max_strength = 10` sets the limits to
  `(1, 10)` and every vertex stays inside.
- **Notes**: on the CDE fit the notes include the per-arm curve text, every summary note text
  (`experimental`, `limits_descriptive`, `per_arm_conditions`), and `limit_reading.sentence`; on
  the ATE fit none of `experimental` or the descriptive sentence appear (mutation: `replace` the
  support to an experimental `Support` and the note appears). A DR-TMLE estimated-mechanism
  E-value (the `drtmle+constant_pair` sweep kind) shows the linear-remainder sentence in the
  notes.

Conventions:

- `assert_style`, `assert_text_inside` (`_plotting_checks.py`), `assert_no_note_text`,
  `assert_short_title`; PNG render; `ax=` draws on the caller's axes; `title=`, `xlabel=`,
  `ylabel=` and `legend="right"` apply; `EValue.plot()` and `confounding(e)` draw the same artists
  (dispatch test, as `TestContour.test_dispatch` L343); the axis words switch on `bias_factor`.
- `tests/unit/test_plotting_result_matrix.py`:
  - `OTHER_INPUTS["confounding"]` becomes "takes an omitted-variable contour, a
    simulated-confounding surface or an E-value" (the current "an omitted-variable bound or a
    benchmark" is stale). In passing, `NOT_FITS["SimulatedConfoundingResult"]` says
    "confounding() draws it" (today "sensitivity() draws it", which is wrong).
  - New `test_the_evalue_figure_draws_on_every_kind_that_reports_one`, parametrized over the
    `KINDS` whose `must_run` holds `"evalue"`: build the kind, call
    `result.sensitivity.evalue(**sweep_arguments(result, kind.arguments).get("evalue", {}))`,
    and require `plotting.confounding(...)` to return a `Figure` with no `GID_EVALUE_LIMIT`
    artist where `limit == 1` and one otherwise. On the four `variable_importance*` kinds the
    call returns a `CandidateReports`: pin the `API_REDIRECTION` refusal and draw each
    candidate's `EValue`.
  - `tests/unit/test_projection_composition_operations.py:100` pins the prefix
    "confounding() takes a SensitivityContour"; the new `TypeError` keeps it.
  - No `EXPECTED` or `FAMILIES` entry: `confounding` is not in `PLOTS` (it takes no fitted
    result), and no result family is added.
- `tests/unit/_capability_sweep_support.py`: no new `KINDS`; the part adds no fit.
- Doctest of `EValue.plot` runs in the fast tier.

## 5. Studies

None. The figure computes no estimator, interval or coverage claim: it draws a deterministic
function (the level sets of the bounding factor) of numbers `evalue()` already reports, and the
limit curve inherits the existing limit reading and its registered or descriptive status
(`evalue-limit-coverage`, unchanged). No result-determining code moves, so no study is
regenerated and no manifest changes. CPU-h budget: 0.

## 6. Plots and assessment

| object / call | status | test |
| --- | --- | --- |
| `confounding(EValue)` | supported (new) | `test_plotting_evalue.py`; matrix test over `KINDS` with `evalue` |
| `EValue.plot()` | supported (new) | dispatch test; doctest |
| `confounding(EValue)` at a point E-value ≤ 1 or `nan` | refused, `CapabilityError`, `INVALID_DECLARATION`, text in section 1 | `test_plotting_evalue.py` |
| `confounding(EValue)` on an edited object or with a bad `max_strength` | refused, `ValueError`, text in section 1 | `test_plotting_evalue.py` |
| `confounding(CandidateReports)` of E-values | refused, `CapabilityError`, `API_REDIRECTION`, text in section 1 | matrix per-kind test |
| `forest`, `curve`, `influence`, `overlap`, `weights`, `balance`, `learners`, `calibration`, `repeats`, `bootstrap` | unchanged: they take fitted results, and no fit changes | matrix as today |
| `sensitivity`, `targeting`, `zipper` | unchanged: an `EValue` is not their input; passing one keeps their own `TypeError` | none new |
| `confounding(SensitivityContour)`, `confounding(SimulatedConfoundingResult)` | unchanged | `test_plotting_confounding.py` as today |
| `evalue()`, the capability rows, `assess()`, refutation, validation and the other sensitivity operations | unchanged: no fit, option or result changes | none new |

`KINDS`: no additions. Matrix: the `OTHER_INPUTS` wording, the `NOT_FITS` wording fix, and the
new per-kind E-value test. No owned exemption is needed.

## 7. Docs

- `docs/api/plotting.md` L61-L64: "`SensitivityContour.plot()`, `SimulatedConfoundingResult.plot()`
  and `EValue.plot()` call `confounding`." Add one sentence: an E-value's figure draws the pairs of
  confounder strengths that would explain the estimate, or its interval limit, away.
- `docs/technical-reference/validation-methods.md`, "E-value" section after L2446: a short
  paragraph, "The figure": the level sets `B(x, y) = RR` for the estimate and for the limit
  nearest the null, the E-value as their diagonal point, the reciprocal below the null, no
  sampling error drawn; and in "Controlled direct effect" (after L2534) one sentence that the
  figure draws the slice where both arms share one pair, so the product is `B(x, y)²`.
  Statistician reader, formulas stay.
- `docs/user-guide/results-assessment.md` after L582: one or two sentences for the data scientist:
  `evalue.plot()` draws the pairs of strengths (how much likelier the hidden factor makes the
  treatment, and the outcome) that would explain the estimate away, with the E-value where the two
  are equal; link `../api/plotting.md`. No refusal list copied.
- Docstrings: `confounding`, `_confounding` module, `EValue.plot` (section 3). numpydoc
  `name : type` form; See Also entries with descriptions.
- `docs/examples/plots.ipynb`:
  - `setup`: remove `from cleverly.plotting import _core`.
  - `evalue`: keep the prints (d, the risk ratio and limit, both E-values); replace the
    `partner_strength` function and the hand-drawn block with
    `evalue_fig = evalue.plot(xlabel="Confounder's link to the offer (risk ratio, converted)",
    ylabel="Confounder's link to the score (risk ratio, converted)")`. The page keeps its words
    "link to the offer/score".
  - `evalue-reading`: drop "The notebook draws this figure itself."; name the call once
    (`evalue.plot()` draws it); the rest stays true (curves, dots at 2.38 and 2.22, the
    conversion). The section heading stays the question.
  - Callback `_check_evalue` (`tutorial_semantics/plots.py` L89-L108): read the two curves by
    gid from `namespace["evalue_fig"]`, check `B(x, y) = ratio` on their vertices with its own
    formula, keep the closed-form E-value checks and the below/above-curve pair checks (now
    against the callback's own `partner`), and assert the new default title
    `Confounding that could explain the estimate away`.
  - Procedure (`example-notebooks.md` L395-L440): `ruff format`, `ruff check`,
    `python scripts/execute_notebook.py docs/examples/plots.ipynb`, read the outputs,
    `--check`, the line-ending check, `python -m tests.prose --path docs/examples/plots.ipynb`,
    `pytest tests/unit/test_documentation_runtime.py -k plots` and `-k plots -m slow`, the link
    test. Only the `evalue` cell's figure output changes.
- Prose ledger: `python -m tests.prose`, judge findings, `--update`, `accepted:` reasons in
  `tests/prose-report.md`; `nox -s docs` (the `-W` build reads the new docstrings).
- `docs/roadmap.md`: none (no item tracks this figure; X123 lives in the plans).

## 8. Order of work

1. `_evalue.py` and its unit tests (witnesses and mutation controls first).
2. `confounding` dispatch, docstrings, `EValue.plot` with doctest.
3. Matrix edits and the per-kind test.
4. Notebook cell, callback, re-execution and `--check`.
5. API, technical-reference and user-guide sentences; prose ledger; `nox -s docs`; fast suite
   `pytest -q -n auto --dist loadgroup`.

No dependency on other X123 parts. PL-M1 can land before or after; if PL-M1 lands first and
makes the contour the section's main figure, this cell stays as the "rough second view" it
describes.

## 9. Open questions

1. **Public name: `confounding(EValue)` or a new `plotting.evalue`?** Recommend dispatch through
   `confounding`: same question in the module table, the review's suggested route, and no new
   name in `__all__` or the matrix meta tests.
2. **Draw the per-arm slice or refuse it on a controlled direct effect?** Recommend draw, with the
   slice stated in the notes: it is exact under its restriction and is the same restriction the
   shipped per-arm E-value uses on its diagonal.
3. **Mark a descriptive limit in the figure (e.g. a dashed limit curve)?** Recommend no: the
   package rule is that the figure carries no notes and a descriptive interval is said in
   `notes()`, as `sensitivity()` does; the key keeps one style per series.
4. **Shade the region beyond the estimate curve?** Recommend no: two curves and the diagonal read
   cleanly, and shading would suggest that a confounder there does explain the estimate away,
   which the bound does not say ("may").
5. **Default range.** Recommend `max(3, ceil(2·point))` with `max_strength=` to override; a log
   axis only if a reviewer finds a common case where the linear range fails.
6. **Cite VanderWeele and Ding (2017) or Mathur et al. (2018) for the figure?** Recommend not
   until the local research thread reads them first-hand; Ding and VanderWeele (2016) Result 1
   carries the curve.
