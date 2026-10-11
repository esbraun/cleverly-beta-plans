# X23 plan: composite-indicator missing-data DR-TMLE (observational missing outcome, missing treatment)

Revision 2. This revision adopts all 30 findings of `X23-plan-review.md` and its Q1-Q14
decisions. None is rejected. Section 7 records the disposition of each finding.

Row: X23, `docs/roadmap.md#x23-composite-indicator-missing-data-dr-tmle`. The X18 PR creates the
row from X18 parts (a) and (b) (`_x18_roadmap_sections.md`, the X23 section; `X18-plan.md`
Section 1 (a) and (b); `X18-plan-review.md` finding 3). This PR delivers it and deletes the row.

Worktree: `C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x23` (branch `agent/beta-x23`, at
origin/main `6a55f038`). Venv: `<worktree>/.venv/Scripts/python.exe`.

Merge first, in this order: RM36, X20, X18, F4. **Implementation starts only after F4 merges**,
with `git fetch && git merge origin/main`. Every line number below is at `6a55f038`. Re-read each
one after the merge (Section 6 lists the overlaps).

Local source copies (plans dir, never commit): `_x18_drtmle.R`, `_x18_estimate.R`,
`_x18_fluctuate.R` (`benkeser/drtmle` at the pinned `538a3a2`, version 1.1.2),
`_x18_bcvdl_preprint.pdf` (Benkeser, Carone, van der Laan and Gilbert, working paper 356), and the
reviewer's probe `_x23_probe.py`.

---

## 1. Scope and contract

### 1.1 What ships

| fit | today | after X23 |
| --- | --- | --- |
| `DRTMLE(guard=("Q","g"))`, `delta=`, observed treatment, `randomized=True` or `treatment_probabilities=` | Díaz and van der Laan (2017); F4 adds K >= 3 | unchanged |
| `DRTMLE` at a non-empty guard, `delta=`, observed treatment, observational | `CapabilityError` | **composite DR-TMLE**, binary and K >= 3 |
| `DRTMLE` at a non-empty guard, a declared missing treatment, with or without `delta=` | `DataError` | **composite DR-TMLE**, binary and K >= 3 |
| `TMLE` and `DRTMLE(guard=())`, a declared missing treatment, with or without `delta=` | `DataError` | **composite TMLE**, binary and K >= 3 |
| `TMLE` and `DRTMLE(guard=())`, `delta=`, observed treatment | shipped missing-outcome TMLE | unchanged, bit for bit (route `"missing_outcome"`) |
| a declared missing treatment with `randomized=True` or `treatment_probabilities=` | `DataError` | `CapabilityError` by name |
| any other estimator, target or composition with a declared missing treatment | `DataError` | refused by the shared gate (2.6) |

All new fits are in sample (`cross_fit=False`). The composite routes accept the compositions
that **both** parents accept (review findings 10-15, verified by the reviewer's probe):

| composition | composite TMLE | composite DR-TMLE |
| --- | --- | --- |
| guards | `()` | `("Q","g")`, `("Q",)`, `("g",)` |
| `reduction=` | n/a | `"univariate"`, `"bivariate"` |
| `weights=` (fixed) | yes | yes; `weights_estimated=True` takes `estimated_weight_plugin`, as today |
| `id=` | yes | yes |
| `strata=` | yes (pooled outcome step, as the missing-outcome TMLE) | refused by the shipped `refuse_stratified_targeting` (X8), with its own message |
| `n_bootstrap=` | yes | yes |
| `screen_treatment=True` | yes, screened on the recorded rows | yes, same |
| `evaluation=`, `reduced_crossfit="nested"` | n/a | refused (2.6) |
| `cross_fit=True` | refused (F21) | refused (F21) |

The reported parameters are the arm means (`ey0`/`ey1` or `ey[a]`) and their reference contrasts
`ate`, and `rr` and `or` on a binary outcome (`MEAN_GROUP_ESTIMANDS`). With `delta=` only and an
observed treatment, the unguarded fit is the shipped path, so `att` and `atc` stay available
there (finding 16). The default simultaneous band is built over the reported names.

### 1.2 Contract (five-part order, X18 finding 16)

1. **Base result.** Benkeser, Carone, van der Laan and Gilbert (2017), *Biometrika* 104(4),
   Section 3.2, Theorem 1 (working paper 356, pp. 10-11). It is a statistical result for
   $\psi = E\{\bar Q(1, W)\}$ on $O = (W, A, Y)$ with a binary $A$ (Section 2.1). The estimator
   that solves the targeting equation and the extra equations of the reduced regressions is
   asymptotically linear with curve $D^* - D^*_Q - D^*_g$ when either $\bar Q$ or $g$ is
   consistent. The single-guard forms and the bivariate reduction are the shipped complete-data
   constructions (`dr-tmle/index.md` line 150; `evidence.md` lines 115-148).
2. **Steps.**
   - *Indicator reduction, per arm.* For arm $a$, set $C_a = \Delta_A \Delta_Y 1\{A = a\}$ and
     $O'_a = (W, C_a, C_a Y)$. Theorem 1 applies to $O'_a$ as stated, with the binary treatment
     $C_a$ and the target $E\{\bar Q'_a(W)\}$, $\bar Q'_a(W) = E(Y \mid C_a = 1, W)$. The mechanism
     is $g_a(W) = P(C_a = 1 \mid W)$. Double robustness holds between $\bar Q'_a$ and $g_a$.
   - *Identification.* $E\{Y(a)\} = E[E\{Y \mid A = a, \Delta_A = 1, \Delta_Y = 1, W\}]$ under
     consistency, $Y(a) \perp A \mid W$, $Y(a) \perp \Delta_A \mid A, W$ and
     $Y \perp \Delta_Y \mid A, \Delta_A = 1, W$, with $g_a > 0$. The fit estimates $g_a$ through
     the law of total probability
     $g_a = P(\Delta_A = 1 \mid W)\,P(A = a \mid \Delta_A = 1, W)\,P(\Delta_Y = 1 \mid A = a, \Delta_A = 1, W)$,
     which holds for every law. No factor needs a causal reading.
   - *What is not identified* (finding 1). The conditions let $\Delta_A$ depend on $A$. Then
     $P(A = a \mid W)$ is not identified from the observed data. Only
     $P(A = a \mid \Delta_A = 1, W)$ is. So every target or clever covariate that reads
     $P(A \mid W)$, or the treatment law of all rows, is not identified with a missing treatment.
     The theorem page states this, and the 2.6 messages cite it.
   - *Fixed-dimension stack.* The K per-arm estimators are asymptotically linear on the same rows.
     Their joint covariance is $P_0[D_a D_b]$. No fluctuation parameter is shared across arms,
     **including at K = 2** (2.4): the composites do not partition the rows, so the two-arm
     complement tilt does not apply.
   - *Linearity* for `ate`. The *delta method* on the log scale for `rr` and `or`. The shipped
     Rademacher multiplier band over the stacked curves.
   - *Fixed weights* (a tilted law, as in both parents) and *a cluster as the unit* (covariance from
     the cluster sums) carry over unchanged. A finite partition carries `strata=` on the composite
     TMLE.
3. **Objection search.** Benkeser et al. (2017) mention no missing data and no caveat about
   coarsening. Díaz and van der Laan (2017) do not establish the observational composition, which
   is an absence. Their page 25 rejects a referee's composite $T = AM$ for the randomized problem,
   because it "ignores intrinsic properties of the variables A and M". That concerns discarded
   design knowledge under a known randomization. On an observational law nothing about $g_A$ is
   known, so the composite discards nothing (finding 3). `drtmle` 1.1.2 implements this
   construction: `R/drtmle.R` lines 207-209 (`DeltaA = as.numeric(!is.na(A))`,
   `a_0 = unique(A[!is.na(A)])`), `R/fluctuate.R` lines 28, 98 and 169-172 (the indicator
   `A == a & DeltaA == 1 & DeltaY == 1`, including the bivariate `H2`), and `R/estimate.R`
   `estimateG` lines 116-200 (the three-factor chain). One slip: `R/estimate.R` lines 1176-1178
   (the `glm_Qr` branch of `estimateQrn`) filter on `trainDeltaY == 1 & trainDeltaY == 1`, so
   `DeltaA` is absent there. The `SL_Qr` branch (lines 1117-1150) filters on `trainDeltaA == 1`.
   Every reduced regression sets `Aeqa[is.na(Aeqa)] <- FALSE` (lines 1109-1110, 1164-1165,
   1339-1340, 1472-1473), so the slip has no effect with `NA` coding. The published derivation
   governs (E12). **Verdict: qualifies** (X18 (a) and (b)).
4. **Inherited conditions.**
   - the three independence conditions above, written on the page;
   - composite positivity $g_a(W) > \delta > 0$ for every arm. The fit's effective floor at the
     defaults is $10^{-6}$ with both indicators (2.4, finding 2), and the page states it;
   - `W` complete on every row (the shipped `check_covariates` refusal);
   - Theorem 1's conditions for each arm on $O'_a$: the Donsker condition (hence in sample), and
     the rate and double-robustness conditions on $(\bar Q'_a, g_a)$ and on the reduced
     regressions;
   - the solved equations of every arm are $o_P(n^{-1/2})$. The stopping rule takes the maximum
     over arms, which is stricter than Theorem 1's per-arm requirement;
   - for `weights=`, fixed weights (the estimand is the tilted-law parameter); for `id=`,
     independent clusters of bounded size.
5. **Acceptance.** The exact-law checks, nonzero witnesses, per-arm reference and mutation
   controls of 3.1, the routing pins of 3.2, the comparator pairing of 3.3, and the registered
   study of 3.4.

**Routing rule** (2.2 states it as code):

| `delta=` | missing treatment | `randomized=True` or `treatment_probabilities=` | guard | route |
| --- | --- | --- | --- | --- |
| no | no | any | any | `"complete"` (shipped) |
| yes | no | yes | `("Q","g")` | `"randomized_missing_outcome"` (D&vdL, unchanged) |
| yes | no | no | non-empty | `"composite"` |
| yes | no | any | `()`, or `TMLE` | `"missing_outcome"` (shipped, unchanged) |
| any | yes | no | any, or `TMLE` | `"composite"` |
| any | yes | yes | any | `CapabilityError`: the declaration selects D&vdL, which observes the treatment on every row (finding 17) |

`randomized=True` with `delta=`, an observed treatment and a partial guard keeps today's D&vdL
refusal ("requires guard=('Q', 'g')").

### 1.3 Definition of done

| DoD item | applies? | how this PR meets it |
| --- | --- | --- |
| estimand registered and covered both ways by the oracle and evidence gates in `tests/unit/test_registry.py`, with an evidence row | partly | no new `Target`. `docs/technical-reference/evidence.md` gains a "composite-indicator missing data" entry under the DR-TMLE and ordinary-TMLE variants: the instruments (E1-E21, the study) and what none can see (a violation of $Y(a) \perp \Delta_A \mid A, W$, which no observed-data check can detect) |
| every well-posed composition still refused has a pre-fit test pinning the refusal and message | yes | 2.6 lists each one; each has a `NeverFit` row in `tests/unit/test_refusals_before_the_nuisance_fit.py`. No row for an unreachable composition (finding 13) |
| signs, masks, guards, counterfactual blocks that can vanish at truth have a nonzero witness or mutation control | yes | 3.1: factor witnesses with margins computed at import, the $\Delta_A$ mask test, the raw-code reader mutation, the renormalization, complement and fill controls, the per-arm reference |
| cross-module changes satisfy `docs/architecture-invariants.md` | yes | one derivation site for the composite (I1-I4); one gate for a missing treatment; `CapabilityError` for compositions, `DataError` for data defects. Re-read the invariants file after the merge |
| reader-facing behavior, methodology, references and evidence updated | yes | Section 4, docs block |
| every relevant check run locally; CI green | yes | Section 4, checks block |

### 1.4 Comparator parity with `drtmle` 1.1.2

`drtmle` supports both parts of this row: an `NA` treatment (`DeltaA`) and a missing outcome
(`DeltaY`), at any number of levels in `a_0`. Its construction is the composite construction, so
the pairing tests the same estimator, not only a shared limit. `out$tmle` (`R/drtmle.R` lines 861
and 884) is `fluctuateQ1` alone: one logistic fluctuation with covariate $C_a/g_c$. On a binary
outcome that is the same maximum-likelihood fit that the composite TMLE's Newton solve reaches, so
it pairs with the composite TMLE (finding 24).

| `drtmle` feature | X23 parity | note |
| --- | --- | --- |
| `DeltaA` from `is.na(A)` | yes, declared (Q1) | the package asks for the indicator by name, as for `delta=` |
| explicit `DeltaA` with a coded `A` on a `DeltaA = 0` row | yes | the value is ignored; E12 pins it. `drtmle`'s `glm_Qr` branch does not ignore it (the slip) |
| `estimateG` three-factor chain | yes | 2.3 |
| `stratify=TRUE` (one `A` fit per arm) | no | one categorical treatment model on the recorded rows |
| `guard = c("Q","g")`, `"Q"`, `"g"` | yes | |
| `reduction = "univariate"`, `"bivariate"` | yes | |
| `cvFolds > 1` with missing data | no | refused; F21 |
| `tolg` floor on the supplied composite | partly | the package bounds each factor, then tilts within the product floor (Q4) |

---

## 2. Design

### 2.1 Data layer: how a missing treatment is declared and accepted

**Decision Q1: an explicit declaration**, mirroring the outcome rule. `validate.py` line 5 records
why the package does not infer outcome missingness. The same reason applies to the treatment, so
an accidental `NaN` in `A` cannot silently become a MAR analysis. This deviates from the roadmap
words "a missing treatment coded as a missing value". The theorem page and the PR body record the
deviation.

| entry point | new keyword | meaning |
| --- | --- | --- |
| `TMLE.fit` / `DRTMLE.fit` | `treatment_delta: str | None = None` | the 0/1 column that is 1 where the treatment is recorded |
| `CausalData.from_frame` | `treatment_delta=` (column name) | same |
| `CausalData.from_arrays` | `treatment_delta=` (array) | same |
| `cleverly.tmle(Y, A, W, ...)` | `DeltaA=` | same, in `drtmle`'s spelling, beside the existing `Delta=` |
| `PointTreatment` (`src/cleverly/study.py`) | `treatment_missingness: str | None = None` | same, beside the existing `missingness=` |

Rules in `CausalData._build` (all `DataError`):

| condition | outcome |
| --- | --- |
| a missing or non-finite treatment and no `treatment_delta=` | refused with M1 (2.6) |
| `treatment_delta=` malformed | exactly what `check_delta` does for `delta=`, with the role name. No stricter rule for the treatment (finding 9) |
| a missing treatment on a row with $\Delta_A = 1$ | refused: "`{A}` is missing for {k} row(s) flagged as recorded by `{treatment_delta}`" (mirrors `check_outcome`) |
| a coded treatment on a row with $\Delta_A = 0$ | accepted and ignored; stored as `NaN` (as `check_outcome` zeroes an outcome where `Delta = 0`). The data page records this |
| `treatment_kind="continuous"` with `treatment_delta=` | refused: "a missing treatment is supported for an arm-coded treatment only; ..." |
| a level that occurs only on $\Delta_A = 0$ rows | not a level. Levels and the per-arm minimum come from the recorded rows |

Code changes:

| file | change |
| --- | --- |
| `src/cleverly/data/validate.py` `encode_treatment` | keyword `recorded: BoolArray | None = None`. When given, levels, the binary pass-through and `_check_arms` read the recorded rows only, and unrecorded rows get code `NaN`. `None` keeps every caller, including LTMLE (`longitudinal/data.py:1066`), byte-identical |
| `src/cleverly/data/validate.py` | `MISSING_TREATMENT_DECLARATION` beside `MISSING_OUTCOME_DECLARATION` (line 52), used by M1 |
| `src/cleverly/data/validate.py` `arm_indicators` | a `NaN` code gives a `NaN` row, so a design built on an unrecorded row fails loudly in a learner instead of reading as the reference arm |
| `src/cleverly/data/causal_data.py` | fields `treatment_observed: BoolArray | None = None` (None means every row) and `treatment_delta_name: str | None = None`; properties `has_missing_treatment` and `treatment_recorded`. `from_frame` reads the treatment with nulls allowed **only** when `treatment_delta=` is given; `_reject_null_labels` keeps its message otherwise. `subset`, the payload (line 1151) and the repr carry both fields |
| `src/cleverly/data/causal_data.py` `treatment_design` | `treatment_design(missing_as: float | None = None)`. The composite route passes the reference code for **every observed-design prediction** of $\pi_Y$ and $\bar Q$ (finding 8). Counterfactual designs set the arm on every row and are unaffected |
| `src/cleverly/data/causal_data.py` `with_treatment` | unchanged. The placebo refuter permutes within the recorded rows (2.6), so it never passes a `NaN` here. A test pins that (finding 9) |
| `src/cleverly/estimators/tmle.py` `_prepare`, `fit`; `tmle()` | thread `treatment_delta=` / `DeltaA=` |
| `src/cleverly/study.py` | `PointTreatment.treatment_missingness`, passed as `treatment_delta=` at line 472; `_check_prepared` reconciles it |
| `src/cleverly/estimators/serialize.py` | verify the two fields round-trip; add a test |

### 2.2 Routing

One function decides the route. The shared preflight calls it, and the fit stamps it:

```python
MissingDataRoute = Literal["complete", "missing_outcome", "randomized_missing_outcome", "composite"]

def missing_data_route(estimator, data) -> MissingDataRoute: ...
```

The table of 1.2 defines it. `result.extra["missing_data"]` and `ReducedFit` record the route.
Every consumer that used `data.has_missing_outcome` to choose the D&vdL path
(`DRTMLE._fit_reduced` line 1061, `_reduction`'s `missing_refit`, `tmle.py` 4233-4244,
`validation/drtmle.py`) branches on the recorded route instead. A grep test asserts that
`has_missing_outcome` no longer chooses a DR-TMLE construction in `estimators/drtmle.py`.

### 2.3 The composite construction (one derivation site)

New module `src/cleverly/estimators/composite.py`. It holds the only definition of $C_a$ and
$g_{c,a}$. Fit, retarget, truncation curve, refits, validators and post-fit readers call it. No
composite array is stored on the result, so a retarget at new bounds cannot read a stale one.

**I1, the view.** `composite_view(data)` returns `replace(data, treatment=c, observed=r,
treatment_observed=None)`, with $c_i = A_i$ where $\Delta_{A,i}\Delta_{Y,i} = 1$ and `NaN`
elsewhere, and $r = \Delta_A \Delta_Y$. Every indicator downstream is `view.treatment == arm`,
which equals $C_a$ on every row. That is $O'_a$ of the contract. **The view is for targeting,
influence, validation and post-fit readers only.** It never enters `fit_nuisances`, because
`view.has_missing_outcome` is True and its `[A, W]` design holds `NaN` (finding 6). The view
carries a private marker, and `fit_nuisances` raises `ValueError` on it. E21 pins that.

**I2, the mechanism.** `composite_mechanism(data, nuisance, bounds, nuisance_bound)` returns
`Propensity(gc, arms, simplex=False)`, `(n, K)` at every K, with

$$g_{c,a}(W) = \bar\pi_A(W)\cdot \bar g(a \mid \Delta_A = 1, W)\cdot \bar\pi_Y(a, W).$$

Each factor is bounded as the shipped missing-outcome TMLE bounds it today: the treatment factor
by `g_bounds` through `Propensity.bounded`, each observation factor below by `nuisance_bound`. An
absent factor is not multiplied. The multiplication order is the shipped one (treatment factor,
then outcome factor, then $\bar\pi_A$), so that without a missing treatment the product equals
the shipped denominator $g\pi$ bit for bit (E14).

**I3, the observed design.** The outcome regression trains on rows with $\Delta_A\Delta_Y = 1$
only, and $\pi_Y$ trains on rows with $\Delta_A = 1$. Both are predicted at each counterfactual arm
on every row. Their observed-design predictions use `treatment_design(missing_as=reference)`. On
an unrecorded row such a prediction is never read, because every consumer multiplies it by a zero
residual mask. E11 pins that the fill value changes nothing, for both learners.

**I4, the readers** (finding 5). When the recorded route is `"composite"`, every reader of
`result.data.treatment` or `result.data.observed` on a TMLE or DR-TMLE result reads
`composite_view(result.data)` instead. A shared accessor, `targeting_data(result)`, returns the
view or the data by the route. Readers call it, and never `result.data` directly, for these two
arrays. The grep-backed list (re-run after the merge with
`grep -rn "data\.treatment\b\|data\.observed\b" src/cleverly`):

| reader | file and lines (at `6a55f038`) |
| --- | --- |
| `correction_parts` (rebuilt from `result.data`, also on a loaded result) | `inference/influence.py`, the module-level wrapper of `reduced_correction_parts` |
| correction and score checks | `validation/drtmle.py` (lines 708-770 and the complete-data branch) |
| nuisance diagnostics by arm | `validation/nuisance.py:788, 820, 840` |
| assessment readers | `assessment.py:2389, 2412, 2420` |
| positivity report | `sensitivity/positivity.py` (arm masks, ESS, line 840) |
| truncation curve, `retarget` | the `tmle.py` retarget path; the truncation sweep in `sensitivity/` |
| missingness tilt | `sensitivity/missingness.py` |
| refuters | `validation/refute.py` |
| omitted-variable bound, simulated confounding | refused before any read (2.6) |

E19 is the mutation control: a `correction_check` fed the raw codes fails on the
$\Delta_A = 1, \Delta_Y = 0$ rows.

Nuisance fitting (`src/cleverly/estimators/_nuisance.py` `fit_nuisances`, line 1025), on the
original data with masks:

| factor | learner | rows it trains on | design | predicted |
| --- | --- | --- | --- | --- |
| $\pi_A(W) = P(\Delta_A = 1 \mid W)$ | `missingness_learner` (Q3) | all | `W` | all rows, `(n,)` |
| $g(a \mid \Delta_A = 1, W)$ | `treatment_learner`, categorical | $\Delta_A = 1$ (`fit_mask`) | `W` | all rows, `(n, K)`, on the simplex |
| $\pi_Y(a, W) = P(\Delta_Y = 1 \mid A = a, \Delta_A = 1, W)$ | `missingness_learner` | $\Delta_A = 1$ | `[A, W]`, filled (I3) | all rows at each arm, `(n, K)` |
| $\bar Q(a, W)$ | `outcome_learner` | $\Delta_A\Delta_Y = 1$ | `[A, W]`, filled (I3) | all rows at each arm |

`cross_fit_companion` / `cross_fit_predictions` use `fit_mask` (the outcome fit already does,
line 1265). `NuisanceEstimates` gains `treatment_observation: FloatArray | None`. The fitted factors
stay on `result.nuisance`, so the nuisance diagnostics describe models that were fitted.
`screen_treatment=True` screens on the recorded rows (one mask).

Targeting:

- **Composite TMLE** (`TMLE`, and `DRTMLE(guard=())`). The ordinary complete-data mean path on the
  view, with the composite mechanism and `missingness=None`. The clever covariate is
  $C_a / g_{c,a}$. The curve is `counterfactual_means(..., observed=view.observed)`. Weights,
  clusters and strata go through the shipped code unchanged.
- **Composite DR-TMLE** (a non-empty guard). The complete-data Benkeser route (`fit_reduced`,
  `solve_with_reduction`, `reduced_correction_parts`) on the view with the composite mechanism, at
  the requested guard and reduction, pooled. `fit_reduced` masks $Q_r$'s training rows by
  `indicator & observed` (`reduced.py:680`), which is $C_a$ on the view. $g_{r,1}$ regresses $C_a$
  on $\bar Q_a$ over all rows; $g_{r,2}$ regresses $(C_a - g_{c,a})/g_{c,a}$. These are Theorem 1's
  reductions on $O'_a$. `fit_reduced` already threads `data.weights` (`reduced.py:867, 912`).

### 2.4 The two-arm form: one carrier

The complete-data route tilts one margin at K = 2 and takes arm 0 as its complement. On the
composite this is wrong, because $g_{c,0} + g_{c,1} < 1$. **The carrier** (finding 4) is the rule
that `fluctuation/reduced.py` already uses: *a targeted mechanism array is `(n,)` exactly when the
complement form applies, and `(n, K)` otherwise.* The composite always carries `(n, K)` and
`Propensity(..., simplex=False)`. Where a `Propensity` exists, the test is
`complement_form(p) = p.n_arms == 2 and p.simplex`. Where a bare array exists, the test is
`values.ndim == 1`. No site keys on `len(arms) == 2` alone.

| site | today | change |
| --- | --- | --- |
| `targeting.py:1416-1443` `solve_with_reduction` (`response`, `targeted_g`, `inner_g`) | `len(arms) == 2` | `complement_form(nuisance.propensity)`. On the composite, `response` is the view's codes, and the armwise solver forms $C_a$ (`mechanism.py:599`) |
| `targeting.py:1182` `_solve_reduced_mechanism`, `1209` `_reduced_mechanism_score` | `len(arms) == 2` | `propensity.ndim == 1` |
| `targeting.py:2538` `_propensity_from`, `_retargeted_mechanism` | `len(arms) == 2` | `values.ndim == 1` builds the complement; `(n, K)` builds `Propensity(values, arms, simplex=...)` with the flag of the fitted mechanism, passed in |
| `influence.py:1166-1185` `reduced_correction_parts` | `len(reduced.arms) == 2`, then `raw.reshape(-1)` | `raw.ndim == 1` |
| `fluctuation/reduced.py` `reduced_mechanism_covariate`, `_bounded_armwise_propensity` | `values.ndim == 1` | none (already the carrier) |
| `tmle.py:4190-4195` `reported_mechanism` | `len(arms) == 2` returns `nuisance.propensity.arm(arms[1])` | on the composite route, return the composite `(n, K)` at every guard, including `guard=()`, where no tilt ran |
| `sensitivity/positivity.py:840` (`1 - inside.max()`) | the complement assumed; a comment records the exception | restructure: the control denominator is the minimum over columns of the bounded mechanism whenever `simplex=False`; delete the recorded exception (finding 5) |
| `validation/drtmle.py` | arm count | the same two predicates |

Tests: `_propensity_from(values, arms, simplex=False)` round-trips `(n, 2)` at K = 2;
`Propensity.simplex` is False on every composite result; E9 forces the complement on the composite
and fails. No constructor in `src/` passes `simplex=False` today (verified by the reviewer;
`positivity.py:840` records it), so every shipped fit keeps its numbers. F4's
`_missing_outcome_state` passes `simplex=True` for its off-simplex `(n, K)` D&vdL state. That is
harmless at K >= 3, and this PR does not change it (finding 30).

**Bounds (Q4, finding 2).** The composite route tilts and clips $g_{c,a}$ inside
`composite_bounds = (g_lo * nb**k, g_hi)`. `(g_lo, g_hi)` are the resolved `g_bounds`,
`nb = nuisance_bound`, and `k` counts the observation factors present (1 or 2). The floor is the
smallest product of the separately bounded factors, so the initial clip is a no-op. At the defaults
it is $0.01 \cdot 0.01^2 = 10^{-6}$ with both indicators, against $10^{-4}$ on the D&vdL route. The
theorem page and the method-evidence page state this number. *Rejected alternative:* floor the
composite at `g_lo` after the tilt, as `drtmle`'s `tolg` floors the product. It would clip
legitimate products of three probabilities, and it would break E14, because the shipped
missing-outcome TMLE does not floor $g\pi$ at `g_lo`. The positivity report adds the composite row
"P(A = a, Delta_A = 1, Delta = 1 | W)" with its minimum and the share of rows below `g_lo` (the
scale of `drtmle`'s `tolg`). The truncation curve reports which factor each `g_bounds` point moved.

### 2.5 Influence curves and inference status

Per arm $a$, with $g_{c,a}$ the targeted bounded composite:

```text
D*[a]   = C_a / g_c,a · (Y - Qbar*_a) + Qbar*_a(W) - psi_a      (C_a Y read only where C_a = 1)
D_g[a]  = Q_r,a / g_c,a · (C_a - g_c,a)                          (reduced_correction_parts, d_g)
D_Q[a]  = C_a · gr2_a / gr1_a · (Y - Qbar*_a)                    (univariate, d_q)
D_Q[a]  = C_a · (gr1_a - g_c,a) / (g_c,a gr1_a) · (Y - Qbar*_a)  (bivariate, d_q)
D_dr[a] = D*[a] - [D_Q[a] if "Q" in guard] - [D_g[a] if "g" in guard]
```

These are the shipped complete-data formulas (`influence.py:1202-1219`) with $1\{A=a\}$ replaced by
$C_a$ through the view. Weights multiply rowwise as today. Clusters sum the curves by cluster.
Contrasts and ratios come from the shared result algebra.

**Inference status:** `influence_curve` for the composite TMLE and DR-TMLE at every admitted guard
and reduction; `estimated_weight_plugin` with `weights_estimated=True` at a non-empty guard, as
today. If RM36 keys a status or a table entry by band shape, register the composite shapes and
cite this study's `simultaneous_coverage` cells. `tests/unit/test_inference_status_registry.py`
pins the status for each sweep kind.

### 2.6 One gate, and what stays refused

**The gate** (finding 7). One check in the shared preflight, `TMLE._preflight_fit_configuration`,
inherited by `CTMLE` and `DRTMLE`, and reached by `CausalStudy` fits and replay:

```python
if data.has_missing_treatment and missing_data_route(self, data) != "composite":
    raise missing_treatment_refusal(data, composition=..., remedy=...)
```

It runs before any learner, before `_check_shifts` (which would otherwise suggest `shifts=`), and
before the estimand resolution reads the arms. `missing_data_route` returns `"composite"` only for
the admitted compositions of 1.1. The table below supplies named messages. Any composition the
table does not name gets the generic message M0g. So the default is a refusal, not a computation on
`NaN`.

Messages (`CapabilityError`, built by `missing_treatment_refusal` in `estimators/composite.py`):

```text
M0  "{A} is missing on {k} row(s). A missing treatment is supported for arm means and their
     contrasts (ey, ate, rr, or) on in-sample TMLE and DRTMLE fits, through the composite
     indicator Delta_A * Delta * 1{A = a}. {reason} {remedy}"
M0g reason = "This fit is not one of those compositions."
```

| composition | `{reason}` | `{remedy}` |
| --- | --- | --- |
| `att`, `atc`, `ey_obs`, `par`, `paf` | "When the missingness of {A} may depend on {A}, P({A} = a \| W) is not identified; only P({A} = a \| Delta_A = 1, W) is. {target} reads the treatment law of every row." (finding 1) | "Request arm means or contrasts." |
| `incremental=`, `shifts=`, `msm=` | the same first sentence; "{axis} reads P({A} \| W)." | "Fit arm means, or drop the rows with a missing treatment if they are missing completely at random." |
| `interventions=`, `learned_rule=` | "{axis} evaluates a rule at each row's recorded treatment, which an unrecorded row lacks, and no composite contract for a regime is written." | the same |
| `intermediate=` | "A controlled direct effect needs P(Z \| A, W) at each row's recorded treatment, which an unrecorded row lacks." | the same |
| `cross_fit=True` | "The composite construction uses the in-sample (Donsker) theorem. The cross-fitted missing-data variants are open (roadmap F21)." | "Pass cross_fit=False (CrossFitting(enabled=False) on a method)." |
| `randomized=True` or `treatment_probabilities=` | "randomized=True and treatment_probabilities= select the Díaz and van der Laan (2017) construction, which observes the treatment on every row." | "Drop them. The composite construction estimates P(A = a, Delta_A = 1, Delta = 1 \| W) from the data." |
| `CTMLE` | "C-TMLE selects a treatment mechanism by a collaborative criterion, and no collaborative score is derived for the composite indicator (roadmap F5)." | "Fit TMLE or DRTMLE." |
| `evaluation=`, `reduced_crossfit="nested"` (composite DR-TMLE, with or without a missing treatment) | "The nested construction and the evaluation companion carry one fold-free treatment mechanism. The composite has up to three factors, and this PR does not carry them." (finding 15) | "Use the default pooled reductions and no evaluation=." |

`repeats > 1` gets no row: in sample it is a `ValueError` for every estimator (finding 13).
`strata=` at a non-empty guard meets `refuse_stratified_targeting` with its shipped message
(finding 12). The observational-`delta=` composite DR-TMLE without a missing treatment keeps the
shipped DRTMLE estimand rule for ATT and ATC (finding 16).

The shipped D&vdL messages that mention "randomized" stay on the D&vdL route only. The
observational refusal ("supported only for a randomized trial", reworded by X18 to name X23) is
deleted, because that composition now routes to the composite.

**Data-layer message M1** (`DataError`, from `CausalData._build`, for every estimator):

```text
"{A} has {k} missing value(s) but no treatment observation indicator. Declare
 treatment_delta=<column> on fit() or CausalData (treatment_missingness=<column> on
 PointTreatment) to analyze a treatment missing at random. That declaration is supported for
 arm means and contrasts on in-sample TMLE and DRTMLE fits."
```

It is accurate for every estimator: the declaration admits the data, and the gate then refuses by
name. `LTMLE` keeps its container and messages; a test pins that a missing treatment there still
raises `DataError` with "missing or non-finite".

**Non-estimator readers** (finding 7). Run `grep -rn "np.unique\|bincount\|\.treatment\b"` over
`study.py`, `assessment.py`, `validation/nuisance.py`, `sensitivity/positivity.py` and
`datasets/`. Each reader of a declared missing treatment reads the view (I4), counts the recorded
rows only, or is unreachable before the gate. `CausalStudy.identify` reports the composite
construction for an admitted design and the gate's message otherwise; a study-route test pins both.

**Post-fit capabilities** (the sweep, E17, decides; expected rows):

| capability | composite, no missing treatment | with a missing treatment |
| --- | --- | --- |
| E-value, `contrast`, `ratio`, band | available | available |
| truncation curve | available (sweeps `g_bounds`, recomputes I2, reports the moved factor) | available |
| positivity report | available, with the composite row | available, with the $\pi_A$ and composite rows |
| `missingness_tilt` | available, plug-in re-mix of the targeted $\bar Q^*$ (F4's decision) | available if the re-mix formula is unchanged on the view (it reads $\pi_Y(a, W)$ and $\bar Q^*$, both defined there); the page says the tilt "holds the treatment-missingness condition fixed". If the formula needs a change, refuse with that sentence as the reason (finding 18) |
| omitted-variable bound | refused (the shipped DR-TMLE refusal; on the composite TMLE, the reason in the next column) | refused: "the Riesz representer is derived for a recorded treatment" |
| simulated confounding | refused (the shipped missing-outcome rule) | refused, the same rule |
| refute `random_common_cause`, `data_subset` | available (refit through the gate) | available |
| refute `placebo_treatment` | available | available: it permutes the recorded treatments within the recorded rows and never calls `with_treatment` with `NaN` |
| `n_bootstrap` | available | available; a replicate resamples rows with their $\Delta_A$ (E15) |
| `variable_importance` | as today | refused by name ("each exposure's refit reads the treatment law of every row") |

A row that reads available and then raises is a defect to fix in this PR.

---

## 3. Evidence

### 3.1 Exact-law checks, witnesses, mutation controls

**Exact law.** New module `tests/discrete_law_composite.py`. Three `W` levels (a binary `W`
saturates the per-arm outcome tilt; F4 finding 14). Treatment-observation tables
$P(\Delta_A = 1 \mid A = a, W = w)$ that depend on both arguments. Two laws: binary arms (`two`)
and three arms (`three`). Build on F4's `tests/discrete_law_mar_multi.py` tables (quarters and
eighths) and add $\pi_A$ in quarters, so that every `N * P(w, delta_a, a, delta_y, y)` cell is an
integer; assert this at import. The docstring writes the identity
$g_{c,a} = g(a \mid w)\,\pi_A(a, w)\,\pi_Y(a, w)$, so no separate
$P(A = a \mid \Delta_A = 1, W)$ table is needed (finding 25). Expose each law as a
`mar_arm_indexed_laws.Law` with `pi_treatment` (3.4), and reuse its oracle learners. Provide
`functional`, a complex-step `gateaux`, `eif`, `frame()`, and a `W`-dependent fixed weight with its
exact weighted functional. Every factor and composite is at least 1/64, above every bound.

**Witness margins at import** (finding 21). The module computes, as finite sums under each drift,
the limit of every omitted-factor, renormalized and complete-case mutation. It asserts at import
that each limit is at least 0.02 from the truth. A law edit that collapses a witness then fails at
import.

New module `tests/unit/test_composite_missing_data.py`. E1-E4 are parametrized over guard
`{("Q","g"), ("Q",), ("g",), ()}`, reduction `{"univariate", "bivariate"}` (non-empty guards) and
weights `{None, W-dependent}`, at K = 2 and K = 3:

| id | check | kind |
| --- | --- | --- |
| E1 | Oracle factors on the exact frame. Each `ey[a]` equals the truth (the weighted truth with weights) to `1e-12`. Each reported curve equals the law's EIF rowwise (Gateaux). The DR corrections vanish | exact law |
| E2 | **Outcome drift** (`Q -> 1 - Q`, oracle factors). Each `ey[a]` equals the truth to the score tolerance. `max|D_g[a]|` exceeds 0.05 where "g" is guarded. `correction_check` holds and reports one term at a partial guard. Docstring: with $g_c$ correct, the solved equation $P_n[C_a/g_{c,a}(Y - \bar Q^*_a)] = 0$ reduces on the exact frame to $\sum_w P_W(w)(\bar Q_a - \bar Q^*_a)(w) = 0$ | nonzero witness for $D_g$ |
| E3 | **Mechanism drift** (oracle `Q`; wrong $\pi_A$ and wrong $g$). `max|D_Q[a]|` exceeds 0.05 where "Q" is guarded; the estimate equals the truth | nonzero witness for $D_Q$ |
| E4 | **Both wrong.** Precondition: nonzero tilt coefficients (finding 27). At least one `ey[a]` misses the truth by the import-computed margin | control |
| E5 | **$\Delta_A$ witness.** Under E2, omit $\bar\pi_A$ from `composite_mechanism`. The estimate moves to the import-computed limit; the correct fit hits the truth | nonzero witness |
| E6 | **$\Delta_Y$ witness.** The same with $\bar\pi_Y$ omitted | nonzero witness |
| E7 | **Renormalization.** Replace $g_{c,a}$ by $g_{c,a}/\sum_b g_{c,b}$ under E2. The estimate misses the truth, and the `D_g` identity fails | mutation control |
| E8 | **Factor order.** Replace $P(A = a \mid \Delta_A = 1, W)$ by a categorical fit on all rows with unrecorded rows read as the reference arm. The estimate misses the truth | mutation control |
| E9 | **Complement, K = 2.** Force the complement form on the composite. The `D*_g` identity fails and the estimate moves | mutation control (2.4) |
| E10 | **Arm-column roll, K = 3.** Roll the composite columns by one. Fails on at least two arms | mutation control |
| E11 | **Fill invariance (I3).** Refit with `treatment_design(missing_as=)` set to each arm in turn, for $\pi_Y$ and $\bar Q$. Every estimate, curve and score is bit-identical | invariance witness |
| E12 | **The `drtmle` slip regression test.** A frame whose $\Delta_A = 0$ rows keep a coded `A` gives a fit bit-identical to the frame with those values blanked. A spy on `fit_reduced` records $Q_r$'s training rows per arm: they equal $\{C_a = 1\}$, with no $\Delta_A = 0$ row. Second layer: `dataclasses.replace` keeps the codes on $\Delta_A = 0$ rows, and the rows and the fit are unchanged (I1 masks by $\Delta_A$ independently of the `NaN` coding). Mutation: a `composite_view` that masks by $\Delta_Y$ only (the slip) changes the rows and the estimate | regression test |
| E13 | **Reduction at K >= 3.** On a complete K = 3 law, force the composite route. It equals the shipped complete-data K = 3 DR-TMLE bit for bit (both armwise; absent factors are not multiplied) | exact reduction |
| E14 | **Initial covariate.** On an observational `delta=` fit, the composite route's initial $C_a/g_{c,a}$ equals the shipped missing-outcome TMLE's $1\{A=a\}\Delta/(g\pi)$ bit for bit | structural pin |
| E15 | Bootstrap: a replicate carries `treatment_observed`; `subset` keeps $\Delta_A$ aligned | integration |
| E16 | Random-law integration fits (Gaussian `W`, logistic learners), binary and K = 3, plain, weighted and clustered: score checks per arm, a serialization round trip, positivity rows, and a truncation curve that reproduces the fit at the fitted bounds | integration |
| E17 | Capability sweep kinds: `drtmle+composite` (binary, `delta=` only), `missing_treatment` (TMLE, binary), `drtmle+missing_treatment+multi_arm` (K = 3), `tmle+missing_treatment+weights`, `drtmle+missing_treatment+id` (finding 23). Rows as in 2.6. Run under each `Mutation` M0-M10 and fill the membership table in the style of F4-plan 3.1 | capability audit |
| E18 | **Per-arm Theorem 1 reference** (finding 20). A test-local implementation of Benkeser et al.'s steps on $(W, C_a, C_a Y)$ for each arm alone, with the same reduction learners and a tight tolerance. Run under E2's and E3's drifts, never at the oracle, with nonzero treatment and outcome tilts asserted as preconditions. The composite fit agrees with the reference per arm within a tolerance measured in this setting and pinned, with the measured gap in a comment. At K = 2, and repeated at K = 3 | independent oracle |
| E19 | **Reader mutation** (finding 5). Feed `correction_check` and `correction_parts` the raw `data.treatment` and `data.observed`. The identity fails on the $\Delta_A = 1, \Delta_Y = 0$ rows; the I4 accessor passes | mutation control |
| E20 | **Clusters** (finding 11). The composite point estimate is identical with and without `id=`; the SE equals the one built from the cluster sums of the returned curve | witness |
| E21 | **View guard** (finding 6). `fit_nuisances` raises on a composite view | guard |

Data-layer tests (`tests/unit/test_causal_data.py`): every row of the 2.1 table; levels from the
recorded rows; `NaN` rows in `arm_indicators`; numeric, object, pandas nullable and pyarrow boolean
columns; `check_delta` parity; LTMLE unchanged. Refusal rows: every 2.6 composition, and M0g on an
estimator that the table does not name, each with `NeverFit` learners and zero learner calls. The
placebo test pins that `with_treatment` never receives a `NaN`.

All mutations are monkeypatches; no source file is edited. Run the mutation tests one process at a
time.

### 3.2 Routing pins and shipped numbers

Route-stamp tests (finding 22):

- `TMLE` with `delta=`, an observed treatment and no `randomized=` is `"missing_outcome"` and
  bit-identical to the pre-X23 fit (a literal `float.hex` pin, taken on the unmodified tree);
- `DRTMLE(guard=())` with an observational `delta=` is the same;
- `DRTMLE(guard=("Q","g"), randomized=True)` with `delta=` is `"randomized_missing_outcome"` at
  K = 2 and K = 3, and F4's K = 2 literal pin stays green;
- a complete-data `DRTMLE` is `"complete"`.

`tests/unit/test_drtmle_missing.py` and the D&vdL tests pass unedited, except the observational
refusal tests, which become routing tests, and
`test_a_missing_treatment_value_is_refused_before_any_learner`, which now pins M1 (no
declaration) and gains a declared-and-admitted twin.

No shipped study is regenerated. Before the PR, a local replay of two replicates each of
`tmle-mar`, `mar-drtmle`, `drtmle`, `multi-arm-drtmle` and F4's `multi-arm-mar-drtmle` matches the
committed artifacts (`float_precision="round_trip"`). `X23-progress.md` records it. It is not a CI
test.

### 3.3 Comparator pairing with R `drtmle` 1.1.2

New runner `tests/canonical/drtmle_composite/run_study.R`, in the form of
`tests/canonical/drtmle_mar/run_study.R`:

- `A` with `NA` on $\Delta_A = 0$ rows; `DeltaA` at its default `!is.na(A)`. R's three-valued
  logic gives `NA & FALSE = FALSE`, so the covariate is 0 on every unrecorded row (finding 24);
- `Y` keeps the shipped runner's convention: `NA` where $\Delta_Y = 0$, with an explicit
  `DeltaY = Delta`. `fluctuateQ1` scales by `min(Y)` and `max(Y)` over the observed values. On a
  binary outcome both conventions agree, and the README says so (finding 24);
- `a_0` = every arm in code order;
- `Qn` = the oracle $\bar Q(a, W)$ columns; `gn` = the oracle composite columns $g_{c,a}(W)$.
  With `gn` supplied, `estimateG` is skipped (`drtmle.R` line 364). `trimLogit(g, tolg)` never
  binds, because the minimum composite is 0.07;
- `glm_Qr = "gn"`, `glm_gr = "Qn"`, `guard = c("Q","g")`, `reduction = "univariate"`,
  `cvFolds = 1`, `maxIter = 100`, `tolIC = 1e-8`, `tolg = 0.01`, `Qsteps = 2`;
- rows for `out$drtmle` (pairs with the composite DR-TMLE) and `out$tmle` (pairs with the
  composite TMLE);
- multi-arm rows through `tests/canonical/multi_arm_helpers.R` `multi_arm_rows_from_moments`, with
  labels in code order (F4 finding 21).

The image is `cleverly-drtmle-reference:538a3a2`. The runner adds one gated R-runner hash.

**Declared fallback** (settle in the smoke run, before the declaration commit; not expected to be
needed): if `drtmle` errors on an `NA` treatment, pass the coded `A` with an explicit `DeltaA` and
`SL_Qr = "SL.glm"`, whose branch filters on `DeltaA`. Do not use `glm_Qr` then, because of the
slip. If `out$tmle` is absent or errors, drop the TMLE pairing and say so on the page.

### 3.4 Registered study

| field | value |
| --- | --- |
| slug | `composite-missing-drtmle` |
| name | "observational missing-data DR-TMLE with a composite indicator" |
| modules | `tests/studies/canonical_composite_drtmle.py` (record), `tests/studies/composite_drtmle_properties.py`, `tests/studies/mar_arm_indexed_laws.py`, `tests/discrete_law_mar.py`, `tests/discrete_law_multi.py`, `tests/studies/evidence/simultaneous.py` (RM36), and the `tests/studies/evidence/*` modules imported. Run `tests/unit/test_study_provenance.py` after writing the list |
| artifacts | `tests/canonical/drtmle_composite/` (`regenerate.py` with `extra_files=("study_harness.R", "multi_arm_helpers.R")`, `run_study.R`, README, CSVs, manifest) |
| document | `docs/technical-reference/method-evidence/observational-missing-data-dr-tmle.md`; the `method-evidence/index.md` toctree; a `validation-grid.md` row |
| implementation / reference | `cleverly-composite-drtmle` / `drtmle-r-composite` (`descriptions.py`) |
| seed / resampling seed | 20262301 / 20262302 (check with `git grep` that both are unused) |
| policy | `reporting`, declared now (3.5) |
| configuration | `cross_fit=False`, `guard=("Q","g")` (and `guard=()` for the TMLE cells), `reduction="univariate"`, `g_bounds=(0.01, 0.99)`, `nuisance_bound=0.01`, `max_outer=100`, `max_iter=100`, `tol=1e-10`, `random_state=0`, default band (`n_multiplier=1000`, rademacher); oracle primaries; reductions `LinearRegression` and `LogisticRegression(C=1e6)` |

**Laws.** Extend `Law` (`tests/studies/mar_arm_indexed_laws.py:70`) with
`pi_treatment: np.ndarray | None = None`, $P(\Delta_A = 1 \mid A = a, W = w)$ indexed `[w, a]`.
`None` keeps every existing law byte-identical. Extend `sample` and `arm_covariance` (denominator
$g\pi\pi_A$). Add the oracle learners `LawTreatmentObservation`
($P(\Delta_A = 1 \mid W) = \sum_a g\,\pi_A$) and a conditional `LawTreatment` table
$g\pi_A / \sum_b g\pi_A$. The docstring writes the composite identity of finding 25.

| scenario | base | `pi_treatment` | min $g_c$ | truths (planning) |
| --- | --- | --- | ---: | --- |
| `binary_observational_mar` | `LAWS["l1"]` | none | 0.12 | `ey0` 0.38, `ey1` 0.59 |
| `binary_mar_outcome_and_treatment` | `LAWS["l1"]` | `[[0.55, 0.70], [0.85, 0.90], [0.95, 0.90]]` | 0.0825 | the same; complete-case bias of `ate` -0.043 |
| `three_arm_mar_outcome_and_treatment` | `LAWS["l3"]` | `[[0.55, 0.60, 0.50], [0.80, 0.75, 0.85], [0.95, 0.90, 0.95]]` (columns in `THREE_ARM_LABELS` order) | 0.07 | `ey` in code order: high 0.685, low 0.38, mid 0.54 |

The planning numbers were computed in the worktree venv from the law tables. EIF SDs of the arm
means: 1.35 and 1.19 (binary with a missing treatment); 1.49, 1.30 and 1.54 (three arms). The design
test recomputes every number, including the complete-case biases and `pointwise_joint_coverage`.

Null law for size: `binary_mar_outcome_and_treatment` with `mu[:, 1] := mu[:, 0]` (a sharp null
for `ate`).

**Cells.** n = 2,000 unless stated.

| family / cell | scenario | nuisances | target | R | pass rule |
| --- | --- | --- | --- | ---: | --- |
| primary (pointwise truth gates; paired equivalence with `out$drtmle`) | all three | both correct | every reported name | 800 each | shared |
| `ordinary_targeting/{binary, three_arm}` (composite TMLE; paired with `out$tmle`) | the missing-treatment scenarios | both correct | `ate` / `ate[mid vs high]` | 800 | bias; 99% coverage lower bound >= 0.90; `se_ratio` in (0.80, 1.20) |
| `corrected_mar_inference/{both_correct, outcome_drift, mechanism_drift}` | all three (`__ate`, or `__ate_low`, `__ate_mid` at K = 3) | drift: `mu -> 1 - mu`; or wrong $g$ and wrong $\pi_A$ (`WRONG_G_*`, a declared wrong $\pi_A$) | contrasts | 800 | positive: `robustness_verdicts`; coverage >= 0.90; `se_ratio` in (0.80, 1.20) |
| `corrected_mar_inference/both_wrong` | all three | both drifts | contrasts | 800 | control: bias resolved away from zero and above a declared floor (half the smoke-run bias) |
| `root_n_and_efficiency/n_500, n_2000, n_8000` and `root_n_rate/*` | binary with a missing treatment | both correct | `ate` | 1,200 | the shared ladder; efficiency band (0.90, 1.10) of the exact EIF SD |
| `interval_calibration/ate__*` (correct, shrunken 0.70, noise) | binary with a missing treatment | both correct | `ate` | 2,400 | `calibration_verdicts`, `calibration_controls` |
| `simultaneous_coverage/arms__simultaneous_band` and `__pointwise_joint_control` | all three scenarios: observational `delta=` only (5 names), binary with a missing treatment (5 names), three arms (9 names) | both correct | all names | 2,400 each | RM36 rule: the 99% joint-coverage interval inside [0.92, 0.98]; the control upper endpoint below 0.95 (finding 26) |
| `type_i_error/sharp_null` | null law | both correct | `ate` | 1,200 | shared: rejection upper bound <= 0.10; coverage >= 0.90 |
| `power/ate` | binary with a missing treatment, n = 500 | both correct | `ate` | 1,200 | shared: rejection lower bound >= 0.80. The design test checks a planned power >= 0.95; else declare n before the run |
| `correction_necessity/composite_cycle__closed_score`, `__initial_score_control` | binary with a missing treatment, outcome drift | | the maximum over arms of the extra scores | 1,200 | as in `mar_drtmle_properties.py` |
| `treatment_complete_case/drop_unrecorded__control` | binary with a missing treatment | both correct, fit on $\Delta_A = 1$ rows only | `ate` | 800 | control: bias resolved away from zero; the exact complete-case bias (-0.043) is the declared expectation |

The band and calibration cells of one scenario share fits. Partial guards, the bivariate reduction,
weights and clusters have no registered cell. The method-evidence page names the instrument for
each. E1-E4 and E18 (exact law and reference) cover guards and reductions. The parent studies
`weighted-point-treatment-tmle` and `clustered-point-treatment-cv-tmle` cover the weight and
cluster algebra, which the composite does not change (finding 26). The page says these
compositions have no coverage study of their own.

**Monte Carlo error.** As F4 3.4: R = 800 gives a 99% half-width of 0.020 at 0.95 coverage;
R = 1,200 gives 0.016; R = 2,400 gives 0.011.

**Budget (declare before the run).** Planning estimate from F4's measurement (binary MAR DR-TMLE
2.3 s per fit at n = 2,000; K = 3 about 3.5 s; composite TMLE about 0.3 s):

| block | fits | CPU-h |
| --- | ---: | ---: |
| primaries | 2,400 | 1.8 |
| corrected inference (3 scenarios x 4 cells) | 9,600 | 7.2 |
| rate ladder | 3,600 | 4.0 |
| calibration and bands (three scenarios) | 7,200 | 5.4 |
| size and power | 2,400 | 1.2 |
| correction necessity, complete case, TMLE cells | 3,600 | 1.4 |
| R `drtmle` | 2,400 | 0.5 |
| **total** | | **about 21.5 CPU-h; about 1.6 h wall on 16 cores** |

Re-measure in the smoke run (`--replicates 8 --n 2000`). Fix R in the declaration commit; accept up
to about 2x. Do not change R, n, margins, laws or learners after a verdict is seen.

### 3.5 Pre-declared red-cell policy

`publication_policy="reporting"`, declared in the record and on the page before the run.

- A red verdict stays red at its registered budget and margin. Raising R, moving a margin, and
  re-declaring a law, learner or n after a verdict are refused.
- A red **positive** cell is first a possible defect. Diagnose it with E1-E21. A defect is fixed in
  this PR, and this study is regenerated once, last.
- With no defect found, add a red-cells ledger row and an owner row `X23-<cell>` in "Red-cell
  owners", with an acceptance sentence, and report it to the orchestrator before the merge. If an
  interval then needs a plug-in status, the orchestrator decides.
- A red **control** cell means that the instrument cannot discriminate. Report it; do not
  re-declare.

---

## 4. Ordered checklist

Setup
- [ ] Wait for RM36, X20, X18 and F4 to merge. `git fetch && git merge origin/main`. Assert that
      `cleverly.__file__` is under the worktree.
- [ ] Re-read the merged X23 roadmap section and reconcile; record differences in
      `X23-progress.md`, including the Q1 deviation.
- [ ] Re-read `_check_drtmle`, F4's K-arm D&vdL code, RM36's `simultaneous.py` and status table,
      X20's `delta.py`, the X18 verdict page, and every line cited in 2.1-2.6.
- [ ] Re-run the I4 grep and the non-estimator reader grep; update the tables in 2.3 and 2.6.
- [ ] Re-run `_x23_probe.py` on the merged tree; confirm that the parents still accept the
      compositions that 1.1 lifts.
- [ ] Baseline on the unmodified merged tree: run `test_drtmle_missing.py`,
      `test_drtmle_missing_multi_arm.py` and the DR-TMLE fast tests; take the `float.hex` literals
      for the 3.2 route pins; run the local replay of 3.2 and record it.

Code
- [ ] Data layer (2.1): `encode_treatment(recorded=)`, `arm_indicators` `NaN` rows, the
      `CausalData` fields and properties, `treatment_design(missing_as=)`, `from_frame`/
      `from_arrays`/`_build`, M1, `subset`/payload/serialization, `fit`/`tmle()`/`PointTreatment`.
- [ ] `missing_data_route` and its stamp (2.2); replace the `has_missing_outcome` construction
      branches.
- [ ] `estimators/composite.py`: `composite_view` (with the view marker), `composite_mechanism`,
      `composite_bounds`, `targeting_data`, `missing_treatment_refusal` (I1-I4).
- [ ] The shared gate in `TMLE._preflight_fit_configuration` (2.6).
- [ ] `fit_nuisances`: the $\pi_A$ factor, the masked treatment and response fits, the filled
      observed designs, the view guard.
- [ ] The carrier rule at every 2.4 site; `reported_mechanism`; restructure `positivity.py:840`.
- [ ] Composite TMLE and DR-TMLE wiring at every admitted guard, reduction, weight and cluster;
      the positivity composite row; the truncation-curve factor report.
- [ ] I4: route every listed reader through `targeting_data`.
- [ ] The 2.6 refusal messages; delete the observational `delta=` refusal; the post-fit rows
      (placebo within recorded rows, the screening mask, the tilt decision).
- [ ] Docstrings in numpydoc `name : type` form: `DRTMLE` (module docstring lines 120-126, class
      Notes 413-415, `randomized`), `TMLE.fit` (`treatment_delta`), `CausalData`, `tmle()`
      (`DeltaA`), `PointTreatment`. An `Examples` section only where `EXAMPLE_TARGETS` requires it.

Tests
- [ ] `tests/discrete_law_composite.py` with the import-time witness margins; `Law.pi_treatment`
      and the oracle learners.
- [ ] `tests/unit/test_composite_missing_data.py` E1-E21 (mutations serially).
- [ ] Data-layer tests; the 3.2 routing pins; refusal rows for every 2.6 composition and M0g;
      the LTMLE pin; the placebo pin.
- [ ] E17 sweep kinds and membership; the inference-status registry; a `CausalStudy` route test
      with `PointTreatment(treatment_missingness=...)` and `DRTMLEMethod`, admitted and refused.
- [ ] Fast suite green before the study work.

Study
- [ ] Record, properties module, R runner, `regenerate.py`, README, `registry.py` and
      `descriptions.py` entries, the provenance list, RM36 design-test numbers.
- [ ] Smoke run (`--replicates 8 --n 2000 --skip-properties --allow-failures`), then a property
      smoke. Measure the cost, the both-wrong biases and the power at n = 500; settle the 3.3
      fallback.
- [ ] **Declaration commit**: R, n, seeds, policy, budget, floors; no verdict seen.
- [ ] After every code and test edit settles, one declared full run (`--jobs 16`, thread
      variables = 1, a clean tree, nothing else running). Copy the artifacts in, written as LF.

Docs (STE; tables for parallel content)
- [ ] `docs/technical-reference/dr-tmle/theorem.md`: rewrite lines 140-149 (finding 28) into a
      section "Observational missing data: the composite indicator": the five-part contract, the
      routing table, the conditions, the identification gap of $P(A \mid W)$, the page-25 note,
      the carrier rule, and the $10^{-6}$ effective floor with the rejected alternative.
- [ ] `dr-tmle/supported-estimands.md`: the `delta=` rows (observational now supported), the
      missing-treatment row (line 143), the guards, reductions, weights and clusters on the
      composite, and the 2.6 refusals.
- [ ] `dr-tmle/index.md`, `dr-tmle/targeting.md` where they say "randomized only".
- [ ] `point-treatment-tmle.md`: line 226, the missing-outcome section (the declaration, the
      composite TMLE, the conditions), and "Weights, strata, and clusters" (line 386).
- [ ] `inference.md#clusters`, and the status table if it lists DR-TMLE shapes.
- [ ] `scope-and-refusals.md`: line 49 and the X23 rows that X18 adds; the 2.6 refusals with their
      pinning tests.
- [ ] Positivity documentation: the composite row and its two numbers.
- [ ] `evidence.md`: the composite entry (instruments; what none can see).
- [ ] The new method-evidence page (the floor; the coverage boundary of guards, reductions,
      weights and clusters), the index toctree and the `validation-grid.md` row.
- [ ] `docs/references.md`: Benkeser et al. (2017) Section 3.2 and Theorem 1; the `drtmle` entry
      with `R/drtmle.R` 207-209, 364, 861 and 884, `R/fluctuate.R` 28, 98 and 169-172, and
      `R/estimate.R` 116-200, 1109-1110, 1117-1150 and 1176-1178 (the slip).
- [ ] `natural-extension-verdicts.md` (X18): set the owning-row column of parts (a) and (b) to
      shipped, in X18's convention.
- [ ] User guide: the missing-data page gains the declaration and one working example with
      explicit learners (fast tier, no `doctest.SKIP`).
- [ ] Grep, including `tests/` (finding 28):
      `grep -rn "X23\|#x23-\|written yet; docs/roadmap.md X23\|randomized trial\. Pass\|no keyword declares a missing treatment" docs src tests README.md`.
      X18's `_x18_dependent_apply.py` (line 134) writes the source and test string "written yet;
      docs/roadmap.md X23 tracks this work."; remove it with the refusal it belongs to.
- [ ] `python -m tests.prose`, review each finding, `python -m tests.prose --update`, and judge
      each retained finding in `tests/prose-report.md`.

Roadmap (last, on the merged file)
- [ ] Delete the X23 row of the main grid and the `### X23` section.
- [ ] F5 (finding 29): drop X18's X23 pointer. Keep "missing treatment" for C-TMLE. The DR-TMLE
      compositions that stay refused with a missing treatment or on the composite shrink to
      `evaluation=` and nested reductions; strata at a non-empty guard stays with X8.
- [ ] F21: add that a cross-fitted fit with a missing treatment, or a cross-fitted composite fit,
      stays refused at every target (Q7).
- [ ] Fix every link to `#x23-` (supported-estimands, scope-and-refusals, the verdict page, and
      F4's former cross-reference "X23's dependency").

Checks
- [ ] `ruff format .` and `ruff check .`; mypy as configured.
- [ ] `pytest -q -n auto --dist loadgroup`.
- [ ] `nox -s docs`.
- [ ] The local replay of 3.2.
- [ ] PR per `docs/development/pull-requests.md`; CI green.

---

## 5. Risks and decisions

| id | question | decision |
| --- | --- | --- |
| Q1 | Derive $\Delta_A$ from a `NaN`, or require a declaration? | **Require `treatment_delta=`** (reviewer accepts). Accept and ignore a coded value on a $\Delta_A = 0$ row, as `check_outcome` does. Record the deviation from the roadmap words |
| Q2 | One binary regression per arm, or the `drtmle` chain? | **The chain**: it equals `estimateG`, reduces to the shipped $g\pi$ (E14), and shows each factor |
| Q3 | Learner for $\pi_A$ | `missingness_learner`, documented beside `drtmle`'s single `SL_g` |
| Q4 | Composite bounds | the product floor; state $10^{-6}$; a positivity row with the minimum and the share below `g_lo`; the post-tilt `g_lo` floor named and rejected (2.4) |
| Q5 | Partial guards | **lift** (finding 14) |
| Q6 | Weights, clusters, strata, repeats, bivariate | **lift** `weights=` and `id=` on both composite routes and `strata=` on the composite TMLE; **delete** the `repeats` row; **lift** bivariate; keep `evaluation=` and nested refused with the honest message |
| Q7 | Cross-fitted composite | refused; F21 names it |
| Q8 | `missingness_tilt` with a missing treatment | lift if the re-mix is unchanged on the view, with the "held fixed" sentence; else refuse with it |
| Q9 | Comparator for the composite TMLE | `out$tmle` (the same maximum-likelihood fit on a binary outcome) |
| Q10 | `drtmle` and an `NA` treatment | the fallback is declared and not expected to be needed |
| Q11 | X18 and F4 rewrite the same refusal block and docs rows | start after F4 merges; take their texts; delete what points at X23 |
| Q12 | `arm_indicators` `NaN` rows and other readers | the shared gate, I4 and the non-estimator grep (finding 7) |
| Q13 | No bit pin for the K = 2 composite | **add** E18, the per-arm Theorem 1 reference under live drift |
| Q14 | Fits that run to the 100-round cap | measure in the smoke run; report the `exit_reason` shares; do not raise `max_outer` after results |
| R1 | A lifted composition (partial guard, bivariate, weights, clusters) misbehaves on the view in a way the parent route does not | E1-E4 are parametrized over each; E16 covers weights and clusters on a random law. A failure is a defect to fix here; do not restore the refusal without the orchestrator's decision |
| R2 | The I4 grep misses a reader | E19 is the control for the correction readers; the capability sweep calls each post-fit row; re-run the grep after the merge |

---

## 6. Overlaps with in-flight branches

| branch | overlap | handling |
| --- | --- | --- |
| RM36 | `tests/studies/evidence/simultaneous.py`, band cells, the design test, possibly a status keyed by band shape | reuse; put this study's design numbers in RM36's design test; register the composite band shapes |
| X20 | `inference/results.py`, `delta.py` (ratios, transforms) | the composite results inherit them; check that the band reads the log-scale `rr` and `or` curves |
| X18 | rewrites the observational refusal text to point at X23 (`_x18_dependent_apply.py`); adds the verdict page; adds X23, narrows F5, and edits rows of `scope-and-refusals.md` and `supported-estimands.md` | take its wording, then delete each X23 pointer and the pinned test string |
| F4 | deletes the `n_arms != 2` refusal in `_check_drtmle`; K-arm D&vdL targeting, influence and `_known_treatment_probabilities`; parametrizes the `test_drtmle_missing.py` refusals over K; adds `drtmle+missing` sweep kinds; `tests/discrete_law_mar_multi.py`; the `multi-arm-mar-drtmle` study | build the routing on F4's `_check_drtmle`; reuse its exact-law tables and sweep conventions. The carrier rule leaves F4's K = 2 complement and K >= 3 armwise D&vdL routes unchanged (finding 30); F4's K = 2 literal pin must stay green. Do not "fix" F4's `simplex=True` off-simplex state |

---

## 7. Review disposition

All 30 findings of `X23-plan-review.md` are adopted. None is rejected.

| # | severity | disposition | where |
| --- | --- | --- | --- |
| 1 | info | adopted: the identification gap of $P(A \mid W)$ on the theorem page and in the messages | 1.2 step 2, 2.6, docs |
| 2 | minor | adopted: the $10^{-6}$ floor stated; a positivity row with the minimum and the share below `g_lo`; the truncation curve reports the moved factor; the post-tilt `g_lo` floor named and rejected | 1.2 step 4, 2.4, Q4 |
| 3 | info | verified; no change | 1.2 step 3 |
| 4 | major | adopted: one carrier (`(n,)` exactly for the complement form); the site table rewritten; `reported_mechanism` at `guard=()` | 2.4 |
| 5 | major | adopted: the I4 accessor and reader list; E19 mutation; `positivity.py:840` restructured | 2.3, 2.4, 3.1 |
| 6 | minor | adopted: the view never enters `fit_nuisances`; E21 | 2.3, 3.1 |
| 7 | major | adopted: one gate in the shared preflight, M0g for unnamed compositions; the non-estimator reader grep | 2.6 |
| 8 | minor | adopted: filled observed designs for $\pi_Y$ and $\bar Q$; E11 covers both | 2.1, 2.3 |
| 9 | minor | adopted: `check_delta` parity; a coded value on a $\Delta_A = 0$ row recorded; the placebo never passes `NaN` to `with_treatment`; the LTMLE pin kept | 2.1, 2.6 |
| 10 | major | adopted: `weights=` on both composite routes; weighted E1 and E16 | 1.1, 3.1 |
| 11 | major | adopted: `id=` on both composite routes; E20 | 1.1, 3.1 |
| 12 | minor | adopted: `strata=` on the composite TMLE; the DR-TMLE meets the shipped X8 refusal | 1.1, 2.6 |
| 13 | minor | adopted: the `repeats` row deleted | 2.6 |
| 14 | major | adopted: partial guards lifted; E1-E4 parametrized; a one-term `correction_check` | 1.1, 3.1 |
| 15 | major | adopted: bivariate lifted; `evaluation=` and nested keep an honest message | 1.1, 2.6 |
| 16 | minor | adopted: the refusals apply only with a missing treatment; `att` stays on the shipped `delta=`-only unguarded fit | 1.1, 2.6 |
| 17 | info | kept | 1.2 routing |
| 18 | minor | adopted: the tilt lifted if the re-mix is unchanged; the placebo within recorded rows; the screening mask | 2.3, 2.6 |
| 19 | info | kept; F21 | 2.6, roadmap |
| 20 | major | adopted: E18, the per-arm reference under drift at K = 2 and K = 3 | 3.1, Q13 |
| 21 | minor | adopted: witness margins computed and asserted at import | 3.1 |
| 22 | minor | adopted: route-stamp pins | 3.2 |
| 23 | info | adopted: weight and cluster sweep kinds | 3.1 E17 |
| 24 | info | adopted: the `Y` convention stated; the `out$tmle` pairing; the fallback kept | 1.4, 3.3 |
| 25 | info | adopted: the composite identity in the law docstrings | 3.1, 3.4 |
| 26 | info | adopted: the page names the instrument for weights, clusters, guards and reductions; a band cell added for the `delta=`-only scenario | 3.4 |
| 27 | info | kept: the E4 precondition | 3.1 |
| 28 | minor | adopted: docs rows added; the `tests/` grep with the X18 test string; `theorem.md` 140-149 | Section 4 docs |
| 29 | info | adopted: F5 shrinks to `evaluation=` and nested on the composite | Section 4 roadmap |
| 30 | info | adopted: F4's routes and pins unchanged; its `simplex=True` state left as is | 2.4, Section 6 |
