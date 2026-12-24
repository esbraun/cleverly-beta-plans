# X133 plan: falsification test of the product-rate condition

Rev 1, 2026-12-24

Code anchors are cleverly-tmle `eccc61e2`. Scope: `rows/X133/scope.md`. Pilot: `rows/X133/pilot.py`
(self-contained; its tables are in 2a).

## 0. Sources read

| source | read | what it gives |
| --- | --- | --- |
| Liu, Mukherjee and Robins, arXiv 2306.10590v4 ("LMR") | in full, from the TeX source, 2026-12-24 | the null `H0,CS(δ)`, Prop. 3.1, Thm. 3.1 (bias and variance of the third-order statistic, `k log k = o(n)`), eq. (3.7) the test, Thm. 3.2 its level, sec. 4 (order-m tests and early stopping, for the different null `H0,k(δ)`), sec. 5 (simulations), Remark 5.1 (`Σ̂` from the estimation sample) |
| Liu, Mukherjee and Robins 2020, arXiv 1904.04276 | in full, from the TeX source, 2026-12-24 | theory for a **known** `Σ_k` only; that `H0,CS` implies `H0,k` for every `k`; the coverage a given `δ` corresponds to. For an unknown `Σ_k` its discussion says there are no theoretical guarantees, so it adds nothing to LMR here |
| Efron and Stein 1981 (Ann. Statist. 9:586) | **not read**; known from general knowledge | the jackknife variance is biased upward for a symmetric statistic. Used as motivation in 2.3, not as the proof; the implementer reads it before the docs cite it |

**Erratum in LMR.** The displayed form of `IF22→33,k` in the main text adds the third-order term. The
appendix's definition and sec. 4's general formula carry `(−1)^j`, which subtracts it. Subtracting is right:
the mean of the statistic given the training rows is `β_b'(2Σ̂⁻¹ − Σ̂⁻¹ΣΣ̂⁻¹)β_p`, and
`2Σ̂⁻¹ − Σ̂⁻¹ΣΣ̂⁻¹ − Σ⁻¹ = −(Σ̂⁻¹ − Σ⁻¹)Σ(Σ̂⁻¹ − Σ⁻¹)`, which is second order in the error of `Σ̂`. With a
plus sign the error is first order. Test W1 holds the sign.

## 1. Scope

**Ships.** `result.diagnostics.product_rate(delta=..., ...)` and the function
`cleverly.validation.product_rate_test`. On a cross-fitted point `TMLE` fit it tests whether the
Cauchy-Schwarz product of the two nuisance errors is at most `delta` standard errors of the estimate. It
makes no refit. It prints a rejection or a non-rejection, never adequacy: `passed` is `False` or `None`.

Covered:

- `TMLE` with `cross_fit=True`: stacked, `cv_evaluation=True` and `targeting_scheme="fold"` alike,
  because all of them start from the same out-of-fold fits;
- binary and categorical treatments; arm means, the ATE and each arm contrast the fit reports on the
  difference scale;
- missing outcomes and a missing treatment, by the indicator reduction in 2.1;
- `repeats=R`: the first draw, against that draw's own SE (2.5).

**Refused.** Every text names what is missing. `{what}` is `product_rate()`.

| request | code | text |
| --- | --- | --- |
| `AdaptiveIPTW` | `API_REDIRECTION` | "{what} refuses an adaptive_iptw fit: the test covers TMLE estimators only." Alternative: "Fit the same estimand with TMLE." |
| `riesz_tmle` | `IMPLEMENTATION_GAP`, X133 | "{what} refuses a riesz_tmle fit: the test is built on inverse arm probabilities, and this fit learned a representer instead. The product of its two errors has no projection built here." |
| `CTMLE`, `DRTMLE` | `IMPLEMENTATION_GAP`, X133 | "{what} refuses a {method} fit: its interval does not rest on the product of the two initial errors alone. {A collaborative propensity is selected on the outcome rows it is read on. / The extra targeting steps of DR-TMLE replace the product-rate condition by conditions on reduced regressions.} No derivation covers that." |
| in-sample fit | `INVALID_DECLARATION` | "{what} needs out-of-fold nuisances: its level is conditional on the training rows, and this fit predicted the rows it was trained on. Refit with cross_fit=True." |
| weights, two-phase, case-control, replicate weights | `IMPLEMENTATION_GAP`, X133 | "{what} refuses a weighted fit: the third-order statistic and its variance are derived for equally weighted independent rows." |
| `id=` clusters | `IMPLEMENTATION_GAP`, X133 | "{what} refuses a clustered fit: the statistic averages over triples of independent rows, and rows of one cluster are dependent." |
| `rr`, `or`, their logs, `att`, `atc`, population-intervention, learned rules, regimes, policies, tilts, MSM projections, strata, `ey_obs` | `IMPLEMENTATION_GAP`, X133 | "{what} reads arm means and their differences. {alias} has another remainder, which this test does not bound." Alternative: name the reported alias it can read, if any |
| intermediate (controlled direct effect) | `IMPLEMENTATION_GAP`, X133 | same, naming the third factor of its denominator |
| continuous or vector treatment | `IMPLEMENTATION_GAP`, X133 | "{what} reads the probability of a treatment arm, and a continuous treatment has none." |
| known propensity, complete outcomes and treatment | `INVALID_DECLARATION` | "The treatment probabilities are declared, so the product of the two errors is zero by design and there is nothing to test." |
| every other result family | `IMPLEMENTATION_GAP`, X133 (`API_REDIRECTION` for `snmm`, as `learners()`) | "{what} covers point TMLE fits. The remainder of a {family} fit is a sequential or different product, and no source read covers it." |
| `delta` missing, non-finite or ≤ 0; `alpha` outside (0, 0.5) | `ValueError`/`TypeError` | states the accepted range |

A fit with known treatment probabilities and *estimated* missingness runs, because its denominator is estimated.

**Dropped from the scope file, with reasons.** Sec. 4's early-stopping budget serves `H0,k(δ)`, the null
about one projection. This row tests only `H0,CS(δ)`, for which LMR need order 3 and no stopping rule.
Wavelets are replaced by B-splines, which the scope allows. The method is `diagnostics.product_rate`,
not a check inside `learners()`: `learners()` has no argument for a declared `delta`, and every check there
is about one learner, while this one reads the product.

**Out of scope.** Modified treatment policies (a later extension), sequential products, any claim that a
non-rejected fit is fine.

## 2. Theory

### 2.1 The null

Fix an arm `a`. Let `R = 1{A = a}` times the indicators that the treatment and the outcome were recorded,
`e(w) = P(R = 1 | w)`, `p = 1/e`, `b(w) = E[Y | R = 1, w]`. Let `b̂_v`, `p̂_v` be the fold-`v` predictions,
`p̂_v` being one over the **bounded** denominator the fit divides by, so truncation error counts as nuisance
error. The one-step remainder of fold `v`, given its training rows, is

`rem_v = E[(p̂_v − p)(b − b̂_v) e]`, so `|rem_v| ≤ CS_v = {E[e(b̂_v − b)²] E[e(p̂_v − p)²]}^{1/2}`.

This is LMR's setting with `S_bp = R`, `λ = e`. For a contrast `Σ_a s_a E Y(a)`, `s_a = ±1`, `rem_v` is the
signed sum and `CS_v = Σ_a CS_{v,a}`. With fold weights `w_v` (`n_v/n`, or `1/K` under `cv_evaluation=True`) the null is

**H0(δ): `Σ_v w_v CS_v ≤ δ · SE`**, `SE` the standard error the fit reports.

A missing outcome or treatment changes only `R` and `p̂`, so it is an indicator reduction. The known-propensity
refusal follows from `p̂ = p`.

### 2.2 Why the initial fits, and what this says about the TMLE (gate 2, first question)

The scope says targeting changes the remainder by `O_P(n^{-1/2})‖ĝ − g‖`. That is **not right in general**. The
fluctuation coefficient solves a score equation whose mean at `ε = 0` is `E[e p̂ (b − b̂)]`, so
`ε = O_P(n^{-1/2}) + O(‖b̂ − b‖)`. The change in the remainder is therefore up to the order of the product itself.

What does hold: `b̂*` differs from `b̂` by at most `C|ε|` (bounded denominators; the logistic link has slope at
most 1/4 on the scaled outcome), so by Cauchy-Schwarz

`|rem_v*| ≤ (‖b̂_v − b‖_e + C|ε|)·‖p̂_v − p‖_e ≤ C' CS_v + O_P(n^{-1/2})‖p̂_v − p‖_e`.

So the condition that makes the TMLE's remainder negligible is the condition on the **initial** product, the
same as for the one-step. `H0(δ)` is a statement about that product, and it is what the test falsifies. The
following is **not** claimed, and the docs say so: that the TMLE's own bias exceeds `delta` SE after a
rejection, or that its interval undercovers. In the pilot's law the two are close (TMLE bias 1.95 SE against a
projected bias of 2.13 SE at `n = 50,000`), but nothing guarantees it.

Rejected alternative: test the targeted fit `b̂*` directly. Its `ε` is fitted on the rows of every fold,
including the one the statistic averages over, so LMR's conditioning on the training rows fails.

### 2.3 One fold's statistic

Drop `v`. For rows `i` of the fold, `z_i = z(W_i)` a dictionary of length `k` fixed by the training rows,
`x_i = R_i(b̂(W_i) − Y_i)`, `c_i = R_i p̂(W_i) − 1`, and `Σ̂` the mean of `R z z'` over the **training** rows. Then
`E[x | W] = e(b̂ − b)`, `E[c | W] = e(p̂ − p)`, and

`T = mean over distinct (i, j, l) of x_i z_i' [2Σ̂⁻¹ − Σ̂⁻¹ R_l z_l z_l' Σ̂⁻¹] z_j c_j`

estimates the projection of `−rem` on the dictionary, whose absolute value is at most `CS` for every dictionary
(LMR, sec. 2). The reported "projected bias" is `−T` on the outcome's scale. For a contrast the kernel is the signed sum over arms and
there is one statistic, one variance and one normal limit; `|T's target| ≤ Σ_a CS_a` is the triangle
inequality. **This settles gate 2's third question.**

**Variance.** The square of `ŝ` is the delete-one jackknife of `T` as a third-order U-statistic, in closed form
at `O(n k²)` cost with no random draws. The plug-in variance over-rejects (one-sided rate up to 0.058 at nominal 0.025
in the pilot). Subtracting the jackknife's known excess for the degenerate part held on ordinary inputs but gave
0.059 on rare treatment with `k` large (2a.3). The raw jackknife stays below or near nominal
everywhere tried. It is consistent when the linear part dominates and at most doubles the degenerate part, so
its asymptotic error is on the conservative side.

**Normality at the boundary.** LMR need `k → ∞`. For a fixed `k` the boundary is still safe: there
`‖b̂ − b‖·‖p̂ − p‖` is of order `n^{-1/2}`, so the larger error is at least of order `n^{-1/4}` and the
linear part of `T` has SD of order at least `n^{-3/4}`, against `√k/n` for the degenerate part. When both
errors are smaller, `T` is not normal but its SD is `O(√k/n)`, far below `δ·SE`, so the test does not reject.

**Dictionary regularity.** LMR's Condition SW: eigenvalues of `Σ_k` bounded away from 0 and infinity, `z'z ≤ Bk`,
bounded data, `k log k = o(n)`. The default dictionary satisfies it under overlap and a density bounded away
from zero. Outcomes need not be bounded in practice; 2a.3 tries lognormal noise.

### 2.4 Combining the folds (gate 2, second question)

LMR prove the level for one estimation/training split. Given its own training rows each fold has
`(T_v − E[T_v | train_v])/ŝ_v → N(0, 1)` one fold at a time. The `K` errors are **not** jointly
independent: every training set contains the other folds' evaluation rows.

**Rule.** Reject when `|Σ_v w_v T_v| > δ·SE + z_{α/(2K)} Σ_v w_v ŝ_v`.

**Proof.** Under `H0(δ)` the centring terms add to at most `δ·SE`. If the upper event holds then
`Σ_v w_v ŝ_v (Z_v − z_{α/(2K)}) > 0`, so some `Z_v > z_{α/(2K)}`. By the union bound its limiting probability is at
most `K·α/(2K) = α/2`; the lower event is the same, and `K` is fixed. The proof uses only each fold's own limit. It allows any
dependence between folds and random `ŝ_v`. The error of the reported `SE` is `O_P(n^{-1})`, below `ŝ_v`.

**Options rejected.**

- *Quadrature*, `z_{α/2}(Σ w_v² ŝ_v²)^{1/2}`. Needs the fold errors to be uncorrelated in the limit. For a
  `k`-nearest-neighbour fit dominated by noise, two neighbouring rows in different folds move each
  other's predictions, and the summed covariance has the order of the variance. A learner-stability condition would be needed that the test
  cannot check, which is what "assumption-lean" rules out. The report does not print it.
- *Expected-shortfall value* `φ(z_{α/2})/(α/2) = 2.338` for every `K`. Smaller than `z_{α/(2K)}` from
  `K = 3`, but its proof needs the ratios of the `ŝ_v` to settle to constants, a condition on the learners.
- *A normal limit for the sum, with a variance bound over fold interactions.* Needs each nuisance error to be additive over the training folds.

**Cost of the rule.** `Σ w_v ŝ_v` grows like `√K` relative to quadrature, so power falls fast with `K` (2a.1). The
report prints the threshold, and the docs tell users to fit with `n_folds=2`, LMR's own design, when they
want this test.

### 2.5 Other choices

- **`delta`** has no default. It is the bias the user would tolerate, in SEs. The docs give the coverage a bias of
  exactly `δ` SE leaves a 95% interval: 0.92 at 0.5, 0.88 at 0.75, 0.83 at 1.
- **Repeats.** The first draw is fixed before the data are seen, so reading it needs no correction. The reading uses
  `result.nuisance` and that draw's own SE (`RepeatFit.inference[alias].se`, `_nuisance.py:1207`), and says
  "first of R draws". Reading all draws would add another union bound.
- **Scale.** `b̂` and `Y` are on the fit's [0, 1] scale; `T`, `ŝ` are multiplied by the outcome range before
  they meet the reported SE.
- **Default dictionary**, chosen per fold from training rows only. `m` is the smallest arm's share of recorded rows in the
  training rows times the fold's size. The budget is `k_max = floor(m/(log m)²)`, LMR's sec. 5 order. For each
  covariate with more than 4 distinct values: `q` cubic B-spline columns with knots at training quantiles, evaluated after
  clipping to the training range; for the others, one linear column. `q` is the largest value from 4 to 10 that fits
  the budget; if none fits, every covariate enters linearly; if that does not fit either, the covariates with the largest
  sum of absolute standardized training-row associations with `R` and `Y`. Columns that are
  collinear within any arm's training rows are dropped by a pivoted QR (relative tolerance 1e-8). With `m < 14` (`k_max` below 2) the call refuses with `INVALID_DECLARATION`: "too few rows of arm {a} per fold".
  Nothing may read the residuals of another fold's fit, because those fits trained on this fold's rows.
- **User dictionary.** `basis=` takes a `cleverly.bases` basis that `check_basis` accepts
  (`bases.py:1633`). `k log k > m` raises `ValueError`, as the theory needs `k log k` small against `m`; between the
  budget and that limit the reading says so.
- **Multiplicity.** One call is one test at level `alpha`. The docs say several `delta`, `basis` or alias values are several tests.

**Linear-remainder verdict:** not applicable. The row ships no interval and no new regression on an estimated index.

## 2a. Early challenge

### 1. Can it work at all?

Gate 1: `python pilot.py power 0 20`, ATE, five covariates, 95% TMLE intervals, `δ` as shown, 80 draws (24 at
50,000). "Threshold" is the mean of `δ + z Σ w ŝ/SE` at `δ = 0.75`, in SEs: the bias the test needs to see. "Independent"
is the rejected quadrature rule at `δ = 0.75`, the nearest thing to a version that need not pay for dependence.

| nuisances | n | folds | k | TMLE bias/SE | coverage | CS/SE | threshold | reject δ = 0.5 | 0.75 | 1 | independent |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| correct | 5,000 | 2 | 21 | 0.13 | 0.96 | 0.34 | 1.29 | 0 | 0 | 0 | 0 |
| ridge 0.02 | 5,000 | 2 | 21 | 1.46 | 0.72 | 2.01 | 1.59 | 0.59 | 0.07 | 0 | 0.69 |
| kNN, 2√n | 5,000 | 2 | 21 | 2.47 | 0.28 | 4.18 | 1.92 | 1 | 0.86 | 0.61 | 1 |
| kNN, 4√n | 5,000 | 2 | 21 | 3.58 | 0.03 | 5.14 | 2.10 | 1 | 1 | 1 | 1 |
| ridge 0.05 | 5,000 | 2 | 21 | 3.64 | 0.01 | 4.65 | 1.90 | 1 | 1 | 1 | 1 |
| ridge 0.05 | 5,000 | 5 | 6 | 3.43 | 0.05 | 4.62 | 2.72 | 1 | 1 | 1 | 1 |
| kNN, 4√n | 5,000 | 5 | 21 | 2.95 | 0.15 | 4.54 | 3.32 | 0.45 | 0.19 | 0.05 | 1 |
| correct | 5,000 | 10 | 6 | 0.14 | 0.94 | 0.18 | 2.38 | 0 | 0 | 0 | 0 |
| ridge 0.05 | 5,000 | 10 | 6 | 3.66 | 0.04 | 4.62 | 4.00 | 0.01 | 0 | 0 | 1 |
| kNN, 4√n | 5,000 | 10 | 6 | 3.07 | 0.14 | 4.34 | 3.72 | 0 | 0 | 0 | 0.55 |
| ridge 0.1 | 5,000 | 10 | 6 | 5.93 | 0.00 | 7.33 | 4.71 | 1 | 0.99 | 0.94 | 1 |
| correct | 50,000 | 10 | 21 | −0.21 | 0.96 | 0.06 | 1.68 | 0 | 0 | 0 | 0 |
| ridge 0.011 | 50,000 | 2 | 21 | 1.59 | 0.58 | 2.74 | 1.24 | 1 | 1 | 1 | 1 |
| ridge 0.011 | 50,000 | 10 | 21 | 1.61 | 0.58 | 2.71 | 2.36 | 0.08 | 0 | 0 | 1 |
| kNN, 4√n (8 draws) | 50,000 | 2 | 21 | 5.38 | | 8.64 | 1.72 | | 1 | | |

**Answer: yes with two folds, hardly with the default ten.** At `K = 2` the test finds bias of about 2 to 2.5 SE at
`n = 5,000` and 1.6 SE at `n = 50,000`, where the interval's coverage is 0.3 to 0.6. At `K = 10` it needs about 4 SE and
2.4 SE. The knowing version (independent folds) shows the loss is the price of 2.4's guarantee, not of the
statistic. The row ships for this use, states the threshold in every report, and recommends `n_folds=2`; below `n = 5,000` the docs
say to expect little power.

### 2. Which routes reach the code?

| route | answer |
| --- | --- |
| folds, `K = 2` to many; unequal sizes | covered: `w_v = n_v/n`; W5 uses unequal folds |
| `cv_evaluation=True` (equal fold weights in the report) | covered: the null is on the same fits; `w_v = 1/K`, as in the report; W5 |
| `targeting_scheme="fold"` | covered, same fits; W5 |
| repeats | covered, first draw and its own SE; W6 |
| clusters, weights, sampling designs, replicate weights | refused; T-refuse |
| refits, retargets (`retarget`, truncation curve) | a retargeted result carries its own bounds; the test reads that result's recorded `g_bounds`; W7 |
| stored copies (`save`/`load`) | covered: reads stored arrays only, never the estimator; W8 |
| contrasts, categorical arms, `reference_arm` | covered; W3 |
| missing outcome, missing treatment | covered through `composite_mechanism`; W4 |
| known treatment probabilities | refused when complete; runs with estimated missingness; W4 |
| screened treatment model (`screen_treatment`) | untouched: the screen runs inside each training set (`_nuisance.py:2176`) |
| outcome scaler learned from the whole sample | untouched: two order statistics of `Y`; same dependence the fit's own analysis ignores |
| empty cells: an arm absent from a fold's evaluation rows | `x` and `c` are defined; covered while the training rows hold the arm; W9 |
| singular `Σ̂` | collinear columns dropped from training rows; the intercept always stays; W9 |
| unconverged nuisance fits | untouched: predictions are read as they are, and a poor fit is what the test looks for |
| zero jackknife variance, zero SE | `INVALID_DECLARATION`, "the reading has no spread"; W9 |

### 3. Which input would break the rule?

`python pilot.py level 0 18`: one fold's `T` exactly at the null boundary (`CS = 0.75 SE`), nuisance errors
proportional and inside the dictionary's span, so LMR's inequality is an equality. The rates are one-sided. The
combined rule rejects far less often, because all folds would have to err together.

| input | rows per fold | folds | smallest arm per fold | k | rate at 0.025 | rate at 0.025/K |
| --- | --- | --- | --- | --- | --- | --- |
| plain | 250 to 2,500 | 2 to 10 | 125 to 1,250 | 6 to 21 | 0.004 to 0.009 | 0.0000 to 0.004 |
| plain | 5,000 | 10 | 2,501 | 41 | 0.004 | 0.0006 |
| 20 covariates | 500 | 10 | 250 | 21 | 0.004 | 0.0000 |
| lognormal noise, bias of either sign | 500 | 10 | 250 | 7 | 0.004, 0.008 | 0.0002, 0.0004 |
| lognormal, negative bias | 2,500 | 2 | 1,250 | 22 | 0.008 | 0.003 |
| binary covariates, one at 5% | 500 | 10 | 225 | 15 | 0.005 | 0.0001 |
| propensity error 20 times the outcome error | 500 | 10 | 250 | 21 | 0.012 | 0.0005 |
| outcome error 20 times the propensity error | 500 | 10 | 250 | 21 | 0.019 | 0.0016 |
| rare treatment | 500 | 10 | 31 | 6 | 0.017 | 0.0019 |
| **rare treatment** | 2,500 | 2 | 153 | 6 | **0.030** | **0.0161** |
| **rare treatment** | 2,500 | 2 | 144 | 7 | 0.024 | **0.0138** |
| rare, `k` four times the budget, bias of either sign | 2,500 | 2 | 149 | 22 | 0.005, 0.004 | 0.0018, 0.0016 |
| rare, `k log k = 0.84 m` | 1,000 | 5 | 111 | 28 | 0.003 | 0.0000 |

Nominal at `0.025/K` is 0.0125 for two folds and 0.0025 for ten. **Hardest input: about 150 treated rows per
fold**, 0.016 against 0.0125. The combined rule needs the average of both folds to pass, so its size stays well
under 0.05, and L5 gates that. Rejected on the way: the plug-in variance (0.058 at 0.025) and the
excess-corrected jackknife (0.059 on "rare, `k` four times the budget").

### 4. What ends the row?

- The combination proof in 2.4 or the TMLE argument in 2.2 is wrong and has no repair that keeps an assumption-lean claim.
- A reviewer shows a law inside the null, with overlap and `k` within the default budget, where the combined rule rejects more than `alpha`, and no
  change of variance or budget repairs it.
- Eric judges a test that needs two folds and about `n = 5,000` not worth its place (question 9.1).

## 3. Code

| file | change |
| --- | --- |
| `src/cleverly/validation/_product_rate.py` (new) | `product_rate_test(result, estimand=None, *, delta, alpha=0.05, basis=None) -> ProductRateTest`; `_third_order(Z, arms)` (the closed form of `pilot.py`, with `solve` on a Cholesky factor); `_default_dictionary`, `_critical(alpha, K)`; the frozen result class |
| `src/cleverly/validation/_product_rate_refusals.py` (new) | `product_rate_refusal(result, what, estimand=None)` answers for the call and the capability row, as `_learner_refusals.py:100` does; `family_refusal` for the static rows |
| `src/cleverly/assessment.py` | `_product_rate_rows()` beside `_learners_rows` (:1279), one row per family, `execution` a stored-arrays read, `cost="cheap"`, deterministic, `requires_arguments=("delta",)` (:1330), so `run_all` and `assess` run it only when given `delta`; the point row resolved for the fit where `learners` is (:1640) and passed through the effect-curve resolver (:1496); `DiagnosticsFacade.product_rate` beside `learners` (:4815); `_routed_callable` (:3754); `_product_rate_item` (:5684, :6255): `WARNING` on a rejection, `COMPLETED` otherwise |
| `src/cleverly/_exposure_ranking_assessment.py` | the per-candidate composer method, as `learners` (:853) |
| `src/cleverly/validation/__init__.py`, `_summary/_learners.py`, `_summary/vocabulary.py` | exports, summary, words |

**Inputs read.** `result.nuisance.outcome` (counterfactual arm predictions, scaled), `scaler`, `folds.assignment`
(`crossfit.py:400`), and the denominators from `composite_mechanism(nuisance, config.g_bounds,
config.missingness_bound)` (`estimators/composite.py:232`), which its docstring says equals the shipped `gπ`
bit for bit without a missing treatment. `R` comes from `treatment_arms` (`base.py:2719`), `data.observed` and `data.treatment_recorded`.
Covariates are the outcome model's and treatment model's union. The SE is the alias's reported `std_error`,
or the first draw's.

**`ProductRateTest` fields:** `estimand`, `delta`, `alpha`, `rejected: bool`, `projected_bias` (`−Σ w T`), `se`, `ratio`
(`|Σ w T|/se`), `threshold`, `critical_value`, `folds` (per fold: rows, smallest arm, `k`, `T`, `ŝ`), `terms`,
`basis_kind`, `repeats`, `passed` (`False` when rejected, else `None`), `to_frame()`, `summary()`.

**Words.** Rejected: "Rejected at alpha = 0.05: the projected product of the nuisance errors is {ratio} SE, over the
{threshold} SE this test needs. The product-rate argument for this interval, with delta = {δ}, is falsified. This does not show how far
the interval's coverage is off." Not rejected: "Not rejected. This is not evidence that the interval is valid: with {K} folds the
test needs a projected bias of about {threshold} SE to reject." With `K > 2` it adds "Fewer folds give this
test more power; n_folds=2 gives the most."

## 4. Tests

`tests/unit/test_product_rate.py` (library tier), each with a mutation that fails:

| id | witness | catches |
| --- | --- | --- |
| W1 | `_third_order` against brute force over all distinct triples, and the jackknife against `n` recomputed leave-one-outs, at `n = 9`, two arms (pilot `exact`: equal to 1e-15) | plus sign of the third-order term, a missing distinct-index correction, a wrong jackknife factor |
| W2 | exact finite law: the conditional mean of `T` given `Σ̂` equals `β_b'(2M − MΣM)β_p`, by enumeration, with `Σ̂ ≠ Σ` | `Σ̂` from the wrong arm, `R_l` dropped from the middle term |
| W3 | a three-arm fit with nonzero products in two arms: contrast `T` equals the signed sum; swapping a sign moves it by twice the arm's value; `reference_arm` changed | arm sign, arm column, reference arm |
| W4 | missing outcome, and missing outcome plus treatment: `c` has mean zero at the true `p` and not when one factor is dropped; known propensity with estimated missingness runs | a dropped indicator or denominator |
| W5 | unequal folds and the three cross-fit constructions; `Σ̂_v` changes when a training row is moved and not when an evaluation row's covariate is | fold weights, `Σ̂` or knots read from evaluation rows |
| W6 | `repeats=3`: equal to the reading of a `repeats=1` fit at the first draw's seed | the median SE paired with one draw |
| W7 | a retarget with a tighter bound changes `p̂` | recorded bounds ignored |
| W8 | save, load, same numbers, with no estimator call | a refit |
| W9 | an arm absent from a fold; a duplicated and a constant covariate; a constant outcome; `m < 14` | singular solve, silent NaN |
| W10 | `_critical`: `z_{α/(2K)}` for `K = 2, 10`; the decision at a hand-made `T` just above and below | a missing `K` or a one-sided α |
| W11 | outcome in units 1,000 times larger: same `ratio`, `projected_bias` 1,000 times larger | the outcome scale |
| W12 | the statement never says adequate or valid; `passed` is never `True` | wording |
| T-refuse | each row of section 1, by code, text and roadmap id; the capability row equals the raise | drift between row and raise |

Extended: `test_refusal_codes.py`, `test_capability_row_sweep.py` and `test_sweep_coverage.py` (new operation on every existing
kind), `test_assessment_cache_budget.py`, a summary fixture, `tests/tiers.py`, `tests/docs_map.py`
(the "post-fit assessment" area, :655), API index tests.

## 5. Study

One gated study, `product-rate-test` (`tests/studies/product_rate_test.py`, `_product_rate_laws.py`,
`product_rate_test_properties.py`, `tests/canonical/product_rate_test/`), modelled on
`tests/studies/inverse_weight_calibration.py`. It runs the public call on real `TMLE` fits. It validates the test, not a learner.

**Boundary law.** Three uniform covariates, `g` logistic with values in about [0.3, 0.7], normal outcome, `δ = 0.75`,
`α = 0.05`. The declared learners are fixed functions: `b̂ = b + t h`, `1/ĝ = 1/g + t h` with `h` linear in `W1`, so the errors
are proportional and in the span (LMR's eq. (1.5) holds with equality); `t² E[g h²] = δ·SE_n`, `SE_n` the SD of
the influence curve at the perturbed nuisances over `√n`, computed by quadrature in the design test. Through a user dictionary
that contains `h` and, for the ATE, `1/(1−ĝ) − 1/(1−g)`. In the ATE law arm 0's outcome error is minus a constant times
that second function, so both arms add and `CS_1 + CS_0 = δ·SE_n`.

| cell | law, estimand | n | K | R | read | gate | expected |
| --- | --- | --- | --- | --- | --- | --- | --- |
| L1 | boundary, arm mean | 5,000; 50,000 | 2 | 8,000 | fold 1's upper tail at 0.0125 | upper bound ≤ 0.01875 | 0.003 to 0.010 |
| L2 | boundary, arm mean | 5,000; 50,000 | 10 | 16,000; 8,000 | fold 1's upper tail at 0.0025 | upper bound ≤ 0.00375 | 0.0001 to 0.0010 |
| L3 | boundary, ATE, both arms | 5,000; 50,000 | 2 | 8,000 | as L1 | as L1 | as L1 |
| L4 | boundary, ATE, 25% missing outcomes | 5,000 | 2 | 8,000 | as L1 | as L1 | as L1 |
| C1 to C4 | the same fits | as L1 to L4 | | | the shipped decision | upper bound ≤ 0.05 | near 0 |
| L5 | boundary, 6% treated | 5,000 | 2 | 8,000 | the shipped decision | upper bound ≤ 0.05 | ≤ 0.01; fold tail reported, about 0.016 |
| M1 | the fits of L1 and L3, `critical_value` set to 0 | | | | the mutated decision | lower bound ≥ 0.40 | 0.45 to 0.50 |
| N1 | correct parametric learners, ATE | 5,000; 50,000 | 2, 10 | 1,000 | the shipped decision | upper bound ≤ 0.05 | 0 |
| P1 | kNN with `4√n` neighbours, ATE, default dictionary | 5,000; 50,000 | 2 | 400; 200 | the shipped decision, `δ = 0.75` | lower bound ≥ 0.80 | 1.00 |
| D1 | the fits of L1, not gated | | | | `Σ̂` from the evaluation fold; the third-order term dropped; the plus sign | reported | |
| D2 | the fits of P1, and P1 at `K = 5, 10`, not gated | 5,000 | 2, 5, 10 | 400 | power, TMLE bias/SE and coverage, for the docs | reported | |

Bounds are one-sided 99% Clopper-Pearson. The scope expected the correct test to reject at `α/2` on the
boundary. Under 2.4 the combined rule is far below that, so a combined rate alone would say little: **the fold-tail gates L1 to L4 are the
real test of the level**, since the union bound rests on them. Their ceiling is 1.5 times nominal, the ratio
`inverse-weight-calibration` used for its redraw reference. Read on one fold per fit, so draws are independent.

**Sizing.** An L1 cell passes with at most 122 rejections in 8,000: probability 0.986 at a true rate of exactly nominal and above 0.9999 at 0.009. An
L2 cell of 8,000 passes with at most 17: 0.990 at 0.0012 and above 0.9999 at 0.0006; the 16,000 cell passes with at most 42, above 0.9999
at 0.0012. At `n = 50,000` the tail should move toward nominal, so the design test
sizes every cell on a 2,000-draw pilot of its own law (seeds apart) and must give a joint pass probability
of at least 0.90 before the declaration; with the pilot's current rates the product is above 0.97. If the L2 pilot at 50,000 is nearer nominal, `R` goes up,
not the ceiling.

**Red cells.** A red L1 to L4 or L5 means the shipped level claim is false: stop, diagnose, no registration. A red M1
means the boundary law is not at the boundary. A red P1 withdraws the power sentence in the docs. No cell may be reclassified as reporting.

**Comparator.** None. No maintained implementation of LMR's test was found; the paper's simulation code is not a package. This blocks
nothing (`docs/architecture-invariants.md`, "Theory and comparators").

**Budget.** From the pilot's timings: boundary fits about 0.3 s at 5,000 and 2 s at 50,000; kNN about 2 s and 35 s. Total about
23 core-hours, one cloud runner for about 6 hours on 4 cores. The brief is written after the smoke.

**Existing studies.** None sits on a changed path: no estimator, SE or label changes.

## 6. Plots and assessment

Adds one diagnostic operation, `product_rate`, and one result class, `ProductRateTest`. No estimator, engine, target family, estimand, option of a fit or support-key value, so **no new
kind in `KINDS`** and no entry in the plot matrix.

- Capability sweep: every existing kind gets the `product_rate` row, available on cross-fitted unweighted unclustered point `TMLE` kinds and refused with section 1's code elsewhere.
- `run_all`, `assess`, `validate_result`: skipped with "needs delta" unless `arguments={"product_rate": {"delta": ...}}`; not in `VALIDATION_OPERATIONS`.
- Public plots in `cleverly.plotting`: unchanged, since none reads this result. `ProductRateTest` has no `plot()`: it is one number against one threshold.
- `refute`, `learners`, sensitivity operations: unchanged; none reads the new result, and it changes no fit.

## 7. Docs

| page | change |
| --- | --- |
| `docs/technical-reference/validation-methods.md` | section "Product-rate test" after "Inverse-weight calibration" (:820): null, statistic, fold rule with its proof, LMR's sign erratum, limits; the row in "Which operations each result family runs" (:1118) |
| `docs/user-guide/assessment.md` | how to run it, the `delta` table, why to fit with two folds, what each answer means |
| `docs/user-guide/methods-learners.md` | one pointer beside the other learner tools: users pick and validate learners |
| `docs/technical-reference/method-evidence/product-rate-test.md`, `validation-grid.md`, `evidence.md`, `index.md` | the study |
| `docs/technical-reference/scope-and-refusals.md`, `docs/user-guide/capabilities.md` | the refusals and the row |
| `docs/api/sensitivity-validation.md`, `results-assessment.md`, `object-index.rst` | API |
| `docs/roadmap.md` | a section X133 for what stays refused (weights, clusters, CTMLE and DRTMLE, ratio and conditional targets, sequential products), because gap refusals cite it. The delivered part goes to `roadmap-delivered.md` |
| release notes, references page | the operation; both LMR papers |

The abstract of LMR says that no assumption-lean test of this kind can be consistent. The user guide says so in its first paragraph on the test.

## 8. Order of work

1. This plan's review, then the independent challenge, both closed. No library code before that.
2. `_product_rate.py` with W1 to W3, W10; refusals and wiring with T-refuse and the sweeps; the rest of the tests.
3. Study module, design test, pilot; docs.
4. Implementation review, then the independent review of the finished change.
5. Study design review, declaration, run, registration, PR.

One PR. No dependency on another open row. X330 (support registry split) does not touch these files.

## 9. Open questions

1. **Is a test worth shipping whose power needs `n_folds=2`?** Recommended: yes. It is the only tool found that reads the product condition on the
   user's data, it catches intervals whose coverage is 0.3 to 0.6, and each report states what it could not have seen.
2. **A stronger rule for ten folds under a stated learner-stability condition?** Recommended: not in this row. It needs a limit theorem for
   dependent folds, which the project treats as a hard stop. The roadmap section names it.
3. **A default `delta`?** Recommended: none. It is a tolerance, and a default would read as a standard.
4. **The name.** Recommended: `product_rate`. "Double robustness" would suggest that the estimate itself is tested.
