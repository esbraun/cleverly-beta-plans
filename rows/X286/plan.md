# X286 plan: limit missingness tilt validation to the measured shifts and level

Rev 4, 2026-12-23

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

**Ships.** One reading per (estimand, nonzero gamma) at the fit's confidence level, on a fit the rows
cover today. Everything not licensed keeps its numbers and reads descriptive, by name, in the short and
full summary, the figure's notes and the combined report's tipping row.

| request | reading |
| --- | --- |
| gamma = 0 | none: the row is the fit's own estimate, and its support label applies |
| -1, 1, 2 at 95% | licensed: the study measured these intervals themselves |
| another nonzero gamma in (-1, 2) at 95%, the estimate's label `supported` | licensed by interpolation (section 2) |
| the same gamma, the estimate's label not `supported` | descriptive |
| below -1 or above 2, so -2 and -1.5 of the default grid | descriptive |
| any nonzero gamma at another level | descriptive |
| any `arm_gamma`, equal multipliers included | descriptive, as today (`+arm_direction` has no row) |
| `atc`, `or`, `paf`, continuous outcome, and every fit outside the row today | descriptive, as today |

**Out of scope.**
- The default grid, every estimate, standard error and limit, and `to_frame()` columns do not change.
- The status column in exports is X282's. This row gives X282 the per-row reading to export, and
  records that in X282's scope.
- The level fault in the sibling instruments (`msm_bound_limit`, `ovb_limit`, `evalue_limit`), which also
  resolve without the level. TRACKER.md, "Fixes first", sends a defect found outside a row's own cells to
  the fix table at the rank its harm sets, so it has its own row, X321. The
  learned-rule `ovb_limit` cells read each one-sided limit at 0.975
  (`_learned_rule_ovb_limits_law.py:126`, `:1107`) while the package default is 0.95, so binding them
  changes licensed output at default settings and needs its own decision. The `msm_bound_limit` study
  used the 95% default.

## 2. Theory

The estimand, influence curve and estimator do not change. The linear-remainder check is unaffected:
no interval is added, and no reduced regression on an estimated index is involved.

**Why values between the cells can be licensed.** At each fixed gamma the targeted tilt solves the
efficient influence curve of its own functional, so the interval is pointwise valid under the row's
nuisance conditions. The curve, the update and the interval are smooth in gamma, and cells measured both
ends and one interior value. No registered cell measured another interior value. Two probes looked for a
reason to doubt them and found none:

- *Shape of the influence curve* (`probes/drivers.py`, exact on the study law, all seven targets, both
  weightings, steps of 0.05). Inside the range the excess kurtosis never exceeds its largest value at -1,
  1 and 2. The absolute skewness exceeds it for two unweighted targets, slightly: `att` (0.611 at 0.05
  against 0.585) and `par` (0.582 at 0.55 against 0.571).
- *Coverage and SE ratio on paired draws* (`probes/paired.py`, output in `probes/paired.txt`). The shape
  check cannot see the nuisance remainder, the estimated standard error or the solver, so this probe
  refits: `in_sample` and `natural_course` (1,500 fits each, n = 1,000), `cross_fit` (900, n = 1,000) and
  `weighted` (900, n = 4,000), each read at -1, -0.5, -0.25, 0.25, 0.5, 1, 1.5 and 2 off the same fit.
  Across the 18 scenario and target pairs, no interior coverage falls more than 0.002 below the lowest
  of the pair's three cells or rises more than 0.008 above the highest, and no interior SE ratio leaves
  their range by more than 0.001. `cv_evaluation` was not probed.

Both use the study's one law. They support the interpolation and are not registered evidence, and the
row's sentence says that the interior was not measured. This is the rule the marginal bounds follow
between their two anchors (`validation-methods.md`, "Confidence limits").

**Why the interior also needs a supported estimate.** As gamma tends to zero the tilted interval tends to
the fit's own. The study has no cell at zero, so that interval's evidence is the estimate's support
label. The label can withhold support: the study's five-target `in_sample` and `cross_fit` fits read
`experimental`, and `natural_course` reads `supported`. A tilt at 0.05 must not read better than the row
at zero beside it, which is the conflict `cap_by_estimate` settles for the learned-rule bounds. The rule
applies to the whole unmeasured interior, because no cell says how far from zero the zero row stops
mattering. The measured gammas keep their licence, which rests on their own cells.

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
- `CalibrationScope`: add `tilts: frozenset[float] | None = None`, the measured gammas, and
  `levels: frozenset[float] | None = None` (both in the `_frozen` list). The scope covers the closed,
  signed range from the smallest to the largest measured tilt. On a restricted axis, `None` in the fit is
  outside.
- Rounding: a value that differs from a range end or a level by rounding only counts as equal
  (absolute 1e-9). `1 - 0.05` and a `linspace` end must match.
- Mirror both axes in `mismatches`, `plain_mismatches` (same order), `describe`, `plain_scope` and the
  docstrings. Print gammas and levels with `distinct_texts`, so that 2.0000001 never prints as "2
  (above 2)".
- `cap_between_cells(reading, support, gamma)`, beside `cap_by_estimate`: a licensed reading at a gamma
  that is not one of its row's `tilts` becomes `L0`, unlicensed, with its own sentence and plain text,
  unless the estimate's label is `supported`. A label that cannot be read counts as not supported. A row
  whose `tilts` is `None` is returned unchanged.
- `_tilt_rows`: `tilts=frozenset(_TILT_GAMMAS)`, `levels=frozenset({0.95})`. The
  sentence keeps the three measured values and adds that the values between them rest on the pointwise
  theory, were not measured, and are covered only when the estimate itself is supported, and that a gamma
  outside -1 to 2 or another level is not covered. `_TILT_THEORY` says the same.

**`src/cleverly/sensitivity/missingness.py`**
- Replace `_tilt_reading` by a function that builds the rule and the fit configuration once per target
  and resolves once per distinct nonzero gamma, with `replace(fit, tilt=gamma, level=level)`, then applies
  `cap_between_cells`. The level
  is `1 - result.config.alpha_sig`, the one source `_tilt_targeting.py:624` builds the limits from.
- `missingness_tilt` passes one reading per (estimand, nonzero gamma), in row order.
- `tipping_interval_reading(result, estimand, tipping, search, *, directed=False)` answers for the span of
  gammas the returned claim covers. `tipping_gamma` returns the crossing nearest zero on either side, so a
  crossing `g` also claims that no limit crosses nearer zero: its span is
  `[max(lower, -|g|), min(upper, |g|)]`. No crossing (`None`) claims the whole search, `[lower, upper]`.
  The reading is the first unlicensed one among the nonzero ends of the span and one unmeasured interior
  gamma, and a licensed one when all three are. That is enough because the covered set is an interval and
  the cap treats every unmeasured gamma alike. A returned zero gives `None`: it reads the fit's own
  interval only.

**`src/cleverly/sensitivity/_objects.py`, `MissingnessTilt`**
- `readings`: tuple of `(estimand, gamma, Resolution)`.
- `descriptive`: the `(estimand, gamma)` pairs whose interval no study licenses, in row order. It stays
  empty exactly when every tilted interval is licensed, so `if tilt.descriptive:` keeps its meaning.
- `studied`: per estimand whose fit a row covers apart from tilt and level, the row's measured gammas and
  levels and whether the estimate is supported; nothing for the other estimands. It is computed when the
  tilt is built, by asking the row's scope with the fit's tilt and level set to covered values, because
  the summary holds the object and not the result. One function computes it for an estimand from the
  result, and the tilt and the tipping row both call it. An axis the row leaves unrestricted keeps the
  fit's own value. The summary derives each cause from it.
- No compatibility code for old objects (CLAUDE.md, Compatibility).

**`src/cleverly/sensitivity/_summaries.py`, `tilt_summary`** (`:1398-1413`). The causes of a descriptive
interval, from `studied`:
1. *Fit or estimand* outside every row (absent from `studied`): today's `limits_descriptive` text,
   unchanged, and no other cause, so the notebooks' output does not move.
2. *Level*: a new `limits_descriptive_level` warning that names the requested level and says the study of
   this kind of fit measured 95% intervals only.
3. *Gamma outside the range*: a new `tilt_descriptive_gamma` warning that lists the gammas and says the
   study measured gamma -1, 1 and 2 only.
4. *Between the cells with an estimate that is not supported*: a new `tilt_descriptive_between` warning
   that lists the gammas and says why.

Causes 2 and 3 both print when both apply, so 80% at gamma 5 does not suggest that 95% would license it.
Cause 4 prints beside cause 2 as well, so 80% at gamma 0.5 with an `experimental` label does not either. One
helper derives the causes from `studied`; the summary, the figure and the tipping row all use it. Estimands
with the same cause and gammas share one note. Full detail prints each distinct evidence sentence once per
estimand, with the gammas it applies to. The new codes and texts join `_summary/vocabulary.py` beside
`limits_descriptive_gamma` (`:4501`, `:4868`).

**`src/cleverly/plotting/_sensitivity.py`.** `_warnings(tilt)` (`:67-72`, used at `:500`) copies every
warning of the summary. For a tilt, build the warnings for the drawn estimand only, from the same helper
the summary uses, so a note about another estimand does not appear.

**`src/cleverly/assessment.py`, `_tipping_item`** (`:6024-6052`), with `use_ci=True`: pass the result
(`None` included) and the search to `tipping_interval_reading`. The three outcomes:
- a zero prints no qualification on any fit, because it reads the fit's own interval (today an uncovered
  fit qualifies it);
- a crossing or no crossing whose reading is licensed prints none;
- any other prints one (today no crossing never does). On a fit outside every row, and for a directed
  search, a crossing keeps today's words, and no crossing says that "the confidence limits the search
  read" are descriptive, for the same reason. Otherwise the text says that the search read limits the
  study does not cover, names the span (never a probed gamma) and gives every cause that holds: the
  level, if it was not measured; the range, if the span leaves [-1, 2]; between the cells, if the
  estimate is not supported and the span holds an unmeasured nonzero gamma inside (-1, 2).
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
4. **Between the cells.** On `in_sample` (label `experimental`) 0.05, 0.5 and 1.5 are descriptive while -1,
   1 and 2 are licensed. On `natural_course` (label `supported`) all six are licensed. Assert the two
   labels first, so a change of labels fails here by name.
   The out-of-range witnesses of 1 and 3 run on `natural_course` too, because on an `experimental` fit the
   cap alone would make them descriptive.
5. **Mutation controls.** Dropping `tilts`, dropping `levels`, replacing the range by its absolute value,
   or removing the cap each makes a named assertion of 1, 3 or 4 fail. The range mutations are asserted on
   the supported fit.
6. **Containment.** The registered tilts equal `study.GAMMAS`, the level equals one minus the manifest's
   `margins.alpha`, and every rule cites passing cells at each registered tilt.
7. **Shape witness.** Put the exact calculation of `probes/drivers.py` in the test. Inside the range the
   excess kurtosis stays at or below the anchors' maximum for every target and both weightings, and the
   skewness exceeds it only for unweighted `att` and `par`, whose excess is pinned at its computed value.
   Control: at gamma 5 the unweighted ATE's kurtosis exceeds the anchors' tenfold. Check the enumerated
   SD against `law.efficiency_sd`.
8. **Numbers unchanged.** Estimates, standard errors and limits of `ate` and `rr` at -2, 1 and 5 equal
   values recorded on main before the change, within a rounding tolerance, and `to_frame()` has the same
   columns.
9. **Other instruments untouched.** Every row of another instrument has `tilts` and `levels` equal to
   `None`.

Existing tests that must change, and how:
- `test_missingness_tilt_interval_registry.py:115-116`: build the base fit with `tilt=1.0, level=0.95`, so
  that the positive control holds and each negative fails on its own axis; add a tilt and a level change
  to the list. Its other `descriptive` assertions become pairs.
- `test_check_summaries.py:240` and `:297`: add both axes to `AXIS_WORDS`, and a case that reaches them.
- `tutorial_semantics/survey_nonresponse.py:360`: `descriptive` becomes pairs.
- `test_missingness_tilt_inference_design.py:346-371`: the readings carry gamma.

Elsewhere:
- `test_missingness_tilt_targeted.py:632`, the tipping reading. The module's fit has 600 rows, below the
  row's 1,000, so use the study's `in_sample` scenario at n = 1,000: fitted for `ate` alone it reads
  `supported`, and with its five targets `experimental`. Assert the labels first.
  - Supported: 0.5 and -0.9 licensed with `search=(-8, 8)`; 1.5 qualified there and licensed with
    `search=(0, 8)`, the control that fails if only the crossing is read; -1.5 and 3 qualified; no
    crossing licensed over (-1, 2) and qualified over the default search; a directed search qualified.
  - Experimental: 0.5 qualified; a crossing at exactly 1 and no crossing over (-1, 2) qualified, the two
    controls that fail if only the ends of the span are read.
  - Zero silent on both, and on the 600-row fit. The point search stays the control without a reading.
  - The report row: the text of each outcome in section 3, `None` and zero included. A crossing at 3 names
    the range alone on the supported fit, and the range and the unmeasured interior on the experimental
    one. At 80%, a crossing at 0.5 names the level, and the interior too on the experimental fit.
- `test_sensitivity_summaries.py`: each new note's code and text; 80% at 1, 80% at 5, 95% at 5, 95% and 80%
  at 0.5 on both labels, and a continuous outcome at 80%; two estimands of different causes; short and full
  detail; the full detail prints a sentence once. Add the three codes to its `T4_CODES`, which does not fail
  when a code is missing.
- Figure notes for a gamma cause, a level cause, a covered grid (empty), an unmeasured gamma beside an
  `experimental` label, and a figure of a covered estimand beside an uncovered one (no note).
- Save and load a result and pickle the tilt: readings and `descriptive` survive.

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
  interpolation argument with its limits, the supported-estimate rule, the level, and the per-row reading.
  "Missingness tilt and tipping gamma" (`:3791`): which searches `use_ci=True` reads as licensed.
- `docs/technical-reference/method-evidence/missingness-tilt.md`: "Result" and "Limitations" (prose
  only; the generated tables stay).
- `docs/user-guide/sensitivity.md`, "When outcomes are missing": the study covers 95% intervals for gamma
  from -1 to 2, the values it did not measure need a supported estimate, and the default grid's -2 and
  -1.5 read descriptive.
- Docstrings of `missingness_tilt`, `tipping_gamma`, `MissingnessTilt` and the module. The one at
  `missingness.py:520-530` says that every parameter reports `plugin_` columns off zero, which is already
  false for the targeted intervals: correct it.
- If `_tilt_reading` is renamed, update `missingness-tilt.md:16`,
  `tests/studies/missingness_tilt_inference.py:16` and `test_missingness_tilt_inference_design.py:346`.
- Example notebooks use `arm_gamma` throughout, so their output should not move. Confirm it by running
  the tilt cells of `plots`, `population-impact` and `survey-nonresponse`.
- Then `python -m tests.docs_impact`, for whatever else it lists. No roadmap edit: X286 has no entry.

## 8. Order of work and overlap

1. Registry axes, cap and rows, with tests 3 to 7 and 9. 2. `missingness.py` and the object. 3. Summary,
   vocabulary, figure and assessment. 4. Docs. One cleverly-tmle PR.

Open PRs, checked file by file on 2026-12-23. None touches `missingness.py`, `_objects.py`'s tilt or
`_interpretation.py`, so X286 waits for none:

| PR | shared file | effect |
| --- | --- | --- |
| 1269 (X238) | `_summaries.py` (E-value), `plotting/_sensitivity.py` (weight-cap curve), `assessment.py`, `vocabulary.py`, `sensitivity.md`, `validation-methods.md` | other functions and sections; textual merge |
| 1273 (X239) | none | moves support labels of point fits, which the cap reads; test 4 asserts the labels it relies on |
| 1267 | `validation-methods.md` | textual merge |
| 1275, 1276, 1278 | none of the source files here | none |
| 1277 | `vocabulary.py`, `assessment.py` | other entries; textual merge |
| 1279 | `_tilt_targeting.py` | clustered variance of the tilt. A clustered tilt reads descriptive before and after |

Plans work, done with this revision: X321 holds the sibling level fault, and X282's scope says that the
export reads `MissingnessTilt.readings` per (estimand, gamma).

## 9. Open questions

1. *License only the three measured gammas?* No, by the review: section 2 justifies the values between
   them on a supported estimate.
2. *Measure -2 and -1.5, so the whole default grid is licensed?* Recommended not here. It is new
   evidence, not part of correcting the claim, and a study can add it later without changing this code.
3. *License other levels from the study's committed draws?* Recommended no. Choosing cells after the data
   are known is not a declared study.
