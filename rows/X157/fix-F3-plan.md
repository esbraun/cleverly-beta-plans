# X157-F3 and F10 fix plan, rev 3: incremental support rows cover only the tilt range their studies measured

Findings: [X157-F3](../../external-review/library-audit-2026-12-06/findings/X157-F3.md) and
[X157-F10](../../external-review/library-audit-2026-12-06/findings/X157-F10.md) (blockers).
Reviews: [review 1](fix-F3-plan-review-1.md) (revise), [review 2](fix-F3-plan-review-2.md)
(approve with changes, folded in).
Branch: cleverly-tmle `claude/x157-f3-factor-range` from main `bcaa3232`. Study moved: none.

## Problem

No support key carries the size of an odds tilt, so `Incremental(1000)` matches T23 and reads
`supported`, though every incremental study fits tilts whose factors differ by at most 4. The
clever covariate of a tilt is bounded by the ratio of its largest to its smallest level factor
(`IncrementalSupport.guaranteed`); finite-sample behaviour grows worse with that ratio (smoke at
delta = 1000, weak overlap: coverage 0.875, SE/SD 0.83).

## The measure

The **tilt ratio** of one incremental intervention is max / min of its level factors, with 1 for
every level it leaves alone. Scalar `Incremental(d)` on a binary treatment: max(d, 1/d). A dict
`{"mid": 2, "low": 0.5}` on three levels: 2 / 0.5 = 4. A longitudinal regimen: the largest ratio
over its tilt nodes (static or other nodes add nothing). A fit's tilt ratio is the largest over
the interventions it reports. `Incremental(1.0)` has ratio 1.

## Measured range of each row (study constants, read at main)

| rows | study | factors | ratio |
| --- | --- | --- | --- |
| T15 | canonical-stratified-incremental-msm | 0.5, 1, 2 (`stratified_alternating_law.DELTAS`) | 2 |
| T23 | incremental-interventions | 0.5, 1, 2 (`discrete_law.IPSI_DELTAS`) | 2 |
| T31.incremental | known-treatment-mechanism | 2 (`known_mechanism_law.DELTA`) | 2 |
| T35.* | categorical-incremental | T_a {mid 2, low 0.5}, T_b {low 0.25} | 4 |
| G33.* | longitudinal-incremental | 0.5, 1, 2; `per_node` (2, 0.5, 1.5) | 2 |
| G34.* | longitudinal-incremental-dropout | 0.5, 1, 2 | 2 |
| G37.* | longitudinal-repeated-ipsi | 0.5, 1, 2 | 2 |
| G43.* | categorical-incremental | T_a, T_b | 4 |
| G44.law_i | longitudinal-repeated-crossfit | `discrete_law_longitudinal_incremental.DELTAS` | 2 |
| G29.g1, G29.g2_g5 | parametric g-formula | 2 (`canonical_parametric_gformula.py:214, 225`) | 2 |
| mediation incremental (`MEDIATION_MEASURED`) | mediation-incremental | 0.5, 2 (`_mediation_incremental_law.DELTAS`) | 2 |
| G10.rr_tilt (F10) | longitudinal-mtp | `RiskRatioTilt(0.25)` | delta in [0.25, 1] |

G33.cross_fitted takes 2: no mechanism limits one kind by ratio, and its `nine_tilts` band cell on
geomspace(0.25, 4) measured a superset grid whose pointwise reading is an expected-fail control.
`BAND_CELLS["G33.cross_fitted"]` keeps the cell, with a comment, and `test_band_cell_mapping.py`'s
docstring notes this one cell. The `RiskRatioTilt` delta is not a max/min ratio: its policy ratio
1 + (1 - delta) g1/g0 grows as delta falls, so [0.25, 1] is no harder than the measured 0.25, and
delta > 1 is another branch of the map, never run.

## Mechanism

1. `SupportKey` options gain `tilt_ratio` (a float) on a fit with an incremental tilt: point keys
   (`point_key`, from `estimator.incremental`) and longitudinal keys (a `tilt_ratio` argument of
   the longitudinal key function, computed by its callers from the regimens' tilt nodes, emitted
   only when a regimen has a tilt node). A longitudinal fit with a `RiskRatioTilt` node carries
   `rr_delta = (min, max)` over every `RiskRatioTilt` in every regimen, a categorical component
   of a `JointPolicy` included. Point keys emit no `rr_delta` (family P8 has no row).
2. `point_row` and `long_row` take `tilt_ratio: float | None` (and `long_row` an `rr_delta`
   range); every row in the table above declares its measured value.
3. One predicate `_option_covered(name, fit, row)` decides coverage for `differing_axes` and
   `_named_axis`: `tilt_ratio` as `fit <= row * (1 + 1e-9)`; `rr_delta` as
   `row_min * (1 - 1e-9) <= fit_min` and `fit_max <= row_max * (1 + 1e-9)`; every other option by equality. A fit with the option against a row without
   it, or the reverse, differs. Docstrings of `SupportKey.options` and `differing_axes` say so.
4. `support_for` (`_support.py` near :2853): when the nearest row differs on `tilt_ratio` or
   `rr_delta` and both the fit's key and that row's key hold the option, the reasons gain one
   sentence after the "differing on ...." sentence (whose `differing on ([^.]*)\.` pattern
   `plain_support_reason` reads, `_summary/_estimates.py:141-149`), numbers formatted `:g`: "The fit's tilts reach a factor ratio of X; the
   nearest row's study measured ratios up to Y." (for `rr_delta`: "deltas from A to B").
5. Mediation: `mediation_support` (`estimators/mediation.py:190-275`) has no `SupportKey`; it takes
   `tilt_ratio: float | None = None`, applied only when `functional == "incremental"` (static
   callers and the doctest at :236 unchanged). The ratio is `max(d, 1/d)` over `_deltas` (:848-854,
   `factors[1] / factors[0]`), passed to both scale calls at :1226, compared with a measured
   maximum of 2 kept beside `MEDIATION_MEASURED`; outside, it reads experimental with a sentence
   naming the `mediation-incremental` study's measured range.
6. One helper computes the ratio (`interventions/incremental.py`, `tilt_ratio(intervention,
   levels)`), shared by the point, longitudinal and mediation paths.

## Tests (witnesses that fail if the gate is removed or weakened)

- Point, T23: `Incremental(2.0)`, `Incremental(0.5)` and `Incremental(1.5)` read T23 (1.5 is below
  the limit, so it flips if coverage becomes equality); `Incremental(2.01)`, `Incremental(0.4)`
  (catches a missing 1/delta) and `Incremental(1000.0)` read experimental with the reason sentence;
  `incremental=[1.5, 3]` reads experimental (largest tilt used). T31.incremental at 2 in, 3 out.
- T35: T_a in; `{"mid": 5, "low": 5}` out (catches a missing 1 for the unnamed level);
  `{"high": 8, "mid": 8, "low": 4}` in (ratio ignores scale); 4.01 out.
- Longitudinal: (1.5, 1.5, 1.5) reads G33 and G37; (1, 1, 3) out (largest node used);
  `tilt_then_static` reads G33 (static nodes skipped); G43 at 4 in, 5 out; G34.msm over (0.5, 3)
  out; G29 at 2 in, 3 out.
- `RiskRatioTilt`: 0.25, 0.5 and a mixed (0.5, 1.0) read G10.rr_tilt; 0.2, 2.0 and a mixed
  (0.25, 2.0) out (catches a check of the min alone).
- Mediation: 1.5 and 2 in, 3 and 0.4 out (catches a missing 1/delta).
- The reason: one test on `plain_support_reason` output for an out-of-range T23 fit.
- The user route: `CausalStudy(...).estimate(IncrementalMean(...))` and `IncrementalEffect` at
  factor 5, point and longitudinal, read experimental.
- The row-table tests (`tests/unit/test_support_rows*.py`, `tests/studies/support_cases.py`) still
  find each row's registered cells and no two rows matching one fit.

## Docs

State the measured range where the conditions are stated: `point-treatment-tmle.md` (near
:3365-3393), `longitudinal-tmle.md` (near :3728 and its IPSI limits), `mediation.md` (:24, :271,
"delta adds no positivity condition"), `evidence.md` (:67, :68, :596, :656),
`natural-extension-verdicts.md` (:65, row ae), `user-guide/policies.md` (:228-249), and the
method-evidence pages for the incremental, stratified incremental MSM, categorical incremental,
longitudinal incremental (and dropout), repeated-outcome IPSI, repeated cross-fitting, incremental
mediation, known mechanism, parametric g-formula and longitudinal MTP studies. No generated
table regenerates. Run `python -m tests.docs_impact`. No study regenerates (a label change only).
