# X286 plan: limit missingness tilt validation to the measured shifts and level

Rev 1, 2026-12-23

Code is cited at cleverly-tmle main `8777b6397e22`. Finding: [scope.md](scope.md) (EFA-103).

## 0. Sources read

No paper is needed: the row changes what the evidence registry claims, not an estimator. Read
first-hand: the audit finding and its challenge (scope.md links), the study page
`docs/technical-reference/method-evidence/missingness-tilt.md`, its module
`tests/studies/missingness_tilt_inference.py` (`GAMMAS = (-1.0, 1.0, 2.0)`, line 126), its law, the
manifest (`margins.alpha` 0.05), and the X176-F1 fix (cleverly-tmle #1039), which solved the same
fault for the marginal bounds.

**Confirmed on main.** `probes/repro.py` fits the study's in-sample scenario at n = 4,000. At 95%, the
ATE reading is L2 and licensed for a singleton gamma of 1, 5 and -2, for the unsorted sweep and for
the default grid, with no warning in the summary or the figure. `arm_gamma` of either direction reads
descriptive.

Cause: `missingness_tilt` resolves one reading per estimand (`sensitivity/missingness.py:596-600`), and
`_tilt_reading` (`:637-700`) hands the registry neither gamma nor the level. `_tilt_rows`
(`validation/_interpretation.py:2778`) names both only in its sentence and cell ids.

## 1. Scope

**Ships.** One reading per (estimand, nonzero gamma) at the fit's confidence level. A tilted interval is
licensed only when the fit is covered as today, gamma lies in [-1, 2], and the level is 95%. Everything
else keeps its numbers and reads descriptive, by name, in the short and full summary, the figure's notes
and the combined report's tipping row.

| request | reading |
| --- | --- |
| gamma = 0 | none: the row is the fit's own estimate, and its support label applies |
| -1, 1, 2 at 95% | licensed (measured) |
| other nonzero gamma in (-1, 2) at 95% | licensed by interpolation (section 2) |
| below -1 or above 2, so -2 and -1.5 of the default grid | descriptive |
| any nonzero gamma at another level | descriptive |
| any `arm_gamma`, equal multipliers included | descriptive, as today (`+arm_direction` has no row) |
| `atc`, `or`, `paf`, continuous outcome, and every fit outside the row today | descriptive, as today |

**Out of scope.**
- The default grid, every estimate, standard error and limit, and `to_frame()` columns do not change.
- The status column in exports is X282's. This row gives X282 the per-row reading to export, and
  records that in X282's scope.
- The level fault in the sibling instruments (`msm_bound_limit`, `ovb_limit`, `evalue_limit`), which also
  resolve without the level. It is a confirmed defect outside this row's cells, so it takes its own row
  (section 8). It is not folded in because the studies measured different levels: the learned-rule
  `ovb_limit` cells read each one-sided limit at 0.975 (`_learned_rule_ovb_limits_law.py:123-125`) while
  the package default is 0.95, so binding them changes licensed output at default settings and needs its
  own decision.

## 2. Theory

The estimand, influence curve and estimator do not change. The linear-remainder check is unaffected:
no interval is added, and no reduced regression on an estimated index is involved.

**Why the range between the cells is licensed.** At each fixed gamma the targeted tilt solves the
efficient influence curve of its own functional, so the interval is pointwise valid under the row's
nuisance conditions at every gamma. That argument holds outside the range too, so it cannot choose the
range. What the range needs is evidence that the finite-sample approximation is no worse between the
cells than at them. On the study law this is computable without simulation. The influence curve is
analytic in gamma, and `probes/drivers.py` enumerates its skewness and excess kurtosis exactly, for all
seven targets, unweighted and weighted, on a grid of 0.05 over [-1, 2]:

- the excess kurtosis never exceeds its largest value at -1, 1 and 2;
- the absolute skewness exceeds that value for two targets only, by under 5%: `att` (0.611 at 0.05
  against 0.585) and `par` (0.582 at 0.55 against 0.571).

So the measured cells hold the worst cases of the range, including the values next to zero, where the
interval tends to the fit's own. This mirrors the marginal bounds, whose row covers the values between
its two anchors (`validation-methods.md`, "Confidence limits").

**Why nothing outside it is licensed.** Above 2 the same quantities grow fast: the ATE's excess kurtosis
is 8.9 at 2, 42 at 3 and 1,332 at 5. Below -1 they move little on this law (`ey0` 12.6 at -1, 13.3 at
-2), but no cell bounds that side, the sign symmetry that would carry +2 to -2 does not hold on a law
whose outcome is not centred, and X176-F1 set the rule that a larger range needs cells.

**Why only 95%.** Coverage at 95% and an SE ratio near 1 do not determine the coverage at 80% or 99%,
which depends on the shape of the studentized estimate at other quantiles. The interval's scale
(range-logit, MOVER) also depends on the level.

## 3. Code

**`src/cleverly/validation/_interpretation.py`**
- `FitConfiguration`: add `tilt: float | None = None` (the nonzero gamma of the interval that asks) and
  `level: float | None = None` (its confidence level). `None` where the question is about neither, as
  `strength` does (`:297`).
- `CalibrationScope`: add `tilt_range: tuple[float, float] | None = None` and
  `levels: frozenset[float] | None = None` (in the `_frozen` list). On a restricted axis, `None` in the
  fit is outside. The range is signed and closed.
- Rounding: a value that differs from a range end or a level by rounding only counts as equal
  (absolute 1e-9). `1 - 0.05` and a `linspace` end must match.
- Mirror both axes in `mismatches`, `plain_mismatches` (same order), `describe`, `plain_scope` and the
  docstrings. Print gammas and levels with `distinct_texts`, so that 2.0000001 never prints as "2
  (above 2)".
- `_tilt_rows`: `tilt_range=(min(_TILT_GAMMAS), max(_TILT_GAMMAS))`, `levels=frozenset({0.95})`. The
  sentence keeps the three measured values and adds that the values between them rest on the pointwise
  theory and the exact shape check, not on a measurement, and that a gamma outside -1 to 2 or another
  level is not covered. `_TILT_THEORY` says the same.

**`src/cleverly/sensitivity/missingness.py`**
- Replace `_tilt_reading` by a function that builds the rule and the fit configuration once per target
  and resolves once per distinct nonzero gamma, with `replace(fit, tilt=gamma, level=level)`. The level
  is `1 - result.config.alpha_sig`, the one source `_tilt_targeting.py:624` builds the limits from.
- `missingness_tilt` passes one reading per (estimand, nonzero gamma), in row order.
- `tipping_interval_reading(result, estimand, gamma, *, directed=False)`: the reading of the limit at
  `gamma`; `None` at zero, where the limit is the fit's own.

**`src/cleverly/sensitivity/_objects.py`, `MissingnessTilt`**
- `readings`: tuple of `(estimand, gamma, Resolution)`.
- `descriptive`: the `(estimand, gamma)` pairs whose interval no study licenses, in row order. It stays
  empty exactly when every tilted interval is licensed, so `if tilt.descriptive:` keeps its meaning.
- `studied_gammas`: `(estimand, (low, high))` pairs for the estimands whose fit and level a row covers,
  read from the registry as `MarginalSensitivityBounds.studied_gamma` is
  (`sensitivity/marginal.py:1665-1677`). The summary uses it to tell "this gamma" from "this fit".
- No compatibility code for old objects (CLAUDE.md, Compatibility).

**`src/cleverly/sensitivity/_summaries.py`, `tilt_summary`** (`:1398-1413`). Each descriptive estimand
gets the first cause that applies, and estimands with the same cause and gammas share one note:
1. the fit or estimand is outside every row: today's `limits_descriptive` text, unchanged, so the
   notebooks' output does not move;
2. the level: a new `limits_descriptive_level` warning that names the requested level and says the study
   of this kind of fit measured 95% intervals only;
3. gamma: a new `tilt_descriptive_gamma` warning that lists the descriptive gammas and says the study
   measured gamma -1, 1 and 2 and covers the values between them.

To separate 1 from 2, resolve the rule once at a covered gamma and level; do not parse sentences. Full
detail prints each distinct evidence sentence once per estimand, with the gammas it applies to. The new
codes and texts join `_summary/vocabulary.py` beside `limits_descriptive_gamma` (`:4501`, `:4868`).

**`src/cleverly/plotting/_sensitivity.py`.** The figure copies the summary's warnings (`:67-72`, `:500`),
so it carries the new notes without a code change. Its note must be about the estimand it draws: a
warning about other estimands only is left out.

**`src/cleverly/assessment.py`, `_tipping_item`** (`:6024-6052`), with `use_ci=True`:
- a crossing: read the limit at the returned gamma. The search runs outward from zero, so a crossing
  inside [-1, 2] rests on licensed limits only;
- no crossing: the claim reads limits over the whole search, so read both ends and say that the limits
  outside gamma -1 to 2 are descriptive when either end is;
- a returned zero is the fit's own interval and adds nothing.
`_missingness_item` states point movements and no limit, so it does not change.

## 4. Tests

In `tests/unit/test_missingness_tilt_interval_registry.py`, on the module's cached study fits:

1. **Requests of the scope.** Singletons -2, 5 and 1; unsorted (5, -2, 1); the default grid; gamma 0
   alone; an 80% fit at 1; `arm_gamma` equal, treated only and reversed. Assert the exact
   `descriptive` pairs, and that a pair's reading does not depend on what else the grid holds.
2. **Measured positives kept.** Every rule and target of the study is licensed at each of its gammas at
   95% (the weighted scenario at n = 4,000, as today).
3. **Sign and boundary witnesses.** -1 and 2 licensed; -1.001 and 2.001 not; -2 not although +2 is, which
   fails an absolute-value cutoff; ends built with `linspace` and a level built as `1 - alpha` licensed.
4. **Mutation controls.** Dropping `tilt_range`, dropping `levels`, or replacing the range by its
   absolute value each makes a named assertion of 1 or 3 fail.
5. **Containment.** The registered range equals the smallest and largest `study.GAMMAS`, the level equals
   one minus the manifest's `margins.alpha`, and every rule cites passing cells at both ends.
6. **Interpolation witness.** Put the exact shape calculation of `probes/drivers.py` in the test. Assert
   that inside the range the excess kurtosis stays at or below the anchors' maximum and the absolute
   skewness within 5% of it, for every target and both weightings. Control: at gamma 5 the
   unweighted ATE exceeds the anchors tenfold. Check the enumerated SD against `law.efficiency_sd`.
7. **Numbers unchanged.** `to_frame()` equals the frame the same calls give with the registry emptied.

Elsewhere:
- `test_missingness_tilt_targeted.py:632`: the tipping reading at a gamma inside and outside the range, a
  `None` result, a zero result, and the point search as control.
- `test_missingness_tilt_inference_design.py:346-371`: the readings now carry gamma.
- `test_sensitivity_summaries.py`: each new note's code and text; one summary with two estimands of
  different causes; short and full detail; the full detail prints a sentence once.
- Figure notes for a gamma cause, a level cause, a covered grid (empty), and a figure of a covered
  estimand beside an uncovered one (no note).
- Save and load a result and pickle the tilt: readings and `descriptive` survive.
- Every other registry test must pass unedited, which shows that the new axes bind no other row.

## 5. Studies

None. The registry narrows and no fitted number changes, so no registered result is in doubt and none
reruns. The manifest, artifacts, thresholds and seeds are untouched.

## 6. Plots and assessment

No estimator, engine, target, option or support key is added, so `KINDS` and the plot matrix do not
change.

| operation | answer |
| --- | --- |
| `sensitivity` plot of a tilt | supported; notes change (section 4) |
| `sensitivity.missingness()` | supported; readings change |
| `tipping_gamma()` | value unchanged; the report row's qualification changes. The function returns a number, so its docstring says which gammas are covered |
| every other plot, refutation, validation and sensitivity operation | unchanged: none reads the tilt's registry rows |

## 7. Docs

- `docs/technical-reference/validation-methods.md`, "Targeted missingness tilt": the range, the
  interpolation argument with its figures, the level, and the per-row reading.
- `docs/technical-reference/method-evidence/missingness-tilt.md`: "Result" and "Limitations" (prose
  only; the generated tables stay).
- `docs/user-guide/sensitivity.md`, "When outcomes are missing": the study covers 95% intervals for gamma
  from -1 to 2, and the default grid's -2 and -1.5 read descriptive.
- Docstrings of `missingness_tilt`, `tipping_gamma`, `MissingnessTilt` and the module.
- Example notebooks use `arm_gamma` throughout, so their output should not move. Confirm it by running
  the tilt cells of `plots`, `population-impact` and `survey-nonresponse`.
- Then `python -m tests.docs_impact`, for whatever else it lists. No roadmap edit: X286 has no entry.

## 8. Order of work and overlap

1. Registry axes and rows, with tests 3 to 6. 2. `missingness.py` and the object. 3. Summary, vocabulary,
   figure and assessment. 4. Docs. One cleverly-tmle PR.

Open PRs, checked file by file on 2026-12-23. None touches `missingness.py`, `_objects.py`'s tilt or
`_interpretation.py`, so X286 waits for none:

| PR | shared file | effect |
| --- | --- | --- |
| 1269 (X238) | `_summaries.py` (E-value), `plotting/_sensitivity.py` (weight-cap curve), `assessment.py`, `vocabulary.py`, `sensitivity.md` | other functions; textual merge |
| 1273 (X239) | none | support labels of point fits only |
| 1277 | `vocabulary.py`, `assessment.py` | other entries; textual merge |
| 1279 | `_tilt_targeting.py` | clustered variance of the tilt. A clustered tilt reads descriptive before and after |

Plans work with this row: open a row for the sibling level fault ("Bind the sensitivity limits of the
bounds and the E-value to the measured confidence level", S1 fix, free), and add to X282's scope that
the export reads `MissingnessTilt.readings` per (estimand, gamma).

## 9. Open questions

1. *License only the three measured gammas?* Recommended no: the exact shape check supports the values
   between them, and the marginal bounds follow the same rule.
2. *Measure -2 and -1.5, so the whole default grid is licensed?* Recommended not here. It is new
   evidence, not part of correcting the claim, and a study can add it later without changing this code.
3. *License other levels from the study's committed draws?* Recommended no. Choosing cells after the data
   are known is not a declared study.
