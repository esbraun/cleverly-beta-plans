# X133 plan: falsification test of the product-rate condition

> **Parked (Eric, 2026-12-25). Do not implement rev 9 as written.** Its power numbers do not carry over to
> ordinary learners, and six majors are open. See "If the row is reopened" in [progress.md](progress.md).

Rev 9, 2026-12-25

Code anchors are cleverly-tmle `eccc61e2`. Scope: `rows/X133/scope.md`. Pilots: `rows/X133/pilot.py` (statistic, level, power) and `rows/X133/pilot_dictionary.py` (the default
dictionary); their tables are in 2a.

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
plus sign the error is first order. The same display prints `(n−2)!/n!` where a triple sum needs `(n−3)!/n!`. Test W1
holds both.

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

**Refused.** Every text names what is missing. `{what}` is `product_rate()`. `Refusal` needs an alternative on every
code but `INVALID_DECLARATION`: where the table names none, it is "Read the learners with
diagnostics.learners()." where that call runs on the fit, else `NO_ALTERNATIVE`.

| request | code | text |
| --- | --- | --- |
| `AdaptiveIPTW` | `API_REDIRECTION` | "{what} refuses an adaptive_iptw fit: the test covers TMLE estimators only." Alternative: "Fit the same estimand with TMLE." |
| `riesz_tmle` | `IMPLEMENTATION_GAP`, X133 | "{what} refuses a riesz_tmle fit: the test is built on inverse arm probabilities, and this fit learned a representer instead. The product of its two errors has no projection built here." |
| `CTMLE`, `DRTMLE` | `IMPLEMENTATION_GAP`, X133 | "{what} refuses a {method} fit: its interval does not rest on the product of the two initial errors alone. {A collaborative propensity is selected on the outcome rows it is read on. / The extra targeting steps of DR-TMLE replace the product-rate condition by conditions on reduced regressions.} No derivation covers that." |
| in-sample fit | `INVALID_DECLARATION` | "{what} needs out-of-fold nuisances: its level is conditional on the training rows, and this fit predicted the rows it was trained on. Refit with cross_fit=True." |
| weights, two-phase, case-control, replicate weights | `IMPLEMENTATION_GAP`, X133 | "{what} refuses a weighted fit: the third-order statistic and its variance are derived for equally weighted independent rows." |
| `id=` clusters | `IMPLEMENTATION_GAP`, X133 | "{what} refuses a clustered fit: the statistic averages over triples of independent rows, and rows of one cluster are dependent." |
| `rr`, `or`, their logs, `att`, `atc`, population-intervention, learned rules, regimes, policies, tilts, MSM projections, strata, `ey_obs` with missing outcomes | `IMPLEMENTATION_GAP`, X133 | "{what} reads arm means and their differences. {alias} has another remainder, which this test does not bound." Alternative: name the reported alias it can read, if any |
| `ey_obs` alone with complete outcomes | the record `learners()` returns | `OBSERVED_LAW_NUISANCE_REFUSAL`: no nuisance was fitted |
| intermediate (controlled direct effect) | `IMPLEMENTATION_GAP`, X133 | same, naming the third factor of its denominator |
| continuous or vector treatment | `IMPLEMENTATION_GAP`, X133 | "{what} reads the probability of a treatment arm, and a continuous treatment has none." |
| known propensity, complete outcomes and treatment | `INVALID_DECLARATION` | "The treatment probabilities are declared, so the product of the two errors is zero by design and there is nothing to test." |
| every other result family | `IMPLEMENTATION_GAP`, X133 (`API_REDIRECTION` for `snmm`, as `learners()`) | "{what} covers point TMLE fits. The remainder of a {family} fit is a sequential or different product, and no source read covers it." |
| the intercept lacks row or outcome support in any fold (2.5, step 1) | `INVALID_DECLARATION` | rows: "{what} needs an effective {r} recorded rows of arm {a} in each fold; the training rows give {c}." outcome: "{what} needs an effective count of {r} for the outcome of arm {a} in each fold, after a linear fit on the covariates; the training rows give {c}. Too few outcome events that the covariates do not predict, or a very skewed outcome, leave too little information for this test." Read from the stored data, so also in the capability row. `r` is 100 up to 5,000 rows and 178 at 50,000 |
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

What does hold: write `B = max_u‖b̂_u − b‖_e` and `Π = max_v‖p̂_v − p‖_e`, maxima over folds and over the arms one
coefficient serves. The default fluctuation fits one `ε` on all folds, so `ε = O_P(n^{-1/2}) + O(B)`, and with bounded
denominators (the logistic link has slope at most 1/4 on the scaled outcome) `b̂*_v` differs from `b̂_v` by at most `C|ε|`. Hence

`|rem_v*| ≤ (‖b̂_v − b‖_e + C|ε|)·‖p̂_v − p‖_e ≤ C'·B·Π + O_P(n^{-1/2})·Π`.

So the product-rate condition that justifies the TMLE's interval is `B·Π = o(n^{-1/2})`, on the **initial** fits. The null's
left side satisfies `Σ_v w_v CS_v ≤ (number of arms)·B·Π`, so **a rejection falsifies the product-rate condition** for the
TMLE as it does for the one-step: at the tolerance `delta`, `B·Π` is not small against the SE. The converse fails.
`Σ_v w_v CS_v` can be zero while the pooled TMLE is biased, when one fold has the outcome error and another the
propensity error (the review's example: bias 0.057 with both `CS_v = 0`). The docs say that a small `Σ_v w_v CS_v` does not bound a pooled TMLE's remainder.

The following is **not** claimed, and the docs say so: that the TMLE's own bias exceeds `delta` SE after a
rejection, or that its interval undercovers. In 2a.1 the biased cells do undercover, but nothing guarantees it.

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
0.059 on rare treatment with `k` large (2a.3). With the support checks of 2.5 the
raw jackknife is below nominal on every ordinary input tried; its fold tail where the checks let a rejection through is up to 5 times nominal on laws whose noise the sample shows (curved cost, log SD 1.5: 0.062),
and up to 0.26 on the law under "What no check can see" (2a.3). It is consistent when the linear part dominates. It doubles the second-order degenerate part and about triples
the third-order one, which is of lower order, so its asymptotic error is on the conservative side.

**Normality at the boundary.** LMR need `k → ∞`. For a fixed `k` the boundary is still safe: there
`‖b̂ − b‖·‖p̂ − p‖` is of order `n^{-1/2}`, so the larger error is at least of order `n^{-1/4}` and the
linear part of `T` has SD of order at least `n^{-3/4}`, against `√k/n` for the degenerate part. When both errors are smaller, `T` is not normal but its SD is `O(√k/n)`, far below `δ·SE`, so the test does not reject. The argument needs
`Var(Y | R = 1, W)` bounded away from zero; with a nearly deterministic outcome the linear part can fall to the order of the
degenerate one, and the docs name that case.

**Dictionary regularity.** LMR's Condition W: eigenvalues of `Σ_k` bounded away from 0 and infinity, `z'z ≤ Bk`,
bounded data, density weight and fitted nuisances, `k log k = o(n)`. The default dictionary satisfies it under overlap and a density bounded away
from zero. Outcomes need not be bounded in practice; 2a.3 tries lognormal noise.

### 2.4 Combining the folds (gate 2, second question)

LMR prove the level for one estimation/training split. Given its own training rows each fold has
`(T_v − E[T_v | train_v])/ŝ_v → N(0, 1)` one fold at a time. The `K` errors are **not** jointly
independent: every training set contains the other folds' evaluation rows.

**Rule.** Reject when `|Σ_v w_v T_v| > δ·SE + z_{α/(2K)} Σ_v w_v ŝ_v`.

**Proof.** *Centring.* With `M = Σ̂⁻¹` and `E = Σ^{1/2}(M − Σ⁻¹)Σ^{1/2}`, both conditional on training,
`E[T_v | train_v]` is the projection's bilinear form with `I − E²` between its two standardized vectors. So
`|E[T_v | train_v]| ≤ ‖I − E²‖·CS_v`, which is at most `CS_v` when `‖E‖ ≤ √2`, that is when the smallest eigenvalue of
`Σ^{-1/2}Σ̂Σ^{-1/2}` is at least `1/(1 + √2) = 0.41`. By a matrix Chernoff bound that has probability tending to one when the largest
leverage of the dictionary, times `log k`, tends to zero, which Condition W with `k log k = o(n)` gives. The leverage check in 2.5
is a practical guard motivated by that bound, not a finite-sample version of it: at the limit the bound is vacuous for the default dictionary, so the evidence for the
guard is simulation. (LMR Thm. 3.1 bounds the same term by `k log k/n` times the product.) So under `H0(δ)` the
centring terms add to at most `δ·SE`, on an event of probability tending to one.
*Union.* If the upper event holds then
`Σ_v w_v ŝ_v (Z_v − z_{α/(2K)}) > 0`, so some `Z_v > z_{α/(2K)}`. By the union bound its limiting probability is at
most `K·α/(2K) = α/2`; the lower event is the same, and `K` is fixed. The proof uses only each fold's own limit. It allows any
dependence between folds and random `ŝ_v`. The error of the reported `SE` is `O_P(n^{-1})`, below `ŝ_v`.

**Options rejected.**

- *Quadrature*, `z_{α/2}(Σ w_v² ŝ_v²)^{1/2}`. Needs the fold errors to be uncorrelated in the limit. They need not be: with two folds and a
nearest-neighbour fit whose noise dominates, the two errors correlate at 0.5 to 0.6 (review, finding 6), because each fold's
projected nuisance error is an average of the other fold's noise and the two statistics share the same bilinear terms. A learner-stability condition would be needed that the test
  cannot check, which is what "assumption-lean" rules out. The report does not print it.
- *Expected-shortfall value* `φ(z_{α/2})/(α/2) = 2.338` for every `K`. Smaller than `z_{α/(2K)}` from
  `K = 3`, but its proof needs the ratios of the `ŝ_v` to settle to constants, a condition on the learners.
- *A normal limit for the sum, with a variance bound over fold interactions.* Needs each nuisance error to be additive over the training folds.

**What is claimed.** The level `alpha` is claimed for the **combined rule only**, as `n` grows at a fixed law. This is a limit statement, like the fit's own interval: no test of this form
keeps its level at every law and finite `n`. What guards the finite sample is the support checks of 2.5. Two things are kept apart:

- *The general guarantee* is the union bound. It holds for any dependence between folds, and it inherits each fold's own error. That error is not bounded at a finite `n`: when a few rows carry the outcome noise, one fold's tail
  reached 0.48 (2a.3), and only the final check keeps such a fold from deciding.
- *The measured rate* of the combined rule at the boundary was at most 0.0057 on the laws of 2a.3 whose noise the sample shows, including one whose learners react to the other fold. It is a description of those laws, not a bound. A law whose extreme values the sample
  misses reached 0.29 (2a.3), and no check on the data can see that. Also, each earlier draft of the
  checks passed its own search and failed on a law outside it, and without the final check rates up to 0.42 occur. A constructed learner can come closer
  to the bound: when a fold's `ŝ_v` shrinks exactly when the other fold errs, idealised normal folds give 0.023 (review 3, finding 2).

The docs give both, and the report prints no per-fold verdict.

The final check (2.5, step 5) reads evaluation rows. It cannot raise the rejection rate, because it only blocks a rejection; the proof covers the rule without it.

**Cost of the rule.** `Σ w_v ŝ_v` grows like `√K` relative to quadrature, so power falls fast with `K` (2a.1). The report prints the threshold, and the docs give it by `K` and `n`.
The test reads the fit's own folds and has no fold setting of its own: a second fit with other folds has other nuisance errors, so a rejection there says nothing about the first fit's interval. The statement names the tested fit's fold count.

**Which fold counts exist, and what the docs advise.** X310 makes the library refuse one split of two to four folds for `TMLE`, because the two-fold interval lost coverage against ten folds with adaptive learners (`archive/closed/2026-12-30-X310.md`, reading `readings/round-2-stage-1.md`). A test must
not steer users to a weaker interval. So the docs advise **five folds**, the smallest count that X310 lets an ordinary fit use and that passed its study, for an analysis that plans to use this test, and never advise two. Two folds stay reachable in one construction, `targeting_scheme="fold"` with `cv_evaluation=True`, which
`fold-targeted-cvtmle` measured at two folds; there the test has its best power, and the docs say so without recommending it. A fit with several repeats is read at its first draw (2.5).

### 2.5 Other choices

- **`delta`** has no default. It is the bias the user would tolerate, in SEs. The docs give the coverage a bias of
  exactly `δ` SE leaves a 95% interval: 0.92 at 0.5, 0.88 at 0.75, 0.83 at 1.
- **Repeats.** The first draw is fixed before the data are seen, so reading it needs no correction. The reading uses
  `result.nuisance` and that draw's own SE (`RepeatFit.inference[alias].se`, `_nuisance.py:1207`), and says
  "first of R draws". Reading all draws would add another union bound.
- **Scale.** `b̂` and `Y` are on the fit's [0, 1] scale; `T`, `ŝ` are multiplied by the outcome range before
  they meet the reported SE.
- **Default dictionary**, chosen per fold from training rows only; steps 1 to 4 may not read the residuals of another fold's fit,
  because those fits trained on this fold's rows. The arms are those of the alias read (one for an arm mean, two for a contrast). `m` is the smallest such
  arm's share of recorded rows in the training rows, times the fold's size `n_v`; nothing counts evaluation rows. Continuous means more than 4 distinct training values.
  1. *Support.* For a function `f` and an arm take, over the arm's training rows and times `n_v/n_train`, the effective counts
     `(Σ f²)²/Σ f⁴` (rows) and `3·(Σ f²u²)²/Σ f⁴u⁴` (outcome). `u` is the residual of `Y` in a least-squares fit, on those same rows, on the intercept and one linear column per covariate (at most a
     fifth as many columns as the smallest arm has training rows, the largest associations first), so events and spread
     that the covariates predict linearly do not count. A residual below `1e-9·max|Y|` is set to 0, and a count with a zero denominator is 0: a constant outcome, or a level without an event, has no support. For a
     level's indicator the first count is its row count. The factor 3 makes normal noise count in full; for a rare binary outcome the second is about three times the unexplained events, and for heavy-tailed noise it
     is small. Both must reach `r_n = 100·max(1, (n/5,000)^{1/4})`: 100 at 5,000 (about 33 events), 178 at 50,000 (about 59). A covariate with at most 4 values enters, as one linear column, only if the indicator of **each** value meets it; a
     continuous one only if its centred linear column does. The **intercept** must meet it in every arm read, or the call refuses (section 1). At a fixed law with
     four outcome moments every fixed column passes eventually.
  2. *Independence.* Taking linear columns, continuous covariates first, then the others, each in data order: one that is linearly dependent on those already
     taken, in any arm's training rows (relative tolerance 1e-6), is left out. So a full one-hot loses one dummy, and a copy of a covariate costs nothing.
  3. *Budget.* `k_max = floor(m/(log m)²)`, the order of LMR's sec. 5. A covariate whose linear column, alone with the intercept, exceeds step 4's leverage limit is left out first. The *association* of a covariate is the sum of its absolute training-row correlations with the arms' `R` and with `Y`. If the linear
     columns exceed the budget, keep the largest associations. Otherwise continuous covariates take `q` cubic B-spline columns, knots at training quantiles, evaluated after clipping to the training range; `q` is the largest value from 10
     down to 4 that fits. A covariate whose raw spline functions do not all meet step 1 stays linear, and if the splines make any arm's matrix singular all stay linear.
  4. *Leverage.* The leverage is the maximum over the arms and over **all** training rows of `z_i'Σ̂⁻¹z_i/n_v`. While it exceeds **0.07**, demote one
     covariate, the least associated first and the later one on a tie: first splines to linear, and once all are linear, linear to out. This ends, because the intercept alone has leverage `1/m` and step 1 needs `m ≥ 100`.
     The covariate that drives treatment therefore goes last.
  5. *Final check, asked only when the rule would reject.* Steps 1 to 4 look at one column at a time, but the noise of `T` rests on two combinations of columns: to first order it is the mean of
     `u_i·z_i'Σ̂⁻¹E[z c]` and of `c_i·z_i'Σ̂⁻¹E[z x]`, `u` the outcome residual. A level left out of a dummy coding, which is the library's default, is such a combination. So, for each fold, estimate both expectations on the fold's
     rows, form the two sums over **all** rows and the arms with their signs, and take `3·(Σ v²)²/Σ v⁴·n_v/n` for the terms `v` of each. `u` is the residual of `Y` in a fit on the fold's columns and the out-of-fold `b̂`. To each sum add per arm
     three *unseen* events, since none seen is compatible with three expected. Each has the arm's largest `u²` (for the second sum the largest `c²` over all rows) times a typical squared value of the combination, `Σf⁴/Σf²` over the same rows. In
     the first sum, when `Y` has only two values in the arm, the three enter as one term of three times the size, which is stricter and costs nothing there (2a.1). Without unseen events a region where no event happened would look noise-free. If either count is below `r_n/2` in any fold, the rejection is **blocked**: `passed` is `None` and the report says that the threshold was passed, but that a few rows carry the result. It is the direct check
     that the terms behind the normal limit are many. It reads evaluation rows, so it may only block; it changes no column and no number, and a fit below the threshold never meets it.
  An ordinary five-covariate design at `n = 5,000` keeps 20.3 of 21 columns with two folds and all 6 with ten. Where the rule drops a column, the test loses power in that direction. An outcome with a signal linear in the covariates and skewed noise behind it is often refused at step 1: with lognormal noise of log SD 1 (skewness 6), 70% of fits at 5,000 rows.
- **User dictionary.** `basis=` takes a `cleverly.bases` basis that `check_basis` accepts (`bases.py:1633`). `ValueError` when
  `k log k > m`, when a column misses either count of step 1, or when the leverage exceeds 0.07, in any fold; the text names the arm, the fold, the
  column and the number. Step 5 applies as well. A basis over the budget but inside these limits runs, and the reading says so.
- **Multiplicity.** One call is one test at level `alpha`. The docs say several `delta`, `basis` or alias values are several tests.

**Linear-remainder verdict:** not applicable. The row ships no interval and no new regression on an estimated index.

## 2a. Early challenge

### 1. Can it work at all?

Gate 1: `python pilot.py power 0 20`, ATE, five covariates, 95% TMLE intervals, `δ` as shown, 80 draws (24 at
50,000). "Threshold" is the mean of `δ + z Σ w ŝ/SE` at `δ = 0.75`, in SEs: the bias the test needs to see. "Independent"
is the rejected quadrature rule at `δ = 0.75`, the nearest thing to a version that need not pay for dependence.
The dictionaries here are fixed. With the shipped default (`python pilot_dictionary.py power`, `δ = 0.75`) the two-fold rates are
0.09 (ridge 0.02), 1 (ridge 0.05), 0.69 and 1 (kNN), 1 (ridge 0.011 at 50,000), 0 (correct), and ten folds give 0.99 on ridge 0.1. No rejection is blocked here.

**What step 5 costs on ordinary designs** (`python pilot_dictionary.py designs`, 200 draws each, `δ = 0.75`, the same covariates and a real violation, 5,000 rows and two folds unless stated):

| outcome | treated | n | folds | learner | rejects | blocked |
| --- | --- | --- | --- | --- | --- | --- |
| normal noise | 25% | 5,000 | 5 | ridge 0.05 | 0.20 | 0.00 |
| normal noise | 25% | 2,500 | 2 | ridge 0.05 | 0.49 | 0.00 |
| normal noise | 14% | 5,000 | 2 | ridge 0.05 | 0.79 | 0.00 |
| normal noise, arm mean | half | 5,000 | 10 | ridge 0.1 | 0.01 | 0.00 |
| gamma, shape 4 | half | 5,000 | 2 | ridge 0.05 | 0.94 | 0.03 |
| gamma, shape 2 | half | 5,000 | 2 | ridge 0.05 | 0.78 | 0.03 |
| gamma, shape 1 | half | 5,000 | 2 | ridge 0.05 | 0.12 | 0.01 |
| lognormal noise, log SD 0.5 | half | 5,000 | 2 | ridge 0.05 | 0.99 | 0.01 |
| lognormal noise, log SD 0.7 | half | 5,000 | 2 | ridge 0.05 | 0.78 | 0.01 |
| half zeros, else lognormal, log SD 0.7 | half | 5,000 | 2 | ridge 0.05 | 0.10 | 0.01 |
| binary, base logit -1.5 | half | 5,000 | 2 | ridge 0.1 | 1.00 | 0.00 |
| binary, base logit -2.5 | half | 5,000 | 2 | ridge 0.1 | 0.46 | 0.00 |
| binary, base logit -1.5 | 25% | 5,000 | 5 | ridge 0.1 | 0.00 | 0.00 |

The largest share blocked is 0.03 of the draws. Strong skewness costs power mainly at step 1 and through a wider threshold.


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

**Answer: yes with five folds in larger samples, best with two, hardly with the default ten.** At `K = 2` the test finds bias of about 2 to 2.5 SE at
`n = 5,000` and 1.6 SE at `n = 50,000`, where the interval's coverage is 0.3 to 0.6. At `K = 10` it needs about 4 SE and
2.4 SE. The knowing version (independent folds) shows the loss is the price of 2.4's guarantee, not of the
statistic. The two-fold rows of the table describe
the construction that 2.4 names, and the rate at which folds cost power; an ordinary fit has five folds or more.

**At five folds** (the shipped default dictionary, `δ = 0.75`, 80 draws at 5,000, 40 at 20,000 and 24 at 50,000; the numbers in brackets are the projected bias and the threshold, both in SEs):

| learner | 5,000 | 20,000 | 50,000 |
| --- | --- | --- | --- |
| correct | 0 (0.10; 1.53) | | |
| ridge 0.011 | | | 1 (1.87; 1.60) |
| ridge 0.02 | 0 (1.34; 2.13) | 1 (2.66; 1.98) | 1 (4.18; 1.95) |
| ridge 0.05 | 1 (3.40; 2.72) | 1 (6.82; 2.63) | |
| kNN, 4√n | 0 (1.50; 2.59) | | |
| kNN, 2√n | | 0 (0.92; 1.80) | |

So at five folds the test needs a bias of about 2 to 3 SE at 5,000 rows, 2 at 20,000 and 1.6 at 50,000. The dictionary then has linear columns only, so it misses errors that are curved in the covariates: both kNN fits go unseen, though the fixed splines of the
table above see one in five at 5,000. The docs say both, and that a user can pass a spline `basis=` inside the limits of 2.5. Below 5,000 rows they say to expect little power.
The level at five folds, 5,000 rows, 4,000 draws a law, combined rule: 0 on an ordinary design, a level at the row limit, a rare outcome with 43 events per fold and arm, a left-out level with 2 or 20 events, and the curved cost law; 0.0018 on the law no check can see with `M` = 30, against 0.20 at two folds.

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
| outcome scale | covered: a cross-fitted fit of a continuous outcome needs a declared `q_bounds` (`tmle.py:6613`), so the scale is fixed; W11 |
| empty cells: an arm absent from a fold's evaluation rows | `x` and `c` are defined; covered while the training rows give 100 per arm and fold (step 1); W9 |
| singular `Σ̂`, or a column few rows of the arm support | the support check demotes it; W9 |
| effect-modification curves, exposure rankings | refused, and composed per candidate; section 3 |
| unconverged nuisance fits | untouched: predictions are read as they are, and a poor fit is what the test looks for |
| zero jackknife variance, zero SE | `INVALID_DECLARATION`, "the reading has no spread"; W9 |

### 3. Which input would break the rule?

`python pilot.py level 0 18`: one fold's `T` exactly at the null boundary (`CS = 0.75 SE`), nuisance errors
proportional and inside the dictionary's span, so LMR's inequality is an equality. The rates are one-sided. These cells use fixed dictionaries without the checks of 2.5, which now refuse the cells with
31 rows per arm.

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

Nominal at `0.025/K` is 0.0125 for two folds and 0.0025 for ten. These cells fix the dictionary. The row with 144 rows and
`k = 7` is one column over the default budget.

`python pilot_dictionary.py 0.07 0 88`: the shipped default dictionary at the same boundary, both signs counted. "No check" is `L = 0`. A refusal, or a blocked rejection, counts as no rejection. The boundary
is placed at the population SE of the perturbed fit, as in the study; the fit's own SE varies around it. In the
level rows a binary covariate has one rare level, the errors sit in it, and its outcome noise is 0.05 (0.3 at the limit) against 1 elsewhere. In the outcome rows the errors sit in a level that 75% of rows hold, and
the outcome there is rare or lognormal. "At the limit" is just inside step 1; the numbers after "error" are the propensity error on the `1/g` scale.

| input | n | folds | fold tail, no check | fold tail | k | combined |
| --- | --- | --- | --- | --- | --- | --- |
| level held by 2% of rows, 20% treated | 5,000 | 2; 10 | **0.0327; 0.0173** | dropped | 1 | 0 |
| level at the limit, half treated, error 1, 2, 8 | 5,000 | 2 | | 0.0081, 0.0063, 0.0090 | 1.8 | 0 |
| the same | 50,000 | 2 | | 0.0144, 0.0150, 0.0106 | 1.8 | 0 |
| level at the limit, 20% treated, error 5 | 5,000; 50,000 | 2 | | 0.0025; 0.0066 | 1.8 | 0 |
| level at the limit, half or 20% treated | 50,000 | 10 | | 0 of 800 | 2 | 0 |
| outcome: 2 events per fold and arm, error 2, 8 | 5,000 | 2 | **0.1182, 0.1323** (combined 0.0330, **0.0890**) | 0.0073, 0.0190 | 1 | 0.0005, 0.0005 |
| outcome: 5 events per fold and arm, error 8 | 5,000 | 2 | above 0.05 | 0.0118 | 1 | 0.0013 |
| outcome: 33 events, error 1, 2, 8 | 5,000 | 2 | | 0.0148, 0.0220, 0.0182 | 1.6 | 0, 0.0003, 0.0013 |
| outcome: 43 events, error 1, 2, 8 | 5,000 | 2 | | 0.0205, **0.0275**, 0.0213 | 2 | 0.0007, 0.0008, 0.0010 |
| outcome: 59 events, error 1, 2, 8 | 50,000 | 2 | | 0.0130, 0.0160, 0.0190 | 1.5 | 0.0005, 0.0005, 0.0010 |
| outcome: 77 events, error 1, 2, 8 | 50,000 | 2 | | 0.0190, 0.0185, 0.0240 | 2 | 0, 0.0010, 0.0020 |
| outcome: lognormal, log SD 0.5, 1, 2.5, error 8 | 5,000 | 2 | –, 0.0270, **0.4267** | 0.0153, 0.0170, 0.0152 | 2, 1.4, 1 | 0.0013, 0.0032, 0.0002 |
| the same | 50,000 | 2 | | 0.0125, 0.0215, 0.0165 | 2, 1.9, 1 | 0.0005, 0.0005, 0.0010 |
| errors in the first half, or eighth, of a covariate's range | 5,000; 50,000 | 2 | | 0.0013; 0.0037 | 2; 11 | 0 |
| poor overlap, `g` from 0.5 to 0.007 | 5,000 | 2 | 0.004; `ŝ` unbounded | 0.0092 | 2 | 0 |
| moderate overlap, `g` from 0.5 to 0.05 | 5,000 | 2 | 0.004; `ŝ/SE` 4.9 | 0.0033 | 2 | 0 |
| five covariates | 5,000 | 2; 10 | 0.0033; 0 | 0.0033; 0 | 20; 6 | 0 |
| five covariates | 20,000 | 2 | 0.0100 | 0.0125 | 20.4 | 0 |
| 6% treated, five covariates | 5,000 | 2 | 0.0017 | 0.0000 | 1.1 | 0 |

**Dependent folds.** `python pilot_dictionary.py dependent` (three covariates, 6,000 draws each): each fold's error pair keeps its product and changes its ratio, which sets `ŝ_v`. With a
fixed ratio the combined rate is 0.0003, with a random one 0.0017, and with a learner that picks the small `ŝ_v` whenever the other fold exceeds 0.0033; one fold alone gives 0.0110.

**Outcomes that covariates explain** (review 4, finding 1). *Cost*: `Y` is a baseline signal of SD 1 plus centred lognormal noise; the errors are constant. *Prevalent*: 5% of rows have the condition for sure, the others get it at a low
rate, and the errors sit in the others. "Linear" means that a linear fit on the covariates finds the signal. "Curved" means that it cannot: an interaction for cost, a corner of two continuous covariates for prevalent.
Half treated, two folds. "Without" is the rule without the outcome checks that answer this: for the linear laws rev 4's count of `Y` itself (review 4), for the curved laws no step 5 (`VETO = 0`).
"Stopped" is the share refused at step 1 plus the share whose rejection step 5 blocked.

| law | n | noise: log SD, SD; or rate | error | combined, without | combined, shipped | stopped |
| --- | --- | --- | --- | --- | --- | --- |
| cost, linear | 5,000 | 2.5, 0.5 | 2 | **0.0765** to 0.19 | 0 | 1 |
| cost, linear | 5,000 | 2.5, 0.07 | 8 | **0.0569** | 0 | 1 |
| cost, linear | 5,000 | 2, 0.5 | 2 | 0.0433 | 0 | 1 |
| cost, linear | 5,000 | 1, 0.5; 0.7, 0.5 | 2 | | 0.0020; 0.0013 | 0.70; 0.09 |
| cost, linear | 50,000 | 2.5, 0.3; 1, 0.3 | 2 | 0.0392; | 0; 0 | 1; 0.11 |
| prevalent, linear | 5,000 | rate 0.0015 | 8; 2 | **0.1175**; 0.0288 | 0; 0 | 1; 1 |
| prevalent, linear | 5,000 | rate 0.04 | 8 | | 0.0022 | 0.01 |
| prevalent, linear | 50,000 | rate 0.00015; 0.006 | 8 | 0.0317; | 0; 0 | 1; 0.12 |
| cost, curved | 5,000 | 2.5, 0.5 | 2 | **0.4238** | 0 | 0.55 |
| cost, curved | 5,000 | 2.5, 0.07 | 8 | **0.1802** | 0 | 0.18 |
| cost, curved | 5,000 | 2, 0.5; 1.5, 0.5; 1, 0.5 | 2 | **0.1110**; 0.0223; 0.0033 | 0.0007; **0.0057**; 0.0027 | 0.32; 0.18; 0.02 |
| cost, curved | 50,000 | 2.5, 0.3 | 2 | **0.140** | 0 | 0.22 |
| prevalent, curved | 5,000 | rate 0.0015; 0.006; 0.012; 0.02 | 8 | **0.1163**; 0.0167; 0.0087; 0.0050 | 0 | 0.12; 0.02; 0.01; 0.005 |
| prevalent, curved | 50,000 | rate 0.00015 | 8 | **0.113** | 0 | 0.11 |

The refusals are the price: with strongly skewed or rare noise the test says nothing. In these laws the interval itself covers (0.944 to 0.953 with the true nuisances, review 4), so a refusal here says nothing against the fit.

**The level a coding leaves out** (review 5, finding 1). A covariate with three levels enters as two dummies. All the error sits in the level left out, where the outcome is rare or its noise is centred lognormal; elsewhere it is a coin flip or
normal noise of SD 1. No column shows that level, so step 1 passes. Half treated, two folds, 5,000 rows unless stated. "Without" is `VETO = 0`.

| in the left-out level | its share | error | fold tail | combined, without | combined, shipped |
| --- | --- | --- | --- | --- | --- |
| rare, 1 event per fold and arm | 75% | 8 | 0.365 | **0.132** | 0 |
| the same with five continuous covariates | 75% | 8 | 0.150 | **0.052** | 0.0020 |
| rare, 2 events | 75% | 8; 4 | 0.140; 0.125 | **0.091; 0.060** | 0; 0 |
| the same with five continuous covariates | 75% | 8 | 0.131 | 0.039 | 0.0018 |
| the same, 50,000 rows | 75% | 8 | 0.146 | **0.092** | 0 |
| rare, 10; 20; 43 events | 75% | 8 | 0.053; 0.037; 0.026 | 0.012; 0.006; 0.004 | 0; 0; **0.0042** |
| log SD 2.5, SD 1, three continuous covariates | 60% | 1 | 0.426 | **0.425** | 0 |
| log SD 2.5, SD 1, 50,000 rows | 50% | 2 | 0.238 | **0.238** | 0 |
| log SD 2.5, SD 0.15 | 50% | 8 | 0.343 | **0.240** | 0 |
| log SD 2, SD 1; 1.5, SD 0.5; 1, SD 1 | 50%; 60%; 60% | 2 | 0.144; 0.061; 0.020 | **0.139**; 0.023; 0.006 | 0; 0.0013; 0.0040 |

**The laws of review 3** (`python pilot_dictionary.py reviewed`; a well-populated level with rare or lognormal noise). 45 events per fold and arm at 5,000: 0.0022 (arm mean), 0.0018 (ATE). 80 events at 50,000, ATE: 0.0010.
Lognormal with log SD 2.5: 0.0015 (arm mean), 0.0005 (ATE). Before rev 4 these laws with few events gave 0.08 to 0.12.

An outcome with a third value gets the three separate unseen events; the rare law with one event and five more covariates then gives 0.037 instead of 0.0020, all from samples without an event (review 7).

**Hardest inputs whose noise the sample shows:** by the combined rate, the curved cost law with log SD 1.5, 0.0057, then a level left out of the coding with 43 events per fold and arm, 0.0042. By one fold's tail alone, up to 0.48 where noise is very skewed, which step 5 then blocks; among laws it lets through, up to 5 times nominal on laws whose noise the sample shows (curved cost, log SD 1.5: 0.062),
and up to 0.26 on the law under "What no check can see". L5 to L8 gate the combined rule.

**What no check can see** (review 6, finding 2). The hardest input overall. The errors sit in a level that half the rows hold. Its noise is normal with SD 0.4, but one row in 1,250 there carries a value `M` above the rest: about one treated row in the
whole sample. In 0.37 of samples none occurs, and the residuals then look normal. With `M` = 25, 30 and 35, propensity error 8, 5,000 rows and two folds, the shipped rule rejects at rates of 0.11, 0.20 and 0.29 at the boundary. In all those draws the null is
false by the *reported* SE, which is also too small. With `CS` lowered to 0.22 to 0.26 population SEs, so that the null holds by both SEs, the rates are 0.07, 0.11 and 0.16 for `M` of 35, 40 and 45. The interval with the true nuisances covers 0.914 to
0.948. At a fixed law the value occurs ever more often as `n` grows, so the asymptotic level stands. The docs give this law and its rates, say that the level is asymptotic, that rare or skewed outcomes are the hard case, and that a blocked rejection
is no evidence either way.

The limit of step 5 is a rule of thumb set by this search: with the shipped unseen events, ordinary designs block at most 0.03 of draws and the failing laws nearly all.

Rejected on the way: the plug-in variance (0.058 at 0.025) and the
excess-corrected jackknife (0.059 on "rare, `k` four times the budget"), and a dictionary with a rank check but no support check (first two rows above).

### 4. What ends the row?

- The combination proof in 2.4 or the TMLE argument in 2.2 is wrong and has no repair that keeps an assumption-lean claim.
- A reviewer shows a fixed law inside the null, with overlap and `k` within the default budget, where the rate stays above `alpha` as `n` grows, or a finite-sample one whose noise the sample shows, and no change of variance, checks or budget
  repairs it. The law under "What no check can see" does not end the row: every test of this form has such laws, and the docs disclose it.
- Eric judges a test with the power of 2a.1 at five folds not worth its place (question 9.1).

## 3. Code

| file | change |
| --- | --- |
| `src/cleverly/validation/_product_rate.py` (new) | `product_rate_test(result, estimand=None, *, delta, alpha=0.05, basis=None) -> ProductRateTest`; `_third_order(Z, arms)` (the closed form of `pilot.py`, with `solve` on a Cholesky factor); `_default_dictionary`, `_effective_rows`, `_leverage`, `_critical(alpha, K)`; the frozen result class |
| `src/cleverly/validation/_product_rate_refusals.py` (new) | `product_rate_refusal(result, what, estimand=None)` answers for the call and the capability row, as `_learner_refusals.py:100` does; `family_refusal` for the static rows |
| `src/cleverly/assessment.py` | `_product_rate_rows()` beside `_learners_rows` (:1279), one row per family, `execution="summarize"`, `cost="cheap"`, deterministic, `requires_arguments=("delta",)` (:1330), so `run_all` and `assess` run it only when given `delta`; the point row resolved for the fit where `learners` is (:1640) and passed through the effect-curve resolver (:1496); `DiagnosticsFacade.product_rate` beside `learners` (:4815); `_routed_callable` (:3754); `_product_rate_item` (:5684, :6255): `WARNING` on a rejection and on a blocked one, whose text says "blocked", `COMPLETED` otherwise |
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
`basis_kind`, `repeats`, `blocked: bool` and the two counts of step 5 (when asked), `passed` (`False` when rejected, else `None`), `to_frame()`, `summary()`.

**Words.** Rejected: "Rejected at alpha = 0.05: the projected product of the nuisance errors is {ratio} SE, over the
{threshold} SE this test needs. The product-rate argument for this interval, with delta = {δ}, is falsified for this {K}-fold fit. This does not show how far
the interval's coverage is off." Not rejected: "Not rejected. This is not evidence that the interval is valid: with {K} folds the
test needs a projected bias of about {threshold} SE to reject." Blocked: "Not rejected. The statistic passed the threshold, but a few rows carry it (effective count {c}, {r/2} needed), so the test's error rate cannot be trusted here. This is not
evidence for or against the interval." With `K > 2` the second text adds "Fewer folds give this test more power, but a second fit with other folds would test that fit, not this one."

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
| W9 | an arm absent from a fold; a duplicated and a constant covariate; two full one-hot encodings, or a copy of a covariate, beside five continuous covariates, which must all stay as splines when the budget allows; 40 covariates with the treatment driven by the last, which must be kept; an outcome constant at 0 and at 0.3, and a level without an event, whose rounding residuals must not count; 95 and 110 rows per arm and fold, refused and run | singular solve, silent NaN |
| W13 | the 2% level and the poor-overlap laws of 2a.3 on fixed seeds: the level's column is dropped, `k` falls, `ŝ/SE` is finite and below 5; with either check switched off a case fails. Levels at 0.95 and 1.05 times `r_n` rows are dropped and kept. A user basis with the 2% column raises. A rare binary and a lognormal outcome (log SD 2.5) in a well-populated level drop that column; on the intercept they refuse. The linear cost law refuses at step 1 and runs if `u` is `Y` minus its mean; the curved cost law and the rare left-out level reject without step 5 and are blocked with it, on a seed where they pass the threshold; the same with no event in the level at all, which fails without the unseen events; a continuous outcome with 25% treated and one with gamma noise stay rejected, and are blocked if the three events enter as one; the ridge fits of 2a.1 stay rejected; step 5 changes no number. More covariates than training rows still runs | the support checks, their scaling by the fold size, its reading of untreated rows |
| W14 | the centring bound: `Σ̂` with eigenvalue ratio below 0.41 gives `|E[T]| > CS`, above it does not, on W2's exact law | the condition in 2.4 |
| W10 | `_critical`: `z_{α/(2K)}` for `K = 2, 10`; the decision at a hand-made `T` just above and below | a missing `K` or a one-sided α |
| W11 | outcome in units 1,000 times larger: same `ratio`, `projected_bias` 1,000 times larger | the outcome scale |
| W12 | the statement never says adequate or valid; `passed` is never `True` | wording |
| T-refuse | each row of section 1, by code, text and roadmap id; the capability row equals the raise | drift between row and raise |

Extended: `test_refusal_codes.py`, `test_capability_row_sweep.py` and `test_sweep_coverage.py` (new operation on every existing
kind), `sweep_arguments` in `_capability_sweep_support.py` (:4477, must pass a `delta`), `test_assessment_contract.py` (:277 pins the operations of
every family), `test_assessment_cache_budget.py`, a summary fixture, `tests/tiers.py`, `tests/docs_map.py`
(the "post-fit assessment" area, :655), API index tests.

## 5. Study

One gated study, `product-rate-test` (`tests/studies/product_rate_test.py`, `_product_rate_laws.py`,
`product_rate_test_properties.py`, `tests/canonical/product_rate_test/`; registration also touches `evidence/registry.py`,
`descriptions.py`, `document.py`, `tests/canonical/clause-bindings.csv`, `test_method_evidence.py`, `test_study_seed_roots.py`), modelled on
`tests/studies/inverse_weight_calibration.py`. It runs the public call on real `TMLE` fits. It validates the test, not a learner.

**Boundary law.** Three uniform covariates, `g` logistic with values in about [0.3, 0.7], normal outcome, `δ = 0.75`,
`α = 0.05`, declared `q_bounds = (−12, 12)`. The declared learners are fixed functions that return predictions on the scaled outcome:
`b̂ = b + t h`, `1/ĝ = 1/g + t h`, `h` linear in `W1`. The errors are proportional, and `h` is in the span of the **default** dictionary (a
cubic spline span holds linear functions, up to the clipping at the training range). `b(W) = (W1 − 1/2) + (W2 − 1/2)` in L1 to L4, noise SD 1. So LMR's eq. (1.5) holds with equality.
`t² E[e h²] = δ·SE_n`, with `SE_n` the SD of the influence curve at the perturbed nuisances over `√n`. The design test computes `SE_n` by quadrature and
checks that the fit's reported SE is within 2% of it. The review ran this law through the public `TMLE`: SE ratio 0.996 (arm
mean) and 1.010 (ATE), smallest `1/ĝ` 1.65.

**ATE law.** The same, with arm 0's outcome error minus a constant times `1/(1−ĝ) − 1/(1−g)`, so both arms add and
`CS_1 + CS_0 = δ·SE_n`. That function is not in a spline span, so these cells pass a user basis: one linear column per
covariate plus this function. Splines plus this function have leverage 0.10 and would raise. In L3 `logit g = 1.69(W1 − 1/2)` and in L4 `logit g = 0.81(W1 − 1/2)`, functions of `W1` only: the reviews measured a largest leverage of 0.021 and 0.020 over 400 draws,
and a smallest count of 105 (L3) and 202 (L4) against 100 over 2,000. L3's margin is thin, so the design test reads both counts and shows
that no pilot draw raises, and a raise in the run counts as a failed draw on the unfavourable side of its gate.

**Rare-level law.** From 2a.3's level rows: one binary covariate, half treated in both levels, a level with 1.12 times the rows step 1 needs,
propensity error 2 on the `1/g` scale and outcome noise 0.3 in it, against 1 elsewhere.

**Rare-outcome law.** 2a.3's outcome rows: 75% of rows in one level with a binary outcome at 1.3 times the event limit (43 per fold and arm at 5,000, 77 at 50,000), half treated, propensity error 2 at 5,000 and 8 at 50,000.
L7 has one event per fold and arm and propensity error 8, in the first level of a three-level **categorical** column, so that the library's own coding leaves it out;
the other two levels share the remaining rows.

**Skewed-noise law (L8).** Declared `q_bounds = (−5,000, 5,000)`, because the noise has a long tail; the design test checks that no draw of the run can leave them. A fit that raises is a failed draw, not a refusal of the test.
2a.3's curved cost law: `b = √2 cos(2πW1) sign(W2 − 1/2)`, noise lognormal with log SD 2.5 and SD 0.5, half treated, constant errors, propensity error 2.

**Folds.** Every cell with `K = 2` fits `TMLE` with `targeting_scheme="fold"` and `cv_evaluation=True`, the one single-split construction that the library allows below five folds once X310 lands. Cells with `K = 5` and 10 use the default construction. The initial
fits, and so `T` and `ŝ`, are the same in both; only the SE differs, and the design test's 2% check covers each.

**Where the null sits.** Every boundary cell places `CS` at `δ` times the population SE `SE_n`. The fit's own SE varies around it, so each cell also reports the share of draws in which the null holds against the reported SE, and
the rate of rejections with the null true by that reading.

| cell | law, estimand, dictionary | n | K | R | read | gate | expected |
| --- | --- | --- | --- | --- | --- | --- | --- |
| L1 | boundary, arm mean, default | 5,000; 50,000 | 2 | 8,000 | fold 1's upper tail at 0.0125 | upper bound ≤ 0.01875 | 0.003 to 0.010 |
| L2 | boundary, arm mean, default | 5,000; 50,000 | 10 | 16,000; 8,000 | fold 1's upper tail at 0.0025 | upper bound ≤ 0.00375 | 0.0000 to 0.0010 |
| L9 | boundary, arm mean, default | 5,000; 50,000 | 5 | 16,000; 8,000 | fold 1's upper tail at 0.005; the shipped decision | upper bounds ≤ 0.0075 and ≤ 0.05 | 0.0005 to 0.003; 0 |
| L3 | boundary, ATE, user | 5,000; 50,000 | 2 | 8,000 | as L1 | as L1 | 0.003 to 0.010 |
| L4 | boundary, ATE, 25% missing outcomes, user | 5,000 | 2 | 8,000 | as L1 | as L1 | 0.003 to 0.010 |
| L5 | rare level, arm mean, default | 5,000; 50,000 | 2 | 8,000; 4,000 | the shipped decision | upper bound ≤ 0.05 | below 0.001; fold tail reported, 0.005 to 0.02 |
| L6 | rare outcome, arm mean, default | 5,000; 50,000 | 2 | 8,000; 4,000 | the shipped decision | upper bound ≤ 0.05 | below 0.004; fold tail reported, 0.02 to 0.03 |
| L7 | one event in the left-out level, arm mean, default | 5,000 | 2 | 8,000 | the shipped decision, blocked or refused counting as no rejection | upper bound ≤ 0.05 | 0; blocked rate reported |
| L8 | skewed noise behind a curved signal, arm mean, default | 5,000 | 2 | 8,000 | as L7 | upper bound ≤ 0.05 | 0; blocked rate reported |
| M2 | the fits of L7, step 5 without its unseen events | | | | the mutated decision | lower bound ≥ 0.05 | 0.13 |
| M3 | the fits of L8, no step 5 | | | | the mutated decision | lower bound ≥ 0.05 | 0.42 |
| C1 to C4 | the same fits | as L1 to L4 | | | the shipped decision | upper bound ≤ 0.05 | below 0.004 |
| M1 | the fits of L1 and L3, `critical_value` set to 0 | | | | the mutated decision | lower bound ≥ 0.40 | 0.46 to 0.58 |
| N1 | correct parametric learners, ATE, default | 5,000; 50,000 | 2, 5, 10 | 1,000 | the shipped decision | upper bound ≤ 0.05 | 0 |
| P1 | kNN with `4√n` neighbours, ATE, default | 5,000; 50,000 | 2 | 400; 200 | the shipped decision, `δ = 0.75` | lower bound ≥ 0.80 | 1.00 |
| P3 | ridge learners, ATE, default: penalty 0.05 at 5,000 and 0.02 at 20,000 | 5,000; 20,000 | 5 | 400; 200 | the shipped decision, `δ = 0.75` | lower bound ≥ 0.80 | 1.00 |
| D1 | the fits of L1, default, not gated | | | | `Σ̂` from the evaluation fold; the third-order term dropped; the plus sign; no support checks on a level held by 2% of rows | reported | |
| P2 | ridge learners, normal outcome with 14% treated, and gamma outcome (shape 4), ATE, default | 5,000 | 2 | 400 each | share of draws above the threshold that step 5 blocks | upper bound ≤ 0.15 | at most 0.03 |
| D3 | the law under "What no check can see", arm mean, default: `M` = 30 at the boundary; `M` = 45 with `CS` = 0.22 population SEs; not gated | 5,000 | 2 | 8,000 each | the shipped decision, and with the null read against both SEs | reported | 0.20; 0.16 by both SEs |
| D2 | the fits of P1, and P1 at `K = 5, 10`, not gated | 5,000 | 2, 5, 10 | 400 | power, TMLE bias/SE and coverage, for the docs | reported | |

Bounds are one-sided 99% Clopper-Pearson. The scope expected the correct test to reject at `α/2` on the
boundary. Under 2.4 the combined rule is far below that, so a combined rate alone would say little: **the fold-tail gates L1 to L4 and L9 are the
real test of the per-fold limit** on ordinary laws, since the union bound rests on it. L5 to L8 are the declared exceptions: their fold tails are above nominal at finite `n`, so they gate the claim that ships, and their page and the docs give the fold tails.
L6 sits just inside the count, so it cannot show that the count is there. L7 and L8 can: M2 requires the same fits to reject above 0.05 once the unseen events are dropped, M3 once step 5 is off. Their ceiling is 1.5 times nominal, the ratio
`inverse-weight-calibration` used for its redraw reference. Read on one fold per fit, so draws are independent. The tails run below nominal, so
these cells would also pass a rule that forgot the split over `K`; W10 catches that, and the docs do not cite the study for it.

**Sizing.** Allowed rejections and pass probabilities: L1, L3, L4 122 of 8,000 (0.986 at a true rate of exactly nominal, above 0.9999 at 0.009); L2 17 of 8,000
(0.990 at 0.0012, above 0.9999 at 0.0006) and 42 of 16,000 (above 0.9999 at 0.0012); L9 at five folds, 0.0075 against at most 0.003, above 0.9999; L5 to L8, M2 and M3 far inside their gates; P2, each of its two laws gated alone, 0.03 against 0.15 at 400 draws, above 0.9999. At
`n = 50,000` the tail should move toward nominal, so the design test sizes every cell on a pilot of its own law (2,000 draws; seeds apart) and must give a joint pass probability of at least 0.90 before the declaration; at the current pilot rates the product is above 0.97. If a pilot reads
nearer the ceiling, `R` goes up, not the ceiling. If the pilot fold tail of L5 or L6 is above 0.05, or its combined rate above 0.01, the support rule goes back to review before any declaration.

**Red cells.** A red L1 to L9, C1 to C4 or N1 means the shipped level claim is false: stop, diagnose, no registration. A red M1 means the boundary law is not at the boundary, and a red M2 or M3 that its cell no longer tests the check. A red P1 or P3 withdraws its power sentence in the docs. A red P2 sends step 5's limit back to review. No cell may be reclassified as reporting.

**Comparator.** None. No maintained implementation of LMR's test was found; the paper's simulation code is not a package. This blocks
nothing (`docs/architecture-invariants.md`, "Theory and comparators").

**Budget.** From the pilot's timings: boundary fits about 0.3 s at 5,000 and 2 s at 50,000; kNN about 2 s and 35 s. The default dictionary adds 3.5 s a draw at
50,000 with ten folds. Total about 50 core-hours, one cloud runner for about 13 hours on 4 cores. The brief is written after the smoke.

**Existing studies.** None sits on a changed path: no estimator, SE or label changes.

## 6. Plots and assessment

Adds one diagnostic operation, `product_rate`, and one result class, `ProductRateTest`. No estimator, engine, target family, estimand, option of a fit or support-key value, so **no new
kind in `KINDS`** and no entry in the plot matrix.

- Capability sweep: every existing kind gets the `product_rate` row. Most kinds fit in sample and refuse; the kind built by `cross_fitted()` runs it.
- `run_all`, `assess`, `validate_result`: skipped with "needs delta" unless `arguments={"product_rate": {"delta": ...}}`; not in `VALIDATION_OPERATIONS`.
- Public plots in `cleverly.plotting`: unchanged, since none reads this result. `ProductRateTest` has no `plot()`: it is one number against one threshold.
- `refute`, `learners`, sensitivity operations: unchanged; none reads the new result, and it changes no fit.

## 7. Docs

| page | change |
| --- | --- |
| `docs/technical-reference/validation-methods.md` | section "Product-rate test" after "Inverse-weight calibration" (:820): null, statistic, fold rule with its proof, LMR's sign erratum, limits; the row in "Which operations each result family runs" (:1118) |
| `docs/user-guide/assessment.md` | how to run it, the `delta` table, how many outcome events per arm and fold it needs beyond those the covariates predict, and that with skewed costs the test often says nothing, what a blocked rejection means, the law no check can see with its rates, the fold advice of 2.4 with the power table by `n`, what each answer means |
| `docs/user-guide/methods-learners.md` | one pointer beside the other learner tools: users pick and validate learners |
| `docs/technical-reference/nuisance-learners.md` (:542, :621), `docs/technical-reference/cv-tmle.md` (:38, "cannot establish the product rate") | pointers to the test |
| `docs/technical-reference/method-evidence/product-rate-test.md`, `validation-grid.md`, `method-evidence/index.md` (toctree), `evidence.md`, `index.md` | the study |
| `docs/technical-reference/scope-and-refusals.md`, `docs/user-guide/capabilities.md` | the refusals and the row |
| `docs/api/sensitivity-validation.md`, `results-assessment.md`, `object-index.rst` | API |
| `docs/roadmap.md` | a section X133 for what stays refused (weights, clusters, CTMLE and DRTMLE, ratio and conditional targets, sequential products), in the same PR, because gap refusals cite it. The delivered part goes to `roadmap-delivered.md` |
| release notes, references page | the operation; both LMR papers |

The abstract of LMR says that no assumption-lean test of this kind can be consistent. The user guide says so in its first paragraph on the test.

## 8. Order of work

1. This plan's review, then the independent challenge, both closed. No library code before that.
2. `_product_rate.py` with W1 to W3, W10; refusals and wiring with T-refuse and the sweeps; the rest of the tests.
3. Study module, design test, pilot; docs.
4. Implementation review, then the independent review of the finished change.
5. Study design review, declaration, run, registration, PR.

One PR. X310's refusal of few folds comes first where it can: the docs page and the study cells follow it, and nothing here needs its code. No other dependency on an open row. X330 (support registry split) does not touch these files.

## 9. Open questions

1. **Is a test worth shipping that, at five folds, finds a bias of 2 to 3 SE at 5,000 rows and 1.6 at 50,000?** Recommended: yes. It is the only tool found that reads the product condition on the user's data, the intervals it catches
   cover at 0.6 or less, and each report states what it could not have seen.
2. **A stronger rule for ten folds under a stated learner-stability condition?** Recommended: not in this row. It needs a limit theorem for
   dependent folds, which the project treats as a hard stop. The roadmap section names it.
3. **A default `delta`?** Recommended: none. It is a tolerance, and a default would read as a standard.
4. **The name.** Recommended: `product_rate`. "Double robustness" would suggest that the estimate itself is tested.
