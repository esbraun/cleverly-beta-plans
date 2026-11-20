# X104 plan, rev 2.1

Rev 2.1 applies the re-review's r1 to r3 and its B1 note.

Rev 2 answers `plan-review.md` (rev 1): B1, B2, M1 to M6, m1 to m8, n1 to n4. Each change is
marked with its finding id.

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
| `DoseResponseResult` | `dose_response` (new) | `support` (per-pair Kish size against the provisional Kish `support_floor`, minimum density; n1), `score_equations` (per-pair fluctuation score), `nuisance_models` (the outcome regression at the observed dose, out of fold on a cross-fitted fit), `influence` (m1) | `corrections`, `truncation_curve` (not applicable); `refute` and every sensitivity row (implementation gap or not applicable, below) |
| `VariableImportanceResult` | `variable_importance` (new) | every operation that every candidate's own fit supports, run on each candidate's fit and reported per candidate | an operation any candidate's fit refuses (that candidate's record, named); `influence` (m1); every operation on a `keep_fits=False` result (the K7 redirect) |

Out of scope: any new refutation test, sensitivity bound or verdict rule for these results (the
refusals name the roadmap items that hold them); plots (section 6); the density held-out report
for a continuous treatment, which the point path also omits
(`src/cleverly/validation/nuisance.py:994`).

## 2. Theory

No new estimand, influence curve or interval. The supported readings are:

- Curve rows: unchanged (`docs/technical-reference/conditional-effects.md`, "Assessing a curve").
- Dose-response `support`: the stored `PairSupport` records (`dose_response.py:68-103`), the same
  numbers that set `low_dose_support_plugin`. No pass rule (B2): the Kish floor is provisional
  (X95, `docs/roadmap.md:1717-1722`), and the package's support items never read `passed`
  (`assessment.py:4012-4021`, 4755-4758). The item reads `completed` when no pair is below the
  floor (facts: minimum Kish size, the count below the floor, the quadrature shift) and `warning`
  when some pair is, worded as a restatement of the fit's own label: "N pair(s) carry the
  experimental `low_dose_support_plugin` interval; the floor is provisional (X95)". `score_equations`: the stored mean weighted score of
  each pair's fluctuation at its solution (`dose_response.py:843`), on the scaled outcome, judged
  by the package's own `score_threshold` (`validation/score.py:133-173`, m3), called with the
  pairs' standard errors on the scaled outcome: each pair's `plugin_std_error` (readable on a
  below-floor pair too) divided by the scaler's range. `score_threshold` uses the largest finite
  SE, as it does for every fit. The fit already refuses an unconverged pair at a far tighter
  tolerance (`src/cleverly/dose_response.py:577-606`, `estimators/dose_response.py:817-823`), so
  a stored fit cannot fail this check; the docs say it restates convergence, and the row stays
  because a later change to the solver or the scale would show here. `nuisance_models`: the
  outcome regression at the observed dose, through the point report's `_binary_report` or
  `_continuous_report` helpers (`validation/nuisance.py:1211`, `1273`). Its `evaluation` label
  comes from the folds as in the point report (`validation/nuisance.py:1078-1080`): out of fold on
  a cross-fitted fit, in sample on `cross_fit=False`, and the row text says "held-out" only in the
  first case (m4).
- EP curve `score_equations` (M5): `DebiasingScores` (`estimators/ep.py:1116-1180`) has no standard
  error and no derived tolerance, so the item reads `completed` with `max_after` and the feature
  count as facts and no pass rule. Today `_score_item` would read it as `failed` with "0 score
  row(s) ... nan"; a pass rule would be a new verdict.
- Variable importance: a finite partition. Each candidate's report is that candidate's own fit's
  report, with that fit's own evidence. A bound or refutation of one candidate reads that
  candidate's own estimate and unadjusted interval, never the Benjamini-Hochberg adjusted test;
  the docs say so.

Linear-remainder check: not applicable, since no interval ships.

## 3. Code

### 3.1 Shared machinery (`src/cleverly/assessment.py`)

- `_FAMILY_METHODS` (342): add `"dose_response": ("tmle",)` and
  `"variable_importance": POINT_METHODS`. The review confirmed that `variable_importance` admits
  `TMLE`, `DRTMLE` and `CTMLE(strategy="derivative")` (m8); each gets a sweep kind.
- `replayability` (1875): add branches.
  - `effect_modification` (m2): `summarize_existing_artifacts` reads `curve.fit is not None`;
    `refit_nuisances` and `rerun_configuration` read that the fit keeps its estimator and, for a
    `TMLEResult` producer, `replayability(curve.fit).refit_nuisances`, so the producer's refit
    preflight (`assessment.py:1953-1957`) propagates. `unreconstructible` names the missing piece.
  - `dose_response`: summarize only; `unreconstructible=("estimator configuration",)`.
  - `variable_importance`: the conjunction of the candidates' slots when `keep_fits`, and
    `Replayability(False, False, False, False, False, ("candidate fits",))` otherwise. The
    composed facades do not re-gate on it (M1, 3.5); it is the summary a user reads.
- Curve rows (756-853): set `requires_replay="summarize_existing_artifacts"` on `support`,
  `nuisance_models` and `score_equations`, and `requires_replay="refit_nuisances"` on the five
  refit rows. Today a curve with `fit=None` reads every row available and each call raises
  (`_curve_assessment.py:339-347`); the replay gate makes the rows tell the truth. The replay
  refusal text and the call's raise must agree: make `CurveDiagnostics._fit()` raise the gate's
  own record (read it from the row), so there is one text. The summary reads check
  `fit is not None` and the refits check the estimator (m2). The gate's record carries today's
  alternative, "Assess the curve in the session that fitted it, before it is saved.", through a
  curve-specific replay refusal rather than the generic `_REPLAY_WORK` text.
- Curve fit-wide rules (M4), applied in `assessment_capabilities` for `effect_modification`, each
  reading the same predicate the call raises from, factored into one helper per rule in
  `_curve_assessment.py` that both the row and the call use, and refusing with the call's own
  record:
  - `modifier_stability`: the basis reads fewer than two modifiers
    (`_curve_assessment.py:666-671`).
  - `stability`: the curve is constant (zero spread, 597-602); or the alternative-basis refit's
    sieve check refuses (the EP curve on a declared sieve at its n, which the review reproduced).
  - `targeting_curve`: the producing fit has `repeats > 1` (`TARGETING_REPEATS_REFUSAL`,
    INFERENCE_GAP, 797-798).
  - Any other fit-wide raise in the five refit methods found while factoring gets a rule the same
    way; a raise that depends on a caller argument gets a request gate instead.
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
  sweep requires come from `ASSESSMENT_CAPABILITIES`, so `test_sweep_coverage.universe()` adds the
  `variable_importance` methods from `_FAMILY_METHODS` explicitly (3.6).
- `influence` (m1): the inherited `DiagnosticsFacade.influence()` (3320-3384) reads
  `result.config` and `.estimates`. Declare it per family: supported on `dose_response` (its
  estimates carry influence curves; add the branch that reads the fit's `alpha`), refused on the
  curve (API_REDIRECTION to `curve.fit.diagnostics.influence()` for a projection, whose
  coefficients carry the curves; INVALID_DECLARATION on an EP curve, which has no influence curve)
  and on variable importance (API_REDIRECTION to `result.fits[c].diagnostics.influence()`). Check
  first whether `influence` is a capability row or a bare method; if bare, the refusal is raised
  by the method with the same records and tested directly.
- `SensitivityFacade._declared` (5199): branches for
  - `effect_modification` (placed before `_tilt_rule()` and every `self._result.data` read at
    5238-5250, which a curve lacks): every route in `SENSITIVITY_ROUTES` refused UNAVAILABLE,
    IMPLEMENTATION_GAP, roadmap P1, with a curve record `curve_sensitivity_refusal(operation)`:
    "{operation} is defined for a mean or a contrast of means, and no derivation of it exists
    for a conditional contrast curve or its working-model coefficients." Alternative: "Run it on
    ATE() or RiskRatio() on the same study." (P1 already holds "the sensitivity analyses and
    refutations of a curve", `docs/roadmap.md:1660`.) Keep `projection_sensitivity_refusal` for
    the point projection fit; do not reword it.
  - `dose_response`: from `_STRUCTURAL_SENSITIVITY`'s operation list, each refused:
    `omitted_confounding`, `robustness_value`, `elements`, `contour`, `benchmark` and
    `marginal_bounds`: IMPLEMENTATION_GAP, roadmap X82 (new part K, section 7; n2), "no omitted-variable or
    marginal sensitivity bound is implemented for a kernel-smoothed dose-response pair."
    `simulated_confounding`: IMPLEMENTATION_GAP, roadmap X66 (new part), "no
    simulated-confounding replay of a dose-response curve is implemented." `evalue`:
    NOT_APPLICABLE, INVALID_DECLARATION, "each pair is a smoothed mean outcome at one dose, not a
    contrast, so there is no ratio to convert." `missingness`, `tipping_gamma`: NOT_APPLICABLE,
    INVALID_DECLARATION, "this fit has no missing outcome, so no observation mechanism exists to
    tilt; the estimator does not yet accept one (X10)." (n3)
- `INTERPRETERS` (4703): `_support_item`, `_score_item` and `_nuisance_item` gain a
  `dose_response` branch for the new reports (or new interpreters routed by family). A
  `variable_importance` item composes per candidate (3.5). `_score_item` gains a
  `DebiasingScores` branch returning `completed` (M5, section 2). `_support_item`'s dose branch
  returns `completed` or `warning`, never `passed` (B2).

### 3.2 Effect curve (`_curve_assessment.py`, `effect_curves.py`)

- `CurveDiagnostics` becomes a subclass of `DiagnosticsFacade` (so it inherits
  `_capability_map`, the method, replay, estimand and request gates, `_capability_for_arguments`,
  `_validated_arguments`, `run_all`, `__getstate__`). It overrides `support`,
  `nuisance_models` and `score_equations` (delegating to the producing fit, as now) and keeps
  the five curve operations. Each public method calls `self._require(operation)` first, as the
  base facade's methods do, and caches through `_cached` with the operation's name and normalized
  arguments, so a combined report and a direct call share one answer. `influence` is overridden
  with its refusal (m1). Its own `capabilities` and
  `capability` (313-337) go; the base class's are used.
- `EffectCurveResult` (622): add `sensitivity` (a `SensitivityFacade`), `validate()`,
  `assess()` and `replayability`, written as on `AdaptiveTMLEResult`
  (`estimators/atmle_result.py:632-702`). `diagnostics` keeps its name and now returns the
  subclass.

### 3.3 Structural nested mean model (`longitudinal/structural.py`)

- Rename the field `diagnostics` (2166) to `structural_diagnostics` (the `StructuralDiagnostics`
  record). The package keeps no backward compatibility (`CLAUDE.md`), so update every reader in
  the same change: the summaries (`longitudinal/_record_summary.py`,
  `longitudinal/_structural_summary.py`), the overlap plot and its margin note
  (`plotting/_overlap_time.py:545`, 587), the learners and calibration plots (M6, section 6), tests
  (`test_structural_nested_mean.py:1094-1099`, `test_plotting_x100.py:592-662`,
  `summary_fixtures/_record_readers.py:315-324`, `test_structural_refutation.py:240-251`, and
  every other hit of `grep -rn "\.diagnostics"` on a structural result) and docs
  (`structural-dynamic-effects.md:367`). The tutorial does not read the field (m6).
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
  not O(n x nodes) (`NODE_MEMORY_BUDGET`, 54). Each pair's scaled standard error for the score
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
  a method recorded on `ImportanceFacts` at run time (new field `fitted_method`; every candidate
  shares one estimator, and a `keep_fits=False` result keeps no fit to read it from); an
  `assessment_cache` field; `diagnostics`, `sensitivity`, `validate()`, `assess()`,
  `replayability`. Update `test_variable_importance_retention.py:185-210`, which builds
  `ImportanceFacts` (m6).
- The refusal of `fits` (`variable_importance.py:150-157`) moves to one module constant
  `KEEP_FITS_REFUSAL: Refusal`, which the property raises and every composed row carries on a
  `keep_fits=False` result (the K7 requirement).
- `CandidateDiagnostics(DiagnosticsFacade)` and `CandidateSensitivity(SensitivityFacade)` (M1).
  A composed row is built only from the candidates' own facades, each of which has already applied
  its method, replay, estimand and request gates. So the VI facades override, and do not inherit:
  - `_gated_map` and `_capability_map`: per operation, the composition of the candidates' rows
    for the bare request; `_capability_for_arguments(operation, request)`: the composition of
    each candidate facade's `_capability_for_arguments(operation, request)`. No VI-level method,
    replay or estimand gate runs.
  - Composition rule: available when every candidate's row is available; DEFERRED when none
    refuses and some defers (union of `requires_arguments`); otherwise the first refusing
    candidate's status and record, its condition prefixed "candidate {name}: ". `cost`,
    `execution` and `accepts_random_state` take the most expensive candidate's values.
  - `_estimand_candidates`, `_with_default_parameter`, `_evalue_selection` and any other inherited
    helper that reads `self._result.data`, `.estimates` or `.nuisance`: delegate to the candidates
    (the shared alias; each candidate's own default), so nothing reads the VI result as a point
    fit. The implementer lists every such helper by grepping `self._result\.` in
    `_CapabilityFacade`, `DiagnosticsFacade` and `SensitivityFacade`, and overrides each or shows
    that the VI path never reaches it.
  - One invocation point `_invoke(operation, arguments)`: `_require(operation)` against the
    composed row, then the candidate facade's method on each candidate in candidate order, with
    the same arguments and `random_state`. A candidate's `CapabilityError` makes the composed call
    raise, naming the candidate (m5), so the sweep reports a mismatch instead of a partial report.
    It returns `CandidateReports`: a read-only mapping from candidate to report, with `to_frame()`
    stacking the candidates' frames under a `candidate` column where every report has one, and a
    `summary()`. Every public operation method of the two facades routes through `_invoke`.
  - Interpreting: one `CandidateReports` dispatch in front of `INTERPRETERS`, used by `_run_all`
    (2726) and `validate_result` (4812): run `INTERPRETERS[operation](report, candidate_fit, args)`
    per candidate, then combine. Status order (m5): FAILED, then WARNING, PASSED, COMPLETED, then
    the omission statuses; the combined status is the first present. Detail: one clause per
    candidate whose status needs attention ("X2: ..."); `next_steps` the union. The item keeps the
    operation's name, so `ran()` and `must_run` read it as one row.
- Docs and summaries say that each candidate's reading uses that candidate's own estimate and
  unadjusted interval, not the Benjamini-Hochberg adjusted test.

### 3.6 Tests infrastructure

- Kinds (`tests/unit/_capability_sweep_support.py`): `curve_projection` (CATE projection curve),
  `curve_projection_crr`, `curve_projection_one_modifier` (M4: `modifier_stability` refused),
  `curve_projection_repeated` (M4: `targeting_curve` refused), `curve_ep` (the plot tests' EP
  curve: one modifier, declared sieve, so `modifier_stability` and `stability` refuse by rule,
  M4), `curve_without_fit` (`replace(curve, fit=None)`: every row refused by the replay gate),
  `snmm`, `dose_response`, `variable_importance`, `variable_importance_drtmle`,
  `variable_importance_ctmle` (m8), `variable_importance_mixed` (M2: covariates `["W", "X2"]`,
  candidates `["X1", "X2"]`, `adjust_for_other_candidates=False`, so X2 adjusts for W alone and
  its `benchmark` refuses while X1's runs; the implementer confirms that refusal before relying on
  it, and picks another accepted heterogeneity if it does not hold), `variable_importance_no_fits`
  (`keep_fits=False`; `must_run` empty, every row refused with `KEEP_FITS_REFUSAL`). Each kind
  lists its `must_run` snapshot.
- Per-kind arguments (m7): `Kind` gains `arguments: Mapping[str, Mapping[str, Any]]`, per
  operation (curve kinds: `calibration`, `risk_comparison`, `modifier_stability`,
  `targeting_curve` get `n_folds=2`; `stability` gets `n_seeds=2`). `sweep(result, kind_arguments)`
  and `sweep_arguments(result, kind_arguments)` take them, with every caller in
  `test_capability_row_sweep.py` (41-42, 123-125) passing `KINDS[kind].arguments`.
- `_fillers` and `_first_estimand` (2488-2515, M3) become VI-aware: on a VI result, `covariates`
  is a covariate in every candidate's adjustment set and `estimand` the shared alias; on a curve
  or dose-response result, any filler a row could defer on is defined or shown unreachable.
- `Kind.build` (2203-2214, M3) copies nested fits so no inner cache or memoized facade is shared:
  `replace(curve, fit=replace(curve.fit))` (and an EP fit's nuisance fit), and
  `replace(vi, kept_fits={name: replace(fit) for ...})` (bypassing `__post_init__` is not needed,
  since the key set is unchanged). `test_each_build_is_a_fresh_copy_of_one_fit` extends to one
  curve kind and one VI kind, asserting the inner fits' caches start empty.
- `tests/unit/test_sweep_coverage.py`: delete the three `_exempt(..., "X104", ...)` blocks;
  `universe()` adds `method:variable_importance/<m>` for each method in `_FAMILY_METHODS`.
- Mutations (M2): new seams, each failing on exactly its kinds and registered in `SEAMS`:
  M-curve-replay (the curve replay branch reads the fit as kept: `curve_without_fit` fails);
  M-curve-rules (the step in `assessment_capabilities` that applies the M4 rules to the rows is
  skipped, while the shared predicate helpers stay intact so the calls still refuse, r3: `curve_ep`, `curve_projection_one_modifier`,
  `curve_projection_repeated` fail with "declined"); M-vi-compose (the composition reads only the
  first candidate's row: `variable_importance_mixed` fails); M-vi-keep-fits (the composed rows
  ignore `keep_fits`: `variable_importance_no_fits` fails). Then run every existing mutation on
  every new kind and update each `fails_on` that changes: M8 (`_benchmark_gated` identity) gains
  `variable_importance_mixed`, and any other change is explained in the test's comment.

## 4. Tests

New or changed unit tests (fast tier, explicit linear learners):

1. `test_curve_assessment.py`: the existing nine tests keep passing through the subclass; add
   (a) the sensitivity facade refuses every route with P1 and the curve text; (b) `assess()`
   returns validation, diagnostics and sensitivity; the EP curve's `score_equations` item reads
   `completed` with `max_after` in its facts (M5), and a mutation that sends `DebiasingScores`
   down the generic path makes the test fail; (c) on `fit=None` every row reads unavailable with
   the replay record and the saved-curve alternative, and each call raises that same text; on the
   kept fit the same rows run (nonzero witness); a fit whose estimator is removed keeps the three
   summary rows available and refuses the refits (m2); (d) each M4 rule: the row and the call
   refuse with one record on its witness curve, and the row is available on a curve that does not
   meet the predicate; (e) `influence` refuses with its record (m1).
2. `test_structural_nested_mean.py` and `test_structural_refutation.py:240-251`: the renamed
   field; the redirect rows name `structural_diagnostics.*`; `diagnostics.capabilities` equals the
   structural rows; `assess(include_refits=True, arguments={"refute": {"n_replicates": 1}})` runs
   `refute` and reports every other row omitted with its record.
3. `test_dose_response_assessment.py` (new):
   - support: the report equals `pair_support` row for row. The item reads `warning`, with the
     count and the X95 wording, on a declaration whose tail pair is below the floor, and
     `completed` when no pair is; never `passed` (B2; witness both ways).
   - score: on a Gaussian outcome whose range is about 8, the ratio uses the scaled SE. A stored
     score of `0.5 x` the threshold passes and `2 x` fails (fed through the record), so a wrong
     scale flips one of the two (m3).
   - nuisance record (B1): (a) the record's predictions equal `nuisance.outcome.observed` from an
     independent `fit_nuisances(...)` call with the result's folds, scaler and seed; (b) fold flip:
     flip fold 0's outcomes, refit the dose-response fit with the same folds and a fixed
     `q_bounds` (so the outcome scaling cannot move), and assert the
     record's fold-0 predictions do not move while the other folds' do; (c) a deliberate mutation
     at the record-building seam (fill it from the targeted vector, or from an in-sample refit)
     makes (a) fail; (d) every array in the record has length n; (e) on `cross_fit=False` the
     report's `evaluation` reads in sample and the text drops "held-out" (m4).
   - `influence` runs and equals the estimates' stored curves (m1).
4. `test_variable_importance.py`:
   - composition on the `variable_importance_mixed` law: the composed `benchmark` row carries X2's
     record prefixed "candidate X2: "; on the clean law the row runs and returns one report per
     candidate equal to each fit's own call (frames equal); a refit operation (`refute`,
     `n_replicates=1`) runs on a VI result whose candidates can run it (the M1 witness: a VI-level
     replay gate would refuse it).
   - `keep_fits=False`: every row unavailable with `KEEP_FITS_REFUSAL`, and `fits` raises the same
     record.
   - status combination: one candidate in `warning` and one `completed` give `warning`; a
     candidate's `CapabilityError` inside a composed call raises, naming the candidate (m5).
5. The sweep, its per-kind arguments, the fresh-copy test and the mutations, as in 3.6.
6. Contract and coverage tables: `test_assessment_contract.py:263-293` (family set gains
   `dose_response` only, since that set equals the families with rows and variable importance
   declares none, r2); `test_summary_coverage.py:108-129` (fixtures for
   `DoseResponseSupportReport`, `DoseResponseScoreReport`, `CandidateReports`); any other table
   that pairs `ASSESSMENT_CAPABILITIES` or `SENSITIVITY_ROUTES` with families (m6). Update the
   tables, not their assertions.
7. Plot matrix (M6): the pinned `EXPECTED` edits of section 6, and the new kinds in
   `test_no_plot_crashes_on_a_capability_sweep_kind` (1095-1102).

Sign, mask and guard witnesses: the replay gate (1c), the curve rules (1d, M-curve-rules), the
keep-fits guard (4), the composition mask (4, M-vi-compose), the score scale (3), the record's
out-of-fold source (3, B1). Each has a deliberate-mutation control.

## 5. Studies

None. No supported operation makes a statistical claim that is not already the producing fit's:
the curve readings are point readings already measured by `ep-assessment`; the dose-response
readings restate stored numbers; a candidate's report is its own fit's. No verdict rule is added
to `VERDICT_EVIDENCE`. CPU budget: 0.

## 6. Plots and assessment

Plots (M6). `calibration()` and `learners()` probe `result.diagnostics.nuisance_models()`
(`plotting/_diagnostics.py:229-234`, 950-956), so the new facades change pinned outcomes:

- Dose response (`test_plotting_result_matrix.py:698-699`): `calibration` draws the outcome
  regression's calibration from the new nuisance report (a restatement of the record; intended)
  and `learners` draws from the report's learner diagnostics, or refuses with the report's own
  omission if it has none. Pin whichever the code gives after the change, each read by a test.
- SNMM (710-711): `learners` and `calibration` refuse today; after the change their refusal
  texts may change (the facade's redirect row, or the renamed field). Pin both outcomes as the
  code gives them (r1). The overlap plot reads the renamed field (545, 587).
- Variable importance: stays in `NOT_FITS` (453), since each candidate is a point fit. The new
  VI kinds enter the no-crash test; every plot keeps refusing cleanly (a `TypeError` or
  `CapabilityError`), and the test pins that, because `vi.diagnostics` now exists and
  `calibration`/`learners` would otherwise reach `CandidateReports`: they refuse it with
  API_REDIRECTION to `result.fits[c]`.
- Curves: unchanged outcomes; the curve kinds enter the no-crash test.

Assessment, per result (S supported with its test; R refused with code and roadmap; N/A):

| operation | curve | SNMM | dose response | variable importance |
| --- | --- | --- | --- | --- |
| support | S (4.1, sweep) | R API_REDIRECTION | S (4.3) | S per candidate (4.4) |
| nuisance_models | S | R API_REDIRECTION | S (4.3) | S per candidate |
| score_equations | S | N/A INVALID_DECLARATION | S (4.3) | S per candidate |
| corrections | N/A | N/A | N/A | per candidate |
| truncation_curve | R IMPLEMENTATION_GAP P1 | N/A | N/A | per candidate |
| influence | R (m1) | as today | S (4.3) | R API_REDIRECTION |
| refute | R IMPLEMENTATION_GAP P1 | S (4.2, sweep) | R IMPLEMENTATION_GAP X82 | per candidate |
| curve operations (5) | S, with the M4 rules | absent | absent | absent |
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
- `docs/technical-reference/structural-dynamic-effects.md` (367): the renamed field,
  `diagnostics` and `assess()`.
- `docs/technical-reference/dose-response.md`: a short "Assessing the curve" section: the
  reports, that the score check restates convergence and the Kish floor is provisional (X95), and
  the refusals, linking the roadmap items.
- Variable importance reference page (find it with `grep -rln variable_importance docs`): a
  paragraph on per-candidate assessment, that a bound reads the candidate's own unadjusted
  estimate, and the `keep_fits=False` refusal; `docs/architecture-invariants.md:287` (the
  `keep_fits` row).
- `docs/user-guide/conditional-effects.md:105-125` (reader page for `curve.diagnostics`):
  `assess()` and the saved-curve refusal, in plain words.
- `docs/api/results-assessment.md`: the new public classes.
- `docs/technical-reference/scope-and-refusals.md`: the new refusal rows (borrowed from the
  owning pages).
- `docs/technical-reference/validation-methods.md` and `docs/user-guide/capabilities.md`: the
  families in any capability table (borrow from the owning pages; do not copy lists).
- `docs/roadmap.md`: X82 gains part K (dose-response refutation and omitted-variable and
  marginal bounds); X66 gains a part for the dose-response replay. X104 has no roadmap section,
  so `docs/roadmap-delivered.md` gets an X104 row linking the roadmap at the merge's parent.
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
   (needed by the sweep) and leaves its readings where they are. Review: agreed.
2. Should variable importance compose candidates, or only redirect to `result.fits[c]`?
   Recommendation: compose. A screening run is where positivity fails for some exposures and not
   others; one `assess()` that names the failing candidate is the useful answer, and it is a
   finite partition of operations that already run. Review: agreed, with M1 to M3 applied.
3. Dose-response `nuisance_models` needs a new O(n) record on the result. Recommendation: keep
   it; the outcome regression's held-out fit is the main check a user of the curve lacks, and the
   cost is small next to the fit's node predictions, which stay unkept. Review: agreed, with
   B1's witness and m4's evaluation label.
