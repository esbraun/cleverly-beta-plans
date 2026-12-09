# X131 plan, Part B: local calibration test of the continuous-time survival and censoring curves

Rev 5, 2026-12-06 (rev 5: study design review remediation, `study-B-review.md`)

Code anchors are at cleverly-tmle main `7fec4e78`. Scope: `rows/X131/scope.md`, Part B. Part A
(the global censored PIT, merged in #991, #1000) is `rows/X131/plan.md`; this part reuses its
interval form (Part A plan, section 2.1) unchanged and does not restate it. Pilot script and
results: `rows/X131/pilot-b/` (section 5).

## 0. Sources read

| source | locator | what it gives this part |
| --- | --- | --- |
| Zhao, Dalmasso, Izbicki and Lee, "Diagnostics for conditional density models and Bayesian inference algorithms", UAI 2021 (PMLR 161), read as arXiv 2102.10473v6 | Thm. 1 and its proof (Supp. A); Thm. 2, Cor. 1 (Section 3); Algorithm 1 and the statistic `S` (Section 3.1); Algorithm 3 (Supp. B) | a global PIT test passes any `f̂(y \| x) = f(y \| g(x))` at every `n` (Thm. 1); local consistency at `x` holds iff `r_α(x) = P(PIT < α \| x) = α` for all `α` (Cor. 1); the regression form: regress `W_α = 1(PIT < α)` on `X` and compare `r̂_α` with `α` (statistic `T(x) = \|G\|^{-1} Σ_α (r̂_α(x) − α)^2`, global `S = n^{-1} Σ_i T(X_i)`); its null is Monte Carlo, redrawing `U ~ U(0,1)` independent of `X` (Alg. 1 lines 9-16, Alg. 3 lines 10-18). The paper notes that power follows the regression's MSE (Section 3.1). No censoring |
| Kim and Ramdas, "Dimension-agnostic inference using cross U-statistics", Bernoulli 30(1), 2024, read as arXiv 2011.05068v7 (the published page numbers were not checked) | Section 2.1 (end: the learned function shrinks to zero under the null, the degenerate case); Section 2.2: Lemma 2.1 (conditional Berry-Esseen bound for the studentized split mean, from Bentkus and Götze's Theorem 1.1), Theorem 2.3, Remark 2.4 ("Effect of studentization", "p-value"); Theorems 2.6 and 3.2 and Section 4 (eq. (31), `m = ⌊n/2⌋`); Section 5 and App. A, Prop. A.1 (the one-direction form) | a statistic that is a mean over one half of terms built from a function learned on the other half is, after studentizing over the first half, N(0, 1) under the null as the first half grows, whatever the second half's size and even when the learned function shrinks to zero (the degenerate case); without studentization the limit is a product of normals. The balanced split maximizes power in their mean and covariance tests' power expressions |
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
   `baseline`). No estimator is refitted. `A` enters the regression as the fit's own 0/1 arm code,
   `result.estimator._arms(data.treatment)[1]` (`engine.py:732-760`), never the raw column, which
   may hold string labels (`data.py:126`). A result with no stored estimator withholds the test
   ("the result holds no estimator, so its arms cannot be coded"); `result.arms` holds arm
   names, not the column's levels, so it cannot code them.
2. `LocalCalibration` (frozen dataclass, `survival/diagnostics.py`): `curve`, `n_train`, `n_test`,
   `statistic` (the studentized `t`), `p_value` (one-sided), `passed` (tri-state, Part A's rule),
   `in_sample`, `reason`, `scope_sentence`, `regressor` (a short description), `default_regressor`
   (bool), `seed` (int, item 6), `where` (the deviation table of item 4), `caveats` (section
   2.6), `backend` (the data's backend, as `CensoredPIT`), `to_frame()`, `plot()`. Exported from
   `cleverly.survival`; it joins `BACKEND_ROUTES` (`tests/unit/test_estimator_contract.py:582`, as
   `"field"`) and `tests/unit/test_summary_coverage.py` (`:94`, `:191`, as `CensoredPIT`).
3. The test of section 2.3: a seeded split of the rows into a training half and a test half; per
   bin `k = 1..10`, a regression of `c_{ik}` on `X_i = (A_i, L_i)` fitted on the training half; on
   the test half the mean of `f_i = Σ_k (c_{ik} − 1/B)(r̂_k(X_i) − 1/B)`, studentized; `p = 1 −
   Φ(t)`. `B = 10` is fixed (Part A's default; no `bins` argument).
4. The "where" table, descriptive: the test half's rows in deciles of the predicted deviation
   `D(x) = Σ_k (r̂_k(x) − 1/B)^2`; per decile the rows, the mean `D`, the mean predicted bin masses
   `r̂(x)`, the mean observed contributions `c`, and the mean of each column of `X` and of its
   absolute value (a symmetric miss, such as an omitted `L1 L2` term, puts both tails of a column in
   the top decile, where its mean is near 0 and its absolute mean is large). It shows where
   in the covariate space the fitted curve misses and in which direction (mass piling in high bins
   means the curve predicts too early events there). No interval: section 2.5 says why.
5. The default regressor: `HistGradientBoostingRegressor(max_iter=100, learning_rate=0.05,
   max_leaf_nodes=15, min_samples_leaf=40, early_stopping=False)`, cloned per bin. Early stopping
   is off because scikit-learn's `"auto"` turns it on above 10,000 rows, where it stops at a
   seed-dependent iteration (review E2: 14 of 100 on noise); with it off the fit is deterministic at
   every `n` and thread count, so the seed drives the split only. A user may
   pass any scikit-learn regressor (`regressor=`); it is cloned per bin and seeded through the
   library's `seed_unset` (`survival/engine.py:461` uses it). The verdict is licensed for the
   default only; another regressor prints its p-value with `passed=None` and the reason "the verdict
   is calibrated with the default regressor". Its size claim still holds from theory on true
   curves (section 2.3); the fitted-curve effect (section 2.4) is measured for the default only.
6. The seed: the split and the regressor's seed derive from the fit's `random_state` through a
   fixed `numpy.random.SeedSequence` spawn key, so a reading is reproducible from the result alone.
   The stored estimator always records the seed it resolved, even for `random_state=None`
   (`engine.py:1014`, `:1036`), so a fit's reading is always reproducible; an explicit `seed=`
   argument (an integer) overrides it. The reading records the root seed it used (`seed`, an
   integer), and passing it back as `seed=` repeats the reading (review 3, nit 4: a `seeded` flag
   would always be true).
7. The verdict, as Part A: `passed=None` with the numbers until the registered study licenses rules
   `"survival"` and `"censoring"` of a new instrument `"censored_pit_local"` through
   `VERDICT_EVIDENCE`. The configuration is Part A's `censored_pit_configuration` with
   `estimand_kind="continuous:censored_pit_local"` and `inference="censored_pit_local"` (a new
   `_plain_inference` phrase, "a local censored PIT reading"); the scope axes are Part A's
   (`n`, `covariates_per_row`, `observed_share_range`, ten-fold cross-fitting, causes). A licensed
   reading passes when `p ≥ 0.05`.
8. The picture: `cleverly.plotting.calibration(source)` with a `LocalCalibration` draws its one
   panel, and with the tuple `local_calibration` returns draws one panel per curve, as the
   `CensoredPIT` path does (`plotting/_continuous.py:672-707`): the mean predicted bin masses of the
   top and bottom deciles of `D` against the uniform line, with `t` and the p-value (or the withheld
   reason) in the subtitle. Descriptive. `ax=` is accepted for a single reading and refused for the
   tuple (`INVALID_DECLARATION`, as the `CensoredPIT` tuple); `regimen=`, `horizon=` and `cause=`
   refuse with `INVALID_DECLARATION` ("a local calibration reading has no regimens, target times or
   causes"); a reading with no `where` table (no data, in-sample, too few rows) refuses with its
   reason, as the `CensoredPIT` path refuses a reading with no masses.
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
The regression of `c` on the full `X` separates the two in either case. Section 4 item 1(b) makes
the case exact under censoring that does not depend on the covariates the reduction drops.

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
are i.i.d. (rows are i.i.d.; a continuous-time fit has no clusters, `engine.py:2629-2633`) with
`E[f_i | D_2] = E[(E[c_i | X_i] − w)ᵀ h(X_i)] = 0` under H0. Kim and Ramdas's Lemma 2.1 bounds the
Kolmogorov distance of `t` from N(0, 1), conditionally on `D_2`, by `C · E[|f|^3 | D_2] /
(E[f^2 | D_2]^{3/2} √m_1)`. Here `|c − w|` is bounded by 1 and `h` by 1, so the ratio is bounded
whenever `f` is not concentrated on a vanishing set: the Lyapunov ratio is scale-free, so the
shrinking of `h` to zero under H0 (the regression learns `w`) does not matter (their Section 2.1
end and Lemma 2.1, the degenerate case). The test is one-sided: under the alternative `E[f | D_2] = E[(r(X) −
w)ᵀ(r̂(X) − w)]`, which is positive once `r̂` tracks `r`, and tends to `E‖r(X) − w‖^2 > 0` when the
regression is consistent; a regularized `r̂` is shrunk toward `w`, which scales the mean down but
keeps its sign. So the test has asymptotic level
5% for any regressor, and its power depends on how well the regressor learns `r` (Zhao's
MSE remark). Studentization is required (Kim and Ramdas Remark 2.4: without it the limit is a
product of normals).

*Why one split, not cross-fitting both halves.* Averaging the two directions (or K folds) doubles
the rows used for testing, but the averaged studentized statistic has no normal-limit theory in
the degenerate null (the fold statistics are dependent through the shared data); Kim and Ramdas
prove the one-direction form (Section 5, App. A, Prop. A.1). The power cost is about a factor `√2` in the noncentrality's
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
   own noise, so the size is not exactly nominal. Under cross-fitting the direction is conservative
   ([derivation], an argument, measured not proved): row `i`'s curve is fitted on the other folds,
   which hold training-half rows `l`; a correct model's fitted error moves `c_i` against `c_l`'s own
   noise in the score directions (the leave-out negative covariance), so `r̂`, learned partly from
   that noise, points against the test rows' deviation and `f̄` is biased down, by an amount of
   order `p / √(p + q)` in `t` for a `p`-parameter model and a regressor of effective size `q`, which
   does not vanish with `n`. It costs power, not size. The pilot reads it (section 5.1: mean `t`
   −0.37 and −0.17 on correct cross-fitted Cox fits). An inefficient or slower-than-`n^{−1/2}` fit
   can move it either way.
2. *Shared curves across rows.* The `f_i` are not exactly independent given `D_2`, because each
   row's curve was fitted on other rows; the dependence is `O(n^{−1})` per pair, as in Part A.

The study's fitted-size cells (F) measure both on correctly specified fits. Because a conservative
fit can mask an anti-conservative statistic, the F gates cannot see a moderate size defect of the
statistic itself; the oracle cells (O) read the statistic's own size on true curves and are the
binding size check, as in Part A. The O cells run the shipped path from the arrays on:
`_pit.local_reading` (section 3), which takes the assembled `X` and computes the contributions,
splits and tests. `X` is assembled in `diagnostics.py` (`_covariate_matrix(result)`: the arm code
of section 1 item 1, then the baseline columns), so the record read and the arm coding are F-only;
section 4 item 4 runs the arm coding through `local_calibration(result)` itself.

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
| `src/cleverly/survival/_pit.py` | `contributions(before, through, time, status, grid_end, curve, bins)` returning the `(n, B)` matrix (`_intervals` then `interval_bins`, the first two lines of `pit_reading`, `_pit.py:313-314`, factored out so both readings share one path); `split_test(contributions, X, regressor, seed, *, _mutation=None) -> SplitReading` (the statistic, the `f_i` moments, the held-out predictions for the table); `local_reading(before, through, time, status, grid_end, curve, X, regressor, seed, *, _mutation=None) -> SplitReading`, the array-level entry point the record path and the study's oracle and mutation cells call. `_mutation`: `"same_half"` (train and test on `D_1`) and `"permute_x"` (the rows of `X` permuted before the split). Stays a leaf module apart from `sklearn.base.clone`; the regressor is passed in. |
| `src/cleverly/survival/diagnostics.py` | `LocalCalibration`, `local_calibration(result, *, regressor=None, seed=None)`, `_local_reading(result, curve, ...)` beside `_reading` (`:639-723`), reusing its array selection (`:670-675`) and the in-sample / no-data paths; the arm coding of section 1 item 1; the default regressor factory; the seed derivation; the withheld and refusal texts; `__all__`. |
| `src/cleverly/survival/__init__.py` | export `LocalCalibration`. |
| `src/cleverly/plotting/_diagnostics.py`, `plotting/_continuous.py` | `calibration()` (`_diagnostics.py:358`, dispatch at `:521-524`) accepts a `LocalCalibration` or the tuple and draws in `_continuous.py` beside the PIT drawer (`:672-707`), with the refusals of section 1 item 8; docstring. |
| `src/cleverly/validation/_interpretation.py` | `CENSORED_PIT_LOCAL_INSTRUMENT`, `CENSORED_PIT_LOCAL_KIND`; `censored_pit_configuration` (`:644`) gains a `local: bool = False` keyword that switches the kind and tag; `_plain_inference` (`:2651`) phrase; `_censored_pit_local_rows()` beside `_censored_pit_rows` (`:1668`), joined at `:2484`, added at registration. The `_share_axis_problems` rule for `{"continuous:censored_pit"}` extends to the local kind. |
| `src/cleverly/_support_rows.py` | `EXEMPT_STUDIES` entry for the new study at registration (as Part A's). |
| `tests/studies/evidence/` | at registration, as Part A: `registry.py` (`:921`), `descriptions.py` `PROPERTIES` (`:16767`), `document.py`'s family branch (`:679`), `interval_audit.py`'s exemption (`:542`), `asymmetric_audit.py` (`:213`). |
| `tests/unit/test_method_evidence.py` (`:2800`), `tests/unit/test_survival_calibration_local_registry.py` (new) | the method-evidence entry; a registry test that recomputes the two rows from the committed artifact, as `test_survival_calibration_continuous_registry.py`. |
| `tests/unit/test_estimator_contract.py`, `tests/unit/test_summary_coverage.py` | `LocalCalibration` joins `BACKEND_ROUTES` and the summary coverage list (section 1 item 2). |
| `tests/docs_map.py` | nothing new (both modules are mapped). |
| `tests/tiers.py`, `tests/ci-budget.json` | the design test and the registry test join the artifact tier; `test_local_calibration.py` the library tier; within budget. |

No record field changes: Part A's arrays are all the test reads. No serialization change.

## 4. Tests

`tests/unit/test_local_calibration.py`:

1. *Exact local null and the reduction witness.* Part A's finite enumeration law
   (`test_censored_pit.py`, its two-stratum law), in two forms:
   (a) the censoring law differs between strata: for each stratum separately, `E[c_k | x] = 1/B` to
   1e-12 for both runs (Part A checked the pooled mean only);
   (b) the censoring law is the same in both strata: the stratum-pooled curve `Ŝ(·|x) = S(·)` (the
   reduction `g(x) = const`) gives pooled bin means `1/B` to 1e-12 and stratum means off by more than
   1e-2 in a named bin (review E1: 8.3e-17 and 6.2e-2). This is Zhao's Thm. 1 made exact for the
   censored form; under (a)'s censoring the pooled means are only close to `1/B` (E1: 8.57e-3), as
   section 2.1 says.
2. *Statistic.* On a fixed `(c, X)` and a stub regressor returning fixed predictions, `t` and `p`
   equal a hand computation, studentized over `D_1` with divisor `m_1 − 1`; the split is the
   documented one for a given seed (indices pinned); `f̄` uses `D_1` only (mutation `same_half`
   changes it).
3. *Null and split control, fast.* 60 draws of an exact null (true curves of a two-covariate
   exponential law with covariate-dependent censoring, n = 400, the default regressor with
   `max_iter=20`): mutation `same_half` rejects in more than 50%, so the test fails if the split is
   lost; the shipped path's mean `t` lies in `[−0.5, 0.5]` (a code-path guard, not the size claim,
   which the O cells hold). Under 20 s.
4. *Detection, fast, and the treatment column.* A treatment witness: a law with an `A × L1` event
   effect (coefficient 2), a randomized arm and censoring independent of `A`; the true curve of the
   reduction `S(·|L)` (Zhao's Thm. 1 with `g(a, l) = l`, so `E[c | L] = w` exactly and only the
   `A` column can see the miss). Two parts:
   (a) through `local_calibration(result)`: one small fit on the witness law with the treatment
   column holding the string labels `"control"`/`"treated"`, its record's four arrays and `grid_end`
   replaced (`dataclasses.replace`) by the reduction curve and the draw's last time; the shipped reading rejects (`t` above 3), and
   with `_covariate_matrix` patched to zero the arm
   column (a tree can then split on nothing there) it does not (`t` below 2), so a wrong or
   missing arm coding fails; the fit's arm code equals that of the same fit with 0/1 labels;
   (b) on 16 oracle draws of n = 1000 through `_pit.local_reading` with a small regressor: the
   shipped path rejects in more than 80%, the `A`-dropped `X` in at most 25%, Part A's global test
   in at most 25%. Under 20 s together.
5. *Report.* In-sample fit: `p_value is None`, `where is None`, the in-sample text. `data is None`:
   the no-data text. A constant regressor (`DummyRegressor`): the degenerate text. 150 rows: the
   too-few-rows text. A user regressor: `passed is None` with its reason even with a registry row in
   place; the default regressor with no registry row: `passed is None` (the X82 empty-registry
   pattern). Reproducibility: two calls on one seeded fit give identical readings; a different
   `seed` gives a different split; a fit with `random_state=None` is still seeded (its estimator
   records the resolved seed) and reproducible, and passing back the recorded `seed` repeats the
   reading; a result with no estimator withholds the test. The default
   regressor at 24,000 rows takes 100 iterations (`n_iter_`), so early stopping stays off. The
   caveats are present on every reading. Refusals on a `longitudinal`, a `continuous_longitudinal`
   and a point fit, and on `regressor=object()`, with their codes.
6. *Where table.* Ten deciles on `n_test` rows, row counts summing to `n_test`, the deviation
   column non-decreasing; on an oracle draw of item 4(b) (n = 1000, its small regressor) the top decile's mean
   `|L1|` exceeds
   the bottom decile's by more than 0.5 (the reduction misses both arms more as `|L1|` grows, so a
   treated-share criterion would fail by design).
7. *Plot.* One panel for a reading and two for the tuple (top and bottom decile bars, uniform line,
   subtitle with `t` and `p`); `ax=` with the tuple, `regimen=`, `horizon=` and `cause=` refuse with
   `INVALID_DECLARATION`; an in-sample reading refuses with its reason. The plot result matrix
   gains the `LocalCalibration` source.
8. *Registry.* The two rows pass `check_scope_containment` and `_share_axis_problems` against the
   declared cell list read from the driver (`CELLS`, with each cell's law, outcome family and role),
   not stand-ins, so a missing power cell for a family fails; the configuration with `local=True`
   records the local kind and tag.

## 5. Studies

One study, `survival-calibration-local` (driver `tests/studies/survival_calibration_local.py`,
design test `tests/unit/test_survival_calibration_local_design.py`). It reuses Part A's laws module
`tests/studies/_survival_calibration_laws.py`, its fit (`survival_calibration_continuous.estimator`:
ten-fold cross-fitted `ContinuousSurvivalTMLE` with `CoxHazard("main")` hazards, `n = 2000`,
target `t80`) and its oracle arrays, on fresh seed streams. Every reading, fitted or oracle, goes
through `_pit.local_reading` with the default regressor. Python only; no comparator exists (no
package computes a censored local calibration test), recorded by a zero-row equivalence artifact as
in Part A.

**Laws.** Part A's `C`, `Cc`, `Ch`, `INT`, `INTc`, `NPH`, `CW` (Part A plan section 5), and new laws
added to the laws module:
- `INT55`, `INT55c`: `INT` and `INTc` with the omitted interaction at `γ = 0.55` (the module's
  `INTERACTION` becomes a per-law field). `INT55` is near saturation (pilot mean `t` 4.06, minimum
  2.07, normal-approximation power 0.998), so D1 reads about 1.0 and cannot see a defect that cuts
  `t` by less than about 40%; D2 (`INT55c`, expected `t` 2.5 to 2.8 before the P0 rule) is the survival
  run's informative power cell.
- `CINT`, `CINTc` (censoring model wrong, the global test's blind spot for the censoring curve):
  event as `C` (and `Cc`); censoring `η_c` adds `γ_c L1 L2`, fitted with `CoxHazard("main")`,
  `γ_c = 0.55` (Part A's review found an `L1 L2` censoring term invisible to the global test, which
  is why it was not in Part A).

**Interaction sizes, decided before the declaration (pilot P0).** A committed pre-declaration
pilot (`tests/studies/survival_calibration_local_pilot.py`, run by a cloud runner on its own seed
stream, summary committed as `survival_calibration_local_p0.json`; the design test reads the
summary and checks it against this rule, as Part A's design test reads its P0) fits 200
replicates of each of `INT55c`, `CINT` and `CINTc` and reads the gated run's rejection rate. Rule:
keep `γ = 0.55` if the rate is at least 0.85; otherwise take the smallest of 0.6, 0.7 and 0.8 whose
200-fit rate is at least 0.85; if 0.8 reads below 0.85, the thread redesigns that law before the
declaration. The chance that a law both passes the rule and then fails its
R = 1000 power gate is at most 0.0034 at any true power (about 0.014 summed over the four `γ` a law
can try; review 3, S1). `INT55` keeps `γ = 0.55` on the pilot's 91 of 91 rejections (Wilson lower
limit 0.959) and is not refitted; P0's summary copies that reading (91 of 91, from
`rows/X131/pilot-b/`) so the design test reads every law's rule from one file. The law names
`INT55` and `INT55c` stay whatever `γ` the rule selects, and the declaration records each law's `γ`.

**Cells and gates** (each its own seed stream; one-sided 5% test; R = replications):

| cell | law | readings | R | gate |
| --- | --- | --- | --- | --- |
| F1 | C (fitted) | size, survival and censoring | 3000 | each rate's 95% Wilson upper limit ≤ 0.075 |
| F2 | Cc (fitted) | same | 3000 | same |
| F3 | Ch (fitted) | same | 3000 | same |
| O1-O3 | C, Cc, Ch (true curves) | same | 3000 each | same |
| D1 | INT55 (fitted) | power, survival; size, censoring | 1000 | power: Wilson lower limit ≥ 0.75; censoring size a reading |
| D2 | INT55c (fitted) | as D1 | 1000 | as D1 |
| D3 | CINT (fitted) | power, censoring; size, survival | 1000 | as D1 with the runs swapped |
| D4 | CINTc (fitted) | as D3 | 1000 | as D3 |
| D5, D5c | INT, INTc (fitted, `γ = 1`) | power, survival; size, censoring | 500 each | readings (detection of the saturated signal) |
| D6 | NPH (fitted) | power, survival; size, censoring | 1000 | readings |
| D7 | CW (fitted) | power, censoring; size, survival | 1000 | readings |
| M1 | C (true curves) | mutation `same_half`, both runs | 500 | each run's rejection rate: Wilson lower limit ≥ 0.90 |
| M2 | D1's fits | mutation `permute_x`, survival run | 1000 (D1's) | rejection rate: Wilson upper limit ≤ 0.20 |
| L1 | C (fitted, `n = 8000`) | size, both runs | 500 | readings (the fitted-curve effect at a larger `n`) |

M2 reads D1's fits with the rows of `X` permuted. It checks that D1's power runs through the
covariates: it fails if D1's detection survives breaking the link between `X` and the rows: a leak
through row order or the split, or a global bin-mass shift on INT55 that the regression's intercept
alone can learn (Part A's global test reads 0.022 there), and passes with probability about 1
otherwise. A
shipped path that lost `X` would fail D1, not M2. F and O cells also read
P(either run rejects), the global test's rejection on the same draws, and the "where" table's
top-decile deviation, as readings. The D6 and D7 power readings are expected high; they are not
gated because NPH and CW were sized for the global test.

**Red-cell reading, declared now.**
- *An O cell above its gate* (with its F cell green or not): the statistic itself is mis-sized; a
  blocker for both rules. No row registers; the thread diagnoses (split, studentization, the
  regressor's degenerate direction) within the row, and any rerun takes a new declaration.
- *An F cell above its gate, its O cell green*: the fitted-curve effect is anti-conservative on
  that law. The scope literal can exclude only some laws, so the mapping is declared now: F2 red
  narrows that run's rule to `outcome_families={"survival"}`, `causes={1}`, and recomputes the
  observed-share range from F1 and F3; F3 red recomputes it from F1 and F2; F1 red leaves that run's rule descriptive (no row),
  because no share interval excludes `C`'s configuration (its shares lie between `Ch`'s and
  `Cc`'s, review 2 R3). The docs print the measured rate, and the thread diagnoses before any
  rerun.
- *A power cell below its gate*: `check_scope_containment` needs a passing power cell for every
  combination of the categorical axes (`_interpretation.py:2849-2944`); a red D1 (or D3) narrows its
  rule to `outcome_families={"competing_risks"}`, `causes={2}`, a red D2 (or D4) to
  `{"survival"}`, `{1}`, and both red cells of a rule leave it descriptive; the docs print the
  measured rates. Narrowings from F and power cells intersect; an empty family set leaves the rule
  descriptive.
- *M1 below its gate*: a blocker; the split control cannot see its failure. *M2 above its gate*:
  D1's detection is not shown to be covariate-borne, so D1 cannot stand as a local-power cell; a
  blocker until diagnosed.
- *A D-cell size reading with a Wilson lower limit above 0.075*: a defect suspect (each run's null
  needs only `C ⊥ T | x`), a blocker for that run's rule until diagnosed, as an O cell's red is (study review m1). A withheld test on a correctly specified run counts as a rejection, and `gates.csv` counts withheld readings (m2). *The primary* red: a fit defect suspect; nothing
  registers until diagnosed.

**Pass probabilities** (exact binomial with Wilson 95% limits, review E3; the design test
recomputes them). Size gates at R = 3000: 0.9999 at a true rate of 0.05, 0.993 at 0.055, 0.897 at
0.06. Power gates at R = 1000: above 0.9999 at true power 0.85 (0.967 at 0.80). M1 at R = 500: 0.988
per run at a true rate of 0.95, about 1 at the pilot's 1.0. M2 at R = 1000: about 1 at a true rate
of 0.05. Family-wise over the twelve size gates, four power gates and three mutation gates: 0.974 at
size 0.05 with the mutation rates at 0.95, 0.999 at the pilot's mutation rates.

**Primary phase.** As Part A: a sanity row of 1,000 fits of law `C` reporting the risk difference
at `t80` against its exact value −0.125039, with `Margins()` gates.

**Budget** (the declaration smoke's costs, study review n3). A fitted key with both readings
about 6 s single-threaded, an oracle key 1.3 s, an L1 key at `n = 8000` 57 s, a primary fit about
3 s: 16,000 fitted keys ≈ 26.7 CPU-h, 9,500 oracle keys ≈ 3.4 CPU-h, L1 ≈ 7.9 CPU-h, primary
≈ 0.8 CPU-h; about 39 CPU-h, two cloud runners at 4 cores each about 5 hours. P0 before it:
600 fits ≈ 1 CPU-h, up to about 3.4 CPU-h if every law falls back to 0.8.

**Registration.** `VERDICT_EVIDENCE` rows `censored_pit_local/survival` and
`censored_pit_local/censoring`, rung L2, with the scope literal of Part A's rows (`n_min` 2000,
ten-fold cross-fitting, the covariate count of the laws, `observed_share_range` from the passing named F
cells' observed shares; the O cells are not named in the tuple and do not enter it) and the study tuples `("survival-calibration-local", "F1/survival", "F2/survival",
"F3/survival", "D1/survival", "D2/survival")` and `("survival-calibration-local",
"F1/censoring", "F2/censoring", "F3/censoring", "D3/censoring", "D4/censoring")`, so each rule has a
passing size and power cell for both outcome families. The scope sentence states the measured sizes
(F and O) and the power on the declared interaction sizes, "measured at n = 2,000" with L1's
reading at 8,000 beside it (study review m4). The page quotes Part A's global rate beside the
local rate on D1 to D4, and calls a miss invisible to the global test only where the global
rate's Wilson upper limit is at most 0.10 (m3). The method-evidence page, `evidence.md` and the
validation grid rows.

**The nuisance standard** (`guide/science.md`). (1) The tool ships one learner, the default HGB
regressor of `local_calibration`, which is a learner a validation tool fits, not a nuisance learner
(decisions 2026-11-30). (2) The licence reads the tool's own regressor, never a nuisance learner;
the rows add no learner axis (Part A's `CalibrationScope` has none, `_interpretation.py:1684-1701`).
(3) The study's `CoxHazard("main")` fits are the laws' correct or deliberately wrong arms, and
nothing gates them as learners. (4) The docs (section 7) lead with the user owning the choice and
validation of their learners, and present the test as a tool for that.

### 5.1 Pilot

`rows/X131/pilot-b/pilot.py` (driver on Part A's study code), results in the same folder:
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
| 91 | INT55 (γ = 0.55), fitted | survival | 1.000 (4.06, 0.85); `permute_x` 0.011 | 0.022 | 0.022 |
| 33 | INTc (γ = 1), fitted | survival | 1.000 (5.03, 0.95) | 0.03 | 0.000 |
| 36 | CINTc (γ_c = 0.55), fitted | censoring | 0.944 (3.07, 1.09); `permute_x` 0.056 | 0.028 | 0.028 |

Readings: on true curves the split test's `t` is N(0, 1) to the pilot's precision (section 2.3);
on correctly specified cross-fitted Cox fits it is conservative (mean `t` below 0, section 2.4);
the omitted interactions that the global test cannot see are detected, and only by a regressor
that can learn an interaction (the linear control misses them); with the rows of `X` permuted the
detection disappears (`permute_x`, M2's control). Against 2.93 for power 0.90, the censoring
laws read mean `t` 3.07 to 3.31 (CINT, CINTc), informative and not saturated, while `INT55` reads
4.06 and is near saturation, so D2 carries the informative survival reading (section 5). `INT55c`
has no pilot reading yet; P0's 200-fit rule (section 5) settles it and confirms the others before
the declaration (`summary.txt`, `summary-2.txt`).

## 6. Plots and assessment

Part B adds no estimator, engine, target, estimand or option. It adds a report class, a function and
a plot path on an existing result class.

| operation | answer |
| --- | --- |
| `cleverly.plotting.calibration` | supported for a `LocalCalibration` and the tuple (section 4 item 7); `ax=` with the tuple, `regimen=`, `horizon=`, `cause=` and a reading with no table refused, `INVALID_DECLARATION` (section 1 item 8); unchanged for every other source |
| `local_calibration()` on another family | refused: `longitudinal` and `continuous_longitudinal` with `IMPLEMENTATION_GAP`, roadmap X131 (Part C); others `INVALID_DECLARATION` |
| other plots (`forest`, `curve`, `influence`, `overlap`, `weights`, `balance`, `learners`, `repeats`, `bootstrap`, `confounding`, `notes`, `sensitivity`, `targeting`, `zipper`) | unchanged: none accepts or reads a `LocalCalibration`, and the result they read is unchanged |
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
- `docs/technical-reference/nuisance-learners.md`, "Checks of one fit's learners": the section
  keeps its lead that the user picks and validates their own learners; the local test is presented
  as a tool for that, with the global test's blind spot as the reason to run it.
- `docs/technical-reference/validation-methods.md` (`:578`, the censored PIT pointer): the local
  test beside it.
- `docs/technical-reference/index.md` (`:65`): the evidence column names the new study at
  registration.
- `docs/api/methods.md` (`:117-132`) and `docs/api/object-index.rst` (`:151-153`): the new public
  names; `docs/api/plotting.md` (`:139`): the `calibration` sources.
- `cleverly.plotting.calibration` docstring.
- The method-evidence page `survival-calibration-local.md`, `evidence.md`, the grid rows, at
  registration.
- `python -m tests.docs_impact --worktree` decides the rest.

## 8. Order of work

1. Plan review and remediation until clean.
2. Implementation on cleverly-tmle `claude/project-thread-a3gr5k`, implementation review and
   remediation.
3. Pilot P0 (the interaction sizes, one cloud runner) and its reading; declaration, design test,
   study design review, runner brief; runs (two cloud runners); reading.
4. Registration, docs review, PR, merge. Then Part C's plan.

No dependency on an open row.

## 9. Open questions

- **Q1. Run it inside `nuisance_models()` (and so `assess()`)? Settled: no.** It fits twenty
  regressions (about 2.2 s at n = 2000; about 20 s single-threaded at 100,000 rows and 100
  covariates, from one HGB fit at 50,000 × 100), while `nuisance_models()` reads stored arrays only.
  The scope's "readings go into `nuisance_models()` first" was written for the storage-only global
  test; scope.md records that Part B ships a separate call. X130's `learners()` can call it when it
  reaches this family.
- **Q2. Default regressor. Settled:** the fixed HGB of section 1 item 5 with early stopping off:
  tabular, fast at scale, learns interactions (the pilot's linear control misses the omitted
  interaction entirely). A random forest (Zhao's choice) is slower at 100k rows. The verdict is
  licensed for the default only, because the fitted-curve effect (2.4) may depend on the
  regressor's flexibility.
- **Q3. Split fraction. Settled:** half, the default Kim and Ramdas's power results back for their
  mean and covariance tests (Theorems 2.6, 3.2); with a learned regression a larger training half
  improves `r̂`, so half is a default, not an optimum here.
- **Q4. `seed` default. Settled:** derived from the fit's `random_state` so a reading is
  reproducible from a saved result; a fit with `random_state=None` is still
  reproducible (the engine records its resolved seed), the reading records its root `seed`, and a
  result with no estimator withholds the test.
