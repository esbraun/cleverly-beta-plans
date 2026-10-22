# X82 part D plan: assessment family and refute adapter for the structural nested mean model (rev 2)

- Row: X82 part D (TRACKER row 31; X82-plan.md rev 5, sections 5.1.2, 5.13, 6, 7.1 row D).
  Absorbs X74 (a).
- Base: cleverly-tmle main 7084e2b5 (C1 #391 merged at 06d50f17). C2+C3 #397 rewrites
  `validation/refute.py`; this part keeps its logic in a new module and edits the shared
  `refute.py` dispatch only after #397 merges.
- Branch: `claude/project-thread-oewvq8` in both repos. Thread "SNMM refuters (X82 part D)".
- No study gates this PR (X82 7). Study SD (cell SN1) follows as its own declaration.

## Rev 2 changes

Rev 1 was approved by the X82 planning thread with one required fix and three nits. Rev 2 records
what the implementation does about each, and two deviations.

| item | change | evidence |
| --- | --- | --- |
| required fix 1: refits must reproduce learner seeds | an unseeded fit draws one `fit_seed`, records it in `result.config.fit_seed`, and seeds both the split and every ensemble that inherits a seed. `refit(frozen_seeds=(fit_seed,))` reproduces the fit | `test_refit_with_the_fit_seed_reproduces_an_unseeded_fit`; the paired-shift witness is exactly 0, and the mutation that drops the seed gives a nonzero shift |
| nit 2: subset on an in-sample adaptive fit | the subset reading runs on the plug-in SE and prints `passed=None` | `test_subset_reads_the_plugin_error_of_an_in_sample_adaptive_fit` |
| nit 3: a thin subset fails part way | every draw is checked before the first subset refit; a fold with fewer than 2 units of a level at a categorical node refuses (`INVALID_DECLARATION`) | `test_a_thin_subset_refuses_before_the_first_refit` |
| nit 4: plan for the negative control | `negative_control_outcome` and its pre-treatment form run after #397 (section 2.3) | section 3 rows below |
| deviation: no regimen positivity check | the placebo runs no regimen positivity check on a structural fit. A contrast is read from the blips, which are 0 on the placebo law, so it needs no unit that follows the regimen | the module docstring of `_structural_refute.py` |
| deviation: the audit row covers the in-sample paths | three rows, not one: cross-fitted, in sample with GLMs, in sample with another learner | `LINEAR-REMAINDER-AUDIT.md` |

## 1. What exists

`StructuralNestedMeanResult` declares `fitted_method = "snmm"` and no `assessment_family`, so
`assessment_capabilities` raises a bare `TypeError`, and `refute` cannot run. The result already
has a field named `diagnostics` (`StructuralDiagnostics`: eigenvalues, extreme shares, learner
diagnostics). The result keeps `estimator` (a copy of the settings) and `folds` (one split; the
estimator has no repeats).

## 2. Design

### 2.1 Family and declarations

| item | decision | reason |
| --- | --- | --- |
| family name | `assessment_family = "structural"` | the result is not a `LongitudinalResult`: no repeats, no regimen plans, no stagewise targeting state. A separate family keeps every longitudinal branch from reading SNMM fits by accident |
| facades | the free functions only: `assessment_capabilities(result)`, `cleverly.validation.refute(result)`, plus `result.sensitivity` | `result.diagnostics` is already the `StructuralDiagnostics` field. Renaming it is out of scope; `DiagnosticsFacade(result)` still works when constructed |
| `replayability` | structural branch: `summarize_existing_artifacts=True`, `rerun_configuration=True` when the result keeps its estimator; every other slot `False` | the refute row needs `rerun_configuration`, as in C1 |

One row per diagnostic operation in `ASSESSMENT_CAPABILITIES`, `methods=("snmm",)`:

| operation | row | refusal |
| --- | --- | --- |
| `support` | unavailable | `API_REDIRECTION`: the positivity record is `result.diagnostics.smallest_eigenvalue` and `.extreme_share` (the fit refuses below the eigenvalue floor) |
| `nuisance_models` | unavailable | `API_REDIRECTION`: `result.diagnostics.learner_diagnostics` and `n_constant_fits`. No held-out nuisance report is built for the product means `m_{j,t}` |
| `score_equations` | not applicable | `INVALID_DECLARATION`: g-estimation solves its linear estimating equations exactly by a backward linear solve; no targeting step iterates |
| `corrections` | not applicable | `INVALID_DECLARATION`: as for the longitudinal row |
| `truncation_curve` | not applicable | `INVALID_DECLARATION`: no mechanism bound enters the estimate (`positivity_margin` truncates nothing) |
| `refute` | available, `execution="refit"`, `requires_replay="rerun_configuration"` | - |

`result.sensitivity` (new property) returns `SensitivityFacade`, whose `_declared` gets a
structural branch. Every row refuses, matching the SNMM column of the X82 matrix:

| operation | status | reason and roadmap |
| --- | --- | --- |
| `omitted_confounding`, `robustness_value`, `elements`, `contour`, `benchmark` | unavailable | `IMPLEMENTATION_GAP`, roadmap X82 section 9 exclusion carried by F16: no Riesz representer of a g-estimation blip is derived (R3) |
| `evalue` | unavailable | `IMPLEMENTATION_GAP`, F16: no E-value conversion of a blip coefficient is derived |
| `simulated_confounding` | unavailable | `IMPLEMENTATION_GAP`, F13 (the matrix's X) |
| `missingness`, `tipping_gamma` | not applicable | `INVALID_DECLARATION`: the estimator refuses missing outcomes and censoring, so no observation mechanism exists (matrix "-") |

Test (roadmap D acceptance): on a structural fit, every row of `assessment_capabilities` and of
`result.sensitivity.capabilities` is available and runs, or refuses with a reason code; every
`IMPLEMENTATION_GAP` refusal names a roadmap id; calling each refused operation raises
`CapabilityError` with the same record. The contract test of the families widens to three.

### 2.2 Refit hook

`StructuralNestedMean.refit(data, *, random_state=None, frozen_folds=None, frozen_seeds=None)`,
the same signature as `_SequentialEstimator.refit`. It copies the settings, sets
`simultaneous=False`, and uses `frozen_folds[0]` as the outer split when given (one split: the
estimator has no repeats; a length other than 1 raises). `frozen_seeds[0]` reseeds the split
draw. `check_model`'s `_refit` reuses it.

### 2.3 Refute adapter (`validation/_structural_refute.py`)

Tests that run: `placebo`, `random_common_cause` (with `noise_nodes`), `subset`,
`bootstrap_stability`, `negative_control_outcome` (rev 2). Every other test refuses before any
refit with `IMPLEMENTATION_GAP`, roadmap X82 (section 2.5).

| test | construction | null or reference | rung now |
| --- | --- | --- | --- |
| `placebo` | the C1 Markov kernel (5.1.2). The SNMM panel has no censoring, no events and no held or known nodes (the estimator refuses them), so the mask is empty | `blip[...]` and `ate_regimen[...]` read 0 exactly (5.1.2 proof, step 4: every `Q_t` is free of `ā'_t`, so `E[Y - Σ_{j≥t} Z_j'ψ_j | H_t, A_t]` is free of `A_t` at `ψ = 0`, and `ψ = 0` solves the population score; the Jacobian is non-singular, so it is the unique root). `ey_reference` and `ey_regimen[...]` have no constant null and refuse placebo, as levels do elsewhere | descriptive (no registry row; SD adds it) |
| `random_common_cause` | one baseline N(0, 1) column, plus one per node with `noise_nodes=True`. Each refit keeps the original split (`frozen_folds=(result.folds,)`), so the paired shift carries no fold noise on an unseeded fit | target unchanged | L0 descriptive |
| `subset` | units drawn without replacement (whole clusters), each keeping its original fold label | the 4.2 `rho` reference with the fit's SE | descriptive until SD; theory V within scope once the audit row reads "no" (section 2.4) |
| `bootstrap_stability` | copy-fold resampling of C1 | none | L0 descriptive |
| `negative_control_outcome` (rev 2) | the control replaces the outcome through `with_outcome`; the refit keeps the original split and `fit_seed`. The pre-treatment form reads the baseline as the adjustment set, as in C2. A control outside {0, 1} needs a regression learner: when `regression_learner` is `None` and the outcome learner only classifies or is a binomial `GLM`, it refuses before any refit | 0 for blips and contrasts; levels refuse | descriptive until SD; V within scope by the audit row |

Placebo positivity: a static regimen with kernel probability 0 prints the C1 reason and runs no
refit, read from `result.static_regimens`. A placebo law whose drawn treatment leaves a node's
Jacobian block below the floor raises the estimator's own refusal from the refit; no draw
is silently skipped.

`fit_configuration` gets a structural branch: method `StructuralNestedMean`, estimand kind the
parameter stem (`blip`, `ate_regimen`), outcome family, treatment kind, learner fingerprints of
`outcome_learner`, `treatment_learner` and `regression_learner`, folds, inference status, `n`,
width over `n`, clusters, arms, `nodes = T`. No `VERDICT_EVIDENCE` row names it, so every
verdict is `None` (empty-registry test extended to a structural fit).

### 2.4 Linear-remainder audit row

`structural-dynamic-effects.md` ("The estimating equation") shows that every nuisance regresses
an observed variable on `H_t`, and the node remainder is
`R_t = E[δ_{t,t} δ_q] - Σ_{j≥t} E[δ_{t,t} δ_{j,t}'] ψ_j`: a sum of products of nuisance errors.

| method / path | condition | exposure | status | detecting cell | action |
| --- | --- | --- | --- | --- | --- |
| `StructuralNestedMean`, cross-fitted, any learner | Lewis and Syrgkanis (2021), supplement Theorem 8: product rates, average positivity, the linear SNMM | **no**: product remainder; no nuisance is fitted on an estimated index | `influence_curve` with the model label | not needed | none |
| the same, `n_folds=1`, every learner a `GLM` | correct GLMs | no | `influence_curve` | - | none |
| the same, `n_folds=1`, another learner | no source | no interval | `adaptive_baseline_plugin` | - | none |

This row goes into `LINEAR-REMAINDER-AUDIT.md` (plans PR) and replaces footnote 6 and the 5.13
SNMM row of `X82-plan.md`: subset and the negative control become "V within scope" for SNMM
(still descriptive until SD registers SN1). The reader-facing statement goes into
`structural-dynamic-effects.md` (a short "Refutation" section) and the SNMM rows of
`validation-methods.md`.

### 2.5 Left for later inside X82

- Held-design generated outcomes for SNMM (matrix row "V"): part E.
- `future_treatment` and `bootstrap_measurement_error` on SNMM: refused, X82 (roadmap part D table).

## 3. Witnesses and mutation controls

| claim | witness | mutation control |
| --- | --- | --- |
| blip null on the placebo law | exact two-node law, enumerated: under `P(O⁻) × K(Ā')` the population g-estimating equation at `ψ = 0` is 0 to `1e-12`, and the population solution of a feature set reading `W` and `A_1` is 0. A nonzero witness: the same enumeration on the observed law gives blips of known nonzero value | a pattern-stratified placebo (draw depends on `L_2`) gives a nonzero population blip |
| refit uses the frozen split | the refit's folds equal `result.folds` labels, sliced on subset | a refit that redraws folds fails |
| paired shift on an unseeded fit | a learner that ignores the noise column gives shift exactly 0 | refit without `frozen_folds` gives a nonzero shift |
| empty registry | every structural `passed` is `None` | - |
| declarations | every operation runs or refuses with a code; gap refusals carry an id | a row with an `IMPLEMENTATION_GAP` refusal and no roadmap fails the `Refusal` constructor |
| levels refuse placebo | `ey_reference` raises `CapabilityError` before any refit | - |
| negative control reads the control's blip (rev 2) | a control independent of treatment: z below 2 | a control that `A1` moves beyond its history: z above 5 |
| control refit keeps split and seed (rev 2) | the recorded `refit` call carries `frozen_folds` equal to the fit's labels and `frozen_seeds == (fit_seed,)` | - |
| continuous control learner refusal (rev 2) | a binomial `GLM` outcome learner refuses; adding `regression_learner=GLM()` runs | - |

## 4. Files

`src/cleverly/longitudinal/structural.py` (family, `refit`, `sensitivity`),
`src/cleverly/assessment.py` (rows, replayability, sensitivity branch),
`src/cleverly/validation/_structural_refute.py` (new), `src/cleverly/validation/_interpretation.py`
(configuration branch), `src/cleverly/validation/refute.py` (dispatch only, last),
`tests/unit/test_structural_refutation.py` (new), contract tests, docs
(`structural-dynamic-effects.md`, `validation-methods.md`, `scope-and-refusals.md`,
`roadmap.md` X74 and X82 part D), prose ledger.
