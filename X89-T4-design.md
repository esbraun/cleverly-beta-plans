# X89 T4 design note: sensitivity-analysis summaries

Thread T4 ("Sensitivity analysis summaries"), plans branch `claude/project-thread-d8edpw`, against
cleverly-tmle main 49465d9 (after T0's #474 and #477). Scope: X89-plan.md rev 2.2 sections 3 (group
F), 3.1, 5, 6, 8.1 row T4, 8.2 and 8.3; X89-T0-design.md for the shared layer. Files: the
`sensitivity/` modules except `positivity.py`, the facade return annotations and docstrings in
`assessment.py`, `tests/unit/summary_fixtures/sensitivity.py`, and the vocabulary entries named in
section 4. No study, threshold, seed or artifact changes; no value any analysis computes changes.

## 1. Inventory against the code (plan 8.3 step 1)

| object | today | decision |
| --- | --- | --- |
| `SensitivityBounds` (`omitted_confounding()`, `omitted_variable_bounds()`) | `summary()` string with `sqrt(sigma^2 nu^2)`, `cf_y`, the Riesz representer in the main text; `repr` is the whole summary; no `to_frame` | Summary |
| `robustness_value()` | bare `dict` (`rv`, `rva` or its status name, `max_bias`, optional `inference`, `nu2_estimator`, `nu2_correction`, `limit_refusal`, `limit_licensed`, `limit_sentence`) | Object: `RobustnessValue`, a `dict` subclass with the same keys and values, plus `summary()` |
| `SensitivityElements` (`elements()`) | frozen dataclass, generated repr dumps three `(n,)` arrays | Summary |
| `BenchmarkResult` (`benchmark()`) | `summary()` with `sigma^2`, `nu^2`; repr is the summary; passed back as `benchmark=` | Summary, and a `_cache_token` |
| `contour_data()` / `contour()` | bare long frame (`cf_d`, `cf_y`, `value`) | Object: `SensitivityContour` |
| `EValue` (`evalue()`) | `summary()`; repr is the summary | Summary |
| `MarginalSensitivityBounds` (`marginal_bounds()`) | `summary()` prints `breakdown gamma (bounds): None` | Summary |
| `missingness_tilt()` / `missingness()` | bare frame, one row per `(gamma, estimand)` | Object: `MissingnessTilt` |
| `tipping_gamma()` | `float \| None` | Unchanged return (plan 3.1; N3) |
| `SimulatedConfoundingResult` (`simulated_confounding()`) | `summary()` prints seeds, `target population: baseline`-style field dumps, laws | Summary |
| `MarginalSensitivityRow`, `SimulatedConfoundingCell`, `ObservedConfounderCalibration` | record dataclasses, generated one-line repr | Unchanged: components a parent summary prints in full; they define no `to_frame`/`to_dict` |
| `ConfounderStrengthGrid` | configuration dataclass passed as `grid=` | Unchanged generated repr (plan 6.7: the assessment cache keys arguments by repr) |

New since b276350 or missed by the plan: none beyond the plan's group F row. `PositivityReport` and
`truncation_curve()` sit in `sensitivity/positivity.py` but belong to T3 (plan 8.1).

## 2. Shared shape of a sensitivity summary

Every summary in this seam has the same parts, in statsmodels' order:

1. A title naming the analysis in plain words.
2. A header whose first fact is **Question**: the question the analysis answers, with the user's
   estimand name in it. Then **Estimate**, the reported value the analysis starts from
   (`ate = 1.260`), then the inputs the reader chose (strengths, grid, null value), in plain words
   with the argument name in parentheses where the reader typed one (`0.050 (cf_y)`), as
   `writing-for-readers.md` asks ("say what the code does, then give the API name").
3. The tables of numbers (`kind="other"`; none of these is an estimate with a standard error in the
   sense of `estimates_table`, see 2.1).
4. Notes. Each summary carries one `sensitivity_assumption` note that states, in plain words, what
   the analysis assumes and how to read its table. statsmodels prints its covariance-assumption
   note on every fit for the same reason: the numbers cannot be read without it. Every other note is
   conditional, with its trigger in section 3.
5. At `detail="full"`: **Assumptions** (the formal statement, with the symbols and the source),
   **Settings** (estimator choices and scale values that do not change the reading), and
   **Definitions** (each symbol the short summary avoids). Symbols (`sigma^2`, `nu^2`, Riesz
   representer, `Gamma` as a model parameter) appear only here (plan 8.1 row T4).

No summary prints a seed (`SimulatedConfoundingResult.root_seed`, `latent_seed`, `refit_seed`,
`BenchmarkResult.random_state`), a learner fingerprint (`SensitivityBounds.mechanism_learner`), a
registry rung (`limit_reading.rung`), a roadmap id, or the registry's coverage sentence verbatim at
short detail (section 3.6). These stay on the objects and in `to_dict()`/`to_frame()`.

### 2.1 Spread labels and inference status

Where a table prints a confidence limit, its label comes from `spread_name` through
`vocabulary.SPREAD_LABELS`, so a limit read off the influence curve of a non-inferential estimate
prints as `plug-in range (diagnostic)`, never as a confidence limit, and the summary adds the
shared `no_inference` note with the status's `plain_reason` (the invariant T0 amended). The
missingness tilt's per-row spread columns already carry their status names
(`std_err`/`plugin_std_err`, ...), and the table labels each from the same map.

## 3. Per object: header, tables, notes

`{e}` is the estimand alias as the user's fit reports it; numbers use `_summary` formatters (shares
and strengths 3 decimals, estimates with decimals from the estimate's own std. error when the
object records it, else 4 significant figures; p-values never appear here).

### 3.1 `SensitivityBounds`

Title: "Bounds under an omitted confounder".

| label | value | omitted when |
| --- | --- | --- |
| Question | "how far an unmeasured confounder of the stated strength could move {e}" | never |
| Estimate | "{e} = {psi}" | never |
| Outcome-side strength | "{cf_y} (cf_y): share of the outcome variation left after adjustment that it explains" | never |
| Treatment-side strength | "{cf_d} (cf_d): share of the variation in the weights that only it adds" | never |
| Alignment | "{rho} (rho)", plus " (worst case)" when `abs(rho) == 1` | never |
| Largest shift | `bias` | never |
| Conclusion | "the range excludes {null}" or "the range includes {null}" (today's "sign survives" test on `lower`, `upper`) | never |

Table 1 (`kind="other"`, no title): one row `{e}`, columns `estimate`, `range under the
confounder` (`[lower, upper]`), and the limits column: `"{level} one-sided limits"` when the
limits are derived and the status supplies inference, `plug-in range (diagnostic)` when they are
derived at a non-inferential status, absent when withheld.

Table 2, titled "Robustness value": rows `estimate` (RV) and `"{level} limit"` (RVa, under
`spread_name("rva", status)`'s plain label; absent when withheld), one column `robustness value`;
an unreachable value prints `none below 1`.

Notes:

| code | kind | trigger | text (draft) |
| --- | --- | --- | --- |
| `sensitivity_assumption` | note | always | "The range is the estimate plus and minus the largest shift a confounder of the stated strengths could cause, if it were the only thing the adjustment missed. A robustness value of {rv} means a confounder with both strengths at {rv} would move the estimate to {null}; a weaker one, with both strengths below it, could not." (RV `None`: second sentence becomes "No confounder with equal strengths below 1 moves the estimate to {null}.") |
| `no_inference` | warning | `not supplies_inference(status)` and limits derived | shared template, `plain_reason` of the status |
| `limits_withheld` | warning | `_limit_reason()` is not `None` | plug-in refusal: "No one-sided limits or limit robustness value: the plug-in estimate of the weight-side scale (nu2_estimator='plugin') has a standard error only for a declared known or a logistic treatment model. nu2_estimator='doubly_robust' gives limits." Zero bias scale: "No one-sided limits or limit robustness value: the bias scale is zero on this fit, and a zero scale has no standard error." |
| `limits_descriptive` | warning | `limit_descriptive` | "No validation study measures how often these one-sided limits cover for this kind of fit, so read them as descriptive." |
| `joint_strength` | note | `joint_strength_sentence(features)` not `None` | "The treatment-side strength here measures a confounder's joint pull on the treatment and the {nouns}." |
| `consistent_mechanism` | note | `assumption` not `None` | the assumption sentence, ids removed with `without_roadmap` |

Full: Assumptions: "|bias| <= |rho| sqrt(cf_y cf_d / (1 - cf_d)) sqrt(sigma^2 nu^2) (Chernozhukov
et al. 2026, Theorem 2)"; "the one-sided limits add the sampling error of the bias-adjusted ends,
from the influence curve of sqrt(sigma^2 nu^2) (Theorem 4)" when derived. Settings: bias scale
`max_bias`; the nu2 estimator in words ("doubly robust", "plug-in, second-order corrected by
{nu2_correction}" or "plug-in, uncorrected"); confidence level; null value; the withheld reason
verbatim minus ids. Definitions: `cf_y`, `cf_d`, `rho`, `sigma^2`, `nu^2` (the second moment of the
Riesz representer, the weight that turns an outcome into the estimate).

Repr: `SensitivityBounds(ate=1.260, range [1.153, 1.367], cf_y=0.05, cf_d=0.05)`.

### 3.2 `RobustnessValue` (new; `robustness_value()`)

A `dict` subclass: keys, values and their order exactly as today, so `rv["rv"]`, `rv.get(...)`,
`"limit_refusal" in rv`, `dict(rv) == {...}` and `json.dumps(rv)` keep working (docs read
`robustness["rv"]`, `["rva"]`, `["limit_licensed"]`). It also holds, as read-only attributes set
once by `robustness_value()`, the context the summary needs: `estimand`, `psi`, `rho`, `level`,
`null_hypothesis`, `reference_df`. Pickles with them (dict subclass `__reduce_ex__`).

Title: "Robustness value". Header: Question "how strong an unmeasured confounder would need to be
to move {e} to {null}"; Estimate; Alignment. Table: as 3.1's table 2. Notes: `sensitivity_assumption`
(RV sentence of 3.1 and the strength definitions in words), `no_inference`, `limits_withheld`,
`limits_descriptive` (from `limit_licensed` false), triggers as 3.1 but read from the keys. Full:
Settings (bias scale `max_bias`, nu2 estimator), Definitions. Repr: `RobustnessValue(ate,
rv=0.448, rva=0.393)`.

### 3.3 `SensitivityElements`

Title: "Inputs to the omitted-confounder bounds". Header: Question "the scales that turn an assumed
confounder strength into a bias bound for {e}". Table: rows `outcome variance left after
adjustment`, `average squared weight`, `bias scale`; column `value`; plus the correction row
`plug-in correction` when `nu2_correction` is set. Notes: `sensitivity_assumption` ("The bias
scale is the square root of the product of the first two rows. A confounder of strengths cf_y and
cf_d shifts the estimate by at most that scale times |rho| sqrt(cf_y cf_d / (1 - cf_d)).");
`limits_withheld` (as 3.1, from `limit_refusal` / zero scale); `joint_strength`. Full: Definitions
with symbols, Settings with the estimator and which draw. Repr: `SensitivityElements(ate,
sigma2=1.033, nu2=4.228, max_bias=2.089)`; the arrays never print.

### 3.4 `BenchmarkResult`

Title: "Benchmark against observed covariates". Header: Question "how strong a confounder would be
if it mattered as much as {covariates}"; Estimate (`psi_long`); Benchmark covariates (names);
Implied strengths "{cf_y} (cf_y), {cf_d} (cf_d)"; Implied alignment "{rho} (rho)".

Table 1, titled "With and without the benchmark covariates": rows `estimate`, `outcome variance
left after adjustment`, `average squared weight`; columns `with`, `without`.

Notes: `sensitivity_assumption` ("These are the strengths an unmeasured confounder would have if
leaving it out hurt the fit as much as leaving out {covariates} does. Dropping them moved the
estimate by {delta_psi}. Pass this record as benchmark= to result.sensitivity.omitted_confounding()
for the range at these strengths."); `strength_clipped` (note, per gain: `gain_y > 1` or `gain_d >=
1`, today's clip sentences in plain words: "The outcome-side gain is {gain_y}, above 1, so cf_y is
1: a confounder this strong would explain all of the outcome variation left." / "The
treatment-side gain is {gain_d}, at least 1, so cf_d is 1, where the bound has no finite value.");
`joint_strength`. Full: Definitions (gain formulas, Chernozhukov et al. Appendix E.5 Remark 8),
Settings (`rho` reading: "an alignment well below 1 says the worst case rho = 1 is pessimistic for
confounders like these"). No seed.

Repr: `BenchmarkResult(W1, cf_y=0.809, cf_d=0.027, rho=0.850)`. `_cache_token()` returns every
field of the dataclass, because `omitted_confounding(benchmark=record)` is cached by its arguments
and two benchmarks with one rounded repr must key apart (T0's `_assessment_cache._normalize` reads
the token).

### 3.5 `SensitivityContour` (new; `contour_data()`)

A frozen object holding the grid as column lists of Python scalars and the backend, like
`_CachedFrame`, so it pickles and keeps no backend frame alive, plus `estimand`, `psi`, `bound`
("lower"/"upper") and `rho`. Data access: `to_frame()` (backend-native, the old return),
`__getitem__` (a column or selection of the frame, for doc cells that index the old frame),
`__len__`, `columns`.

Title: "Bias-adjusted bounds over a grid of strengths". Header: Question "the {bound} end of the
range for {e} over a grid of confounder strengths"; Estimate; Alignment; Grid "{k} x {k}, cf_d and
cf_y from 0 to {max}". Table (`kind="other"`, title "{bound} end of the range"): rows are cf_y
values, columns cf_d values; at most 6 rows and 5 columns, always both ends, evenly spaced grid
indices. Notes: `sensitivity_assumption` (each cell is the {bound} end for a confounder with that
pair of strengths at alignment {rho}); `grid_thinned` (note, when the table shows fewer points than
the grid: "The table shows {r} of the {k} cf_y values and {c} of the {k} cf_d values;
to_frame() holds every point."). Full: Definitions. Repr:
`SensitivityContour(ate, lower end, 20 x 20)`.

### 3.6 `EValue`

Title: "E-value". Header: Question "how strongly an unmeasured confounder would need to be associated
with both the treatment and the outcome to explain away {e}"; Estimate "{e}"; Scale "{scale}" plus
", converted to a risk ratio" when `approximate`.

Table: rows `estimate` and `"{level} limit nearest the null"`, columns `risk ratio`, `E-value`.
`EValue` gains a `level: float = 0.95` field, set by `evalue()` from the fit's `alpha_sig`, so the
label names the interval's real level (not added to `to_dict()`, whose keys stay).

Notes: `sensitivity_assumption` (today's two sentences: equal strength, and that unequal strengths
trade off; per-arm product wording when `bias_factor == "per_arm_product"`; "the interval already
includes the null" when `limit == 1`); `approximate_scale` (note, `approximate`: the conversion
`note` text); `bound_truncated` (note, `truncated_bound` set: "The converted lower limit,
{truncated_bound}, lies below 0, outside the risk-ratio scale, so the table shows 0."); 
`experimental` (shared code, support label experimental: the plain support reason from T0's
`plain_support_reason`); `limits_descriptive` (as 3.1, for the limit E-value). Full: Assumptions
(the bounding-factor statement, VanderWeele and Ding 2017), Settings (source estimand when it
differs, the registry sentence with ids removed). Repr: `EValue(ate, point=3.07, limit=2.67)`.

### 3.7 `MarginalSensitivityBounds`

Title: "Bounds under the marginal sensitivity model". Header: Question "the range of {e} if an
unmeasured confounder could change each unit's odds of treatment by up to a factor Gamma"; Outcome
"binary" / "continuous"; Breakdown Gamma "{g}" or "none up to {max}" (bounds), and Breakdown Gamma,
interval (same, from `limit_breakdown`); both omitted for an arm mean (`null is None`).

Table: one row per Gamma; columns `Gamma`, `lower`, `upper`, `"{level} interval for the range"`.

Notes: `sensitivity_assumption` ("Gamma = 1 is no unmeasured confounding, where the range is the
estimate. At Gamma the treatment odds given the covariates and the confounder may differ from the
odds given the covariates alone by up to a factor Gamma in either direction, with no limit on the
confounder's link to the outcome. The interval covers the whole range with {level} probability.");
`limits_descriptive` (from `limit_descriptive`). Full: Settings (quantile and tail-regression
learners, scale of the std. errors), the registry sentence minus ids. Repr:
`MarginalSensitivityBounds(ate, Gamma 1 to 2, breakdown none)`.

### 3.8 `MissingnessTilt` (new; `missingness_tilt()`)

Holds the tilt rows like 3.5 (column lists, backend), plus the fit facts the summary needs, read
when the tilt is built: outcome name, the count of missing outcomes and rows, and the declared
`arm_gamma` (or `None`). Data access as 3.5. `tipping_gamma()` calls a private `_tilt_frame()`
that returns the frame, so its search does not build objects.

Title: "Sensitivity to outcomes missing not at random". Header: Question "how {estimands} would move
if units with a missing outcome differed from recorded units with the same treatment and
covariates"; Missing outcomes "{k} of {n}"; Direction "every arm alike" or "arm {a} x {m}, ..." from
`arm_gamma`.

One table per estimand, titled with its alias: columns `gamma`, `estimate`, the spread column under
its plain label, the interval column (`95% CI` when its rows are inferential, `plug-in range
(diagnostic)` otherwise); the `gamma = 0` row's label reads `0 (missing at random)`. A row whose
spread is a diagnostic in an otherwise inferential table gets `*` and the shared mark rule.

Notes: `sensitivity_assumption` ("gamma moves the missing units' outcome, on the log-odds scale of
the outcome rescaled to [0, 1], away from recorded units with the same treatment and covariates;
gamma = 0 is the main analysis, which assumes outcomes are missing at random, and a positive gamma
means the missing outcomes were higher. The intervals treat gamma as known: they describe sampling
error at that gamma, not doubt about gamma. result.sensitivity.tipping_gamma() finds the gamma at
which the estimate reaches its null."); `tilt_diagnostic` (note, some estimand's rows off gamma = 0
carry `plugin_` columns: "For {names} the spread off gamma = 0 is the main analysis's std. error
around the moved estimate, a diagnostic: no interval is claimed there."); `no_inference` (status
withholds inference). Full: Assumptions (the tilt formula, Scharfstein, Rotnitzky and Robins 1999),
Settings (the per-arm tilts). Repr: `MissingnessTilt(ate, ey1, ey0; gamma -2 to 2)`.

`tipping_gamma()` keeps returning `float | None` (plan 3.1, review N3). The assumption note of the
tilt names it, and the assessment report's tipping row (T3's `_tipping_item`) states the no-crossing
case.

### 3.9 `SimulatedConfoundingResult`

Title: "Simulated confounding". Header: Question "how {e} moves when the data are refit with a
simulated common cause of the treatment and the outcome"; Estimate (`original_estimate`); Movement
"difference in the estimate" or "difference in the log ratio"; Cells "{k}, {f} failed"; Population
(ATT/ATC only) "units in arm {conditioning_arm} in each cell's treatment"; Repeated splits
"{n_repeats}, coordinate-wise median" when `n_repeats > 1`.

Table 1: one row per cell; columns `treatment strength` (one per component for a vector treatment,
headed by the component), `intermediate strength` (CDE only), `outcome strength`, `estimate`,
`movement`, `treatment association` (per component), `intermediate association` (CDE),
`outcome association` (bounded law), `population share` (ATT/ATC only). A failed cell prints
`failed` under estimate and its error type under movement.

Table 2, titled "Observed covariates on the same scale" (only with calibrations): `covariate`,
`role`, (`component`), `strength`.

Notes: `sensitivity_assumption` ("Each cell adds a simulated cause that moves the treatment with
the first strength and the outcome with the second, refits, and reports how far the estimate moved.
The surface is qualitative: it is not a bound and carries no interval." then `treatment_law` and
`outcome_law`, which are already plain sentences); `association_reading` (note: today's
`_reading_guard` sentences for the family, unchanged in substance); `population_moves` (note,
`population == "perturbed_treatment_group"`: "Each cell rebuilds the {ATT|ATC} population from its
own treatment, so part of a movement can be a change of population; the population share column
shows how much of it stayed."); `cells_failed` (warning, failures: "{f} of {k} cells failed; the
movement is missing there. result.failures gives each error."); `calibration_nan` (note, today's
separation/non-convergence/sign lines). Full: Settings: `population_lines()` rewritten as plain
facts (no field names), the latent level and its rho, the held decision, refit folds, the bounded
law, the observation-mechanism declaration. Seeds never print. Repr:
`SimulatedConfoundingResult(ate=1.260, 4 cells, 0 failed)`.

`population_lines()` is read by T3's `_simulated_item` row; it keeps its signature and
`label: value` lines (the assessment row joins them), so this seam does not change T3's text.

## 4. Vocabulary additions (`_summary/vocabulary.py`)

Header labels: `ESTIMATE_ANALYSED = "Estimate"`, `OUTCOME_STRENGTH = "Outcome-side strength"`,
`TREATMENT_STRENGTH = "Treatment-side strength"`, `ALIGNMENT = "Alignment"`, `LARGEST_SHIFT = "Largest
shift"`, `CONCLUSION = "Conclusion"`, `BENCHMARK_COVARIATES = "Benchmark covariates"`,
`IMPLIED_STRENGTHS = "Implied strengths"`, `IMPLIED_ALIGNMENT = "Implied alignment"`, `GRID = "Grid"`,
`SCALE = "Scale"`, `BREAKDOWN = "Breakdown Gamma"`, `BREAKDOWN_INTERVAL = "Breakdown Gamma,
interval"`, `MISSING_OUTCOMES = "Missing outcomes"`, `DIRECTION = "Direction"`, `MOVEMENT =
"Movement"`, `CELLS = "Cells"`, `POPULATION = "Population"`, `REPEATED_SPLITS = "Repeated splits"`;
all join `HEADER_LABELS`. Note codes with kinds: `sensitivity_assumption` note, `limits_withheld`
warning, `limits_descriptive` warning, `joint_strength` note, `consistent_mechanism` note,
`strength_clipped` note, `grid_thinned` note, `approximate_scale` note, `bound_truncated` note,
`tilt_diagnostic` note, `association_reading` note, `population_moves` note, `cells_failed`
warning, `calibration_nan` note. Templates in `NOTE_TEXTS` under those codes (and
`assumption_<analysis>` keys for the per-analysis assumption texts), every number through a
placeholder (T0's `test_note_numbers_come_from_constants`). Internal terms: add "Riesz", "sigma^2",
"nu^2", "seed" to `INTERNAL_TERMS`? No: the first three are allowed at full detail, and the
contract check runs at both details. Instead the T4 tests assert that the short summary of every
sensitivity fixture holds none of `SHORT_DETAIL_SYMBOLS = ("sigma^2", "nu^2", "Riesz", "rung")`, a
new vocabulary constant, and that "seed" appears at neither detail.

## 5. Contract test

The contract test assumes a `TMLEResult` in four places (`result.to_frame().set_index("estimand")`
for fidelity, `result.data` for user names and header counts, `result.fit_warnings`). T3 generalises
it in its first PR (planning thread, 2026-10-24 19:43Z): `summary_fixtures/__init__.py` gains
`Case(build, names=(), fidelity=None)`, a `FIXTURES` value may be a callable or a `Case`, and a
fixture without an estimates table must supply a fidelity checker, so no fixture passes item 2
vacuously. T4 uses `Case` and adds nothing of its own to the contract file; whichever of T3 and T4
merges second rebases.

- `names`: the user-supplied names a sensitivity summary prints (estimand aliases with arm labels,
  covariate names), replaced before the house-style check.
- `fidelity`: a checker that parses every number of every printed table out of the summary text
  (the contract's parsing, applied per table title) and compares it, within half a unit of the
  last shown place, with the value read independently from the object's fields or
  `to_frame()`/`to_dict()`. One shared checker builder in `sensitivity.py` takes, per fixture, the
  expected `(table title, row label, column label) -> value` map.

`tests/unit/test_sensitivity_summaries.py` holds the T4 mutation controls (a renderer that swaps
two rows of a `kind="other"` table, and one that swaps two numeric columns, each must make the
checker fail), the header-number checks (Estimate equals `psi`, cf_y and cf_d equal the fields,
missing-outcome counts equal the data) with a control that shifts the Estimate fact, and the
short-detail symbol check of section 4.

## 6. Fixtures (`tests/unit/summary_fixtures/sensitivity.py`)

Compact, explicit linear and logistic learners, `cross_fit=False` where the analysis allows it.

| fixture | object | fires |
| --- | --- | --- |
| `bounds` | `omitted_confounding(cf_y=0.05, cf_d=0.05)` on `make_linear_ate(n=300)` | assumption, limits table |
| `bounds_benchmarked` | the same with `benchmark=` | |
| `bounds_plugin_withheld` | `nu2_estimator="plugin"` with a random-forest mechanism (cross-fitted) | `limits_withheld` |
| `bounds_collaborative` | a greedy C-TMLE fit with `assume_consistent_mechanism=True` | `consistent_mechanism`, `no_inference` or `limits_withheld` (whichever the fit gives) |
| `bounds_descriptive` | a fit with a part G feature (a second mechanism, e.g. missing outcomes) | `limits_descriptive`, `joint_strength` |
| `robustness` | `robustness_value()` | |
| `robustness_unreachable` | a near-zero effect, so RV is reached at once, and a large one where `rv` is `None` if reachable in a compact fit, else a literal check | RV wording |
| `elements` | `elements()` | |
| `benchmark` | `benchmark(covariates=("W1",))` | |
| `benchmark_clipped` | a covariate whose gain exceeds 1 | `strength_clipped` |
| `contour` | `contour(grid_size=20)` | `grid_thinned` |
| `contour_small` | `contour(grid_size=3)` | no thinning (negative paired with `contour`) |
| `evalue` | continuous outcome, approximate conversion | `approximate_scale` |
| `evalue_binary` | binary outcome `rr`, exact branch, limit at 1 if reachable | |
| `evalue_experimental` | an unclassified or experimental source | `experimental` |
| `marginal` | `marginal_bounds(gamma=(1, 1.5, 2))` on the ATE | breakdown "none up to 2", `limits_descriptive` |
| `marginal_mean` | the same for `ey1` | no breakdown facts |
| `tilt` | `missingness(gamma=(-1, 0, 1))` on `make_missing_outcome` with ate, ey1, ey0 | |
| `tilt_ratio` | the same with `rr` | `tilt_diagnostic` |
| `surface` | `simulated_confounding` 2 x 2 with `benchmark_covariates=("W1",)` | calibration table |
| `surface_att` | ATT surface | `population_moves` |
| `markup` | bounds on a fit whose estimand arm labels and covariate hold `<script>` and `&` | escaping |

`bound_truncated`, `cells_failed` and `calibration_nan` are reached by literal checks (a
constructed `EValue` with `truncated_bound`, a constructed result with a failed cell and a
separated calibration), since no compact fit produces them reliably.

## 7. Return-type changes and docs

- `robustness_value()` returns `RobustnessValue` (a `dict`): every doc cell that reads keys keeps
  working (cross-fitting, point-treatment-tmle, collaborative-tmle, twins, survey, interventions,
  msm-projections). No code cell changes.
- `missingness_tilt()` and the `missingness` facade return `MissingnessTilt`: the survey notebook
  (cell 27) indexes it (`at["psi"].to_numpy()`, `at["psi"].iloc[1]`, and the assessment report's
  `missingness_curve[[...]].copy()`), which `__getitem__` keeps. I run `pytest -q
  tests/unit/test_documentation_runtime.py -k survey -m slow`.
- `contour_data()`/`contour()` return `SensitivityContour`: no doc cell calls it.
- `_assessment_cache._frame_payload` and `_pack_cached` accept an object with `to_frame()`
  (one line each), so the assessment rows `_contour_item` and `_missingness_item` (T3's file) and
  the cache read the new objects unchanged.
- Facade docstrings and return annotations in `assessment.py` name the new types; docs pages that
  state "returns a frame/dict" for these three (technical reference `validation-methods.md`,
  `inference.md`, user-guide `results-assessment.md`) say what they return now. Notebook outputs
  that print a sensitivity `summary()` go stale until T6 re-executes them (plan 8.3 step 3); their
  code cells do not change.
- The three new classes join `cleverly.sensitivity.__all__` and the API page that lists the
  sensitivity classes.

## 8. Tests that assert old strings

About 50 test files call these summaries (`test_post_fit_assessment_battery.py`,
`test_simulated_confounding*.py`, `test_omitted_variable_*.py`, `test_evalue_part_g.py`,
`test_marginal_sensitivity.py`, `tests/e2e/test_sensitivity_and_validation.py` and others). Each
old-line assert moves to the structured fact (a header value, a table cell, a `Note.code`, a
section line), each negative paired with a positive witness in the same test. Assertions on
`to_dict()`, `to_frame()`, mapping keys, accessor refusals and computed values do not change. No
validation test is weakened.

## 9. Departures

- **A standing `sensitivity_assumption` note.** Plan section 5 and T0 section 5.3 say a note fires
  only when its condition holds. Each sensitivity summary instead always prints one note that says
  what its strengths or parameter mean. statsmodels does the same: OLS prints "[1] Standard Errors
  assume..." on every fit. A sensitivity table cannot be read without that sentence, and each text
  is specific to its analysis and carries its numbers. No text repeats the generic
  unmeasured-confounding assumption, and each stays within three sentences.
- **`reading` for the verdict.** The bounds, the robustness value and the E-value put their one
  verdict sentence (what strength would move the estimate to the null) in `reading`, the slot T0
  gives a check's verdict.

## 10. Design review remediation (Opus medium, APPROVE WITH CHANGES)

| # | finding | resolution |
|---|---|---|
| 1 | E-value note dropped conditions | `EValue.note_parts` holds `(kind, text)` parts; `note` is their join. Codes `approximate_scale`, `censoring_conditions`, `per_arm_conditions`, `bound_truncated` print plain at short detail; the formal parts print under Assumptions at full. A derived ratio prints only under Settings, in plain words (the formal text names internals). |
| 2 | Marginal coverage overstated | "In large samples the interval contains the true range with probability at least {level}" prints only when the reading is licensed; otherwise `limits_descriptive`. Gamma = 1 reads "the bound's own doubly robust estimate, close to the fit's". Adds "if this confounder is all the adjustment missed". |
| 3 | Breakdown read as exact | A "Where the range reaches {null}" table prints the first grid gamma that includes the null and the last that excludes it, for the range and for the interval. |
| 4 | Tilt dropped the reused SE | The note says each interval reuses the main analysis's standard error; "average outcome"; the per-arm multiplier; `tilt_diagnostic` says "on the log scale" for ratio estimands (`MissingnessTilt.ratios`). |
| 5 | `limits_withheld` wrong for some causes | Text chosen by `limit_refusal.key`: learner, configuration, correction failures, `consistent_mechanism`, zero scale; each ends with the refusal's `alternative`. "qualifying scikit-learn LogisticRegression". `limits_descriptive` gated on `_limits_derived`. |
| 6 | OVB wording | "could, at worst"; "at alignment {rho}"; one sentence each for RVa (`rv_limit`), the one-sided limits and a stated rho (`alignment_stated`). Benchmark: "a common calibration (Chernozhukov et al.) takes these as the strengths"; the `benchmark=` pointer drops when cf_d is clipped. |
| 7 | Surface caveats hidden | Short-detail notes `incremental_reading`, `learned_rule_reading`, `observation_reads`, `bounded_rows`, `redrawn_folds`, each when it holds. Plain treatment and outcome laws per family (binary, categorical, continuous, vector, longitudinal, intermediate; Gaussian, binomial, bounded logit, normal score); formulas under full Assumptions. The association definition stays. `population_lines()` unchanged. |
| 8 | `_pack_cached` | Only `_frame_payload` changes; tests check `sensitivity.missingness()` twice and `assess().report("missingness")` return `MissingnessTilt`. |
| 9 | Standing note undeclared | Section 9. |
| 10 | `no_inference` template | `no_inference_sensitivity` for bounds and the robustness value; the tilt, which has an SE column, keeps `no_inference`. SPREAD_LABELS gains the robustness-value limit names. |
| 11 | `consistent_mechanism` text | Plain sentence at short detail; the formal assumption, with object addresses removed, under full Assumptions. |
| 12 | Long header values | Short values and questions, `header_split` per summary; the definitions live in the notes. |
| 13 | Contour grid, elements draw | Grid prints both maxima; no "which draw" claim. |
| 14 | Surface table width | "Movement" and "Associations" tables, rows labelled by cell number; `surface.failures`; the population lines the `population_moves` note covers are dropped from `association_reading`. |
| 15 | Fixture specs | As section 6, with `rho=0` for the unreachable value, one definite code per fixture, a `no_inference` witness, and explicit linear learners for the marginal bounds. |
| 16 | Frame-method callers | Listed as `.to_frame()` edits; no `__getattr__` delegation. |
| 17 | Component reprs | `MarginalSensitivityRow`, `SimulatedConfoundingCell` and `ObservedConfounderCalibration` get a `short_repr`; `ConfounderStrengthGrid` keeps its generated repr. |
| 18 | gamma, rung, wording | Lowercase `gamma` defined in words; "rung" removed from `SHORT_DETAIL_SYMBOLS`; "no validation study licenses the {what}"; coverage detail under full Settings without ids. |
| 19 | Ownership | T3 told about the facade docstrings; `BenchmarkResult` joins T0's cache-key test; prose ledger and the survey slow test run. |
