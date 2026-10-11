# X29 plan: per-arm outcome-adaptive C-TMLE with baseline strata and missing data (rev 1)

Row: X29, "Per-arm outcome-adaptive C-TMLE with baseline strata and missing outcomes". X17 adds the
row to `docs/roadmap.md` (X17 plan rev 2, section 2.7) at priority 1.12, beside verdict row (m) of
`natural-extension-verdicts.md`. Worktree `C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x29`,
branch `agent/beta-x29`, at origin/main `d7727727` (PR #268). **Implementation starts after X17
merges** (checklist step 0). Every X17 name below (`oat_design`, `per_arm_design_admits`,
`OAT_PER_ARM_INFERENTIAL`, `CTMLEOutcomeAdaptiveFit.design`, `tests/studies/oat_per_arm_laws.py`,
`run_drtmle_oat_per_arm.R`, study `ctmle-oat-per-arm`) is the planned name. Step 0 re-reads them
from the merged code.

Sources: `_x17_bcvdl.txt` (Benkeser, Cai and van der Laan 2020, arXiv:1901.05056v1), the X17 plan
and review, `_x18_estimate.R` (drtmle 1.1.2 `estimateG`), and main at `d7727727`:
`estimators/ctmle.py`, `estimators/composite.py` (X23), `estimators/_strata.py`,
`estimators/reduced.py:893-960` and `tests/unit/test_stratified_drtmle_exact.py` (stratified DR-TMLE,
the X8 verdict (i) machinery), `estimators/tmle.py:1625-1990` (the missing-outcome contracts),
`sensitivity/missingness.py:224-264` (the tilt rules).

---

## 1. Scope, contract, definition of done

### 1.1 What ships after X17

| configuration | X17 status | why |
| --- | --- | --- |
| per-arm, complete, no strata, fixed or no weights, any `repeats`, in sample or cross-fitted | `influence_curve` (flag `OAT_PER_ARM_INFERENTIAL`) | Theorem 1, parts (a)-(f) |
| per-arm with `strata=` (in sample or cross-fitted) | `generated_design_plugin` | the X17 design ignores `S`. Theorem 1 inside a stratum needs `P(A = a \| Qbar(a, W), S = s)` |
| per-arm with `delta=`, in sample | `generated_design_plugin` | the X17 design multiplies the per-arm `g_a(Qbar(a, W))` by the full-`W` `pi(a, W)` from the base fit. That product is not a projection on the design, so Theorem 1 does not apply |
| per-arm with `delta=`, cross-fitted | refused before any learner (`tmle.py:1851-1857`, the C-TMLE clause of the arm-indexed stacked contract) | |
| any `oat` fit with `ey_obs`, `par` or `paf` and `delta=` | refused (`tmle.py:1959-1970`, the natural-course contract: "use ordinary TMLE ...") | |
| any `CTMLE` fit with `treatment_delta=` | refused (`composite.py:461-467`, the F5 collaborative clause) | |
| `missingness_tilt` on an `oat` fit with `delta=` | runs, plug-in columns only | reads the full-`W` `pi(a, W)` |

### 1.2 What this row changes

X29 makes the per-arm design stratum-local and adds per-arm observation factors on the same scalar
design. **Product form, not one composite regression** (decided, 5 Q1). For arm `a`, with
`q_a = Qbar_n(a, W)`:

| factor | regression | rows it is fitted on |
| --- | --- | --- |
| treatment (X17) | `1{A = a}` on `q_a` | rows with a recorded treatment |
| outcome observation (new) | `Delta` on `q_a` | rows with `A = a` (and a recorded treatment) |
| treatment observation (new, only with `treatment_delta=`) | `Delta_A` on `q_a` | every row |

With `strata=`, each factor is fitted inside each stratum, on that stratum's rows of each training
complement. The product of the factors is `P(C_a = 1 | q_a)` (or `P(C_a = 1 | q_a, S)`), where
`C_a = Delta_A Delta 1{A = a}`. This is the law of total probability on the design sigma-field, so
it holds for every law. It is the composite mechanism of X23, regressed on the design instead of on
`W`.

- **Missing outcome only.** The fit stays on the shipped `"missing_outcome"` route
  (`missing_data_route` returns it, because `CTMLE` has no `guard`). `nuisance.propensity` is the
  per-arm treatment factor and `nuisance.missingness` is the `(n, K)` observation factor. The arm
  covariate `1{A=a} / (g_a pi_a)` on the observed rows is `C_a / P(C_a = 1 | q_a)`, which is the X23
  composite covariate bit for bit (`dr-tmle/theorem.md`, "The bounds": "without a missing treatment
  the composite's initial covariate is the shipped missing-outcome covariate ... bit for bit").
- **Missing treatment.** The fit takes the X23 `"composite"` route. `composite_state` builds the
  view and the product. `treatment_observation` becomes `(n, K)` for this fit (one column per arm,
  because each arm has its own design). The `(n,)` form stays for TMLE and DRTMLE.
- **Natural course with `delta=`.** `natural_course_submodel` reads `pi` at the realised arm, which is
  `P(Delta = 1 | A, Qbar(A, W))`. That is the adaptive design of Theorem 1 with `Delta` as the
  treatment and `(A, W)` as the covariates. No new nuisance is needed. `ey_obs`, `par` and `paf`
  therefore ship with missing outcomes.
- **No new targeting code.** The stratified submodel (one block `I(S = s) H / P_n(S = s)` per stratum,
  `tmle.py:3320-3335`), the mean and natural-course fluctuations, `embed_stratum_curve`, the stacked
  covariance and the band are shipped.

### 1.3 Contract (new subsection of `collaborative-tmle.md`, after the X17 per-arm contract: "Baseline strata and missing data in the per-arm design")

| item | content |
| --- | --- |
| base result | Benkeser, Cai and van der Laan (2020), Theorem 1, as the X17 contract states it (same locators, conditions (i)-(vi), the R21-R24 mechanism, the measurability step, the source's own SE warnings) |
| step (g): baseline strata | a finite partition into a fixed number of strata with `P(S = s) > 0`. A stratum parameter is the parameter of the law given `S = s`. Theorem 1 applies inside each stratum, with the design `P(A = a \| Qbar(a, W), S = s)` fitted inside the stratum. The measurability step holds, because the stratified update `Q*(a, W) = expit(logit q_a + sum_s eps_{a,s} 1{S=s} / (P_n(S=s) g_{a,s}(q_a)))` is a function of `(q_a, S)`. The marginal estimate is the `P_n(S = s)` mixture. Its curve is the linearity curve with the mass term (`embed_stratum_curve`). The marginal design conditions on `(q_a, S)`, which is finer than the unstratified `q_a`, so the marginal estimate differs from an unstratified fit. This is the convention of stratified DR-TMLE (`dr-tmle/supported-estimands.md`, "Baseline strata") |
| step (h): missing outcome, arm means | an indicator reduction. On `O'_a = (W, C_a, C_a Y)` with `C_a = Delta 1{A = a}`, Theorem 1 applies as stated, with the regression `E[Y \| A = a, Delta = 1, W]` and the design target `P(C_a = 1 \| q_a)`. The fit estimates that target as the product `P(A = a \| q_a) P(Delta = 1 \| A = a, q_a)`. Then the X17 stack (b), contrasts (c), cross-fitted form (d) and fixed weights (e). Appendix C (p. 24) is about general CAR strategies, and it does not record this reduction as open |
| step (i): missing treatment | the same reduction with `C_a = Delta_A Delta 1{A = a}` and three factors. In sample only. The identification conditions are the X23 composite conditions |
| step (j): natural course with a missing outcome | Theorem 1 with `Delta` as the treatment, `X = (A, W)` as the covariates, and `Qbar(A, W) = E[Y \| A, Delta = 1, W]`. The design is `(A, Qbar(A, W))`, a finite refinement of the scalar design by the arm. The natural-course update `expit(logit Qbar(A, W) + eps / pi_A(Qbar(A, W)))` is measurable in that design. `par` by linearity and `paf` by the delta method on the stack with the arm means |
| one estimator, two routes | the missing-outcome route and the X23 composite route give the same arm covariate without a missing treatment. A fast test checks the identity (3.1 #6) |
| inherited conditions | the X17 conditions (i)-(vi), with (iii) operational for **each factor**: each factor learner is consistent for its projection at `o_p(n^{-1/4})`. Positivity: each factor's projection lies inside its bound (`g_bounds` for the treatment factor, `nuisance_bound` below for each observation factor). The X23 identification conditions: `Y(a) ⊥ A \| W`; `Y(a) ⊥ Delta_A \| A, W`; `Y ⊥ Delta \| A, Delta_A = 1, W`; `W` complete on every row. With strata: a fixed number of strata, each with positive mass, and the conditions inside each stratum |
| admitted (status `influence_curve`) | every X17-admitted configuration with `strata=`, `delta=` or both, in sample and cross-fitted; and `treatment_delta=` in sample, with or without `strata=`. Estimands: `ey, ey1, ey0, ate, rr, or`; plus `ey_obs, par, paf` without a missing treatment. Outputs as X17 (intervals, p-values, band at `repeats=1`, X20 contrasts, E-value with CI, `variable_importance`). Conditions: `repeats=1` with missing data (2.5), and the flags of 2.4 |
| still `generated_design_plugin` | every `oat_design="shared"` fit (F19); a per-arm fit with missing data and `repeats > 1` (F21) |
| still refused | 2.6 |
| bootstrap | diagnostic framing on every `oat` fit (X17 2.4) |

### 1.4 Definition of done

- The per-arm design fits per stratum and fits the observation factors (1.2), in both builders.
- The X17 complete, unstratified per-arm arrays are byte-identical to the X17 baseline (3.6). So are
  the shared-design arrays, the X23 composite arrays and the stratified DR-TMLE arrays.
- Admitted fits (1.3) take `influence_curve`. Non-admitted per-arm fits take
  `generated_design_plugin` with the 2.7 reason. The 2.6 refusals raise their exact messages before
  any learner.
- The fast tests, witnesses and mutation controls of 3.1 and 3.2 pass.
- The registered study `ctmle-oat-per-arm-strata-missing` (3.4) runs once, last, and publishes under
  its declared policy. The revert flags apply as declared.
- Docs (step 9), verdict row (m) "shipped", the prose ledger judged, and the roadmap edits (step 10).
- `ruff format`, `ruff check`, `mypy`, the fast suite, `python -m tests.prose` and `nox -s docs` pass.
  CI is green, and the PR reads MERGEABLE.

### 1.5 Parity table

| comparator | construction | `cleverly` after X29 |
| --- | --- | --- |
| `drtmle` 1.1.2 (`538a3a2`), binary recode per arm (X17 3.3), plus `DeltaY`, `stratify = TRUE` | `estimateG` under `adapt_g` sets the design to the `Qn` columns (`_x18_estimate.R:70-95`). With `glm_g` and `stratify = TRUE` it fits `DeltaY ~ glm_g$DeltaY` on rows with `A == a` and `DeltaA == 1` (lines 495-523). `gn = gn_A * gn_DeltaY * gn_DeltaA` (lines 587-590) | the product form of 1.2, in sample: the paired primaries `missing_outcome` and `three_arm_missing` |
| the same call with `DeltaA` | `DeltaA ~ glm_g$DeltaA` on every row of the `Qn` design (lines 116-169); `A` on rows with `DeltaA == 1` | the three-factor product, in sample: the paired primary `missing_treatment` |
| the same call on each stratum's rows | the stratum parameter is the parameter of the subset law | the stratum estimates, in sample: the paired primary `strata` |
| `drtmle` with `cvFolds > 1` | stitched out-of-fold `Qn` (X17 1.5) | no parity claim |
| natural course | `drtmle` has none with `adapt_g` (a one-level `a_0` fails, X17 3.3) | truth only |

---

## 2. Design

### 2.1 Nuisance code (`ctmle.py`)

- **One helper per arm and factor.** `_per_arm_factor(learner, design_column, target, fit_mask,
  folds, data, seed)` wraps `cross_fit_predictions(..., task="classification", classes=(0.0, 1.0),
  clip=(0, 1), fit_mask=...)` and returns the class-1 column. With strata it loops over the strata
  and stitches the predictions by stratum. This is the `_stratified_column` pattern
  (`reduced.py:893-945`). The helper sits in `ctmle.py`, so `reduced.py` and the DR-TMLE arrays stay
  untouched.
- **Fit masks.** Treatment factor: recorded treatment (`data.treatment_recorded`) and, with strata,
  `S == s`. Outcome observation factor: `A == a`, recorded treatment, and `S == s`. Treatment
  observation factor: `S == s` only.
- **Constant targets.** If a factor's training target is constant at 1 inside a mask (for example no
  missing outcome among arm `a`'s rows in stratum `s`), the factor predicts 1 there and fits no
  learner. Step 5 checks how `predict_probabilities` handles a single class. A target that is
  constant at 0 is refused before any learner (2.6 R3).
- **Cross-fitted.** `_cross_fit_outcome_adaptive.run_fold` builds `generated` from the fold's outcome
  model as now. Then it fits each factor on `train` rows under the masks above, per stratum, and
  predicts the `test` rows. The X17 nesting is unchanged: no validation outcome and no validation
  `Delta` reaches its own row's factors.
- **Base fit.** `_fit_nuisances` gains `fit_observation: bool = True`. A per-arm fit passes `False`,
  so the full-`W` `pi(a, W)` and `P(Delta_A = 1 | W)` are not fitted. The shared design and the
  selector strategies keep `True` and stay byte-identical.
- **Seeds.** One seed for every arm, factor and stratum, as X17 2.1.
- **`CTMLEOutcomeAdaptiveFit`** gains `strata: tuple[str, ...]`, `factors: tuple[str, ...]` (for
  example `("P(A=a|Qbar(a,W),S)", "P(Delta=1|A=a,Qbar(a,W),S)")`) and
  `risk_by_factor: Mapping[str, float]`. `describe()` and `summary()` name the factors and the strata.
  The diagnostics list carries one entry per arm, factor and stratum.

### 2.2 Shared machinery edits

| file | edit |
| --- | --- |
| `estimators/_strata.py` | new `refuse_untrainable_stratum_designs(data, folds)` (2.6 R3). It reads the data and the drawn folds only. Without strata it checks the whole sample as one stratum |
| `estimators/composite.py` | `composite_mechanism` and `composite_clipping_mask` accept `treatment_observation` of shape `(n,)` or `(n, K)`. `(n,)` keeps the current arithmetic bit for bit. `missing_treatment_refusal`: the collaborative clause applies only when the fit is not a per-arm `oat` fit (2.6 R1). `_message` names per-arm outcome-adaptive `CTMLE` among the supported fits |
| `estimators/tmle.py` | (1) a hook `_admits_natural_course_with_missing(self) -> bool` (TMLE: `True`; base for DRTMLE and CTMLE: `False`; CTMLE per-arm `oat`: `True`), read by `_resolve_natural_course_contract` in place of `self._assessment_method != "tmle"`. Every other natural-course clause stays. (2) `CTMLE._on_arm_indexed_stacked_surface` returns `False` for a per-arm `oat` fit, so the TMLE stacked contract does not apply to it. The general scale rule (`_refuse_unbounded_cross_fitted_scale`) still applies |
| `sensitivity/missingness.py` | new rule `("outcome_adaptive_observation", _refuse_outcome_adaptive_observation)` after `"missing_outcome"` in `_FIT_WIDE_TILT_RULES` (2.6 R4) |
| `sensitivity/positivity.py`, `validation/nuisance.py`, `tmle.py:3023` | the factor labels read the fit's design (`P(A=a\|Qbar(a,W))` and so on) instead of `W`, for a per-arm `oat` fit. Audit in step 4 |

### 2.3 Status key

```python
def per_arm_design_admits(estimator, data) -> bool:          # X17 key, extended
    if estimator.strategy != "oat" or estimator.oat_design != "per_arm":
        return False
    if not OAT_PER_ARM_INFERENTIAL:                            # X17 flag
        return False
    if data.has_strata and not OAT_PER_ARM_STRATA_INFERENTIAL:
        return False
    missing = data.has_missing_outcome or data.has_missing_treatment
    if missing and not OAT_PER_ARM_MISSING_DATA_INFERENTIAL:
        return False
    if missing and estimator.repeats > 1:                      # F21, 2.5
        return False
    return True
```

The key reads the configuration and `data` only, never a fitted array. The cross-fitted missing
treatment is refused before the key is asked (2.6 R1).

### 2.4 Revert flags (declared in the declaration commit; `ctmle.py`, beside the X17 flag)

```python
#: Declared True with study ctmle-oat-per-arm-strata-missing. A red listed cell, with no defect
#: found, sets it to False: a per-arm fit with strata= then takes generated_design_plugin.
OAT_PER_ARM_STRATA_INFERENTIAL: Final[bool] = True
#: The same rule for a per-arm fit with delta= or treatment_delta=.
OAT_PER_ARM_MISSING_DATA_INFERENTIAL: Final[bool] = True
```

| flag | listed positive cells (3.4) |
| --- | --- |
| strata | `strata` primary coverage (marginal and every stratum estimand); `interval_calibration/strata_missing`; `simultaneous_coverage/band` |
| missing data | `missing_outcome`, `three_arm_missing` and `missing_treatment` primary coverage (every estimand); `interval_calibration/missing_outcome`; `interval_calibration/strata_missing`; `generated_design/estimated` and `/oracle_design` |

`interval_calibration/strata_missing` is in both lists, so a red there withdraws both. This is
conservative and declared now (5 Q7). The X17 flag gates both. A test monkeypatches each flag and
asserts which configurations withhold (3.1 #9).

### 2.5 Interactions

| setting | decision | argument |
| --- | --- | --- |
| fixed weights | admitted with strata and with missing data | X17 step (e) under the reduction. The stratum mass is `P_n(S = s)` under the weights (`stratum_probabilities`). Evidence: the duplication test (3.1 #10) |
| estimated weights | `estimated_weight_plugin`, through `super()._inference_status` | as X17 |
| repeats, complete data | admitted with strata | X17 step (f) per stratum |
| repeats with missing data | `generated_design_plugin` | F21 records the repeated-split report after targeting with missing outcomes as open. The natural-course contract keeps its "set repeats=1" refusal. 5 Q4 records the tension with X17 (f) |
| cross-fitting with strata | admitted | fold-local factors per stratum; pooled coefficient per arm and stratum block |
| cross-fitting with missing outcome | admitted, arm means and contrasts; `ey_obs`, `par`, `paf` under the natural-course contract's cross-fitted clauses (binary outcome, unweighted, no clusters) | X17 (d) on `O'_a` |
| cross-fitting with missing treatment | refused (2.6 R1) | F21: "any cross-fitted fit with a missing treatment" stays refused; X23 ships it in sample only |
| `targeting="one_step"`, `fluctuation="linear"`, `target_weights=True` | admitted for arm targets, as X17 | the reduction maps the fit to the X17 complete-data fit. The natural course keeps its clauses (logistic, iterative, no target weights) |
| bands | default band over marginal and stratum estimates at `repeats=1` | the shipped multiplier band on the stacked curves |
| bootstrap | diagnostic framing | X17 2.4 |
| `id=` | refused (F22) | unchanged |
| `ey_obs`, `par`, `paf` with a missing treatment | refused (X23 rule) | unidentified |

### 2.6 Remaining refusals, exact messages

R1. `missing_treatment_refusal`, collaborative clause, now reached only by the selector strategies
and the shared design:

> reason: "The C-TMLE selector strategies and the shared outcome-adaptive design
> (oat_design='shared') fit a treatment mechanism with no collaborative score for the composite
> indicator (roadmap F5)." remedy: "Fit TMLE, DRTMLE or CTMLE(strategy='oat',
> oat_design='per_arm')."

A per-arm `oat` fit falls through to the shipped clauses. Cross-fitted, it meets the shipped
sentence unchanged: "The composite construction uses the in-sample (Donsker) theorem. The
cross-fitted missing-data variants are open (roadmap F21)." The `_message` lead sentence gains
"and per-arm outcome-adaptive CTMLE" after "on in-sample TMLE and DRTMLE".

R2. The C-TMLE clause of the arm-indexed stacked contract (`tmle.py:1851-1857`), now reached only by
the selector strategies and the shared design:

> "C-TMLE selector strategies and the shared outcome-adaptive design (oat_design='shared') have no
> audited selection and inference result with cross-fitted arm-indexed missing outcomes. Use
> CTMLE(strategy='oat', oat_design='per_arm'), or the ordinary TMLE (TMLE, or TMLEMethod)"

The natural-course contract's method clause (`tmle.py:1962-1968`) becomes:

> "use ordinary TMLE or CTMLE(strategy='oat', oat_design='per_arm'); the C-TMLE selector
> strategies, the shared outcome-adaptive design and DR-TMLE need separate targeting and inference
> results"

R3. `refuse_untrainable_stratum_designs`, after the fold draw and before any learner, at the top of
`CTMLE._nuisances` for a per-arm fit:

> cross-fitted: f"inside baseline stratum {label}: a cross-fitting fold has no trainable rows for
> the outcome-adaptive {factor} of arm {arm!r}. " + `_POST_DRAW_REMEDY.format(remedy="declare fewer
> baseline strata, or fit with cross_fit=False")`
>
> in sample: f"inside baseline stratum {label}: no row of arm {arm!r} has {what}, so the
> outcome-adaptive {factor} of that arm cannot be fitted. Declare fewer baseline strata."

`factor` is "treatment design" (needs a row with `A = a` and a row with `A != a`, among recorded
treatments) or "observation design" (needs a row with `A = a` and an observed outcome). Without
strata, the label reads "the sample". If a shipped pre-learner check already covers the in-sample
case, reuse its message.

R4. `missingness_tilt` on a per-arm `oat` fit with `delta=`:

> "missingness_tilt mixes the observed and unobserved outcomes of each arm by P(Delta = 1 | A = a,
> W). A per-arm outcome-adaptive CTMLE fit estimates that factor on Qbar(a, W) alone, so the
> mixture would be a different parameter. Fit TMLE with the same delta= to run the tilt."

Reason: the tilt's mixture `E_W[pi(a, W) Q* + (1 - pi(a, W)) Q_miss]` needs `E[pi(a, W) | q_a]`. The
fitted factor is `E[pi(a, W) | A = a, q_a]`, which differs unless `A ⊥ W | q_a` (5 Q5).

### 2.7 The `generated_design_plugin` reason after X29

> "This outcome-adaptive collaborative fit, strategy='oat', reports no confidence interval, no
> p-value and no standard error. The shared design, oat_design='shared', fits one treatment
> mechanism on the outcome predictions of every arm, and no result covers it. A per-arm fit with
> missing data and repeats > 1 has no result for its median report (F21). The point estimate
> stands. The plug-in standard error of the ordinary curve remains as a diagnostic under
> plugin_std_error and plugin_interval. For an interval, fit oat_design='per_arm' with repeats=1,
> or fit TMLE. F19 and F21 in docs/roadmap.md track the rest."

If a flag reverts, the post-run commit adds one sentence that names the red cells and the withheld
configuration. The other `StatusRecord` fields stay unchanged.

---

## 3. Evidence

### 3.1 Fast tier (new `tests/unit/test_outcome_adaptive_per_arm_extensions.py`, xdist group `outcome_adaptive_per_arm`)

Shared support: the X17 `_SaturatedCategorical` learner and a fixed outcome learner that returns a
declared function of `W` (the `WOnlyTreatment` pattern of `test_stratified_drtmle_exact.py`).

1. **Exact subset (strata).** A finite law with three unequal strata, where `g` depends on `S`
   given `q_a`. Each stratum estimate equals an unstratified per-arm fit on the stratum subset with
   the same fixed outcome function, to 1e-9; curves to 1e-6. In sample and cross-fitted (the subset
   fit uses the same fold labels), complete and with `delta=`, at K=2 and K=3. **Witness:** the
   design fitted on all rows (pooled across strata) moves a stratum estimate by more than 1e-3.
2. **Marginal = mixture.** The marginal point equals `sum_s P_n(S=s) psi_s`, and its curve equals the
   linearity curve with the mass term, to 1e-12. Witness: the mass term has norm above 1e-3.
3. **Composite design (exact law).** A discrete law where `pi(a, W)` varies inside a tie cell of
   `q_a`. With the saturated learner, `g_a pi_a` equals the cell share of `C_a = 1` to 1e-12. It
   differs from the X17-style product `g_a(q_a) pi(a, W)` by more than 0.05 on the tie cell.
4. **Longhand Theorem 1 on `O'_a`.** A numpy/scipy longhand of steps 1-7 (pp. 8-9) on
   `(W, C_a, C_a Y)` with the product design gives `psi`, `std_error` and `ci`, and they agree with
   the fit to 1e-8. Binary and three-arm with `delta=`; binary with `treatment_delta=`.
5. **The crux, exact law.** With an oracle `Qbar` and the saturated learner, the per-arm curve under
   `delta=` equals `D(Q_0, G_0(. | Q_0))` on `O'_a` row by row, to 1e-12. Witness: it differs from the
   EIF by more than 1e-3 on the tie rows. The same check for the natural course (step j), with the
   design `(A, Qbar(A, W))`.
6. **Route identity.** Without a missing treatment, the per-arm arm covariate on the missing-outcome
   route equals `composite_state(...)`'s covariate bit for bit (local); `rtol=1e-12` in CI.
7. **Natural course and PAR/PAF.** The `ey_obs` point and SE equal a longhand to 1e-8. The `par` and
   `paf` SEs equal the stacked-curve formulas to 1e-12. Witness: `|cov(D_nc, D_ref)| > 1e-3 sqrt(var
   D_nc var D_ref)`.
8. **Scores.** Every arm-by-stratum block and the natural-course score are below 1e-8. Witness: the
   initial scores are nonzero and differ in sign across strata.
9. **Status matrix.** Each 1.3 admitted configuration reports `ci`, `pvalue`, `std_error` and the band.
   Per-arm with missing data and `repeats=3` withholds with the 2.7 reason, before any learner
   (`never_fit_learners`). Each flag monkeypatched to `False` withholds exactly its configurations.
   The X17 flag set to `False` withholds all of them. Shared with strata or `delta=` still withholds.
10. **Fixed weights = duplication.** Integer weights in {1, 2, 3} give the duplicated-row `psi`, with
    strata and with `delta=`, to solver tolerance.
11. **Fold-local nesting.** Change every validation-fold outcome and every validation-fold `Delta`.
    Each row's own factors and its initial `Qbar` stay the same.
12. **Refusals.** R1-R4 raise their exact messages before any learner. R3 at K=2 and K=3, in sample
    and cross-fitted.
13. **Save and load.** Status, `oat_design`, strata and factors survive.
14. **Capability rows.** RM23 predicates and the 30-kind sweep: inference available for the admitted
    requests; `missingness_tilt` unavailable with R4 on a per-arm `delta=` fit.
15. **No "efficien".** The new status, summary and describe strings do not contain it.
16. **Byte identity.** The 3.6 baselines.

### 3.2 Mutation controls (monkeypatch only; one probe process; hash-verified backup if a source file is touched)

| mutation | must fail |
| --- | --- |
| fit each factor on all rows, pooled across strata | #1 |
| drop the mass term from the marginal curve | #2 |
| drop `Delta` from the design (observation factor = 1) | #3, #4, #5 |
| use the full-`W` `pi(a, W)` as the observation factor | #3, #5 |
| fit the observation factor on every row (`P(Delta=1 \| q_a)`, not given `A = a`) | #3, #4 |
| read the natural-course `pi` at arm 0, not the realised arm | #5, #7 |
| broadcast arm 0's treatment-observation column to every arm | #4 (missing treatment) |
| fit a factor on stitched global out-of-fold `Qbar` | #11 |
| status key ignores a flag, or admits `repeats > 1` with missing data | #9 |
| drop the weights from the factor fits | #10 |

### 3.3 Comparator pairing (`drtmle` 1.1.2 by binary recode, in sample)

- New runner `tests/canonical/drtmle_oat_per_arm_strata_missing/run_drtmle_oat_per_arm_strata_missing.R`
  on the pinned `tests/canonical/drtmle/Dockerfile`. A new runner keeps the X17 runner hash, which is
  gated, unchanged.
- Call per replicate and arm `a` (and per stratum subset for `strata`):

  ```r
  drtmle(W, A = as.numeric(A == a), Y = ifelse(dY == 1, Y, NA), DeltaY = dY,
         DeltaA = dA,                                # missing_treatment only
         a_0 = c(1, 0), adapt_g = TRUE, stratify = TRUE,
         Qn = list(q_a, q_a),
         glm_g = list(A = B, DeltaY = B, DeltaA = B), # B: the cubic-in-logit(Q1W) basis of X17 3.4
         cvFolds = 1, guard = NULL, targeted_se = TRUE, tolg = 1e-4, returnNuisance = TRUE)
  ```

  Read `tmle$est[1]` and `tmle$cov[1, 1]`. Step 2 confirms the line numbers at `538a3a2`, and how `A`
  must be coded on rows with `DeltaA = 0`.
- **Bounds.** `drtmle` floors the product at `tolg`. `cleverly` bounds each factor. The laws keep
  every factor projection inside its bound (3.4 condition d), and `tolg = 1e-4` sits below every
  product. Each replicate records the rows at any bound. A nonzero count is reported, not dropped.
- **Smoke** (1 replicate per law): `length(tmle$est) == 2`; `gn[[1]]` equals the `cleverly` product to
  1e-6; points and SEs agree to 1e-6. If it fails after the alignments, record the reason in
  `X29-progress.md` before the declaration commit, drop that pairing, and keep 3.1 #4.

### 3.4 Registered study `ctmle-oat-per-arm-strata-missing` (gated, two revert flags)

**Laws** (new `tests/studies/oat_per_arm_extension_laws.py`; numbers from a new
`_x29_law_design.py`, saved with its log beside this plan; the repo test recomputes them). They
extend the X17 active laws: `W = (W1, W2, W3)` iid N(0, 1), `W3` an instrument, an `A x W`
interaction per arm, binary `Y`.

| law | added piece (candidate; step 7 may move a coefficient only to meet a condition below, before the declaration commit, and records the move) |
| --- | --- |
| `strata_missing` | `S` in {0, 1, 2}, P = (0.5, 0.3, 0.2), independent of `W`. `logit Qbar_0` = X17 `binary_active` index + `0.3 S` (a=0), + `(0.6 - 0.4 S)` (a=1). `logit g_0(1)` = `0.5 W1 + (1.6 - 0.6 S) W3 + 0.3 S`. `logit pi_0(a, W, S)` = `1.4 + 0.4 a - 0.5 W1 + 0.7 W3 - 0.3 S` |
| `strata_complete` | `strata_missing` with `pi_0 = 1` |
| `missing_outcome` | `strata_missing` without `S` in any piece (`S = 0`), fitted without `strata=` |
| `three_arm_missing` | X17 `three_arm_active` with `logit pi_0(a, W)` = `1.4 + 0.3 1{a=1} - 0.3 1{a=2} - 0.5 W1 + 0.6 W3` |
| `missing_treatment` | `missing_outcome` with `logit pi_A(A, W)` = `1.6 - 0.6 A + 0.5 W3` |
| `missing_null` | `missing_outcome` with the arm-1 outcome index equal to arm 0's (sharp null); treatment and missingness unchanged |

**Conditions computed from the law** (10^6 Monte Carlo and 40-node Gauss-Hermite projections; no
estimator fit), each declared before any fit:

| # | condition | target |
| --- | --- | --- |
| a | strata design gap: `L2(P(A=a \| q_a, S), P(A=a \| q_a))` per arm | >= 0.02 |
| b | missing design gap: `L2(P(C_a=1 \| q_a), P(A=a \| q_a) pi_0(a, W))` per arm, and `L2(P(Delta=1 \| A, Qbar(A, W)), pi_0(A, W))` | >= 0.02 |
| c | efficiency ratio `Var D(Q_0, G_0(. \| Q_0)) / Var EIF` on `O'_a`, per target | <= 0.8 |
| d | factor projections inside bounds: treatment in (0.02, 0.98) against `G_BOUNDS = (0.01, 0.99)`; each observation factor >= 0.05 against `nuisance_bound` | no row outside |
| e | learner-limit distance to each factor projection (cubic in `logit q`; per stratum) | <= 0.01, else knots before declaration (X17 R4) |
| f | stratum ATEs at least 0.03 apart; every arm mean in [0.1, 0.9] | |
| g | the smallest stratum at the cell's `n` | >= 400 rows |
| h | power cell: exact power of the two-sided 5% Wald test from the `ate` contrast, the condition-c SD and `n` | >= 0.90 (0.858 is the least power at which the 99% Clopper-Pearson lower bound clears `MINIMUM_POWER = 0.80` with probability 0.95 at R = 800) |

If a condition fails at the candidate, step 7 moves a coefficient, recomputes everything, and records
the move and the before and after values in the law module docstring, as `stratified_law.py` does.

**Learners.** X17's treatment pipeline (cubic in `logit q`, `LogisticRegression(C=np.inf)`) for every
factor. Outcome: an unpenalized logistic GLM on `(A one-hot, W, S one-hot, A x W, A x S)`, which is
correctly specified. `G_BOUNDS = (0.01, 0.99)`, `nuisance_bound = 0.01`, `q_bounds=(0, 1)`,
`stratify_folds="none"`, `random_state=0`.

| cell | law, fit, n, R | estimands |
| --- | --- | --- |
| primary `strata` (paired per stratum) | `strata_complete`, in sample, `strata=S`, n=2,000, R=800 | marginal and stratum `ey0, ey1, ate` |
| primary `missing_outcome` (paired) | `missing_outcome`, in sample, n=1,500, R=800 | `ey0, ey1, ate, rr, or, ey_obs, par, paf` (natural course: truth only) |
| primary `three_arm_missing` (paired) | `three_arm_missing`, in sample, n=2,000, R=800 | three means; `ate`, `rr`, `or` with `reference=0` |
| primary `missing_treatment` (paired) | `missing_treatment`, in sample, n=2,000, R=800 | `ey0, ey1, ate, rr, or` |
| `interval_calibration/missing_outcome` + `shrunken_se_control` | `missing_outcome`, cross-fitted (`n_folds=5`), n=2,000, R=1,000 | arm means, `ate`, `ey_obs`, `par` |
| `interval_calibration/strata_missing` + `shrunken_se_control` | `strata_missing`, cross-fitted, `strata=S`, n=3,000, R=1,000 | marginal and stratum `ate` |
| `generated_design` (`oracle_design` vs `estimated`) | `missing_outcome`, cross-fitted, `GENERATED_DESIGN_REPLICATES` | arm means, `ate`. Verdict logic of `ctmle_oat_properties.summarize_properties` |
| `type_i_error` / `power` | `missing_null` / `missing_outcome`, cross-fitted, n from condition h (at least 1,000), R=800 | `ate` |
| `simultaneous_coverage/band` + `pointwise_joint_control` | `strata_missing`, cross-fitted, `strata=S` | the band over the three stratum `ate`s and the marginal `ate`. R by the RM36 power rule (2,400, raised to 4,000 or 9,600), fixed in the declaration commit |

| item | declaration |
| --- | --- |
| record | name "outcome-adaptive per-arm C-TMLE with strata and missing data"; slug `ctmle-oat-per-arm-strata-missing`; artifacts `tests/canonical/drtmle_oat_per_arm_strata_missing/`; document: a new section `#baseline-strata-and-missing-data` of the X17 page `method-evidence/outcome-adaptive-per-arm-c-tmle.md`; `implementation="cleverly-ctmle-oat-per-arm"`; `reference="drtmle adapt_g per-arm binary recode with DeltaY and DeltaA"`; `Margins()`; `publication_policy="gated"`; runner `tests.studies.canonical_ctmle_oat_per_arm_strata_missing`; properties `tests.studies.ctmle_oat_per_arm_strata_missing_properties` |
| truths | arm and stratum means by Gauss-Hermite over each normal index, per stratum; `ey_obs = E[sum_a g_0a Qbar_0a]`; contrasts from those. A unit test checks each truth against a 10^6 Monte Carlo, to 3 MC SEs. Near-zero truths (the null `ate`) are compared with a named absolute floor, never `atol=0` |
| reported quantities | `design_gap_strata`: on the `strata` primary draws, `mean \|psi_strat_design - psi_pooled_design\| / SE` per stratum `ate` (800 extra fits). `design_gap_missing`: on the `missing_outcome` primary draws, against the X17-style product `g_a(q_a) pi(a, W)` (800 extra fits). Quoted through `claims.py`; the law-level conditions a and b are their population values |
| pass rules | `apply_shared_verdicts`, `robustness_verdicts` where used, and `finish`. Coverage: 99% Clopper-Pearson against the 0.90 floor. SE ratio in [0.8, 1.2]. Bias inside the `Margins()` margin. Power: `rejection_ci_lower >= MINIMUM_POWER`. Pairing: the paired margins of the parent `drtmle` study |
| seeds | a new `SEED`, checked unused. Primary draws through `draw_replicate`; property draws through `stream_seed(STUDY, "property_sample", family, cell, r)`; controls reuse their positive cell's draws |
| failure rule | a replicate that raises is not redrawn. Before declaration, a failure-only probe runs 2,000 draws per cell. A cell with any failure is dropped and stated as a limit. In the run, a failure makes its cell red, and the count is published |
| smoke | 20 replicates per cell (disposable), the R smoke, and the time per fit. Probes stay at n <= 8k and < 4 GB while another study runs |
| budget (estimate; the declaration commit replaces it with a measured table) | Python: about 4,000 in-sample fits (primaries), 1,600 design-gap fits, about 8,000 cross-fitted fits (calibration, generated design, type I and power), and 2,400 to 9,600 band fits. A per-arm, per-stratum factor fit is a small GLM, so 0.2-1.5 s per fit and 4-8 CPU-hours. R: about 10,400 `drtmle` calls at 0.2-0.5 s, about 1 CPU-hour. Python first, then R, never together, all cores, nothing else heavy |
| revert flags | 2.4, with the listed cells. A red listed cell with no defect found sets its flag(s) to `False` in the post-run commit. The study then publishes under `reporting`, the reason gains its sentence (2.7), and the docs say which per-arm configurations withhold intervals. Other red cells (power, type I, design gaps, the controls) follow the red-cell rule and trip no flag |
| red-cell rule | gated. If the first run is red, stop and look for a defect. If one is found, fix it, regenerate once, and add a revision row to `tests/canonical/provenance-revisions.md` (the R-runner hash is gated). If none is found, no re-run: apply the flags and publish under `reporting`. Owner row, declared now: "finite-sample limits of the per-arm outcome-adaptive C-TMLE with strata and missing data: the listed red cells of `ctmle-oat-per-arm-strata-missing`". The orchestrator assigns its ID. Never move a margin, R, n, a law, a learner or the fold count after a result |

### 3.5 Studies that must not move (baselines before any source edit, local only)

One replicate of each subject of: `ctmle-oat-per-arm` (X17), `canonical-ctmle-oat`,
`canonical-multi-arm-ctmle-oat` and their property studies, `canonical-composite-drtmle`,
`canonical-stratified-drtmle`, and `canonical-mar-tmle`. Record estimates, curves, propensity and
missingness arrays. Read CSVs with `float_precision="round_trip"`. After the edits, assert
`np.array_equal`. Any difference is a defect to fix, not a regeneration.

---

## 4. Ordered checklist

0. **Start.** Wait for X17 to merge. `git merge origin/main` into `agent/beta-x29`. Read the merged
   X17 code and rename this plan's X17 names where they differ. Read X17's post-run state: if
   `OAT_PER_ARM_INFERENTIAL` is `False`, stop and report to the orchestrator (5 Q8). Check that the
   X29 roadmap row and verdict (m) exist, and that the study slug and the flag names are free. Run a
   baseline fast suite.
1. Record the 3.5 baselines.
2. Read `drtmle` at `538a3a2`: confirm the `adapt_g` design, the `stratify` DeltaY branch, the DeltaA
   branch, `A` coding with `DeltaA = 0`, and `tolg`. Write the line numbers in `X29-progress.md`.
3. Code: 2.1, 2.2, 2.3 (flags at `True`), 2.6, 2.7. Numpydoc docstrings (`name : type`). Update the
   `ctmle.py` module docstring and the `missing_data_route` table docstring.
4. Audit every reader of `nuisance.missingness` and `treatment_observation` for a per-arm fit:
   positivity report, truncation curve, `_moved_factor` labels, nuisance validation labels, the
   assessment battery, `variable_importance`, simulated confounding (F12 refuses missing outcomes;
   check strata), retarget, save and load. Smoke each at K=2 and K=3.
5. Write 3.1. Run 3.2 one mutation at a time.
6. Assert 3.5.
7. Study: `_x29_law_design.py` and its log; the laws module; runner, properties, descriptions, R
   runner, registry, modules list. Recompute conditions a-h in the repo test. Learner distances, R
   smoke, 20-replicate smokes, failure probe, measured budget. Declaration commit (R, n, seeds,
   budget, flag cell lists, owner wording). Push `agent/beta-x29`.
8. Merge `origin/main` again if it moved.
9. Docs (STE): `collaborative-tmle.md` (1.3, the variations row, the evidence table);
   `natural-extension-verdicts.md` (verdict (m) "shipped", its steps g-j and its conditions row;
   verdict (e)'s "`DRTMLE` and `CTMLE` keep theirs" narrowed to the selector and shared designs);
   `inference.md` (status table); `scope-and-refusals.md` (R1-R4); `cv-tmle.md` (the arm-indexed
   contract's C-TMLE clause); `point-treatment-tmle.md:343` (the `CTMLE` natural-course row);
   `dr-tmle/theorem.md` (the route table and the `(n, K)` treatment-observation carrier);
   `user-guide/results-assessment.md` (the tilt refusal); `user-guide/methods-learners.md`;
   `references.md` (the `drtmle` `stratify`/`DeltaA` provenance); `evidence.md`,
   `validation-grid.md`, the evidence page section, `red-cells.md` if red. Then `python -m
   tests.prose`, `--update`, and judge each finding in `tests/prose-report.md`.
10. Roadmap: delete the X29 grid row and section, and fix the grid order. F19: its section and grid
    row drop the per-arm strata and missing-outcome wording ("every `oat_design="shared"` fit
    refuses ..."). F21: the in-sample C-TMLE status sentence (selector `working_mechanism_plugin`,
    shared `generated_design_plugin`, per-arm `influence_curve`), and one sentence that a per-arm fit
    with missing data and `repeats > 1` takes `generated_design_plugin`. F5: narrow "a missing
    treatment on `CTMLE`", "C-TMLE with cross-fitted arm-indexed missing outcomes", the in-sample
    status sentence and PAR/PAF to the selector strategies and the shared design; update the F5 row
    of the Future-investigations table. `grep -rn "x29-" docs src tests` and fix each link.
11. Run the study once, last: Python, then R. Apply the red-cell rule and the flags as declared.
    Write the evidence section from the artifacts.
12. Checks: `ruff format .`, `ruff check .`, `mypy`, `pytest -q -n auto --dist loadgroup`, the prose
    ledger, `nox -s docs`. Merge `origin/main`, check `gh pr view --json mergeable`. Literal pins use
    `rtol=1e-12` in CI; bit-exact checks stay local.

---

## 5. Risks and open questions (with proposed decisions)

| # | item | proposed decision |
| --- | --- | --- |
| Q1 | product form or one composite regression `C_a ~ q_a` | **product.** Both target `P(C_a = 1 \| q_a)`. The product matches `drtmle` `stratify = TRUE` to 1e-6, keeps the shipped missing-outcome route and the X23 composite route, keeps per-factor bounds, and gives the natural-course design for free. The single regression has no comparator and cannot serve the natural course |
| Q2 | `ey_obs`, `par`, `paf` with `delta=` | **include** (step j). The design already exists (the observation factor at the realised arm). This lifts one refusal. Truth-only evidence; no comparator has it |
| Q3 | `treatment_delta=` | **include, in sample.** The same indicator reduction; `drtmle` pairs it. Cross-fitted stays refused, as F21 states for every estimator |
| Q4 | `repeats > 1` with missing data | **withhold** (`generated_design_plugin`). F21 records the repeated MAR report as open. X17 (f) admits repeats on complete data by Chernozhukov et al. (2018) eq. 3.14, and the reduction would carry that argument here. The orchestrator may admit it instead; then add a `repeats_missing` cell and drop the key line |
| Q5 | `missingness_tilt` on a per-arm `delta=` fit | **refuse** (R4). The fit has no `P(Delta=1 \| A=a, W)`. Alternative: keep the full-`W` fit only for the tilt, at the cost of one more stored nuisance and learner. This is a narrowing against X17, where the tilt runs on a non-inferential per-arm fit |
| Q6 | the marginal estimate with strata differs from the unstratified fit | stated in the contract, as stratified DR-TMLE states it |
| Q7 | `interval_calibration/strata_missing` sits in both flag lists | accept the over-withholding. A third flag for the combination is more exact but adds a configuration class |
| Q8 | X17's flag ends `False` | stop at step 0 and report. Proposed: build X29 anyway, run the study under `reporting`; nothing is inferential while the X17 flag is `False` |
| Q9 | weights with missing data or strata have no study cell | accept: the fast duplication test (3.1 #10) and the X17 `weighted` cell. Add a cell only if the reviewer asks |
| R1 | single-class factor targets inside a small stratum | the constant-1 rule and R3; tested at K=3 |
| R2 | `drtmle` product floor against per-factor bounds | condition d, `tolg = 1e-4`, per-replicate bound counts |
| R3 | learner limit not the factor projection (condition iii) | condition e, per stratum and factor; knots before declaration |
| R4 | superefficiency and the source's anti-conservative SEs | the X17 quotes, pointwise claim, and the two declared flags |
| R5 | readers that assume `treatment_observation` is `(n,)` or that `pi` reads `W` | step 4 audit; the broadcast mutation |
| R6 | touching `composite.py` moves X23 | the `(n,)` path stays bit for bit; 3.5 asserts it |
| R7 | budget and memory | measured in step 7; probes <= 8k rows, < 4 GB; one heavy run on the machine |
| R8 | merge collisions with X16 (also edits `ctmle.py`) | merge `origin/main` at steps 0, 8 and 12 |

## Orchestrator decisions (2026-10-07)
- Q2, Q3: include the natural course (ey_obs/par/paf with delta=) and the missing treatment (in sample).
- Q4: withhold repeats with missing data only if the combination reaches F21's unproven fixed-repeat median/dispersion report; if X17's repeats are a plain fixed-dimension average, admit it here too. The reviewer decides.
- Q5: limit refusals. Do not remove a feature that runs today. Keep `missingness_tilt` available on per-arm `delta=` fits as the plug-in sensitivity it is, unless the reviewer shows it would now be wrong.
- Q9: add a weights x strata/missing study cell if it is cheap (one cell); the reviewer decides.
