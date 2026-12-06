# X131 plan, Part B: local calibration test of the continuous-time survival and censoring curves

Rev 1, 2026-12-06

Code anchors are at cleverly-tmle main `7fec4e78`. Scope: `rows/X131/scope.md`, Part B. Part A
(the global censored PIT, merged in #991, #1000) is `rows/X131/plan.md`; this part reuses its
interval form (Part A plan, section 2.1) unchanged and does not restate it. Pilot script and
results: `rows/X131/pilot-b/` (section 5).

## 0. Sources read

| source | locator | what it gives this part |
| --- | --- | --- |
| Zhao, Dalmasso, Izbicki and Lee, "Diagnostics for conditional density models and Bayesian inference algorithms", UAI 2021 (PMLR 161), read as arXiv 2102.10473v6 | Thm. 1 and its proof (Supp. A); Thm. 2, Cor. 1 (Section 3); Algorithm 1 (Section 3.1); Algorithm 3 and the statistic `S` (Supp. B) | a global PIT test passes any `f̂(y \| x) = f(y \| g(x))` at every `n` (Thm. 1); local consistency at `x` holds iff `r_α(x) = P(PIT < α \| x) = α` for all `α` (Cor. 1); the regression form: regress `W_α = 1(PIT < α)` on `X` and compare `r̂_α` with `α` (statistic `T(x) = \|G\|^{-1} Σ_α (r̂_α(x) − α)^2`, global `S = n^{-1} Σ_i T(X_i)`); its null is Monte Carlo, redrawing `U ~ U(0,1)` independent of `X` (Alg. 1 lines 9-16, Alg. 3 lines 10-18). The paper notes that power follows the regression's MSE (Section 3.1). No censoring |
| Kim and Ramdas, "Dimension-agnostic inference using cross U-statistics", Bernoulli 30(1), 2024, read as arXiv 2011.05068v7 (the published page numbers were not checked) | Section 2.1-2.2: the split statistic `T†_mean`, Lemma 2.1 (conditional Berry-Esseen bound for the studentized split mean, from Bentkus and Götze's Theorem 1.1), Theorem 2.3, Remark 2.4 ("Effect of studentization", "p-value"); Section 4, eq. (31) and the choice `m = ⌊n/2⌋` | a statistic that is a mean over one half of terms built from a function learned on the other half is, after studentizing over the first half, N(0, 1) under the null as the first half grows, whatever the second half's size and even when the learned function shrinks to zero (the degenerate case); without studentization the limit is a product of normals. The balanced split maximizes power in their power expressions |
| Part A plan, section 2.1 (this row's own derivation, reviewed four times) | `rows/X131/plan.md` | each row's interval contribution `c_i ∈ [0, 1]^B` satisfies `E[c_{ik} \| x] = 1/B` for every `k` and every `x`, given `C ⊥ T \| x`, for any survival law (steps, ties, the administrative cut). Pointwise in `x`: this is what makes a local test possible without a censoring model |

Not used: Lundborg, Kim, Shah and Samworth (2022, arXiv 2211.02039), a split-sample test of a
conditional covariance; it was opened to check the construction is standard and is not cited.

## 1. Scope

**Ships** (one cleverly-tmle PR):

1. A public function `cleverly.survival.diagnostics.local_calibration(result, *, regressor=None,
   seed=None)`
   returning `tuple[LocalCalibration, LocalCalibration]`, one reading for the all-cause survival
   curve and one for the censoring curve. It reads the record's arrays that Part A stores
   (`survival_before_time`, `survival_through_time`, `retention_at_time`,
   `retention_through_time`, `grid_end`) and the result's data (`time`, `event`, `treatment`,
   `baseline`). No estimator is refitted.
2. `LocalCalibration` (frozen dataclass, `survival/diagnostics.py`): `curve`, `n_train`, `n_test`,
   `statistic` (the studentized `t`), `p_value` (one-sided), `passed` (tri-state, Part A's rule),
   `in_sample`, `reason`, `scope_sentence`, `regressor` (a short description), `default_regressor`
   (bool), `where` (the deviation table of item 4), `caveats` (section 2.6), `to_frame()`,
   `plot()`. Exported from `cleverly.survival`.
3. The test of section 2.3: a seeded split of the rows into a training half and a test half; per
   bin `k = 1..10`, a regression of `c_{ik}` on `X_i = (A_i, L_i)` fitted on the training half; on
   the test half the mean of `f_i = Σ_k (c_{ik} − 1/B)(r̂_k(X_i) − 1/B)`, studentized; `p = 1 −
   Φ(t)`. `B = 10` is fixed (Part A's default; no `bins` argument).
4. The "where" table, descriptive: the test half's rows in deciles of the predicted deviation
   `D(x) = Σ_k (r̂_k(x) − 1/B)^2`; per decile the rows, the mean `D`, the mean predicted bin masses
   `r̂(x)`, the mean observed contributions `c`, and the mean of each column of `X`. It shows where
   in the covariate space the fitted curve misses and in which direction (mass piling in high bins
   means the curve predicts too early events there). No interval: section 2.5 says why.
5. The default regressor: `HistGradientBoostingRegressor(max_iter=100, learning_rate=0.05,
   max_leaf_nodes=15, min_samples_leaf=40, random_state=<derived>)`, cloned per bin. A user may
   pass any scikit-learn regressor (`regressor=`); it is cloned per bin and seeded through the
   library's `seed_unset` (`survival/engine.py:461` uses it). The verdict is licensed for the
   default only; another regressor prints its p-value with `passed=None` and the reason "the verdict
   is calibrated with the default regressor". Its size claim still holds from theory on true
   curves (section 2.3); the fitted-curve effect (section 2.4) is measured for the default only.
6. The seed: the split and the regressor's seed derive from the fit's `random_state` through a
   fixed `numpy.random.SeedSequence` spawn key, so a reading is reproducible from the result alone.
   A fit with `random_state=None` draws a fresh seed and the reading records `seeded=False`. An
   explicit `seed=` argument (an integer) overrides both.
7. The verdict, as Part A: `passed=None` with the numbers until the registered study licenses rules
   `"survival"` and `"censoring"` of a new instrument `"censored_pit_local"` through
   `VERDICT_EVIDENCE`. The configuration is Part A's `censored_pit_configuration` with
   `estimand_kind="continuous:censored_pit_local"` and `inference="censored_pit_local"` (a new
   `_plain_inference` phrase, "a local censored PIT reading"); the scope axes are Part A's
   (`n`, `covariates_per_row`, `observed_share_range`, ten-fold cross-fitting, causes). A licensed
   reading passes when `p ≥ 0.05`.
8. The picture: `cleverly.plotting.calibration(reading)` on a `LocalCalibration` draws one panel
   per curve: the mean predicted bin masses of the top and bottom deciles of `D` against the uniform
   line, with the `t` and p-value (or the withheld reason) in the subtitle. Descriptive.
9. The roadmap's X131 section marks Part B shipped; the technical reference gains a subsection.

**Withheld, with text.**

- *In-sample fits*: the test and the table are withheld (`p_value=None`, `where=None`) with Part A's
  in-sample text (`diagnostics.py`, `IN_SAMPLE_TEXT`): an in-sample curve was fitted on the rows the
  regression reads, so `E[c | X] = 1/B` fails by construction.
- *No data* (`result.data is None`): Part A's `NO_DATA_TEXT`.
- *A degenerate direction*: when the test half's `f_i` have zero sample variance (the regressor
  predicted `1/B` everywhere, or fewer than two test rows), `p_value=None` with "the regression
  found no direction to test".
- *Fewer than 200 rows*: `p_value=None` with "too few rows to split" (each half needs 100 rows
  for the conditional normal limit of section 2.3; the study reads n = 2000).

**Refused** (same texts and codes as Part A's `censored_pit`, `diagnostics.py:841-847`):
`longitudinal` and `continuous_longitudinal` fits with `IMPLEMENTATION_GAP` naming X131 (Part C);
any other result with `INVALID_DECLARATION`; a `regressor` that is not a scikit-learn regressor
(no `fit`/`predict`) with `INVALID_DECLARATION`.

**Not offered.**
- *A local p-value at a chosen `x`* (Zhao's LCT, Alg. 1). Its Monte Carlo null redraws
  `U ⊥ X`; under censoring whether a row's PIT is observed depends on the censoring law, which is
  the other model under test, so that null needs a censoring model (scope.md, split review m4). The
  split test of section 2.3 needs none, but it is a global test of local calibration; a pointwise
  p-value would need inference on a nonparametric regression at a point, which no source here gives.
  The "where" table is the descriptive substitute. No parameter requests a local p-value, so no
  refusal code is added; the docs say why.
- *A cause-specific local test*: as Part A (no source defines a cause-specific censored PIT).
- *`nuisance_models()` and `assess()`*: unchanged; see Q1.

**Out of scope.** Part C (the `longitudinal` and `continuous_longitudinal` forms). Non-TMLE
estimators are not reached by this family.

## 2. Theory

A test, not an estimator: no estimand, influence curve or remainder, and the linear-remainder check
does not apply. What needs theory is the null and the statistic's null law.

### 2.1 The local null without a censoring model

Write `c(O; S) ∈ [0, 1]^B` for a row's interval contribution under a curve `S` (Part A, 2.1), and
`w = (1/B, …, 1/B)`. Part A proved, conditionally on `x` and on `C = c` and then integrating over
`C | x`, that `E[c(O; S) | X = x] = w` for the true curve `S(· | x)` and any censoring law with
`C ⊥ T | x` (the cut at `u_M` included). That argument never integrates over `x`, so it is a
pointwise statement.

Conversely, define the local calibration function of a fixed curve `Ŝ`:
`r(x; Ŝ) = E[c(O; Ŝ) | X = x]`. If `Ŝ(· | x) ≠ S(· | x)` on `[0, last]` at a set of `x` of positive
probability, is `r(x; Ŝ) ≠ w` there? Without censoring (`C = ∞` before the cut) `c` is the
interval form of the PIT of `T` under `Ŝ(·|x)`, and its bin probabilities are all `1/B` for every
`B`-partition only if the PIT is uniform, which by Zhao's Thm. 2 is `Ŝ = S` at `x`; with a fixed
`B = 10` the test sees the curve through ten bin probabilities, so a miss that leaves every bin's
mass at `1/B` is invisible (this is the global test's limitation too, Part A 2.5). With censoring,
a censored row spreads its mass by `Ŝ` itself, so a miss confined to times after most rows are
censored is attenuated: this is Part A's heavy-censoring caveat, now pointwise. The null tested is
therefore `H0: r(x; Ŝ) = w` for almost every `x`, which holds for the true curve under the family's
coarsening-at-random assumption, needs no model of the other curve, and fails for a curve whose
local PIT is non-uniform at the ten bins before censoring hides it.

This is what Zhao's Thm. 1 shows a global test cannot see. Without censoring, a curve
`Ŝ(·|x) = S(·|g(x))` for a reduction `g` has `E[c | g(X)] = w`, so its global bin means are `w`
while `r(x; Ŝ) ≠ w` wherever `S(·|x) ≠ S(·|g(x))`. Under censoring the global means of such a
curve are only close to `w` (the spreading reads `Ŝ`, not the law given `g(x)`), which is why
Part A's omitted-interaction cells read a low but nonzero rejection rate (Part A plan, D2 and D5).
The regression of `c` on the full `X` separates the two in either case. Section 4 item 1 makes the
uncensored case exact.

The censoring run is the same with roles swapped (Part A 2.1): its null needs `C ⊥ T | x` and
nothing about the survival model.

### 2.2 Which covariates

`X = (A, L)`: the received treatment and the baseline covariates the fit received, which is what
the curves condition on (`engine.py`, the received-arm reads of Part A's arrays). A covariate the
fit never received is outside the test: a curve that ignores an unrecorded confounder of censoring
is not detectable from these data (that is the CAR assumption itself). The docs say so.

### 2.3 The statistic and its null law

Split the rows at random into a training half `D_2` (`⌈n/2⌉` rows) and a test half `D_1`
(`m_1 = ⌊n/2⌋` rows). On `D_2`, fit `r̂_k(x)` by regressing `c_{ik}` on `X_i`, `k = 1..B`. On
`D_1`, let `h(x) = r̂(x) − w`, `f_i = (c_i − w)ᵀ h(X_i)`, and

`t = √m_1 · f̄ / s_f`, with `f̄` and `s_f` the mean and standard deviation (divisor `m_1 − 1`) of
the `f_i` over `D_1`; `p = 1 − Φ(t)`.

*Null law (true curves).* Conditional on `D_2`, `h` is a fixed function, and the `f_i`, `i ∈ D_1`,
are i.i.d. (rows are i.i.d.; a continuous-time fit has no clusters, `engine.py:2417-2420`) with
`E[f_i | D_2] = E[(E[c_i | X_i] − w)ᵀ h(X_i)] = 0` under H0. Kim and Ramdas's Lemma 2.1 bounds the
Kolmogorov distance of `t` from N(0, 1), conditionally on `D_2`, by `C · E[|f|^3 | D_2] /
(E[f^2 | D_2]^{3/2} √m_1)`. Here `|c − w|` is bounded by 1 and `h` by 1, so the ratio is bounded
whenever `f` is not concentrated on a vanishing set: the Lyapunov ratio is scale-free, so the
shrinking of `h` to zero under H0 (the regression learns `w`) does not matter (their Remark 2.4,
the degenerate case). The test is one-sided: under the alternative `E[f | D_2] = E[(r(X) −
w)ᵀ(r̂(X) − w)]`, which is positive once `r̂` tracks `r`, and tends to `E‖r(X) − w‖^2 > 0` when the
regression is consistent; the noise of `r̂` adds a mean-zero term. So the test has asymptotic level
5% for any regressor, and its power depends on how well the regressor learns `r` (Zhao's
MSE remark). Studentization is required (Kim and Ramdas Remark 2.4: without it the limit is a
product of normals).

*Why one split, not cross-fitting both halves.* Averaging the two directions (or K folds) doubles
the rows used for testing, but the averaged studentized statistic has no normal-limit theory in
the degenerate null (the fold statistics are dependent through the shared data); Kim and Ramdas
prove the one-direction form. The power cost is about a factor `√2` in the noncentrality's
square root, which the study's power cells measure at `n = 2000`.

*Why the bin form, not Zhao's cumulative indicators.* `c_i` is Part A's object, exact under
censoring with steps and ties; Zhao's `W_α = 1(PIT < α)` is the cumulative sum of bins, a linear
transform, so the two regressions span the same calibration function. The bin form keeps Part A's
code and the "where" table's columns.

*Why not Zhao's Monte Carlo null with a parametric bootstrap.* Redrawing `(T*, C*)` from the fitted
`Ŝ` and `Ĝ` makes the survival test's null depend on the censoring model (scope.md, split review
m4), costs `B*` regressions per reading, and a wrong `Ĝ` distorts the reference. The split test
needs neither curve but the one under test.

### 2.4 Estimated curves

As in Part A 2.2, the test reads the fitted curves: under cross-fitting each row's `c_i` uses its
fold's out-of-fold curve. The null is `r(x; Ŝ) = w` for the curves the TMLE used. Two effects move
the finite-sample size:

1. *Estimation error of a correct model.* `r(x; Ŝ) − w` is `O_p(n^{−1/2})`, the order of `h`'s
   own noise, so the size is not exactly nominal. Its sign is not given by theory here. Part A's
   argument (an efficient fit's error projects the contributions onto the score's complement,
   making the global test conservative) has a pointwise analogue only for the score directions,
   and the regression may also learn the error pattern `r(·; Ŝ) − w` from `D_2`'s rows, which share
   the curves with `D_1`; that would make the test liberal by an `O(1)` shift in `t`, of order
   `p / √(2(p + q))` for a `p`-parameter correct model and a regressor of effective size `q`
   ([derivation], a heuristic). The pilot (section 5) read the opposite on correct cross-fitted Cox
   fits: mean `t` below 0 and rejection rates below 5%.
2. *Shared curves across rows.* The `f_i` are not exactly independent given `D_2`, because each
   row's curve was fitted on other rows; the dependence is `O(n^{−1})` per pair, as in Part A.

The study's fitted-size cells (F) measure both on correctly specified fits, beside oracle cells (O)
that measure the statistic's own size on true curves, as Part A did.

### 2.5 Why the "where" table has no interval

Pointwise inference on `r̂(x)` needs a rate and a bias bound for the regression at `x`, which a
generic learner does not give. The table is descriptive: deciles of the predicted deviation on the
held-out half, and the observed mean contributions beside the predicted ones, so a reader sees
whether the held-out rows confirm the regression's direction.

### 2.6 What it cannot show (printed with every reading)

- It reads only under the estimator's own assumption that censoring is independent of the event
  times given treatment and baseline covariates, and only through the covariates the fit received.
- It tests the curves on `[0, last]` at ten bins; a miss that keeps every bin's local mass at
  `1/10` is invisible, and heavy censoring attenuates misses at late times (Part A 2.5).
- Its power is the regressor's: a pattern the regressor cannot learn from half the rows is not
  detected. A non-rejection never certifies a curve.
- The "where" table is descriptive and carries no interval.
- The null is the calibration of the fitted curves; the study measured the size on correctly
  specified fits and on true curves (both printed in the docs), and calibration is necessary, not
  sufficient, for the rate the estimator needs.

## 3. Code

| file | change |
| --- | --- |
| `src/cleverly/survival/_pit.py` | a public helper `contributions(before, through, time, status, grid_end, curve, bins)` returning the `(n, B)` matrix (the first two lines of `pit_reading`, `_pit.py:313-314`, factored out so both readings share one path); `split_test(contributions, X, regressor, rng, *, _mutation=None) -> SplitReading` (the statistic, the `f_i` moments, the held-out predictions for the table). `_mutation`: `"same_half"` (train and test on `D_1`), `"unstudentized"` (divide by the null-free `√(mean f^2)` of `D_2`; for the design test only). Stays a leaf module apart from `sklearn.base.clone`; the regressor is passed in. |
| `src/cleverly/survival/diagnostics.py` | `LocalCalibration`, `local_calibration(result, *, regressor=None, seed=None)`, `_local_reading(result, curve, ...)` beside `_reading` (`:639-723`), reusing its array selection (`:670-675`) and the in-sample / no-data paths; the default regressor factory; the withheld and refusal texts; `__all__`. |
| `src/cleverly/survival/__init__.py` | export `LocalCalibration`. |
| `src/cleverly/plotting/_diagnostics.py`, `plotting/_continuous.py` | `calibration()` (`_diagnostics.py:358`, dispatch at `:521-524`) accepts a `LocalCalibration` and draws its panel in `_continuous.py` beside the PIT panel drawer (`:672-707`); docstring. |
| `src/cleverly/validation/_interpretation.py` | `CENSORED_PIT_LOCAL_INSTRUMENT`, `CENSORED_PIT_LOCAL_KIND`; `censored_pit_configuration` (`:644`) gains a `local: bool = False` keyword that switches the kind and tag; `_plain_inference` (`:2651`) phrase; `_censored_pit_local_rows()` beside `_censored_pit_rows` (`:1668`), joined at `:2484`, added at registration. The `_share_axis_problems` rule for `{"continuous:censored_pit"}` extends to the local kind. |
| `src/cleverly/_support_rows.py` | `EXEMPT_STUDIES` entry for the new study at registration (as Part A's). |
| `tests/docs_map.py` | nothing new (both modules are mapped). |
| `tests/tiers.py`, `tests/ci-budget.json` | the new design test joins the artifact tier; `test_local_calibration.py` the library tier. |

No record field changes: Part A's arrays are all the test reads. No serialization change.

## 4. Tests

`tests/unit/test_local_calibration.py`:

1. *Exact local null.* Part A's finite enumeration law (`test_censored_pit.py`, its two-stratum
   law) extended so the censoring law differs between strata: for each stratum separately,
   `E[c_k | x] = 1/B` to 1e-12 for both runs (Part A checked the pooled mean only). Witness that the
   pointwise check can fail: a curve equal to the stratum-pooled law (`Ŝ(·|x) = S(·)`, a reduction
   `g(x) = const`) gives pooled bin means `1/B` (to 1e-12) but stratum means off by more than 1e-2
   in a named bin. This is Zhao's Thm. 1 made exact for the censored form.
2. *Statistic.* On a fixed `(c, X)` and a stub regressor returning fixed predictions, `t` and `p`
   equal a hand computation; the split is the documented one for a given seed (indices pinned);
   `f̄` uses `D_1` only (mutation `same_half` changes it).
3. *Null calibration, fast.* 400 draws of an exact null (true curves of a two-covariate exponential
   law with covariate-dependent censoring, n = 1000, a small HGB): rejection rate's 99% binomial
   interval contains 0.05 (this guards the code path, not the claim; the study holds the claim).
   Mutation `same_half` on the same draws rejects in more than 30% (it fits the regression on the
   rows it tests, so `f̄ > 0` by overfit), so the test fails if the split is lost.
4. *Detection, fast.* A reduction witness: the true curve of a reduction `S(·|g(x))` that drops
   the covariate an interaction runs through, on 100 draws of n = 2000 of a two-covariate law with
   an interaction (sized so the expected `t` is above 5, as INT's 8.2 in the pilot), rejects in
   more than 80%; Part A's global test on the same draws rejects in under 20% (pins the
   motivation). The implementer sizes the law with a short run before fixing the thresholds.
5. *Report.* In-sample fit: `p_value is None`, `where is None`, the in-sample text. `data is None`:
   the no-data text. A constant regressor (`DummyRegressor`): the degenerate text. 150 rows: the
   too-few-rows text. A user regressor: `passed is None` with its reason even with a registry row in
   place; the default regressor with no registry row: `passed is None` (the X82 empty-registry
   pattern). Reproducibility: two calls on one seeded fit give identical readings; a different
   `seed` gives a different split. The caveats are present on every reading. Refusals on a
   `longitudinal`, a `continuous_longitudinal` and a point fit, and on `regressor=object()`, with
   their codes.
6. *Where table.* Ten deciles on `n_test` rows, row counts summing to `n_test`, the deviation
   column non-decreasing; on the reduction witness of item 4 the top decile's mean `X` column of
   the dropped covariate is extreme (beyond the 80th percentile of that column).
7. *Plot.* The panel draws for a cross-fitted fit (top and bottom decile bars, uniform line,
   subtitle with `t` and `p`), the withheld subtitle for an in-sample fit. The plot result matrix
   gains the `LocalCalibration` source.
8. *Registry.* The two rows pass `check_scope_containment` and `_share_axis_problems` against
   stand-in passing cells; the configuration with `local=True` records the local kind and tag.

## 5. Studies

One study, `survival-calibration-local` (driver `tests/studies/survival_calibration_local.py`,
design test `tests/unit/test_survival_calibration_local_design.py`). It reuses Part A's laws module
`tests/studies/_survival_calibration_laws.py`, its fit (`survival_calibration_continuous.estimator`:
ten-fold cross-fitted `ContinuousSurvivalTMLE` with `CoxHazard("main")` hazards, `n = 2000`,
target `t80`) and its oracle arrays, on fresh seed streams. Python only; no comparator exists (no
package computes a censored local calibration test), recorded by a zero-row equivalence artifact as
in Part A.

**Laws.** Part A's `C`, `Cc`, `Ch`, `INT`, `INTc`, `NPH`, `CW` (Part A plan section 5), and one new
law:
- `CINT` (censoring model wrong, the global test's blind spot for the censoring curve): event as
  `C`; censoring `η_c` adds `γ_c L1 L2`, fitted with `CoxHazard("main")`. `γ_c = 0.55` (pilot, section
  5.1: power 0.94 at n = 2000) (Part A's review found an `L1 L2` censoring term invisible
  to the global test, which is why it was not in Part A).

**Cells and gates** (each its own seed stream; one-sided 5% test; R = replications):

| cell | law | readings | R | gate |
| --- | --- | --- | --- | --- |
| F1 | C (fitted) | size, survival and censoring | 3000 | each rate's 95% Wilson upper limit ≤ 0.075 |
| F2 | Cc (fitted) | same | 3000 | same |
| F3 | Ch (fitted) | same | 3000 | same |
| O1-O3 | C, Cc, Ch (true curves) | same | 3000 each | same |
| D1 | INT (fitted) | power, survival; size, censoring | 1000 | power: Wilson lower limit ≥ 0.75; censoring size a reading |
| D2 | INTc (fitted) | as D1 | 1000 | as D1 |
| D3 | CINT (fitted) | power, censoring; size, survival | 1000 | as D1 with the runs swapped |
| D4 | NPH (fitted) | power, survival | 1000 | reading |
| D5 | CW (fitted) | power, censoring | 1000 | reading |
| D6 | INT55 (event `γ = 0.55`, fitted) | power, survival | 1000 | reading |
| M1 | C (true curves) | mutation `same_half`, both runs | 500 | each run's rejection rate: Wilson lower limit ≥ 0.90 |
| M2 | C (true curves) | Part A mutation `no_spreading` fed to the split test, both runs | 500 | same |

F and O cells also read P(either run rejects), the global test's rejection on the same draws, and
the "where" table's top-decile deviation, as readings. Size readings of D cells follow Part A's rule
(a Wilson lower limit above 0.075 is a defect suspect, routed like a red cell). The D4 and D5 power
readings are expected high (the local test should also see a non-proportional curve); they are not
gated because NPH and CW were sized for the global test.

**Pass probabilities.** As Part A at R = 3000: `P(Wilson upper ≤ 0.075)` is 0.9999 at a true rate of
0.05, 0.993 at 0.055 and 0.897 at 0.06. Power gates at R = 1000 pass with probability above 0.9999
at true power 0.85. M1 and M2 pass with probability above 0.999 when their true rate is at least
0.95 (pilot reads them). Family-wise over the twelve size gates, three power gates and two mutation
gates: about 0.999 at size 0.05; the design test recomputes it from the pilot rates.

**Primary phase.** As Part A: a sanity row of 1,000 fits of law `C` reporting the risk difference
at `t80` against its exact value −0.125039, with `Margins()` gates; its red reading is a fit defect
suspect and nothing registers until diagnosed.

**Pilot.** Run 2026-12-06 before this plan's review; section 5.1.

**Budget.** A fit costs 2.7 s per worker (Part A's declared run); a reading of both curves costs
about 1.4 s single-threaded (20 HGB fits on 1,000 rows at 0.07 s). F cells 9,000 fits × 4.1 s ≈
10.3 CPU-h; O cells 9,000 × 1.4 s ≈ 3.5 CPU-h; D cells 6,000 × 4.1 s ≈ 6.8 CPU-h; M cells
1,000 × 1.4 s ≈ 0.4 CPU-h; primary 1,000 × 2.7 s ≈ 0.8 CPU-h. About 22 CPU-h; two cloud runners
at 4 cores each finish in about 3 hours. The smoke in the brief re-measures it.

**Registration.** `VERDICT_EVIDENCE` rows `censored_pit_local/survival` and
`censored_pit_local/censoring`, rung L2, with the scope literal of Part A's rows (`n_min` 2000,
ten-fold cross-fitting, the covariate count of the laws, `observed_share_range` from the gated F
and O cells) and `study=("survival-calibration-local", "F1/<curve>", "F2/<curve>",
"F3/<curve>")`; the scope sentence states the measured sizes and the power on the omitted
interaction laws. The method-evidence page, `evidence.md` and the validation grid rows.

### 5.1 Pilot

`rows/X131/pilot-b/pilot.py` (driver on Part A's study code), results in the same folder. Rejection
rates at 5%, n = 2000, the default HGB, `L` the study's linear-regression control:

rejection rates at the one-sided 5% level, mean and standard deviation of `t`, n = 2000, and Part
A's global test on the same draws. The split is seeded per draw; the oracle rows use true curves.

| draws | law, curves | run | split test, HGB: rate (mean t, sd t) | split test, linear: rate | Part A global: rate |
| --- | --- | --- | --- | --- | --- |
| 400 | C, true | survival | 0.050 (0.03, 1.04) | 0.055 | 0.050 |
| 400 | C, true | censoring | 0.050 (0.03, 1.02) | 0.058 | 0.063 |
| 129 | C, fitted | survival | 0.008 (−0.37, 0.95) | 0.016 | 0.000 |
| 129 | C, fitted | censoring | 0.023 (−0.17, 0.97) | 0.023 | 0.000 |
| 53 | INT (γ = 1), fitted | survival | 1.000 (8.23, 0.77) | 0.000 | 0.000 |
| 53 | INT, fitted | censoring | 0.057 | 0.000 | 0.000 |
| 34 | CINT (γ_c = 0.55), fitted | censoring | 0.94 (3.31, 1.07) | 0.03 | 0.03 |
| 37 | CINT (γ_c = 0.7), fitted | censoring | 1.000 (5.51, 0.74) | 0.000 | 0.000 |
| 40 | C, true, mutation `same_half` | both | 1.000 / 1.000 | - | - |

Readings: on true curves the split test's `t` is N(0, 1) to the pilot's precision (section 2.3);
on correctly specified cross-fitted Cox fits it is conservative (mean `t` below 0), the direction
of Part A's efficient-fit argument and not the liberal one of the 2.4 heuristic; the omitted
interactions that the global test cannot see are detected, and only by a regressor that can learn
an interaction (the linear control misses both). `γ_c = 0.55` is declared for `CINT` (pilot power
0.94 on 34 fits, mean `t` 3.31 against 2.93 for power 0.90); the design test confirms it on 200 fits before
the declaration. INT at Part A's `γ = 1` reads `t ≈ 8`, so D1 and D2 pass with probability about 1;
the study adds `INT55` (event `γ = 0.55`), as a power reading, to show the test is not only
reading a saturated signal.

## 6. Plots and assessment

Part B adds no estimator, engine, target, estimand or option. It adds a report class, a function and
a plot path on an existing result class.

| operation | answer |
| --- | --- |
| `cleverly.plotting.calibration` | supported for a `LocalCalibration` (section 4 item 7); unchanged for every other source |
| `local_calibration()` on another family | refused: `longitudinal` and `continuous_longitudinal` with `IMPLEMENTATION_GAP`, roadmap X131 (Part C); others `INVALID_DECLARATION` |
| other plots (`forest`, `curve`, `influence`, `overlap`, `weights`, `balance`, `learners`, `repeats`, `bootstrap`) | unchanged: none reads the new reading |
| `diagnostics.nuisance_models()`, `assess()` | unchanged (Q1) |
| `diagnostics.support()`, `score_equations()`, `influence()`, `refute()`, `truncation_curve()`, `corrections()`, sensitivity operations | unchanged: none reads it |
| `diagnostics.learners()` (X130) | unchanged; the X130 part that reaches this family may call `local_calibration` |

No new kind in `KINDS`; no new result class, fitted method, engine, target family, estimand or
support-key value. New public names: `LocalCalibration`,
`cleverly.survival.diagnostics.local_calibration`.

## 7. Docs

- `docs/roadmap.md`: X131 Part B shipped (summary row and section).
- `docs/technical-reference/continuous-time-survival.md`: a subsection after the censored PIT on
  the local test (the pointwise null, the split statistic, the regressor, the "where" table, what
  it cannot show), and the Assessment table's pointer.
- `docs/technical-reference/nuisance-learners.md`, "Checks of one fit's learners": the local test,
  with the global test's blind spot as the reason to run it.
- `cleverly.plotting.calibration` docstring; `docs/user-guide/plots.md` if it lists sources.
- The method-evidence page `survival-calibration-local.md`, `evidence.md`, the grid rows, at
  registration.
- `python -m tests.docs_impact --worktree` decides the rest.

## 8. Order of work

1. Plan review and remediation until clean.
2. Implementation on cleverly-tmle `claude/project-thread-a3gr5k`, implementation review and
   remediation.
3. Declaration, design test, study design review, runner brief; runs (two cloud runners); reading.
4. Registration, docs review, PR, merge. Then Part C's plan.

No dependency on an open row.

## 9. Open questions

- **Q1. Run it inside `nuisance_models()` (and so `assess()`)?** Recommend not in Part B. It fits
  twenty regressions (about 1.4 s at n = 2000; about 20 s single-threaded at 100,000 rows and 100
  covariates, measured for one HGB fit at 50,000 × 100), while `nuisance_models()` today reads stored
  arrays only; the scope's "readings go into `nuisance_models()` first" was written for the
  storage-only global test. A separate call keeps `nuisance_models()` cheap at the audit's scale and
  lets the user choose the regressor. X130's `learners()` can call it when it reaches this family.
- **Q2. Default regressor.** Recommend the fixed HGB of section 1 item 5: tabular, fast at scale,
  learns interactions (the pilot's linear control misses the omitted interaction entirely). A
  random forest (Zhao's choice) is slower at 100k rows. The verdict is licensed for the default
  only, because the fitted-curve effect (2.4) may depend on the regressor's flexibility.
- **Q3. Split fraction.** Recommend half, Kim and Ramdas's power-optimal balanced split (Section 4).
- **Q4. `seed` default.** Recommend deriving it from the fit's `random_state` so a reading is
  reproducible from a saved result; with `random_state=None` the reading is unseeded and says so.
