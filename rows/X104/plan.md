# X104 plan, rev 1

Assessment facades for the four public fit results that have none: the effect curve
(`EffectCurveResult`, CATE and log CRR by the projection TMLE and the EP learner), the structural
nested mean model (`StructuralNestedMeanResult`), the kernel-smoothed dose-response curve
(`DoseResponseResult`) and variable importance (`VariableImportanceResult`).

Base: cleverly-tmle main `d6179903` (X101 PR 2, #727). Branch `claude/project-thread-738fyr`.
Every `file:line` below is at that commit.

## 0. Sources read

No paper is cited. The row ships no estimator, interval or verdict rule: every supported
operation reads an artifact the fit already computes, or runs a candidate fit's own operation.
Code read: `src/cleverly/assessment.py` (rows 417-853, `assessment_capabilities` 978-1180,
`replayability` 1875-1959, `_CapabilityFacade` 2252-2886, `DiagnosticsFacade` 3038-3726,
`INTERPRETERS` 4703-4726, `validate_result` 4798, `assess_result` 4821, structural sensitivity
rows 4990-5076, `SensitivityFacade._declared` 5199-5240); `src/cleverly/_curve_assessment.py`
299-700; `src/cleverly/effect_curves.py` 622-718; `src/cleverly/longitudinal/structural.py`
1105-1117 and 2105-2625; `src/cleverly/estimators/dose_response.py` 105-170, 273-320, 527-731;
`src/cleverly/variable_importance.py` 100-260, 497-560; `tests/unit/test_sweep_coverage.py`;
`tests/unit/_capability_sweep_support.py` 2179-2662; `tests/unit/test_capability_row_sweep.py`;
roadmap P1 (`docs/roadmap.md:1642`), X82 (1417), X66 (1332).

## 1. Scope

The sweep (`tests/unit/test_capability_row_sweep.py`) asks every row of every kind through
`result.diagnostics`, `result.sensitivity` and `result.assess()`. Four result classes lack that
surface, so their `UNSWEPT` entries (`tests/unit/test_sweep_coverage.py:79-110`) name X104. The
row gives each one the surface, declares every operation as supported or refused, adds sweep
kinds, and deletes the four exemptions.

What ships, per result:

| result | family (new or existing) | supported | refused |
| --- | --- | --- | --- |
| `EffectCurveResult` | `effect_modification` (existing rows) | as today: `support`, `nuisance_models`, `score_equations` (read the producing fit), `calibration`, `risk_comparison`, `stability`, `modifier_stability`, `targeting_curve` (refit). New: `sensitivity` facade, `validate()`, `assess()`, `replayability`, per-request row resolution | `corrections`, `truncation_curve`, `refute` (as today); every sensitivity operation (new rows, P1) |
| `StructuralNestedMeanResult` | `structural` (existing rows) | `refute` (as today). New: `diagnostics` facade, `validate()`, `assess()` | `support`, `nuisance_models` (redirect to the renamed fit record), `score_equations`, `corrections`, `truncation_curve`; every sensitivity row (as today) |
| `DoseResponseResult` | `dose_response` (new) | `support` (per-pair Kish size, density floor), `score_equations` (per-pair fluctuation score), `nuisance_models` (held-out outcome regression) | `corrections`, `truncation_curve` (not applicable); `refute` and every sensitivity row (implementation gap or not applicable, below) |
| `VariableImportanceResult` | `variable_importance` (new) | every operation that every candidate's own fit supports, run on each candidate's fit and reported per candidate | an operation any candidate's fit refuses (that candidate's record, named); every operation on a `keep_fits=False` result (the K7 redirect) |

Out of scope: any new refutation test, sensitivity bound or verdict rule for these results (the
refusals name the roadmap items that hold them); plots (section 6); the density held-out report
for a continuous treatment, which the point path also omits
(`src/cleverly/validation/nuisance.py:994`).

## 2. Theory

No new estimand, influence curve or interval. The supported readings are:

- Curve rows: unchanged (`docs/technical-reference/conditional-effects.md`, "Assessing a curve").
- Dose-response `support`: the stored `PairSupport` records (`dose_response.py:68-103`), the same
  numbers that set `low_dose_support_plugin`. `score_equations`: the stored mean weighted score of
  each pair's fluctuation at its solution (`dose_response.py:843`), on the scaled outcome, judged
  against that pair's standard error on the same scale over root n, at the package tolerance
  `DEFAULT_TOLERANCE` (`validation/score.py:130`). The pair's `ParameterEstimate.std_error` is on
  the unscaled level, so the check divides it by the scaler's range first. `nuisance_models`: the
  held-out outcome regression at the observed dose, through the point report's `_binary_report`
  or `_continuous_report` helpers (`validation/nuisance.py:1211`, `1273`).
- Variable importance: a finite partition. Each candidate's report is that candidate's own fit's
  report, with that fit's own evidence. A bound or refutation of one candidate reads that
  candidate's own estimate and unadjusted interval, never the Benjamini-Hochberg adjusted test;
  the docs say so.

Linear-remainder check: not applicable, since no interval ships.

## 3. Code

### 3.1 Shared machinery (`src/cleverly/assessment.py`)

- `_FAMILY_METHODS` (342): add `"dose_response": ("tmle",)` and
  `"variable_importance": POINT_METHODS` restricted to the methods `variable_importance` admits
  (`TMLE`, and `CTMLE(strategy="derivative")`; check whether a `DRTMLE` instance is accepted and
  declare it only if so).
- `replayability` (1875): add branches.
  - `effect_modification`: `summarize_existing_artifacts` reads whether the curve keeps its
    producing fit; `refit_nuisances` and `rerun_configuration` read whether that fit keeps its
    estimator. `unreconstructible` names the missing piece.
  - `dose_response`: summarize only; `unreconstructible=("estimator configuration",)`.
  - `variable_importance`: summarize when `keep_fits`; nothing else at the result level (the
    candidates carry their own).
- Curve rows (756-853): set `requires_replay="summarize_existing_artifacts"` on `support`,
  `nuisance_models` and `score_equations`, and `requires_replay="refit_nuisances"` on the five
  refit rows. Today a curve with `fit=None` reads every row available and each call raises
  (`_curve_assessment.py:339-347`); the replay gate makes the rows tell the truth. The replay
  refusal text and the call's raise must agree: make `CurveDiagnostics._fit()` raise the gate's
  own record (read it from the row), so there is one text.
- `assessment_capabilities` (978): return the `dose_response` and `variable_importance` rows
  without the point and longitudinal rules, as the augmented-trial branch at 983 does.
- New rows, `dose_response` (insert after the effect-modification block):
  - `support`: available, summarize, cheap. Artifacts: the declared pairs' support records.
  - `score_equations`: available, summarize, cheap.
  - `nuisance_models`: available, summarize, cheap.
  - `corrections`: NOT_APPLICABLE, INVALID_DECLARATION, "each declared pair is targeted by its
    own one-dimensional fluctuation, and no doubly-robust correction system is solved."
  - `truncation_curve`: NOT_APPLICABLE, INVALID_DECLARATION, "no mechanism bound enters a
    dose-response fit: the clever covariate divides by the fitted density without a floor, and
    `support_floor` labels pairs below it and truncates nothing." (Confirm against
    `dose_response.target_pair` before writing; if a floor does enter, the row becomes an
    IMPLEMENTATION_GAP naming X82 part K instead.)
  - `refute`: UNAVAILABLE, IMPLEMENTATION_GAP, roadmap X82, "no refutation test is derived for a
    kernel-smoothed dose-response curve: each pair is a smoothed mean outcome at a dose, the
    placebo, common-cause and subset references of `refute` are written for a contrast or an
    arm mean of a point treatment, and the result keeps no estimator to refit." Alternative:
    `NO_ALTERNATIVE`.
- New rows, `variable_importance`: none in `ASSESSMENT_CAPABILITIES`. Its facades compose the
  candidates' resolved rows (3.5), so a table row would restate them. The `method:` elements the
  sweep requires come from `ASSESSMENT_CAPABILITIES`, so declare the family through a
  `_FAMILY_METHODS` entry and add `variable_importance` to the universe in
  `test_sweep_coverage.universe()` explicitly (3.6).
- `SensitivityFacade._declared` (5199): branches for
  - `effect_modification`: every route in `SENSITIVITY_ROUTES` refused UNAVAILABLE,
    IMPLEMENTATION_GAP, roadmap P1, with a curve record `curve_sensitivity_refusal(operation)`:
    "{operation} is defined for a mean or a contrast of means, and no derivation of it exists
    for a conditional contrast curve or its working-model coefficients." Alternative: "Run it on
    ATE() or RiskRatio() on the same study." (P1 already holds "the sensitivity analyses and
    refutations of a curve", `docs/roadmap.md:1660`.) Keep `projection_sensitivity_refusal` for
    the point projection fit; do not reword it.
  - `dose_response`: from `_STRUCTURAL_SENSITIVITY`'s operation list, each refused:
    `omitted_confounding`, `robustness_value`, `elements`, `contour`, `benchmark` and
    `marginal_bounds`: IMPLEMENTATION_GAP, roadmap X82 (part K, 7), "no omitted-variable or
    marginal sensitivity bound is implemented for a kernel-smoothed dose-response pair."
    `simulated_confounding`: IMPLEMENTATION_GAP, roadmap X66 (new part), "no
    simulated-confounding replay of a dose-response curve is implemented." `evalue`:
    NOT_APPLICABLE, INVALID_DECLARATION, "each pair is a smoothed mean outcome at one dose, not a
    contrast, so there is no ratio to convert." `missingness`, `tipping_gamma`: NOT_APPLICABLE,
    INVALID_DECLARATION, "the dose-response fit refuses a missing outcome, so no observation
    mechanism exists to tilt."
- `INTERPRETERS` (4703): `_support_item`, `_score_item` and `_nuisance_item` gain a
  `dose_response` branch for the new reports (or new interpreters routed by family). A
  `variable_importance` item composes per candidate (3.5). Check that `_score_item` reads the
  EP curve's `DebiasingScores`; if it does not, add the branch (an EP curve's `validate()` runs
  it).

### 3.2 Effect curve (`_curve_assessment.py`, `effect_curves.py`)

- `CurveDiagnostics` becomes a subclass of `DiagnosticsFacade` (so it inherits
  `_capability_map`, the method, replay, estimand and request gates, `_capability_for_arguments`,
  `_validated_arguments`, `run_all`, `__getstate__`). It overrides `support`,
  `nuisance_models` and `score_equations` (delegating to the producing fit, as now) and keeps
  the five curve operations. Each public method calls `self._require(operation)` first, as the
  base facade's methods do, and caches through `_cached` with the operation's name and normalized
  arguments, so a combined report and a direct call share one answer. Its own `capabilities` and
  `capability` (313-337) go; the base class's are used.
- `EffectCurveResult` (622): add `sensitivity` (a `SensitivityFacade`), `validate()`,
  `assess()` and `replayability`, written as on `AdaptiveTMLEResult`
  (`estimators/atmle_result.py:632-702`). `diagnostics` keeps its name and now returns the
  subclass.

### 3.3 Structural nested mean model (`longitudinal/structural.py`)

- Rename the field `diagnostics` (2166) to `structural_diagnostics` (the `StructuralDiagnostics`
  record). The package keeps no backward compatibility (`CLAUDE.md`), so update every reader in
  the same change: the summaries (`longitudinal/_record_summary.py`,
  `longitudinal/_structural_summary.py`), the overlap plot (`plotting/_overlap_time.py`), tests
  (`test_structural_nested_mean.py`, `test_plotting_x100.py`, `summary_fixtures/_record_readers.py`
  and every other hit of `grep -rn "\.diagnostics" ` on a structural result), docs and the
  tutorial `docs/examples/model-based-over-time.ipynb` with its semantics file.
- Add `diagnostics` (a `DiagnosticsFacade`), `validate()` and `assess()` as on
  `AdaptiveTMLEResult`.
- The two redirect rows (`assessment.py:546-579`) now name
  `result.structural_diagnostics.smallest_eigenvalue`, `.extreme_share`,
  `.learner_diagnostics` and `.n_constant_fits`. They stay redirects (open question 1).

### 3.4 Dose response (`estimators/dose_response.py`)

- `DoseResponseResult`: add `assessment_family: ClassVar[str] = "dose_response"`,
  `fitted_method: ClassVar[str] = "tmle"`, an `assessment_cache` field (`init=False`, as on
  `StructuralNestedMeanResult` at 2178), and a slim held-out nuisance record
  `nuisance_record: DoseNuisanceRecord` holding the observed-dose out-of-fold outcome predictions,
  the observed outcome, the weights, the fold assignment, the outcome family, the scaler and the
  outcome learner diagnostics. It holds no node predictions, so the result grows by O(n) floats,
  not O(n x nodes) (`NODE_MEMORY_BUDGET`, 59). Each pair's scaled standard error for the score
  check comes from the stored estimates and the scaler range, which the record keeps.
- Add `diagnostics`, `sensitivity`, `validate()`, `assess()`, `replayability`.
- New report classes (frozen dataclasses with `to_frame(backend=None)` emitting in `backend`,
  `__repr__` and `summary()` as the package's other reports): `DoseResponseSupportReport`
  (the pair rows, the floor, the count below it, the quadrature shift as a fact) and
  `DoseResponseScoreReport` (per pair: score, scaled SE, ratio, tolerance, passed). The nuisance
  report reuses `NuisanceDiagnostics` with one `outcome` model.
- `DiagnosticsFacade.support`, `.score_equations`, `.nuisance_models` gain the `dose_response`
  branch (as the augmented-trial and continuous-survival branches at 3208-3214 and 3303-3309).

### 3.5 Variable importance (`variable_importance.py`, `assessment.py`)

- `VariableImportanceResult`: `assessment_family = "variable_importance"`; `fitted_method` reads
  the first candidate fit's method (every candidate shares one estimator), or, on a
  `keep_fits=False` result, a method recorded on `ImportanceFacts` at run time (add the field);
  an `assessment_cache` field; `diagnostics`, `sensitivity`, `validate()`, `assess()`,
  `replayability`.
- The refusal text of `fits` (`variable_importance.py:150-157`) moves to one module constant
  `KEEP_FITS_REFUSAL: Refusal`, which the property raises and every composed row carries on a
  `keep_fits=False` result (the K7 requirement, plans `rows/X104/progress.md` 2026-11-15).
- `CandidateDiagnostics(DiagnosticsFacade)` and `CandidateSensitivity(SensitivityFacade)`:
  - `_declared`/row resolution: for each operation of the first candidate's facade, resolve the
    row on every candidate for the same request. Available when every candidate's row is
    available; DEFERRED when none refuses and one defers (with the union of
    `requires_arguments`); otherwise UNAVAILABLE or NOT_APPLICABLE with the first refusing
    candidate's record, its condition prefixed "candidate {name}: ". `cost`, `execution` and
    `accepts_random_state` take the most expensive candidate's values.
  - Estimand: every candidate reports the one requested alias, so the estimand gate reads the
    candidates' shared candidates list.
  - Each operation call runs the candidate fit's own facade method with the same arguments (and
    the same `random_state`) on each candidate in candidate order and returns
    `CandidateReports`: a read-only mapping from candidate to report, with `to_frame()` stacking
    the candidates' frames under a `candidate` column where every report has one, and a
    `summary()`.
  - Interpreter: run the candidate's own interpreter on each candidate's report, then combine:
    status the most blocking in `_SUMMARY_CHECK_ORDER`, detail one clause per candidate whose
    status needs attention ("W2: ..."), `next_steps` the union. The combined item keeps the
    operation's name, so `ran()` and `must_run` read it as one row.

### 3.6 Tests infrastructure

- `tests/unit/_capability_sweep_support.py`: kinds `curve_projection` (CATE projection curve
  from `fit_cate_projection().effect_curve()` or the study path), `curve_projection_crr`,
  `curve_ep`, `curve_without_fit` (`dataclasses.replace(curve, fit=None)`, every refit row
  refused by the replay gate), `snmm`, `dose_response`, `variable_importance`,
  `variable_importance_ctmle` (only if VI admits CTMLE derivative), `variable_importance_no_fits`
  (`keep_fits=False`; must_run empty, every row refused with `KEEP_FITS_REFUSAL`). Curve kinds
  pass cheap refit arguments through the kind (add an optional `arguments` mapping to `Kind`,
  merged into `sweep_arguments`): `n_folds=2`, `n_seeds=2`. Each kind lists its `must_run`
  snapshot.
- `sweep_arguments` (2566) and `problems` (2582) read `result.diagnostics` generically, so they
  need no change beyond the per-kind arguments. The `refits` assertion is point-only (test line
  77) and stays.
- `tests/unit/test_sweep_coverage.py`: delete the three `_exempt(..., "X104", ...)` blocks.
  `universe()` reads `method:` from `ASSESSMENT_CAPABILITIES`, so add the `variable_importance`
  family's methods from `_FAMILY_METHODS` (one line, with a comment), and `covered()` already
  reads `assessment_family/fitted_method`.
- Mutations (`MUTATIONS`, 2762): add one per new seam, each failing on exactly its kinds:
  M-curve-replay (the curve's replay branch reads the fit as kept: `curve_without_fit` fails
  with "declined" or "raised"); M-vi-compose (the composition reads only the first candidate's
  row: a VI kind whose second candidate refuses an operation the first runs fails; build that
  kind so it has one, for example a candidate with a constant arm cell); M-vi-keep-fits (the
  composed rows ignore `keep_fits`: `variable_importance_no_fits` fails). Register each seam in
  `SEAMS`.

## 4. Tests

New or changed unit tests (fast tier, explicit linear learners):

1. `test_curve_assessment.py`: the existing nine tests keep passing through the subclass; add
   (a) the sensitivity facade refuses every route with P1 and the curve text; (b) `assess()`
   returns validation, diagnostics and sensitivity, and the EP curve's validation reads its
   `DebiasingScores`; (c) on `fit=None` every row reads unavailable with the replay record, and
   each call raises that same text (nonzero witness: on the kept fit the same rows run).
2. `test_structural_nested_mean.py`: the renamed field; `diagnostics.capabilities` equals the
   structural rows; `assess(include_refits=True, arguments={"refute": {"n_replicates": 1}})`
   runs `refute` and reports every other row omitted with its record.
3. `test_dose_response.py` (or a new `test_dose_response_assessment.py`):
   - support report equals `pair_support` row for row; the below-floor count drives the item to
     attention on a declaration whose tail pair is below the floor, and to passed when no pair is
     (nonzero witness both ways).
   - score check: on a law whose outcome range is not 1 (Gaussian outcome scaled to [0, 1] with
     range about 8), the ratio uses the scaled SE. Mutation control: computing it with the
     unscaled SE moves the ratio by the range factor, and a test that feeds a stored score of
     `0.5 * tolerance * se_scaled / sqrt(n)` passes while `2 *` fails, so a wrong scale flips
     one of the two.
   - nuisance report: the outcome model's held-out MSE equals the hand computation from the
     record; a mutation that reads in-sample instead of out-of-fold predictions changes it (the
     record keeps only out-of-fold predictions, so the test builds the in-sample vector from a
     refit and checks they differ).
   - the record holds no node predictions: its arrays all have length n.
4. `test_variable_importance.py`:
   - composition: two candidates, the second with a constant treated arm cell so its
     `truncation_curve` or `support` differs; the composed row carries the second candidate's
     record prefixed by its name; with two clean candidates the row runs and returns one report
     per candidate equal to each fit's own call (`==` on the frames).
   - `keep_fits=False`: every row unavailable with `KEEP_FITS_REFUSAL`, and `fits` raises the
     same record (one text).
   - a combined item's status is the most blocking candidate's (witness: one candidate in
     attention makes the item attention).
5. The sweep and its mutations, as in 3.6.
6. `test_assessment_contracts`-style checks that already pair `ASSESSMENT_CAPABILITIES` with
   families and `SENSITIVITY_ROUTES` (find them with `grep -rn "SENSITIVITY_ROUTES\|_FAMILY_METHODS"
   tests/unit`) must cover the new families; update their tables, not their assertions.

Sign, mask and guard witnesses: the replay gate (1c), the keep-fits guard (4), the composition
mask (4 and M-vi-compose), the score scale (3). Each has a deliberate-mutation control.

## 5. Studies

None. No supported operation makes a statistical claim that is not already the producing fit's:
the curve readings are point readings already measured by `ep-assessment`; the dose-response
readings restate stored numbers; a candidate's report is its own fit's. No verdict rule is added
to `VERDICT_EVIDENCE`. CPU budget: 0.

## 6. Plots and assessment

Plots: unchanged. The plot result matrix (`tests/unit/test_plotting_result_matrix.py`) already
covers the curve and the structural fit; `VariableImportanceResult` stays in `NOT_FITS` (453)
because each candidate is a point fit; `DoseResponseResult` keeps its own `curve` plot coverage
(confirm its matrix entry; if it has none and is not in `NOT_FITS`, the matrix test already fails
on main, which it does not). No plot reads an assessment facade.

Assessment, per result (S supported with its test; R refused with code and roadmap; N/A):

| operation | curve | SNMM | dose response | variable importance |
| --- | --- | --- | --- | --- |
| support | S (4.1, sweep) | R API_REDIRECTION | S (4.3) | S per candidate (4.4) |
| nuisance_models | S | R API_REDIRECTION | S (4.3) | S per candidate |
| score_equations | S | N/A INVALID_DECLARATION | S (4.3) | S per candidate |
| corrections | N/A | N/A | N/A | per candidate |
| truncation_curve | R IMPLEMENTATION_GAP P1 | N/A | N/A | per candidate |
| refute | R IMPLEMENTATION_GAP P1 | S (4.2, sweep) | R IMPLEMENTATION_GAP X82 | per candidate |
| curve operations (5) | S | absent | absent | absent |
| omitted_confounding, robustness_value, elements, contour, benchmark | R IMPLEMENTATION_GAP P1 | R F16 (as today) | R IMPLEMENTATION_GAP X82 | per candidate |
| evalue | R P1 | R F16 | N/A INVALID_DECLARATION | per candidate |
| simulated_confounding | R P1 | R F13 | R IMPLEMENTATION_GAP X66 | per candidate |
| missingness, tipping_gamma | R P1 | N/A | N/A INVALID_DECLARATION | per candidate |
| marginal_bounds | R P1 | R (as today) | R IMPLEMENTATION_GAP X82 | per candidate |

KINDS added: listed in 3.6. Result classes, fitted methods, families added: `dose_response/tmle`,
`variable_importance/<methods>`; no engine, target family, estimand or support-key value.

## 7. Docs

- `docs/technical-reference/conditional-effects.md` "Assessing a curve": the sensitivity facade
  and `assess()`, the replay gate on a saved curve.
- `docs/technical-reference/structural-dynamic-effects.md` and
  `method-evidence/structural-nested-mean.md`: the renamed field, `diagnostics` and `assess()`.
- `docs/technical-reference/dose-response.md`: a short "Assessing the curve" section: the three
  reports and the refusals, linking the roadmap items.
- Variable importance reference page (find it with `grep -rln variable_importance docs`): a
  paragraph on per-candidate assessment, that a bound reads the candidate's own unadjusted
  estimate, and the `keep_fits=False` refusal.
- `docs/technical-reference/validation-methods.md` and `docs/user-guide/capabilities.md`: the
  families in any capability table (borrow from the owning pages; do not copy lists).
- `docs/roadmap.md`: X82 gains part K (dose-response refutation and omitted-variable and
  marginal bounds); X66 gains a part for the dose-response replay. X104 has no roadmap section,
  so `docs/roadmap-delivered.md` gets an X104 row linking the roadmap at the merge's parent.
- Release-notes fragment if the repo uses one (check `docs/development/releases.md`).
- Prose ledger: `python -m tests.prose`, judge, `--update`, record reasons; `nox -s docs`.

## 8. Order of work

One cleverly-tmle PR (no study, so nothing to wait on):

1. Shared machinery and the curve (3.1, 3.2), with tests 4.1.
2. SNMM rename and facade (3.3), tests 4.2.
3. Dose response (3.4), tests 4.3.
4. Variable importance (3.5), tests 4.4.
5. Sweep kinds, mutations, exemption removal (3.6); docs (7).

Dependencies: none open. X106 part G waits on this row (same assessment modules); tell its
thread when the PR merges.

## 9. Open questions

1. Should the SNMM `support` and `nuisance_models` rows become available, reading the
   structural record? Recommendation: no. Eric's 2026-11-14 decision bars new work on non-TMLE
   estimators unless a TMLE row needs it; the row gives the structural fit the uniform surface
   (needed by the sweep) and leaves its readings where they are.
2. Should variable importance compose candidates, or only redirect to `result.fits[c]`?
   Recommendation: compose. A screening run is where positivity fails for some exposures and not
   others; one `assess()` that names the failing candidate is the useful answer, and it is a
   finite partition of operations that already run.
3. Dose-response `nuisance_models` needs a new O(n) record on the result. Recommendation: keep
   it; the outcome regression's held-out fit is the main check a user of the curve lacks, and the
   cost is small next to the fit's node predictions, which stay unkept.
