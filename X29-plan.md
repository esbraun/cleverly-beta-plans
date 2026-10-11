# X29 plan: per-arm outcome-adaptive C-TMLE with baseline strata and missing data (rev 2)

Rev 2 adopts `X29-plan-review.md` (15 findings) and the orchestrator decisions of 2026-10-06 (Q4
withhold, Q5 keep the tilt, Q9 add a weighted cell, finding 3 by adding estimands). The review
disposition is at the end. Rev 1 is saved as `_x29_plan_rev1.md`.

Row: X29, "Per-arm outcome-adaptive C-TMLE with baseline strata and missing outcomes". X17 adds the
row to `docs/roadmap.md` (X17 plan rev 2, section 2.7) at priority 1.12, beside verdict row (m) of
`natural-extension-verdicts.md`. Worktree `C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x29`,
branch `agent/beta-x29`, at origin/main `d7727727` (PR #268). **Implementation starts after X17
merges** (checklist step 0). Every X17 name below (`oat_design`, `per_arm_design_admits`,
`OAT_PER_ARM_INFERENTIAL`, `CTMLEOutcomeAdaptiveFit.design`, `tests/studies/oat_per_arm_laws.py`,
`run_drtmle_oat_per_arm.R`, study `ctmle-oat-per-arm`) is the planned name. Step 0 re-reads them
from the merged code.

Sources: `_x17_bcvdl.txt` (Benkeser, Cai and van der Laan 2020, arXiv:1901.05056v1), the X17 plan
and review, `_x18_estimate.R` / `_x18_drtmle.R` / `_x18_fluctuate.R` (drtmle 1.1.2), and main at
`d7727727`: `estimators/ctmle.py`, `estimators/composite.py` (X23), `estimators/_strata.py`,
`estimators/reduced.py:893-945` and `tests/unit/test_stratified_drtmle_exact.py` (stratified DR-TMLE,
the X8 verdict (i) machinery), `estimators/tmle.py:1625-2030` (the missing-outcome contracts and
preflights), `sensitivity/missingness.py` (the tilt).

---

## 1. Scope, contract, definition of done

### 1.1 What ships after X17

| configuration | X17 status | why |
| --- | --- | --- |
| per-arm, complete, no strata, fixed or no weights, any `repeats`, in sample or cross-fitted | `influence_curve` (flag `OAT_PER_ARM_INFERENTIAL`) | Theorem 1, parts (a)-(f) |
| per-arm with `strata=` (in sample or cross-fitted) | `generated_design_plugin` | the X17 design ignores `S`. Theorem 1 inside a stratum needs `P(A = a \| Qbar(a, W), S = s)` |
| per-arm with `delta=`, in sample | `generated_design_plugin` | the X17 design multiplies the per-arm `g_a(Qbar(a, W))` by the full-`W` `pi(a, W)` of the base fit. That product is not a projection on the design, so Theorem 1 does not apply |
| per-arm with `delta=`, cross-fitted | refused before any learner (`tmle.py:1851-1857`, the C-TMLE clause of the arm-indexed stacked contract) | |
| any `oat` fit with `ey_obs`, `par` or `paf` and `delta=` | refused (`tmle.py:1956-1968`, the natural-course contract) | |
| any `CTMLE` fit with `treatment_delta=` | refused (`composite.py:459-466`, the F5 collaborative clause) | |
| `missingness_tilt` on an `oat` fit with `delta=` | runs, plug-in columns only | reads the full-`W` `pi(a, W)` |

### 1.2 What this row changes

X29 makes the per-arm design stratum-local and adds per-arm observation factors on the same scalar
design. **Product form, not one composite regression** (5 Q1). For arm `a`, with `q_a = Qbar_n(a, W)`:

| factor | regression | rows it is fitted on |
| --- | --- | --- |
| treatment observation (only with `treatment_delta=`) | `Delta_A` on `q_a`: `P(Delta_A = 1 \| q_a)` | every row |
| treatment (X17) | `1{A = a}` on `q_a`: `P(A = a \| Delta_A = 1, q_a)` | rows with a recorded treatment (every row without `treatment_delta=`) |
| outcome observation (new) | `Delta` on `q_a`: `P(Delta = 1 \| A = a, Delta_A = 1, q_a)` | rows with a recorded `A = a` |

With `strata=`, each factor is fitted inside each stratum, on that stratum's rows of each training
complement, and each conditional gains `S = s`. By the chain rule on the design sigma-field, the
product is `P(C_a = 1 | q_a)` (or `P(C_a = 1 | q_a, S)`), with `C_a = Delta_A Delta 1{A = a}`. This
holds for every law. It is the X23 composite mechanism, regressed on the design instead of on `W`.

- **Missing outcome only.** The fit stays on the shipped `"missing_outcome"` route
  (`missing_data_route` returns it, because `CTMLE` has no `guard`). `nuisance.propensity` is the
  treatment factor and `nuisance.missingness` is the `(n, K)` observation factor. The arm covariate
  `1{A=a} / (g_a pi_a)` on the observed rows is `C_a / P(C_a = 1 | q_a)`, the X23 composite covariate
  bit for bit (`dr-tmle/theorem.md`, "The bounds").
- **Missing treatment.** The fit takes the X23 `"composite"` route. `composite_state` builds the view
  and the product. `treatment_observation` is `(n, K)` for this fit, one column per arm. The `(n,)`
  form stays for TMLE and DRTMLE.
- **Natural course with `delta=`.** `natural_course_submodel` reads `pi` at the realised arm, which is
  `P(Delta = 1 | A, Qbar(A, W))`, the design of step (j). No new nuisance.
- **The tilt keeps the full-`W` model** (5 Q5). The base fit keeps fitting `P(Delta = 1 | A = a, W)`
  (on the composite route, `P(Delta = 1 | A = a, Delta_A = 1, W)`). It is stored in a new
  `NuisanceEstimates.tilt_missingness` field that no targeting code reads. `missingness_tilt` and
  `tipping_gamma` read it through one accessor (2.2). The full-`W` treatment-observation learner is
  skipped, because nothing reads it.
- **No new targeting code.** The stratified submodel (`tmle.py:3320-3335`), the mean and
  natural-course fluctuations, `_stratum_natural_course`, `embed_stratum_curve`, the stacked
  covariance and the band are shipped.

### 1.3 Contract (new subsection of `collaborative-tmle.md`, after the X17 per-arm contract: "Baseline strata and missing data in the per-arm design")

| item | content |
| --- | --- |
| base result | Benkeser, Cai and van der Laan (2020), Theorem 1, as the X17 contract states it (the locators, conditions (i)-(vi), the R21-R24 mechanism, the measurability step, the source's SE warnings) |
| step (g): baseline strata | a finite partition into a fixed number of strata with `P(S = s) > 0`. A stratum parameter is the parameter of the law given `S = s`. Theorem 1 applies inside each stratum, with each factor fitted inside the stratum. The stratified update `Q*(a, W) = expit(logit q_a + sum_s eps_{a,s} 1{S=s} / (P_n(S=s) G_{a,s}(q_a)))` is a function of `(q_a, S)`, so the measurability step holds. The marginal estimate is the `P_n(S = s)` mixture, and its curve is the linearity curve with the mass term (`embed_stratum_curve`). The marginal design conditions on `(q_a, S)`, finer than `q_a`, so the marginal differs from an unstratified fit. Stratified DR-TMLE states the same convention (`dr-tmle/supported-estimands.md`, "Baseline strata") |
| step (h): missing outcome, arm means | an indicator reduction. On `O'_a = (W, C_a, C_a Y)`, Theorem 1 applies as stated, with `Qbar_0(W) = E[Y \| C_a = 1, W]` and the design target `P(C_a = 1 \| q_a)`. The proof uses two facts, and both hold for any design that is a function of `q_a`. (1) Double robustness: `P_0 D(Qbar_0, Q_0W, G*) = E[ E[C_a (Y - Qbar_0) \| W] / G*(q_a) ] = 0` for every `G*`, because `E[C_a (Y - Qbar_0(W)) \| W] = 0` by the definition of `Qbar_0`, with no MAR assumption. (2) The R2 chain (pp. 30-31): `G_0(W)` is replaced by `C_a`, then `C_a` by `E[C_a \| Qbar_n, Qbar*_n, Qbar_0]`. That needs every factor and `Q*(a, .)` to read `q_a` only. **The design needs no MAR property. MAR enters through `Qbar` only**: `E[Y(a)] = E_W Qbar_0(W)` under the identification conditions below. Then the X17 stack (b), contrasts (c), cross-fitted form (d) and fixed weights (e) |
| step (i): missing treatment | the same reduction with `C_a = Delta_A Delta 1{A = a}` and three factors. In sample only. The identification conditions are the X23 composite conditions |
| step (j): natural course with a missing outcome | the proof of Theorem 1, with a refined design. Take `Delta` as the treatment, `X = (A, W)` as the covariates, and `Qbar(X) = E[Y \| A, Delta = 1, W]`. The design is `X_n = (A, Qbar_n(A, W))`, the scalar design refined by the arm. (1) The R2 chain holds with `X_n` in place of `Qbar_n(X)`. (2) Lemma 1 applies inside each arm, because the design is differentiable in its continuous coordinate. (3) The update `expit(logit Qbar_n(A, W) + eps / pi_A(q_A))` is measurable in `(A, q_A)`. (4) Condition (i) is the single pooled natural-course equation, which the shipped coefficient solves. This is not Theorem 1 as stated. It is its proof with a finite refinement of the design. `par` by linearity and `paf` by the delta method on the stack with the arm means. With strata, step (g) applies on top |
| Appendix C | p. 24 ends: "We leave to future work the identification of general strategies for selecting adaptive censoring mechanism target parameters." Steps (h)-(j) are not such a general strategy. Each data structure has Theorem 1's form (`O'_a`; `(X, Delta, Delta Y)`), and the target is Theorem 1's own projection, refined by a finite partition |
| one estimator, two routes | the missing-outcome route and the X23 composite route give the same arm covariate without a missing treatment (3.1 #6) |
| inherited conditions | the X17 conditions (i)-(vi). Condition (iii) is operational for **each factor**: each factor learner is consistent for its projection at `o_p(n^{-1/4})` in `L2` of the rows it is fitted on. **The transfer to `L2(P_0)`** uses `E f(q)^2 <= E[f(q)^2 \| sub] P(sub) / inf_q P(sub \| q)`, so it needs the projections of the preceding factors bounded below. That is the positivity clause. The product then converges at the same rate, because `\|prod a_i - prod b_i\| <= sum \|a_i - b_i\|` for factors in `[0, 1]`. Positivity: each factor's projection lies inside its bound (`g_bounds` for the treatment factor, `nuisance_bound` below for each observation factor). Identification (X23): `Y(a) ⊥ A \| W`; `Y(a) ⊥ Delta_A \| A, W`; `Y ⊥ Delta \| A, Delta_A = 1, W`; `W` complete on every row. With strata: a fixed number of strata, each with positive mass, and the conditions inside each stratum |
| admitted (status `influence_curve`) | every X17-admitted configuration with `strata=`, `delta=` or both, in sample and cross-fitted; and `treatment_delta=` in sample, with or without `strata=`. Estimands: `ey, ey1, ey0, ate, rr, or`; and `ey_obs, par, paf` without a missing treatment, marginal and per stratum. Outputs as X17 (intervals, p-values, band at `repeats=1`, X20 contrasts, E-value with CI, `variable_importance`). Conditions: `repeats=1` with missing data (2.5), and the flags of 2.4 |
| still `generated_design_plugin` | every `oat_design="shared"` fit (F19); a per-arm fit with missing data and `repeats > 1` (F21) |
| still refused | 2.6 |
| bootstrap | diagnostic framing on every `oat` fit (X17 2.4) |

### 1.4 Definition of done

- The per-arm design fits per stratum and fits the observation factors (1.2), in both builders. The
  tilt reads the full-`W` model.
- The X17 complete, unstratified per-arm arrays are byte-identical to the X17 baseline (3.5). So are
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

Line numbers are of `_x18_estimate.R` (drtmle 1.1.2). Step 2 confirms them at `538a3a2`.

| comparator | construction | `cleverly` after X29 |
| --- | --- | --- |
| `drtmle` binary recode per arm (X17 3.3), with `DeltaY`, `DeltaA` and `stratify = TRUE` | under `adapt_g` the design is the `Qn` columns (lines 70-95). `gn_DeltaA`: `DeltaA` on every row (116-169). `gn_A[[1]]`: `P(A_rec = 1 \| DeltaA = 1, Qn)`, two-level GLM branch (316-331). `gn_DeltaY[[1]]`: the glm `stratify` branch on rows with `DeltaA == 1 & A == a` (521-548). `gn[[1]] = gn_A * gn_DeltaY * gn_DeltaA` (585-591); `tolg` floors the product only (593-596) | the product form of 1.2, in sample: the paired primaries `missing_outcome`, `three_arm_missing` and `missing_treatment` |
| the same call on each stratum's rows | the stratum parameter is the parameter of the subset law | the stratum estimates of the `strata` primary. The marginal is paired too (3.3) |
| `drtmle` with `stratify = FALSE` | the `DeltaY` formula has no `A`, so it fits `P(Delta = 1 \| q)` on all recorded rows | the "observation factor on every row" mutation (3.2), not a parity target |
| `drtmle` with `cvFolds > 1` | stitched out-of-fold `Qn` (X17 1.5) | no parity claim |
| natural course | `drtmle` has none with `adapt_g` (a one-level `a_0` fails, X17 3.3) | truth only |

`drtmle`'s `stratify` stratifies the `DeltaY` regression by arm. It is not a baseline stratum, and
`references.md` keeps the two words apart.

---

## 2. Design

### 2.1 Nuisance code (`ctmle.py`)

- **One helper per arm and factor.** `_per_arm_factor(learner, design_column, target, fit_mask,
  folds, data, seed)` wraps `cross_fit_predictions(..., task="classification", classes=(0.0, 1.0),
  clip=(0, 1), fit_mask=...)` and returns the class-1 column. With strata it loops over the strata
  and stitches by stratum, the `_stratified_column` pattern (`reduced.py:893-945`). The helper sits in
  `ctmle.py`, so `reduced.py` and the DR-TMLE arrays stay untouched.
- **Fit masks.** Treatment observation: `S == s`. Treatment: recorded treatment and `S == s`. Outcome
  observation: recorded `A == a` and `S == s`.
- **Constant targets.** A factor whose training target is constant at 1 inside a mask (for example no
  missing outcome among arm `a`'s rows in stratum `s`) predicts 1 there and fits no learner. Step 5
  checks how `predict_probabilities` handles one class. A target that cannot be fitted is refused
  before any learner (2.6 R3).
- **Cross-fitted.** `_cross_fit_outcome_adaptive.run_fold` builds `generated` from the fold's outcome
  model as now. It fits each factor on `train` rows under the masks, per stratum, and predicts the
  `test` rows. The X17 nesting holds: no validation outcome and no validation `Delta` reaches its
  own row's factors.
- **Base fit.** `_fit_nuisances` gains `fit_treatment_observation: bool = True`. A per-arm fit passes
  `False`. The full-`W` outcome-observation model is still fitted and moves to
  `tilt_missingness` (1.2). The shared design and the selector strategies keep the current call and
  stay byte-identical.
- **Seeds.** One seed for every arm, factor and stratum, as X17 2.1.
- **`CTMLEOutcomeAdaptiveFit`** gains `strata: tuple[str, ...]`, `factors: tuple[str, ...]` (for
  example `("P(A=a|Delta_A=1,Qbar(a,W),S)", "P(Delta=1|A=a,Delta_A=1,Qbar(a,W),S)")`) and
  `risk_by_factor: Mapping[str, float]`. `describe()` and `summary()` name the factors and strata.
  The diagnostics list has one entry per arm, factor and stratum.

### 2.2 Shared machinery edits

| file | edit |
| --- | --- |
| `estimators/_nuisance.py` | `NuisanceEstimates.tilt_missingness: FloatArray \| None = None`. A module accessor `tilt_missingness(nuisance, lower)` returns the bounded `tilt_missingness` when set, else `nuisance.bounded_missingness(lower)` |
| `estimators/_strata.py` | generalize `refuse_untrainable_stratum_folds` (X8, lines 189-232) with a `family` argument (`"reduced regression"`, `"treatment design"`, `"observation design"`) and a no-strata mode. No sibling function (2.6 R3) |
| `estimators/composite.py` | `composite_mechanism` and `composite_clipping_mask` accept `treatment_observation` of shape `(n,)` or `(n, K)`; `(n,)` keeps its arithmetic bit for bit. `missing_treatment_refusal`: a per-arm `oat` `CTMLE` skips the collaborative clause **and** passes the method gate (`method not in ("tmle", "drtmle") and not per_arm_oat`). `per_arm_oat` is one shared predicate, `is_per_arm_oat(estimator)` in `ctmle.py`, which is also the first line of `per_arm_design_admits`. `_message` names per-arm outcome-adaptive `CTMLE`. Module docstring: name per-arm `CTMLE` and Benkeser, Cai and van der Laan (2020), Theorem 1, beside the 2017 Theorem 1, and the `(n, K)` carrier. `missing_data_route` docstring: the per-arm rows |
| `estimators/tmle.py` | (1) a hook `_admits_natural_course_with_missing(self) -> bool` (TMLE `True`; DRTMLE and CTMLE `False`; per-arm `oat` CTMLE `True`), read by `_resolve_natural_course_contract` in place of `self._assessment_method != "tmle"`. Every other natural-course clause stays. Its refusal prefix changes (2.6 R2). (2) `CTMLE._on_arm_indexed_stacked_surface` returns `False` for a per-arm `oat` fit. 2.5b lists each clause it drops. The general scale rule (`_refuse_unbounded_cross_fitted_scale`) still applies |
| `sensitivity/missingness.py` | `missingness_tilt` (line 463) and `tipping_gamma` read the accessor, not `bounded_missingness` |
| `sensitivity/positivity.py`, `validation/nuisance.py`, `tmle.py:3023` | the factor labels read the fit's design (`P(A=a\|Delta_A=1,Qbar(a,W))` and so on) for a per-arm `oat` fit. `truncation_curve(mechanism=True)` and the positivity report read the design factor. Audit in step 4 |

### 2.3 Status key

```python
def is_per_arm_oat(estimator) -> bool:                       # shared with composite.py
    return getattr(estimator, "strategy", None) == "oat" and \
        getattr(estimator, "oat_design", None) == "per_arm"

def per_arm_design_admits(estimator, data) -> bool:          # X17 key, extended
    if not is_per_arm_oat(estimator) or not OAT_PER_ARM_INFERENTIAL:
        return False
    if data.has_strata and not OAT_PER_ARM_STRATA_INFERENTIAL:
        return False
    missing = data.has_missing_outcome or data.has_missing_treatment
    if missing and not OAT_PER_ARM_MISSING_DATA_INFERENTIAL:
        return False
    if missing and estimator.repeats > 1:                      # F21 (Q4)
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
| strata | `strata` primary coverage (marginal and every stratum estimand); `interval_calibration/strata_missing` (every estimand, natural course included); `weighted/strata_missing`; `simultaneous_coverage/band` |
| missing data | `missing_outcome`, `three_arm_missing` and `missing_treatment` primary coverage (every estimand, natural course included); `interval_calibration/missing_outcome`; `interval_calibration/strata_missing`; `weighted/strata_missing`; `simultaneous_coverage/band`; `generated_design/estimated` and `/oracle_design` |

Every cell on the `strata_missing` configuration sits in both lists, so a red there withdraws both
(5 Q7). **A red natural-course cell (`ey_obs`, `par` or `paf`) withdraws all missing-data inference,
arm targets included.** This is conservative and declared now. The X17 flag gates both. A test
monkeypatches each flag and asserts which configurations withhold (3.1 #9).

### 2.5 Interactions

| setting | decision | argument |
| --- | --- | --- |
| fixed weights | admitted with strata and with missing data | X17 step (e) under the reduction. The stratum mass is `P_n(S = s)` under the weights. Evidence: 3.1 #10 and the `weighted/strata_missing` cell |
| estimated weights | `estimated_weight_plugin`, through `super()._inference_status` | as X17 |
| repeats, complete data | admitted with strata | X17 step (f) per stratum |
| repeats with missing data | `generated_design_plugin` (Q4) | the report is the coordinatewise median with the split-dispersion variance (`inference/influence.py:1136-1166`, Chernozhukov et al. 2018, eq. 3.14). F21 records exactly that report for a targeted MAR plug-in as open. The natural-course "set repeats=1" refusal stays. The tilt's multi-draw branch becomes reachable on these fits and reports plug-in columns (3.1 #17) |
| cross-fitting with strata | admitted | fold-local factors per stratum; one pooled coefficient per arm and stratum block |
| cross-fitting with missing outcome | admitted: arm targets; `ey_obs`, `par`, `paf` under the natural-course contract's cross-fitted clauses (binary outcome, unweighted, no clusters) | X17 (d) on `O'_a` |
| cross-fitting with missing treatment | refused (2.6 R1) | F21 holds every cross-fitted fit with a missing treatment; X23 ships it in sample only |
| natural course with strata | admitted, marginal and per stratum | step (g) on step (j). Evidence: 3.1 #7b and the natural-course estimands of `interval_calibration/strata_missing` |
| bands | default band over marginal and stratum estimates at `repeats=1` | the shipped multiplier band |
| bootstrap | diagnostic framing | X17 2.4 |
| `id=` | refused (F22) | unchanged |
| `ey_obs`, `par`, `paf` with a missing treatment | refused (X23 `_UNIDENTIFIED_TARGETS`) | unidentified |

### 2.5b The arm-indexed stacked-contract clauses a per-arm fit leaves

`_resolve_arm_indexed_missing_contract` (`tmle.py:1836-1933`) no longer runs on a per-arm fit.

| clause | disposition for a per-arm cross-fitted `delta=` fit | pinned by |
| --- | --- | --- |
| C-TMLE (R2) | reached by the selector and shared designs only | 3.1 #12 |
| linear fluctuation | admitted for arm targets (reduction to X17 on `O'_a`); the natural-course contract keeps its own clause | 3.1 #9 |
| one-step update | admitted for arm targets, as above | 3.1 #9 |
| target weights | admitted for arm targets, as above | 3.1 #9 |
| `cv_evaluation=True` | refused earlier by `CTMLE.__init__` (`ctmle.py:752`) | shipped test |
| `att`, `atc` | refused earlier by `CTMLE._check_estimands` | shipped test |
| continuous outcome, `q_bounds=None` | refused by the general scale rule, which still runs | 3.1 #12 |
| supplied `split_plan` | the general fold-policy rule refuses a plan with no generator record on every cross-fitted fit; a plan with a record is admitted, as for X17 | 3.1 #12 |
| `repeats != 1` | status, not refusal: `generated_design_plugin` (Q4) | 3.1 #9 |
| `targeting_scheme="fold"` | refused earlier by `CTMLE._validate_ctmle_settings` (`ctmle.py:807`) | shipped test |
| weights | admitted (2.5) | 3.1 #9, #10; `weighted/strata_missing` |
| `id=` | refused earlier (F22) | shipped test |
| strata | admitted (2.5) | 3.1 #1, #7b |
| bootstrap | admitted with diagnostic framing | 3.1 #9 |

**Preflight.** `_preflight_missing_outcome_folds` (`tmle.py:2010-2027`) runs the arm-indexed content
preflight for `tmle` only. A per-arm `CTMLE` fit gets the general `_check_training_support`
(`tmle.py:2333-2344`) and R3, which checks every arm, factor and stratum. 3.1 #12 has a fold with no
respondent in arm `a`.

The admitted set is wider than what ordinary TMLE ships on the same data. The per-arm fit earns it
through the reduction to X17 on `O'_a`. The same argument applies to ordinary TMLE, so the asymmetry
is package conservatism, not theory. `cv-tmle.md` says so in one sentence. 5 Q10 suggests a later row.

### 2.6 Remaining refusals, exact messages

R1. `missing_treatment_refusal`, collaborative clause, now reached only by the selector strategies
and the shared design:

> reason: "The C-TMLE selector strategies and the shared outcome-adaptive design
> (oat_design='shared') fit a treatment mechanism with no collaborative score for the composite
> indicator (roadmap F5)." remedy: "Fit TMLE, DRTMLE or CTMLE(strategy='oat',
> oat_design='per_arm')."

A per-arm `oat` fit passes the collaborative clause and the method gate (2.2). Cross-fitted, it meets
the shipped sentence unchanged: "The composite construction uses the in-sample (Donsker) theorem.
The cross-fitted missing-data variants are open (roadmap F21)." In sample with `ey_obs`, it meets the
shipped `_UNIDENTIFIED_TARGETS` sentence. The `_message` lead sentence gains "and per-arm
outcome-adaptive CTMLE" after "on in-sample TMLE and DRTMLE".

R2. The C-TMLE clause of the arm-indexed stacked contract (`tmle.py:1851-1857`):

> "C-TMLE selector strategies and the shared outcome-adaptive design (oat_design='shared') have no
> audited selection and inference result with cross-fitted arm-indexed missing outcomes. Use
> CTMLE(strategy='oat', oat_design='per_arm'), or the ordinary TMLE (TMLE, or TMLEMethod)"

The natural-course contract (`tmle.py:1956-1968`). Prefix:

> "NaturalCourseMean, PAR and PAF with missing outcomes currently support ordinary TMLE and the
> per-arm outcome-adaptive CTMLE under their audited implementation contracts; {reason}"

Method clause:

> "use ordinary TMLE or CTMLE(strategy='oat', oat_design='per_arm'); the C-TMLE selector
> strategies, the shared outcome-adaptive design and DR-TMLE need separate targeting and inference
> results"

R3. The generalized `refuse_untrainable_stratum_folds(data, folds, family=...)`, after the fold draw
and before any learner, at the top of `CTMLE._nuisances` for a per-arm fit:

> cross-fitted: f"inside {where}: a cross-fitting fold has no trainable rows for the
> outcome-adaptive {family} of arm {arm!r}. " + `_POST_DRAW_REMEDY.format(remedy="declare fewer
> baseline strata, or fit with cross_fit=False")`
>
> in sample: f"inside {where}: no row of arm {arm!r} has {what}, so the outcome-adaptive {family} of
> that arm cannot be fitted. Declare fewer baseline strata."

`where` is "baseline stratum {label}", or "the sample" without strata (then the cross-fitted remedy
is "fit with cross_fit=False"). `family` is "treatment design" (needs a recorded row with `A = a` and
one with `A != a`) or "observation design" (needs a recorded row with `A = a` and an observed
outcome). The DR-TMLE call keeps `family="reduced regression"` and its message bit for bit. No
pre-learner check covers the in-sample case today (`absent_arm_error`, `tmle.py:3724`, fires at
targeting), so the in-sample sentence is new.

R4 (rev 1, the tilt refusal) is removed (Q5).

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

1. **Exact subset (strata).** A finite law with three unequal strata, where `g` depends on `S` given
   `q_a`. Each stratum estimate equals an unstratified per-arm fit on the stratum subset with the same
   fixed outcome function, to 1e-9; curves to 1e-6. In sample and cross-fitted (same fold labels),
   complete, with `delta=`, and with `treatment_delta=` (in sample), at K=2 and K=3. **Witness:** the
   design fitted on all rows moves a stratum estimate by more than 1e-3.
2. **Marginal = mixture.** The marginal point equals `sum_s P_n(S=s) psi_s`, and its curve equals the
   linearity curve with the mass term, to 1e-12. Witness: the mass term has norm above 1e-3.
3. **Composite design (exact law).** A discrete law where `pi(a, W)` varies inside a tie cell of
   `q_a`. With the saturated learner, the factor product equals the cell share of `C_a = 1` to
   1e-12. It differs from the X17-style `g_a(q_a) pi(a, W)` by more than 0.05 on the tie cell.
4. **Longhand Theorem 1 on `O'_a`.** A numpy/scipy longhand of steps 1-7 (pp. 8-9) on
   `(W, C_a, C_a Y)` with the product design gives `psi`, `std_error` and `ci`. They agree with the
   fit to 1e-8. Binary and three-arm with `delta=`; binary with `treatment_delta=`, with and without
   `strata=`. The outcome learner is estimated, so `eps` is nonzero: witness `|eps_a| > 1e-3` for
   every arm.
5. **The crux, exact law.** With an oracle `Qbar` and the saturated learner, the per-arm curve under
   `delta=` equals `D(Q_0, G_0(. | Q_0))` on `O'_a` row by row, to 1e-12. Witness: it differs from the
   EIF by more than 1e-3 on the tie rows. The same check for the natural course, with the design
   `(A, Qbar(A, W))`. With an oracle `Qbar`, `eps = 0`, so the point is blind to the design here; the
   curve and #4 carry the design.
6. **Route identity.** Without a missing treatment, the per-arm arm covariate on the missing-outcome
   route equals `composite_state(...)`'s covariate bit for bit (local); `rtol=1e-12` in CI.
7. **Natural course and PAR/PAF.** The `ey_obs` point and SE equal a longhand to 1e-8. The `par` and
   `paf` SEs equal the stacked-curve formulas to 1e-12. Witness: `|cov(D_nc, D_ref)| > 1e-3
   sqrt(var D_nc var D_ref)`.
   **7b (strata).** Each stratum `ey_obs` equals an unstratified per-arm fit on the stratum subset, to
   1e-9. The marginal `ey_obs` equals the `P_n(S=s)` mixture with the mass term; witness: the mass
   term above 1e-3. In sample and cross-fitted. Stratum `par` and `paf` SEs equal the stacked
   formulas to 1e-12.
8. **Scores.** Every arm-by-stratum block and every natural-course score are below 1e-8. Witness: the
   initial scores are nonzero and differ in sign across strata.
9. **Status matrix.** Each 1.3 admitted configuration reports `ci`, `pvalue`, `std_error` and the band,
   including the 2.5b admitted clauses (linear, one-step, target weights, weights, bootstrap with
   diagnostic framing). Per-arm with missing data and `repeats=3` withholds with the 2.7 reason,
   before any learner (`never_fit_learners`). Each flag monkeypatched to `False` withholds exactly
   its configurations; the X17 flag withholds all. Shared with strata or `delta=` still withholds.
10. **Fixed weights = duplication.** Integer weights in {1, 2, 3} give the duplicated-row `psi`, with
    strata and with `delta=`, to solver tolerance.
11. **Fold-local nesting.** Change every validation-fold outcome and every validation-fold `Delta`.
    Each row's own factors and its initial `Qbar` stay the same.
12. **Refusals.** R1 (selector and shared: new text; per-arm cross-fitted: the F21 sentence; per-arm
    in-sample `ey_obs` with `treatment_delta=`: the `_UNIDENTIFIED_TARGETS` sentence), R2 and R3
    raise their exact messages before any learner. R3 at K=2 and K=3, in sample and cross-fitted,
    with and without strata, including a fold with no respondent in arm `a`. The DR-TMLE R3 message is
    unchanged. The scale rule and the generator-record rule still refuse a per-arm cross-fitted
    `delta=` fit.
13. **Save and load.** Status, `oat_design`, strata, factors and `tilt_missingness` survive.
14. **Capability rows.** RM23 predicates and the 30-kind sweep: inference available for the admitted
    requests; `missingness_tilt` available on a per-arm `delta=` fit.
15. **No "efficien".** The new status, summary and describe strings do not contain it.
16. **Byte identity.** The 3.5 baselines.
17. **Tilt witness.** A law where `pi(a, W)` varies inside a `q_a` tie cell and `A` depends on `W`
    given `q_a`. On a per-arm `delta=` fit, the tilt at `gamma = ±1` equals a longhand with
    `pi(a, W)` to 1e-10. It differs from the design-factor version by more than 1e-3. A per-arm fit
    with missing data and `repeats=3` (withheld) gets the plug-in columns from the multi-draw branch.

### 3.2 Mutation controls (monkeypatch only; one probe process; hash-verified backup if a source file is touched)

| mutation | must fail |
| --- | --- |
| fit each factor on all rows, pooled across strata | #1, #7b |
| drop the mass term from the marginal curve | #2, #7b |
| drop `Delta` from the design (observation factor = 1) | #3, #4, #5 |
| use the full-`W` `pi(a, W)` as the observation factor | #3, #5 |
| fit the observation factor on every row (`P(Delta=1 \| q_a)`, not given `A = a`) | #3, #4 |
| fit the treatment factor on every row, an unrecorded treatment counted as not `a` | #4 (missing treatment) |
| read the natural-course `pi` at arm 0, not the realised arm | #5, #7 |
| broadcast arm 0's treatment-observation column to every arm | #4 (missing treatment) |
| fit a factor on stitched global out-of-fold `Qbar` | #11 |
| status key ignores a flag, or admits `repeats > 1` with missing data | #9 |
| drop the weights from the factor fits | #10 |
| the tilt reads `nuisance.missingness` (the design factor) | #17 |

### 3.3 Comparator pairing (`drtmle` 1.1.2 by binary recode, in sample)

- New runner `tests/canonical/drtmle_oat_per_arm_strata_missing/run_drtmle_oat_per_arm_strata_missing.R`
  on the pinned `tests/canonical/drtmle/Dockerfile`. A new runner keeps the X17 runner hash, which is
  gated, unchanged.
- Call per replicate and arm `a` (and per stratum subset for `strata`):

  ```r
  A_a <- as.numeric(!is.na(A) & dA == 1 & A == a)   # 0, never NA, on unrecorded rows
  drtmle(W, A = A_a, Y = ifelse(dY == 1, Y, NA), DeltaY = dY,
         DeltaA = dA,                                # always passed; all ones without treatment_delta
         a_0 = c(1, 0), adapt_g = TRUE, stratify = TRUE,
         Qn = list(q_a, q_a),
         glm_g = list(A = B, DeltaY = B, DeltaA = B), # B: the X17 cubic-in-logit(Q1W) basis
         cvFolds = 1, guard = NULL, targeted_se = TRUE, tolg = 1e-4, returnNuisance = TRUE)
  ```

  Why `A` is never `NA`: the two-level branch tests `length(a_0) == length(unique(A))` (lines 179 and
  318), and `unique` keeps `NA`, so an `NA` sends the call into the multi-level branch, whose
  `colnames(thisDat)` line (351) fails on the `Qn` design. `drtmle`'s default `DeltaA =
  as.numeric(!is.na(A))` (`_x18_drtmle.R:207`) would then be all ones, so `DeltaA` is passed
  explicitly. Every downstream step masks by `DeltaA` (the `A` fit at 319-321, `include` at 381,
  `fluctuateQ1` at `_x18_fluctuate.R:28`). `Y = NA` on `DeltaY = 0` rows is safe, as the X23
  composite pairing showed. `stratify = TRUE` is required (1.5). Read `tmle$est[1]` and
  `tmle$cov[1, 1]`.
- **Marginal of the `strata` primary.** Paired: the `P_n(S=s)` mixture of the R subset estimates,
  with the variance of the embedded subset curves plus the mass term, computed in Python from the R
  outputs (`est` and the per-row curve the runner returns).
- **Bounds.** `drtmle` floors the product at `tolg`; `cleverly` bounds each factor. The laws keep
  every factor projection inside its bound (3.4 condition d), and `tolg = 1e-4` is below every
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
| b | missing design gaps: `L2(P(C_a=1 \| q_a), P(A=a \| q_a) pi_0(a, W))` per arm; `L2(P(Delta=1 \| A, Qbar(A, W)), pi_0(A, W))`; on `missing_treatment`, the three-factor `P(C_a=1 \| q_a)` against the two-factor product that ignores `Delta_A` | >= 0.02 each |
| c | efficiency ratio `Var D(Q_0, G_0(. \| Q_0)) / Var EIF` on `O'_a`, per target | <= 0.8 |
| d | factor projections inside bounds: the treatment factor in (0.02, 0.98) against `G_BOUNDS = (0.01, 0.99)`; each observation factor, `P(Delta_A = 1 \| q_a)` included, >= 0.05 against `nuisance_bound` | no row outside |
| e | learner-limit distance to each factor projection (cubic in `logit q`; per stratum) | <= 0.01, else knots before declaration (X17 R4) |
| f | stratum ATEs at least 0.03 apart; every arm mean in [0.1, 0.9] | |
| g | the smallest stratum's realised count at the cell's `n`: the `strata` primary runs at n=2,250 (mean 450, SD 19), so the count is >= 400 with probability > 0.99 | >= 400 |
| h | power cell: exact power of the two-sided 5% Wald test from the `ate` contrast, the SD of the per-arm C-TMLE curve of `ate` on `O'_a` (the condition-c numerator, not the EIF SD) and `n` | >= 0.90. The threshold is 0.858: at R = 800, 670 rejections clear `MINIMUM_POWER = 0.80` under the 99% Clopper-Pearson bound, and `P(X >= 670 \| p = 0.858) = 0.9545` |

If a condition fails at the candidate, step 7 moves a coefficient, recomputes everything, and records
the move and the before and after values in the law module docstring, as `stratified_law.py` does.

**Learners.** X17's treatment pipeline (cubic in `logit q`, `LogisticRegression(C=np.inf)`) for every
factor, and an unpenalized logistic GLM on `(A, W)` for the tilt's full-`W` model. Outcome: an
unpenalized logistic GLM on `(A one-hot, W, S one-hot, A x W, A x S)`, which is correctly specified.
`G_BOUNDS = (0.01, 0.99)`, `nuisance_bound = 0.01`, `q_bounds=(0, 1)`, `stratify_folds="none"`,
`random_state=0`.

| cell | law, fit, n, R | estimands |
| --- | --- | --- |
| primary `strata` (paired per stratum and marginal) | `strata_complete`, in sample, `strata=S`, n=2,250, R=800 | marginal and stratum `ey0, ey1, ate` |
| primary `missing_outcome` (paired) | `missing_outcome`, in sample, n=1,500, R=800 | `ey0, ey1, ate, rr, or, ey_obs, par, paf` (natural course: truth only) |
| primary `three_arm_missing` (paired) | `three_arm_missing`, in sample, n=2,000, R=800 | three means; `ate`, `rr`, `or` with `reference=0` |
| primary `missing_treatment` (paired) | `missing_treatment`, in sample, n=2,000, R=800 | `ey0, ey1, ate, rr, or` |
| `interval_calibration/missing_outcome` + `shrunken_se_control` | `missing_outcome`, cross-fitted (`n_folds=5`), n=2,000, R=1,000 | arm means, `ate`, `rr`, `or`, `ey_obs`, `par`, `paf` |
| `interval_calibration/strata_missing` + `shrunken_se_control` | `strata_missing`, cross-fitted, `strata=S`, n=3,000, R=1,000 | marginal and stratum `ate`, `ey_obs`, `par`, `paf` |
| `weighted/strata_missing` (`interval_calibration` verdicts) + `shrunken_se_control` | `strata_missing`, cross-fitted, `strata=S`, `delta=`, known weight `w(W) = 0.5 + 1{W1 > 0}` (X17's), n=3,000, R=1,000 | marginal and stratum `ate`. Truth under the weight-tilted law; `S ⊥ W`, so the stratum masses do not move |
| `generated_design` (`oracle_design` vs `estimated`) | `missing_outcome`, cross-fitted, `GENERATED_DESIGN_REPLICATES` | arm means, `ate`. Verdict logic of `ctmle_oat_properties.summarize_properties` |
| `type_i_error` / `power` | `missing_null` / `missing_outcome`, cross-fitted, n from condition h (at least 1,000), R=800 | `ate` |
| `simultaneous_coverage/band` + `pointwise_joint_control` | `strata_missing`, cross-fitted, `strata=S` | the band over the three stratum `ate`s and the marginal `ate`. R by the RM36 power rule (2,400, raised to 4,000 or 9,600), fixed in the declaration commit after a separate timing smoke |

| item | declaration |
| --- | --- |
| record | name "outcome-adaptive per-arm C-TMLE with strata and missing data"; slug `ctmle-oat-per-arm-strata-missing`; artifacts `tests/canonical/drtmle_oat_per_arm_strata_missing/`; document: a new section `#baseline-strata-and-missing-data` of the X17 page `method-evidence/outcome-adaptive-per-arm-c-tmle.md`; `implementation="cleverly-ctmle-oat-per-arm"`; `reference="drtmle adapt_g per-arm binary recode with DeltaY and DeltaA"`; `Margins()`; `publication_policy="gated"`; runner `tests.studies.canonical_ctmle_oat_per_arm_strata_missing`; properties `tests.studies.ctmle_oat_per_arm_strata_missing_properties` |
| truths | arm and stratum means by Gauss-Hermite over each normal index, per stratum; `ey_obs = E[sum_a g_0a Qbar_0a]`; contrasts from those; the weighted cell under the tilted law. A unit test checks each truth against a 10^6 Monte Carlo, to 3 MC SEs. A near-zero truth (the null `ate`) is compared with a named absolute floor, never `atol=0` |
| reported quantities | `design_gap_strata`: on the `strata` primary draws, `mean \|psi_strat_design - psi_pooled_design\| / SE` per stratum `ate` (800 extra fits). `design_gap_missing`: on the `missing_outcome` primary draws, against the X17-style product `g_a(q_a) pi(a, W)`. The study builds that product locally from the fit's `tilt_missingness` and the treatment factor. It is not a code path. Quoted through `claims.py`; conditions a and b are the population values |
| pass rules | `apply_shared_verdicts`, `robustness_verdicts` where used, and `finish`. Coverage: 99% Clopper-Pearson against the 0.90 floor. SE ratio in [0.8, 1.2]. Bias inside the `Margins()` margin. Power: `rejection_ci_lower >= MINIMUM_POWER`. Pairing: the paired margins of the parent `drtmle` study |
| seeds | a new `SEED`, checked unused. Primary draws through `draw_replicate`; property draws through `stream_seed(STUDY, "property_sample", family, cell, r)`; controls reuse their positive cell's draws |
| failure rule | a replicate that raises is not redrawn. Before declaration, a failure-only probe runs 2,000 draws per cell, the weighted cell included. A cell with any failure is dropped and stated as a limit. In the run, a failure makes its cell red, and the count is published |
| smoke | 20 replicates per cell (disposable), the R smoke, and the time per fit, with the band cell timed on its own. Probes stay at n <= 8k and < 4 GB while another study runs |
| budget (estimate; the declaration commit replaces it with a measured table) | Python: about 4,000 in-sample fits (primaries), 1,600 design-gap fits, about 9,000 cross-fitted fits (calibration, weighted, generated design, type I and power), and 2,400 to 9,600 band fits. A three-stratum cross-fitted fit carries about 60 small GLMs plus the outcome folds, so the band may dominate: 6-15 CPU-hours in all. R: about 10,400 `drtmle` calls at 0.2-0.5 s, about 1 CPU-hour. Python first, then R, never together, all cores, nothing else heavy |
| revert flags | 2.4, with the listed cells. A red listed cell with no defect found sets its flag(s) to `False` in the post-run commit. The study then publishes under `reporting`, the reason gains its sentence (2.7), and the docs say which per-arm configurations withhold intervals. Other red cells (power, type I, design gaps, controls) follow the red-cell rule and trip no flag |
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
2. Read `drtmle` at `538a3a2`. Confirm the 1.5 and 3.3 line numbers and the `A`/`DeltaA` coding in a
   one-replicate R probe. Write them in `X29-progress.md`.
3. Code: 2.1, 2.2, 2.3 (flags at `True`), 2.6, 2.7. Numpydoc docstrings (`name : type`). Update the
   `ctmle.py` module docstring, the `_inference_status` docstring (it says a `delta=` fit is outside
   the theorem), the `composite.py` module docstring and the `missing_data_route` docstring.
4. Audit every reader of `nuisance.missingness`, `tilt_missingness` and `treatment_observation` for a
   per-arm fit: positivity report, truncation curve, `_moved_factor` labels, nuisance validation
   labels, the tilt and `tipping_gamma`, the assessment battery, `variable_importance`, simulated
   confounding (F12 refuses missing outcomes; check strata), retarget, save and load. Smoke each at
   K=2 and K=3.
5. Write 3.1. Run 3.2 one mutation at a time.
6. Assert 3.5.
7. Study: `_x29_law_design.py` and its log; the laws module; runner, properties, descriptions, R
   runner, registry, modules list. Recompute conditions a-h in the repo test. Learner distances, R
   smoke, 20-replicate smokes, the band timing smoke, failure probe, measured budget. Declaration
   commit (R, n, seeds, budget, flag cell lists, owner wording). Push `agent/beta-x29`.
8. Merge `origin/main` again if it moved.
9. Docs (STE): `collaborative-tmle.md` (1.3, the variations row, the evidence table);
   `natural-extension-verdicts.md` (verdict (m) "shipped", its steps g-j, the Appendix C quote in the
   objection-search cell, and its conditions row with the norm transfer and the refined
   natural-course design; verdict (e)'s "`DRTMLE` and `CTMLE` keep theirs" narrowed to the selector
   and shared designs); `inference.md` (status table); `scope-and-refusals.md` (R1-R3);
   `cv-tmle.md` (the arm-indexed contract's C-TMLE clause, and one sentence on why per-arm `CTMLE` is
   admitted where the TMLE contract refuses); `point-treatment-tmle.md:343` (the `CTMLE`
   natural-course row); `dr-tmle/theorem.md` (the route table and the `(n, K)` carrier);
   `user-guide/results-assessment.md` (the tilt on a per-arm fit reads the full-`W` model);
   `user-guide/methods-learners.md`; `references.md` (the `drtmle` `stratify`/`DeltaA` provenance,
   with `stratify` kept apart from baseline strata); `evidence.md`, `validation-grid.md`, the
   evidence page section, `red-cells.md` if red. Then `python -m tests.prose`, `--update`, and judge
   each finding in `tests/prose-report.md`.
10. Roadmap: delete the X29 grid row and section, and fix the grid order. F19: its section and grid
    row drop the per-arm strata and missing-outcome wording ("every `oat_design="shared"` fit
    refuses ..."). F21: the in-sample C-TMLE status sentence (selector `working_mechanism_plugin`,
    shared `generated_design_plugin`, per-arm `influence_curve`); one sentence that a per-arm fit
    with missing data and `repeats > 1` takes `generated_design_plugin`; the follow-up table's strata
    row stays for TMLE and gains one sentence that per-arm `CTMLE` ships it. F5: narrow "a missing
    treatment on `CTMLE`", "C-TMLE with cross-fitted arm-indexed missing outcomes", the in-sample
    status sentence, PAR/PAF, and "Each C-TMLE extension needs its target-specific collaborative
    score and selection-risk contract" (a per-arm `oat` fit selects nothing) to the selector
    strategies and the shared design; update the F5 row of the Future-investigations table.
    `grep -rn "x29-" docs src tests` and fix each link.
11. Run the study once, last: Python, then R. Apply the red-cell rule and the flags as declared.
    Write the evidence section from the artifacts.
12. Checks: `ruff format .`, `ruff check .`, `mypy`, `pytest -q -n auto --dist loadgroup`, the prose
    ledger, `nox -s docs`. Merge `origin/main`, check `gh pr view --json mergeable`. Literal pins use
    `rtol=1e-12` in CI; bit-exact checks stay local.

---

## 5. Risks and open questions

| # | item | decision |
| --- | --- | --- |
| Q1 | product form or one composite regression `C_a ~ q_a` | **product.** Both target `P(C_a = 1 \| q_a)`. The product matches `drtmle` `stratify = TRUE` to 1e-6, keeps the shipped missing-outcome route and the X23 composite route, keeps per-factor bounds, and gives the natural-course design for free |
| Q2 | `ey_obs`, `par`, `paf` with `delta=` | include (step j), marginal and per stratum. Truth-only evidence |
| Q3 | `treatment_delta=` | include, in sample. Cross-fitted stays refused (F21) |
| Q4 | `repeats > 1` with missing data | **decided (orchestrator): withhold** (`generated_design_plugin`). It reaches F21's median and dispersion report |
| Q5 | `missingness_tilt` on a per-arm `delta=` fit | **decided (orchestrator): keep it.** The full-`W` model stays in `tilt_missingness`; R4 is removed; witness #17 and the tilt mutation |
| Q6 | the marginal estimate with strata differs from the unstratified fit | stated in the contract, as stratified DR-TMLE states it |
| Q7 | cells on the `strata_missing` configuration sit in both flag lists | accept the over-withholding, declared in 2.4 |
| Q8 | X17's flag ends `False` | stop at step 0 and report. Proposed: build X29 anyway and run the study under `reporting`; nothing is inferential while the X17 flag is `False` |
| Q9 | weights with missing data or strata | **decided (orchestrator): add the cell** `weighted/strata_missing` |
| Q10 | ordinary TMLE refuses the cross-fitted linear fluctuation, one-step, target weights, weights and strata with missing outcomes, and the same reduction would lift them | out of X29 scope. Suggest a later row to the orchestrator |
| R1 | single-class factor targets inside a small stratum | the constant-1 rule and R3; tested at K=3 |
| R2 | `drtmle` product floor against per-factor bounds | condition d, `tolg = 1e-4`, per-replicate bound counts |
| R3 | learner limit not the factor projection (condition iii) | condition e, per stratum and factor; knots before declaration |
| R4 | superefficiency and the source's anti-conservative SEs | the X17 quotes, pointwise claim, and the two declared flags |
| R5 | readers that assume `treatment_observation` is `(n,)`, that `pi` reads `W`, or that the tilt reads `missingness` | step 4 audit; the broadcast and tilt mutations |
| R6 | touching `composite.py` or `_strata.py` moves X23 or stratified DR-TMLE | the `(n,)` path and the DR-TMLE R3 message stay bit for bit; 3.5 asserts it |
| R7 | budget and memory, the band cell above all | measured in step 7; probes <= 8k rows, < 4 GB; one heavy run on the machine |
| R8 | merge collisions with X16 (also edits `ctmle.py`) | merge `origin/main` at steps 0, 8 and 12 |

---

## Review disposition (`X29-plan-review.md`, rev 1 to rev 2)

| # | sev | disposition | where |
| --- | --- | --- | --- |
| 1 | confirm | adopted: the double-robustness identity, "the design needs no MAR property", the subpopulation-to-`L2(P_0)` transfer, the treatment factor written given `Delta_A = 1` | 1.2; 1.3 (h), inherited conditions |
| 2 | HIGH | adopted, verified at `composite.py` (the method gate follows the collaborative clause): per-arm passes both through one shared predicate `is_per_arm_oat`; R1 text corrected; the natural-course prefix changed | 2.2; 2.3; 2.6 R1, R2; 3.1 #12 |
| 3 | HIGH | adopted, first option per the orchestrator: `ey_obs`, `par`, `paf` added to `interval_calibration/strata_missing` (and the free `rr`, `or`, `paf` to the missing-outcome cell), and test #7b | 1.3; 2.5; 3.1 #7b; 3.4; step 10 (F21) |
| 4 | MEDIUM | adopted, verified at `tmle.py:2010-2027`: the 2.5b clause table, the preflight statement and test, the `cv-tmle.md` sentence, Q10 | 2.5b; 3.1 #9, #12; step 9; Q10 |
| 5 | MEDIUM | adopted, verified at `_x18_estimate.R:179, 318`: `A` coded 0 on unrecorded rows, `DeltaA` always passed, line references corrected | 1.5; 3.3 |
| 6 | DECISION | adopted (Q4 withhold), with the tilt plug-in-columns test | 2.5; 3.1 #17 |
| 7 | DECISION | adopted (Q5 keep), verified at `missingness.py:463`: `tilt_missingness` on `NuisanceEstimates` (per draw, so repeats carry it), the accessor, R4 and its rule removed, witness #17 and the mutation. Only the full-`W` treatment-observation learner is skipped | 1.2; 2.1; 2.2; 3.1 #14, #17; 3.2 |
| 8 | DECISION | adopted (Q9): `weighted/strata_missing`, in both flag lists, in the budget and the failure probe | 2.4; 3.4 |
| 9 | MED-LOW | adopted: step (j) as the proof with a refined design (four points); the Appendix C quote | 1.3; step 9 |
| 10 | MEDIUM | adopted: the band and the new cells in both lists; the natural-course consequence declared | 2.4 |
| 11 | LOW | adopted: (b) gains the `Delta_A` gap, (d) gains `P(Delta_A = 1 \| q_a)`, (g) by raising the `strata` primary to n=2,250, (h) reads the C-TMLE curve SD | 3.4 |
| 12 | LOW | adopted: the treatment-factor mutation, `treatment_delta=` with `strata=` in #1 and #4, the `eps` witness in #4, the note in #5 | 3.1; 3.2 |
| 13 | LOW | adopted: R3 generalizes `refuse_untrainable_stratum_folds`; the in-sample sentence is new | 2.2; 2.6 R3 |
| 14 | LOW | adopted: the marginal is paired; the design-gap product is built locally from `tilt_missingness`; free estimands added; the band timed separately | 3.3; 3.4 |
| 15 | LOW | adopted: the `composite.py`, `missing_data_route` and `_inference_status` docstrings, F5's selection-risk sentence, the F21 strata row, the verdict (m) conditions | steps 3, 9, 10 |

No finding was rejected.
