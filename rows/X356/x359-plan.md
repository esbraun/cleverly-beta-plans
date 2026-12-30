# X359 plan: the doubly robust projection without its alternation

A copy, kept because this row's plan builds on it. X359 is [closed](../../archive/closed/2026-12-30-X359.md); read any file named `rows/X359/...` with `git show 4f99690:<path>`. What merged is in cleverly-tmle PR #1372 and its docs.

Rev 7, 2026-12-30, after the review of the finished change (`rows/X359/independent-review.md`): the tilt's `Q_r` is trained and read at `ḡ`, the bounded probability that divides it, in the rows and in each slab. Read at the raw `ĝ` it leaves the span on the rows outside the bounds, and (9) often has no solution there. This replaces "trained and read at the raw `ĝ`" in sections 2, 2a.4 and 3.4.
Rev 6, 2026-12-30. Specify numerical zeros before column scaling, retain both existing refusals and sharpen the condition for shared coefficients. Both the measure in 2a.4 and the numerical zero rule were settled after seeing numbers.

Rev 5, 2026-12-30, after the second round of the independent review (`rows/X359/independent-plan-review-repeat.md`) and its check (`rows/X359/independent-plan-review-repeat-check.md`) (no blocker, 2 confirmed majors). The estimator of rev 4 is unchanged.
Rev 4, 2026-12-30, after the independent challenge (`rows/X359/independent-plan-review.md`) and its check (`rows/X359/independent-plan-review-check.md`): 8 confirmed majors, no blocker. The declared form is now one correction term after the ordinary TMLE, in place of a second fluctuation. Code read at cleverly-tmle `3e2fe8ff7`. **S2**, statistical ([early challenge](../../guide/early-challenge.md)): it changes the estimate, standard error and interval of every guarded
`DRTMLE(effect_modification=)` fit.

## 0. Sources

| source | locator read | what it gives |
| --- | --- | --- |
| cleverly-tmle `docs/technical-reference/dr-tmle/theorem.md` | "Appendix C", "The remainder terms", "The conditioning terms are linear in one error" and its case table | the expansion of Benkeser, Carone, van der Laan and Gilbert (2017) as the library reads it, and that with declared probabilities the ordinary TMLE interval is valid too |
| cleverly-tmle `docs/technical-reference/conditional-effects.md` | "The DR-TMLE projection" | the reported curve, and which fits show an interval |
| cleverly-tmle `docs/technical-reference/dr-tmle/targeting.md` | "The update order", "How many rounds" | the alternation, its exits and its known non-uniqueness |

The 2017 paper was not read again. Section 2 needs no theorem of it where an interval is shown: it uses only that the probabilities are declared.

## 1. Scope

**What is wrong.** A guarded projection fits `p` weighted reduced regressions per arm and alternates equations (8), (9) and (10). Three faults, all measured in section 2a:

| | fault | consequence |
| --- | --- | --- |
| E1 | equation (9) has `2p` columns `Q_r,j,a / g_a`. With reduced regressions that are polynomials of degree `d` in `g` they span at most `d + 2` functions, so three terms with cubic regressions are exactly collinear, and so are two terms with linear ones. Each round also rebuilds the columns from the `g*` it just moved | the loop stalls, runs out of rounds, or lands elsewhere after a change of 1e-12. 41% to 55% of natural fits with three terms and cubic regressions fail `score_check` |
| E2 | with declared probabilities `g_r2` estimates zero. Equation (10) then divides noise by noise and moves `Q̄` by an amount that does not shrink with `n`, in a direction the same data chose | bias of 0.5 standard deviations at 1,000 rows, and with trees a standard error half as large as it should be |
| E3 | the loop refits regressions on values that E2 moved | with trees the point has 2 to 3.3 times the error of the TMLE projection |

**What ships.** The alternation goes, for projections only.

- **Declared probabilities** (`treatment_probabilities=`): the *corrected form*. The targeting is that of `guard=()`, bit for bit. Then one term `C`, whose expectation is known to be zero, is subtracted: its projected mean from the estimate, and the term itself from the curve (section 2). Nothing moves the mechanism, and equation (10) is not solved.
- **Estimated mechanism**: the *one-pass form*. Equation (8), one fit of `Q_r`, one convex solve of (9) with its columns held at `ĝ`, one fit of `g_r1` and `g_r2`, one joint convex solve of (8) and (10). Every solve works on the span of its columns. The interval stays withheld (`reduced_regression_plugin`).

**Unchanged, bit for bit:** arm means, `guard=()`, missing outcomes, survival, longitudinal drift, and every other estimator. `solve_with_reduction` stays for arm means.

**Refused.** `update_order="benkeser"` and a `max_outer` other than the default, with `effect_modification=` and a guard: `invalid_declaration`, "A DR-TMLE projection is fitted in one pass, so `update_order=` and `max_outer=` have nothing to set. Leave them out." Refused before any learner. `guard=()` accepts both options today and keeps doing so.

**The guard in force.** With declared probabilities the fit uses `("Q",)` of the guard it was given: a declaration is a statement of fact, so if it is true `"g"` has nothing to guard against. **If the declared column is wrong, no equation repairs it.** Today's `"g"` guard does repair a simple case (true probability 0.5 ± 0.25 declared as 0.5: a contrast of -0.001 against -0.100). The docs promise no such protection, and `guard=()` never had it. The guard note, the user guide and the PR body say so: leave the column out when the probabilities are not known by design, and the interval is then withheld. This must not be silent. The guard note goes by the declared guard, so `("g",)`, whose guard in force is empty, prints the same caveat and not only the note of an ordinary TMLE. The record keeps the declared guard and gains the one in force, and the summary says that equation (10) was left out because the probabilities are declared (section 3.9).
`guard=("g",)` is then the ordinary TMLE projection: it runs, and it reads the label that `guard=()` reads.

**Not in scope.** Arm means share E2 with declared probabilities and flexible regressions: [X361](../X361/scope.md). They have their own registered studies, whose cells are calibrated, so they need their own plan.

### Withholding or warning first?

No. The question was whether a fit that did not solve should warn and lose its interval before the loop is repaired. The measurement says that this signal does not find the bad intervals.

| 2,000 fits at 1,000 rows, law `strong`, binary | fits | coverage |
| --- | --- | --- |
| `score_check` passes | 1,093 | 0.937, 0.926, 0.933 |
| fails, largest score below 0.01 SE | 519 | 0.950, 0.952, 0.934 |
| fails, 0.01 to 0.1 SE | 216 | 0.958, 0.921, 0.944 |
| fails, above 0.1 SE | 163 | 0.982, 0.933, 0.969 |

Half of the failing fits miss by less than 0.01 of a standard error, since the bar of `score_check` is `1e-3 SE / √n`. The rule would remove about 45% of the intervals and leave those that solve, which carry E2, on display.
Failing fits already read `experimental` with the unsolved equations named. The repair is one PR of moderate size, and after it a projection has no unsolved alternation to warn about.

## 2. Theory

Notation: `φ` the basis, `s(a) = ±1`, `M = P_n φφᵀ`, `D*(Q̄, g)` the curve of `Mβ`: `φ(τ − φᵀβ) + φ s(A)(Y − Q̄(A, W))/g(A | W)`, `τ = Q̄(1, ·) − Q̄(0, ·)`.

**Declared probabilities, the corrected form.** Let `g_0` be the declared probabilities. A fit or truncation curve whose `g_bounds` cut one is refused today, so no truncated copy is needed. A direct `estimator.retarget` does not ask, for any estimator; the declared form asks, with the same refusal (section 3.1).

1. Solve (8) as `guard=()` does: `P_n φ s(A)/g_0 (Y − Q̄¹) = 0`. `β̂_T = M⁻¹ P_n φ τ¹` is the ordinary TMLE.
2. Fit `Q_r,j,a`, the regression of `φ_j (Y − Q̄¹)` on `g_0(a | W)` in the training rows of arm `a`. Read it at the **nearest value of the index among those rows** (positive weight; a tie takes the smaller), so it is never read where it was not fitted.
3. `C = Σ_a s(a) Q_r,a/g_0,a · (1{A = a} − g_0,a)`, a vector of `p` columns.
4. Report `β̂ = β̂_T − M⁻¹ P_n C` and the curve `M⁻¹(D*(Q̄¹, g_0; β̂) − C)`. Its empirical mean is zero up to the residual of step 1.

*Why it is valid.* `E[1{A = a} − g_0,a | W] = 0`, so `P_0 C = 0` for *every* function `Q_r` of `W`, right or wrong. The nearest training value is still a function of `W` and of the training rows. `P_0 D*(Q̄, g_0)` is zero at the true `β` for every `Q̄`. With (8) solved, plugging in gives exactly
`M(β̂ − β_0) = (P_n − P_0)(D*(Q̄¹, g_0; β_0) − C)`.
Suppose that `Q̄¹` and `Q_r` converge in `L_2` to some limits, right or wrong, so that the weighted scores, summed in clusters, converge too, and that they are cross-fitted or in a Donsker class.

For each fold `k`, arm `a` and term, write `q_{−k,e}` for the cross-fitted `Q_r` at coefficients `e` of (8). With shared estimate `ê` and fixed limit `e_0`, require the following condition from `rows/X356/plan.md` rev 5, section 2. The shared estimate reads treatments and outcomes in the fold, so conditioning on covariates or assuming only convergence of the predictions in `L_2` does not suffice.

`n^{-1/2} Σ_{i in k} w_i (1{A_i = a} − g_0,a(W_i))/g_0,a(W_i) · {q_{−k,ê}(W_i) − q_{−k,e_0}(W_i)} → 0` in probability.

Then the estimate is asymptotically linear with the reported curve. The interval needs neither `Q̄` nor `Q_r` to be consistent.
**Both parts of the condition matter in practice.** `P_0 C = 0` needs `Q_r` not to follow the row's own `A` and `Y`. An in-sample tree with 5 rows a leaf, or a function with 100 steps, does follow them, and its interval is too short (section 2a.3). A cross-fitted `Q_r` with no limit fails too. Every text that says that `Q_r` need not be consistent says beside it: converging to some limit, and cross-fitted or in a Donsker class such as a fixed low-degree polynomial.
*Weights.* A declaration beside weights is the mechanism of the weighted law, and the `"sample"` reading refuses a guard, so the weighted mean of `C` has expectation zero too. Clusters sum `C` with the curve.

*What `C` buys.* With two arms and independent rows of equal weight, if `Q_r` is consistent for `E[φ_j(Q̄_0 − Q̄) | g_0]`, `C` is the projection of `D*` on the scores of the mechanism along these columns, and subtracting it can only narrow the interval. With unequal weights or clusters the interval is valid and can be wider even then (7% in a law built to show it). If it is not consistent, the interval is valid and can be a little wider than the TMLE projection's (6% at worst from 1,000 rows, with linear regressions). For a pair out of more arms the interval is valid and can be wider even then, since the arms have different indices.

*Why not a second fluctuation.* Rev 3 fluctuated `Q̄¹` until its score equalled `P_n C`. That target can have no finite solution, the library's separation check does not see it, and each stopping rule would need the term. The two forms are equal to first order. Measured on the same draws they cover alike, and this one is slightly less spread at 100 and 1,000 rows (check, finding 1).
The price: `β̂` is not the projection of the targeted contrast `τ¹`, so the docs say that it is a TMLE plus one correction. Coefficients of a difference-scale projection have no bounds that the correction could leave.

*Why the nearest training index.* A cubic fitted without a site's arm and read at that site takes any value there. Two trials, 2,000 draws, cubic, results (`rows/X359/evidence/results-rev4-nearest.txt`):

| trial | rows | TMLE projection | as fitted | clipped to the range of the index | nearest index |
| --- | --- | --- | --- | --- | --- |
| 1% of rows at a 4:1 site, the end of the range | 1,000 | 0.949, 0.933 | **0.863, 0.862**, spread 3.6 | 0.947, 0.933, spread 1.01 | the same |
| 1% of rows at 0.65, between sites at 0.51 and 0.80 | 300 | 0.941, 0.913 | 0.917, 0.897, spread 6.7 | **0.918, 0.899**, spread 1.41 | 0.937, 0.910, spread 1.02 |

Cross-fitting does not repair the first two columns. Clipping the *value* of `Q_r` to the range of its targets repairs the first trial as well, but that range depends on how the user codes the basis: recoding then moves an estimate by up to 5 standard errors, where the nearest index moves it by 1e-11. That is the fault of X356, and this row must not add to it.

*What it costs.* Where a small site lacks an arm and the outcome fit is weak, a linear regression read directly can do better. With 4% of 1,000 rows at 0.05, the rest between 0.45 and 0.80, a constant outcome fit and a continuous outcome, the first coefficient covers 0.890 for the TMLE projection, 0.838 for the nearest index and 0.922 read directly. With fitted main effects the order is 0.929, 0.958, 0.927. The loss is gone at 4,000 rows, where the site always has the arm. The sparse-arm rule does not see such a site, since it counts the rows that are present. So the record keeps, for each arm, the largest distance between a row's index and the index it was read at, and `correction_check` prints it. It changes no label.

*Linear remainder* ([rule](../../guide/science.md#the-linear-remainder-check)): the term is linear in `g_n − g_0`, which is zero here (H2). The interval ships.

*Why equation (10) goes.* Its purpose is the remainder of a wrong mechanism, and that is zero here. Its covariate is `H = 1_a ĝ_r2/g_r1` with `ĝ_r2 = O_P(n^{-1/2})` noise. With a wrong `Q̄` its score `P_n H(Y − Q̄)` is of order `n^{-1/2}` and its information `P_n H²` of order `n^{-1}`, so the coefficient grows as `n^{1/2}` and `Q̄` moves by an amount of order one.
The direction depends on `1_a − g_0` of the same rows, so `Q̄*` has no fixed limit, and the expansion above does not apply to it. Repeated, the regressions are fitted on that moved `Q̄`.

*Why not the tilt of the mechanism.* The published form moves `g` along `Q_r/g` until `P_n C = 0`. Both forms have the same curve to first order when `Q_r` is consistent. The tilt was tried with its columns held at `g_0`, which removes E1.
It fails where a declared probability is near 0 or 1: the tilted value reaches the bound, and some fits at 300 rows end without a finite estimate. Dropping the tilt in such fits (47% of them in law `two` at 1,000 rows) biases the estimate by up to 0.29 standard deviations, because the data choose which fits are dropped. The corrected form never divides by an estimated probability.

**Estimated mechanism, the one-pass form.** The theorem asks for three equations solved at consistent reduced regressions, not for a route. The columns of (9) are held at `ḡ`, the initial `ĝ` at its bounds, so it is a logistic likelihood with a concave objective. Against columns at `g*` the equation differs by `P_n Q_r(1/g* − 1/ḡ)(1_a − g*)`, a product of two small terms when the mechanism is consistent. When it is wrong and `Q̄` is right, `Q_r` is noise and (9) moves `g` by order one, the mirror of E2. The point stays consistent through `Q̄`, and the interval is withheld. `Q_r` is read at its own index here, as today: the tilt is bounded, the first trial above does not break it, and clipping the index raises the error by up to 40% (law `two`, 1,000 rows, estclamp.py (`rows/X359/evidence/estclamp.py`)).
`D_A` is reported with the same `ḡ` in its denominator, so the equation solved is the one the curve reads. Equations (8) and (10) are one concave fit on `p + Kp` columns for `K` arms, `p` for (8) and `p` for each arm for (10), as the code builds them today. The columns of an arm outside the pair are zero in the rows of the pair, and those of the pair are zero in its rows. So they solve the scores that the record and `correction_check` hold for that arm, and do not move the pair. The point solves (8) at `(Q̄*, g*)`, so it is consistent when either nuisance is, as before, provided that the reduced regressions, scaled as the solve scales them, do not follow the row's own `A` and `Y`. An in-sample tree can break the point too. (9) and (10) are solved with their columns held at the values of the one pass.
E2 is not removed here: with an estimated mechanism no fit knows that `g_r2` is zero, and dropping (10) would drop the protection the guard names. Its effect on the point is small once nothing is refitted on it (section 2a). The interval stays withheld for the reason it is today.

**Numerical zeros before scaling.** Write `R(x) = √(Σ w_i x_i² / Σ w_i)`. In the estimated form compare each observed column `h` with its size `S` before cancellation. Use the term as coded and evaluate the following expressions on the scoring rows. Each extra block orders columns first by term and then by arm.

| Equation | Observed column | Natural size |
| --- | --- | --- |
| (8) in the joint solve | `φ_j s(A)/g*_A`, zero outside the pair | `R(h)`. No fitted residual enters. |
| (9) | `±Q_r,j,a / ḡ_a` | `R(φ_j / ḡ_a)`. The target is `φ_j (Y_scaled − Q̄¹_a)` with unit residual scale. The binary lower arm has a minus sign and uses the complement of the bounded upper probability. Separate margins use positive signs. |
| (10) | `1_a g_r2,j,a / b_a` | `R(1_a φ_j / (t_a b_a))`. The target is `φ_j (1_a − t_a)/t_a`. Replacing the treatment residual by unit scale leaves its divisor in place. The observed column adds the indicator and a second divisor. |

Here `ḡ` uses the initial probabilities at the active bounds. In (10), `t` is the current probability after any tilt, bounded at the reduced fit's recorded `g_bounds`, and `b` is `g_r1` at the active targeting bounds. These bounds can differ on a truncation sweep. Counterfactual rows use the same coefficient map as observed rows.

Drop `h` if `R(h) ≤ 1e-12 S`, assigning it coefficient zero. An empty tilt leaves the margin and its carried predictions unchanged with zero iterations. By weighted Cauchy–Schwarz the original score against residual `r` satisfies `|P_n hr| ≤ R(h) R(r) ≤ 1e-12 S R(r)`, about `1e-12 √n` standard errors on the natural score scale. The actual standard error can be smaller than this comparison scale. A fitted zero at 1e-16 to 1e-15 of its size would otherwise become a unit column. Multiplying a term and its regression by any nonzero constant scales both sides by its absolute value. Translation can mix terms. Check a signal proportional to the spread at both `0 ± 1` and `98.2 ± 0.9`, including changes of sign and units by factors of 1e-6 and 1e6.

**The span of the columns.** Scale the remaining columns to unit weighted RMS and retain singular values above 1e-9 of the largest. For `m` columns a dropped direction leaves a score, in the scaled columns, of at most `1e-9 √m` times the root mean square of the residual (both weighted), which is all that the expansion reads. It can still separate fitted values; that is accepted, since a direction this thin is rounding noise. With more than two arms each arm's tilt has its own map. The coefficients reported are those of least norm in the scaled columns.

**Estimand, identification.** Unchanged.

## 2a. Early challenge

Laws (all with declared probabilities, in measure.py (`rows/X359/evidence/measure.py`)): `trial` 1/2; `strata` 1/3, 1/2, 2/3 by site; `score` a logistic rule; `two` and `strong` two normal modifiers with an interaction the outcome regression omits. Three-term basis, main-effects outcome regression. The corrected form: addform.py (`rows/X359/evidence/addform.py`), form `n`, numbers in results-rev4-nearest.txt (`rows/X359/evidence/results-rev4-nearest.txt`). Earlier runs: results.txt (`rows/X359/evidence/results.txt`).

1. **Can it work at all?** Law `two`, continuous outcome, cubic regressions; Monte Carlo error 0.004, and 0.002 at 10,000 draws:

   | rows, draws | TMLE projection | corrected form | its spread over the TMLE's | its SE over its spread |
   | --- | --- | --- | --- | --- |
   | 1,000, 4,000 | 0.946, 0.929, 0.928 | 0.938, 0.930, 0.935 | 0.88, 0.88, 0.79 | 0.962, 0.941, 0.958 |
   | 4,000, 10,000 fresh | 0.951, 0.944, 0.942 | 0.947, 0.946, 0.945 | 0.87, 0.88, 0.80 | 0.991, 0.981, 0.985 |

   Loss of coverage against the TMLE projection over the five laws and both outcomes, 27 different coefficients, 1,000 draws a cell:

   | rows | cubic: mean, worst | linear: mean, worst |
   | --- | --- | --- |
   | 100 | 0.014, 0.037 | 0.004, 0.018 |
   | 300 | 0.003, 0.016 | not run |
   | 1,000 | 0.002, 0.012 | 0.000, 0.005 |
   | 4,000 | 0.001, 0.012 | not run |

   Trees with 40 rows a leaf, four laws, continuous: mean 0.002 and worst 0.008 at 1,000 rows, 0.003 and 0.014 at 4,000. Five folds, laws `two` and `trial`, cubic and trees: at most 0.006.
   *Bias.* Reading the nearest index adds some, which falls with the sample: law `score`, 1,000 rows, -0.18 and 0.19 standard deviations on the first two coefficients against -0.06 and 0.06 for the TMLE projection; law `two`, 4,000 rows, -0.10 and 0.09 against -0.06 and 0.04.
   *Other designs* (own4.py (`rows/X359/evidence-review/r4/own4.py`), written for the review from section 2, clipped index, which agrees with the nearest within 0.002 on these laws; 1,000 to 2,000 draws): lognormal weights, 100 clusters of 1 to 60 rows, both together, and a constant index lose at most 0.007. The shipped loop covers 0.45 to 0.80 with these trees (40 draws, X356).
   The shipped fit on law `two` at 1,000 rows covers 0.964, 0.907, 0.896 (193 fits with an interval) with a bias of -0.52 standard deviations on the first slope. With guard `("Q",)` that bias is 0.00, which isolates E2.
   On the registered study's law (4,000 draws at 4,000 rows, `Q_r` as fitted): coverage 0.955, 0.941 and spread 0.96, 0.95 of the TMLE's. The estimated form there (study_law.py (`rows/X359/evidence/study_law.py`), 2,000 draws): SE ratios 1.134 and 1.026 with the correct mechanism (registered: 1.128 and 0.979); the slow mechanism biased by -0.90, -1.26, -1.48 and -0.54, -0.66, -0.96 standard deviations at 4,000, 16,000 and 64,000 rows, growing as its control requires.

   *What it costs.* The shipped fit is narrower in law `two` (spread 0.69, 0.71, 0.67 of the TMLE's at 4,000 rows, against 0.88, 0.89, 0.81), because equation (10) recalibrates the wrong `Q̄` by accident. A better outcome regression gets that gain honestly. It is not kept, since its interval has no argument behind it. So some intervals get wider: at 1,000 rows, in three binary fits that read `supported`, by up to 7.7%. A spline reduction loses the `supported` label and keeps its interval (section 3.10).

2. **Which routes reach the code?**

   | route | answer |
   | --- | --- |
   | in sample | covered, run above. A reduced learner that follows single rows needs cross-fitting (2a.3) |
   | cross-fitted, `reduced_crossfit="foldwise"` | covered by the argument, `experimental`. Five folds run above with `Q_r` out of fold; the leave-two-out slabs are tested in section 4 |
   | cross-fitted, `"pooled"` | runs, `experimental`. Its targets come from fits that saw the fold, so there is no argument for a flexible `Q_r` |
   | weights, clusters, `repeats=` | covered; every mean above is weighted, and `C` is summed in clusters with the curve. Tests |
   | probabilities outside `g_bounds` | refused today, before any learner, also on a truncation curve; the declared form also asks in a direct `retarget` |
   | a pair of a multi-arm treatment | covered: `C` sums the two arms; the one-pass form tilts each arm alone, as today. Precision: section 2 |
   | bootstrap, replicate weights including JK1, truncation curves, `retarget` | each refits or retargets through the same entry, tested one by one |
   | `simulated_confounding` for a projection coefficient and `cluster_variance="jackknife"` for this fit | both refusals on BASE stay |
   | `step_bound=`, `stopping=`, `iterate="best"` | declared: they set the ordinary solve of (8), as with `guard=()`, and nothing else is solved. Estimated: they set (8), and the joint solve runs to `RULE_TOL` with no step bound |
   | constant probabilities (`trial`), or few values (`strata`) | covered: one to three functions in the span; both in the runs |
   | strata, missing outcomes, log ratio, `one_step`, `evaluation=`, bivariate | refused today, unchanged |
   | estimated weights, replicate design | status unchanged |
   | loaded results | the version warning is the contract |

3. **Which input would break the rule?** Three did, and each has an answer. Two were found in review.

   *Extrapolation.* The first trial of section 2, 2,000 draws, cubic, with the nearest index:

   | rows | TMLE projection | corrected form | as fitted |
   | --- | --- | --- | --- |
   | 300 | 0.947, 0.914 | 0.943, 0.910 | 0.885, 0.902, spread 8 times |
   | 1,000 | 0.949, 0.933 | 0.947, 0.933 | **0.863, 0.862**, spread 3.6 times |
   | 1,000, five folds | 0.949, 0.933 | 0.951, 0.932 | 0.898, 0.895, spread 4.7 times |

   *An in-sample `Q_r` that follows single rows.* The forms differ little here, so these numbers of the second-fluctuation form stand for both (own.py (`rows/X359/evidence-review/own.py`), own_cf.py (`rows/X359/evidence-review/own_cf.py`), 2,000 draws; the last row study_forms.py (`rows/X359/evidence-check/study_forms.py`), corrected form, 4,000 draws):

   | `Q_r` | rows | TMLE projection | in sample | `Q_r` cross-fitted |
   | --- | --- | --- | --- | --- |
   | trees, 5 rows a leaf | 1,000 | 0.946, 0.932, 0.933 | **0.897, 0.898, 0.900** | 0.946, 0.932, 0.933 |
   | the same | 4,000 | 0.944, 0.941, 0.941 | **0.905, 0.891, 0.893** | 0.949, 0.935, 0.941 |
   | the nearest row | 1,000 | 0.946, 0.932, 0.933 | **0.684, 0.660, 0.689** | |
   | a function with 100 steps, registered law | 1,000 | 0.950, 0.938 | **0.927, 0.914** | |

   The shipped loop covers 0.107, 0.153, 0.000 with 5 rows a leaf, and 0.815, 0.780 with 100 steps. The tree reads `experimental` in sample through the Donsker gate. **The 100 steps read `supported` today**, since the gate admits a spline of any number of knots. Section 3.10 closes that for projections.

   *Small samples.* At 100 rows with cubic regressions the loss is up to 0.037.
   *A pair of three arms* with a varying index: 0.899, 0.828 against 0.913, 0.846 for the TMLE projection at 1,000 rows, and 0.912, 0.843 against 0.923, 0.871 at 4,000. The TMLE covers too little there too, and a pair reads `experimental`; it stays so, and the limits text says it.

   Stability of the point under a change of 1e-12 in the estimated logit (est.py (`rows/X359/evidence/est.py`), 60 draws a cell), largest move in SE:

   | law, regressions | loop | one pass | error of the loop, of one pass (TMLE = 1) |
   | --- | --- | --- | --- |
   | `score`, cubic | 0.7 | 7e-12 | 0.95 to 1.03, 0.98 to 1.01 |
   | `score`, linear | 2 | 4e-12 | 0.96 to 1.00, 0.98 to 1.01 |
   | `two`, wrong mechanism, cubic | 0.8 | 2e-11 | 1.05 to 1.47, 1.03 to 1.43 |
   | `strong`, trees (change of 1e-6) | 6 | 0.1 | **2.09 to 3.31**, 0.97 to 1.07 |

   So the tree case belongs to this row: the loop amplifies it.
4. **What ends the row?** The library's point and first-order curve (`_first_order_curves`) must reproduce a reference at 1e-8 of a standard error, on five draws of each law. The reference starts from the library's own initial `Q̄` and `ĝ` arrays, because a second fit of the outcome GLM alone differs by up to 1.2e-3 SE. For the estimated form it trains `Q_r` on the untruncated `ĝ` and solves the bounded score, not the raw score followed by a clip; it is judged by its score. One draw has an active bound after the tilt, one has not, and one has a raw `ĝ` outside the bounds before it. Standard errors are not compared, because the library adds a leverage correction. If this fails, the build is wrong and stops.
   If the pilot of section 5 puts the whole 99% interval of a declared-mechanism SE ratio outside 0.95 to 1.05, the theory above misses something and the row returns to planning.

**The rank.** S1 needed an interval that reads `supported` and covers too little. The rule was fixed before the run (severity-rule.txt (`rows/X359/evidence/severity-rule.txt`)). Law `strong`, binary, fresh draws, intervals that read `supported`: 0.942, 0.920, 0.932 at 1,000 rows (878 fits) and 0.926, 0.959, 0.967 at 4,000 (338). None is below 0.93 by two Monte Carlo errors. The undercovering cells have a continuous outcome or trees, and read `experimental`. S2.

## 3. Code

1. **Declared form.** The dispatcher (`tmle.py:10081`) sends an `effect_modification` group with a set of `Q_r` alone to the ordinary branch, so submodel, floor, stopping and step bound are those of `guard=()`. After it, the refit closure of `_reduction` fits `Q_r` once at `Q̄¹`, on the slabs when foldwise. `_solve` and `_solve_rows` (`tmle.py:11031`, `11349`) gain `carry=()`, filled by `_Companion.slabs_of(...).outcome_carry(...)` and read back from `Fluctuation.carried`, so each slab moves by the same clipped steps. A rebuild from `epsilon` would not be exact. It returns the ordinary `Fluctuation` with a reduction record. The bound check of section 2 stands before the dispatcher, where the bounds of the group are resolved (`tmle.py:10062`), for every projection with declared probabilities and a nonempty declared guard, so `("g",)` gets it too.
2. **Nearest index.** `fit_reduced` reads a declared projection's `Q_r` at the nearest index among the positive-weight rows of arm `a` that trained the fit that predicts, which is the fold's own fit under `"pooled"` and `"foldwise"` alike, for the rows and for each slab. No other caller changes.
3. **Point and curve.** `effect_modification_coefficients` (`influence.py:7253`), which already takes `corrections`, gains `corrects_point: bool`. It is true when the draw's record has a `point_correction`, and `TargetContext` carries it from `tmle.py:11781` to `targets/base.py:665`. When true, `beta` loses `M⁻¹ P_n w C` right after `model.project`, on the outcome's scale, and every later use of `beta` (the plug-in factor, the leverage pieces) reads the corrected one. This is the one place where a difference-scale projection makes its coefficients, so refits, retargets and cached curves follow. `C` stays a fixed term for the leverage.
4. **Estimated form.** `solve_projection_once(...)` in `estimators/targeting.py`, called where `needs_reduction` holds: (8), `Q_r` trained and read at the raw `ĝ`, `solve_bounded_mechanism` once, started at the raw `ĝ`, on the reduced columns of `Q_r/ḡ`, where `ḡ` is the initial `ĝ` at its bounds and, with two arms, the lower arm is one minus the bounded upper arm, `g_r1` and `g_r2` once, one joint solve of (8) and (10). Its first solve takes `floor_source(...).at()` and its second `.continued()`. `solve_with_reduction` loses its projection branch, and `targeting.py:1975-1991` its override of `free_basis`.
5. `fluctuation/_span.py`: `span_basis(columns, weights, sizes) -> (reduced columns, back-map)`, used by the tilt and the joint solve. Scores and thresholds of (9) and (10) are recomputed in the original `pK` columns after it, so no record holds a score of a reduced column. A guarded projection with `target_weights=True` and two terms is refused today and stays so.
6. **Records.**

   | field | declared | estimated |
   | --- | --- | --- |
   | `Fluctuation.mechanism` | `None` | the tilt |
   | `ReductionFluctuation.guard` | the guard in force, `("Q",)` | the declared guard |
   | new `ReductionFluctuation.point_correction` | `P_n w C`, `p` numbers, treated minus reference, in outcome units, before `M⁻¹`. The identity row does not scale it again | `None` |
   | new `ReductionFluctuation.nearest_distance` | one number per arm, over the rows of positive weight | `None` |
   | new `ReductionFluctuation.mechanism_index` | `None`: `g_0` serves both places | `ḡ`, the array that divided the columns of (9), for the denominator of `D_A`. The residual reads the returned, bounded `g*` |
   | `rounds`, `max_outer`, `trace` | 1, 1, one row | the same |
   | `exit_reason` | `"tolerance"` when every equation is solved, else `"cap"` | the same |

   With declared probabilities the stored score of (10) is an empty array, and the entries of (9) and (10) in the one trace row are missing (`nan`), not zero.
7. **The set.** `ReducedSet` may hold `qr` alone: `g_r1` and `g_r2` are `None`, together or not at all. That is a full construction and not a partial refit, so `fit_reduced`, its slab branch, `_replace_families`, `__post_init__` and `bounded_gr1` accept it. No placeholder numbers.
8. **Correction parts.** `reduced_correction_parts` takes `mechanism_index`, passed by `correction_parts` (`tmle.py:12486`), which every reader calls. It enters the denominator of `D_A` only; the residual reads `reported_mechanism`. Without `g_r2` there is no `D*_Q` row and no `gr1_margin`. The arm-mean branch does not change.
9. **Checks.** The score row of (8) stays as it is, since (8) is solved to zero. `validation/drtmle.py` gets a third state beside solved and unsolved, *subtracted*: the arm rows of `C` report means as `diagnostic`, one identity row for each term and draw compares the signed pair with `point_correction`, and the sentence reads "the estimate subtracts the mean of this term and the curve subtracts the term". `_term_rows` reads the recomputed `pK` scores. It also prints `nearest_distance` as `diagnostic`. Files: `validation/drtmle.py`, `validation/score.py`, `_score_summary.py`, `_summary/vocabulary.py`, `_method_summary.py`.
10. **Families and guard in force.** `DRTMLE.guard_in_force(data)`: for a projection with declared probabilities the declared guard without `"g"`, else the declared guard. `DRTMLE.reduced_families(data)`: `("qr",)` or `()` for such a projection, else what is fitted today.

   | reader of the families | today |
   | --- | --- |
   | `_refuse_classifier_regression_slots` (`drtmle.py:1882`) | refuses a fit over a learner it would not train |
   | learner resolution in `_fit_reduced` (`:1627`), `kept_roles` | resolves all three |
   | `_plan_extras` (`:1247`) | loops over arms only. It now multiplies `Q_r` and `g_r2` by the number of terms and counts one refit exactly: 12 `Q_r` fits for two arms and three terms in sample |
   | `_in_sample_learners` (`_support.py`) | counts learners never fitted |

   | reader of the guard in force | what it decides |
   | --- | --- |
   | the key in `_support.py`, with `reduced_crossfit`; the default guard in `_support_families/_build.py:75` stays, since the arm-mean rows read it | the label |
   | `_foldwise` | the leave-two-out designs, the three-fold minimum, the one-step refusal |
   | the branches on `self.guard` in `_nuisances`, `ReductionSpec(guard=)`, the refit closure | what is fitted, and the refusal of untrainable stratum folds |
   | `_uses_corrections` (`TMLE`, `AdaptiveIPTW`, `DRTMLE`) | `solved_corrections`, read by `assessment.py`, `sensitivity/positivity.py`, `_tilt_targeting.py` |
   | `_inference_status` | the interval withheld under weights declared estimated |
   | `ReducedFit`, which gains `guard_in_force`; `ReducedFit.describe`, the summary header, the guard note, `GUARD_SENTENCES`, `validation/_fit_record.py:493`, `_learner_assessment.py`, `effect_modification.py:280` | the texts: equation (10) was left out because the probabilities are declared |

   `_reduction_configuration_refusal` keeps comparing declared guards, and gains `data` for its comparison of `reduced_crossfit`. The constructor has no data, so with `effect_modification=` set it leaves the three-fold minimum to the fit. `group_clipping` (`sensitivity/positivity.py:1262`) gives its count when the record has a `point_correction`; arm means keep their reading. Two readers of "a reduction record exists" ask instead whether the curve has other terms in its mean, which the declared form has not: `inference/replicate.py:560`, the check of the curve's mean, and `validation/score.py:1126`, the bound on the remaining score.
   *The label.* For a guarded projection the in-sample reduced outcome learner reads `supported` only when it is linear, a class that declares itself, or a pipeline of `_fixed_basis_transforms()`, which has no splines, that ends in one of these two. Any other reads `experimental`.
11. `estimators/drtmle.py`: the two refusals of section 1, and the docstring.

## 4. Tests (`tests/unit/test_drtmle_projection_once.py`)

- *Against the reference* of 2a.4, both forms. Mutations, declared form: `C` left out of both the point and the curve; the sign of an arm; the scale of the outcome.
- *`P_0 C = 0` for a wrong `Q_r`.* On an exact law with declared probabilities and a deliberately wrong, nonzero `Q_r`: the point is the truth and the curve is the derivative of the estimator. Mutations: `C` left out of the curve alone, and out of the point alone. A change that both share leaves a valid estimator, so this test cannot see it.
- *The targeting is that of `guard=()`*: the fluctuation agrees bit for bit under each `stopping=`, `step_bound=` and `iterate=`. The curve's mean equals the residual of (8), below 1e-10 SE at the default.
- *Nearest index.* A small site that lacks one arm, once at the end of the range and once inside it: the point stays within one standard error of `guard=()`. Mutations: as fitted, for the first; clipped to the range, for the second. In the first two trials `nearest_distance` equals the gap computed by hand. An exact recoding of the basis moves a fit with cubic or linear reductions by less than 1e-8 SE. Mutation: values clipped to the range of the targets.
- *Collinear columns* (estimated form). Three terms with cubic regressions, two with linear, a constant index, three distinct values: solved, equal to the fit on hand-reduced columns, scores recomputed in the original columns. Mutation: no span step.
- *Stability.* A change of 1e-12 in the declared or estimated logit moves the estimate by less than 1e-8 SE, for each guard, on laws whose index varies. A constant index is left out: noise around one value is a new regressor, and the estimate can move by 0.1 SE between two valid answers. Mutation: the alternation.
- *Equation (10) is absent with declared probabilities*: guards `("Q", "g")` and `("Q",)` agree bit for bit, and so do `("g",)` and `guard=()`: point, curve, interval, status and label, in sample, cross-fitted with five folds, with two (`("Q", "g")` against `("Q",)` with `reduced_crossfit="pooled"`, since the default refuses both), and with weights declared estimated. The summary is rendered at each guard. With an estimated mechanism (10) is solved, on a law where it is nonzero.
- *Index.* `ĝ` 0.4, `g*` 0.5, `I` 1, `Q_r` 0.2 give `D_A` 0.25, not 0.20 or 0.30.
- *Learners.* A binary outcome with the residual slot unset fits under `("Q", "g")`, and with both regression slots unset under `("g",)`. An estimated mechanism keeps both refusals. The planned count equals that of a counting learner.
- *Labels.* An in-sample tree and a 100-step spline as `reduced_outcome_learner` read `experimental`; a cubic reads `supported`; a tree as `reduced_treatment_learner` alone changes nothing with declared probabilities.
- *Checks.* Arm means of 0.03 and 0.01 give the identity 0.02. Collinear columns pass through `correction_check`.
- *Routes*: each row of 2a.2, with the foldwise fit checked against a hand-written leave-two-out computation, on one draw where a prediction touches the outcome floor, and a direct `retarget` at bounds that cut a declared probability refused.
- *Nothing else moves*: arm means at each guard and update order, stratified, missing-outcome and `guard=()` fits, byte for byte.

*Existing tests that change*; the PR body lists each edit:

| test | change |
| --- | --- |
| `test_drtmle_projection.py`, `TestTheKnownMechanism.test_equation_nine_is_solved_per_arm_and_term` | no tilt, a `point_correction` of `p` numbers |
| the same, `TestTheFiniteSampleWitness` | the declared mechanism is not moved, and `C` is not zero |
| the same, `TestTheCurve.test_the_rows`, `TestTheCorrectionCheck` | the arm rows of `C` and the identity rows |
| the same, the six-score test with three arms | keeps its purpose, with an estimated mechanism, and also asserts that the six scores of (10) are solved |
| `test_projection_basis.py:1319`, `test_projection_fold_rank.py:260-280` | drop the exceptions made for the alternation's raw columns |
| `test_projection_deciding_outputs.py:235` | the size of the corrections on a declared fit is measured again |
| `test_projection_methods_design.py` | section 5 |

`test_reduction_alternation.py` keeps its arm-mean cases.

## 5. Studies

The change moves every guarded projection, so the evidence behind `T49.drtmle.known` and `T49.drtmle` no longer describes the shipped fit. `projection-methods` renews both. The few-cluster study stands if a paired probe says so.

| study | what runs | size |
| --- | --- | --- |
| `projection-methods` | its DR groups and primary at the declared sizes, laws, margins and controls: `dr_known_4k` 5,600, `dr_both_4k` 2,400, `dr_glm_4k` 17,600, `dr_slow_*` 1,000 a rung, primary 2,400 | as registered |
| the same, one new group `dr_known_three_4k` | law `two` of `measure.py`: continuous outcome, basis of three terms, cubic regressions, 4,000 rows, with its own terms, truth and draw. Positive: `interval_calibration` of the three coefficients, one arm each. Control: below | sized alone, by X32a's rule from a pilot of 10,000 draws: at least 5,600, at most 17,600. Planning value 5,600: at the ratios of 2a.1 the three arms pass together with probability 0.987, pilot error counted (size4.py (`rows/X359/evidence/size4.py`)). If the rule asks for more than 17,600, the row returns to planning |

*The control* reads nothing that the guarded fit recorded. On the same draw it takes the SE of `guard=()`, which is the curve without `C` in the same units and conventions, against the spread of the guarded estimates. It is registered as `inflated_se_control` on the third coefficient, and its whole 99% interval must lie above 1.07. The prototype gives 1.24. If a build leaves `C` out of both the point and the curve, the guarded fit is the TMLE projection and the control is near 1, so red. A design test runs that joint mutation. `d_star_curves` is limited to binary outcomes, since it adds scaled corrections to a curve in outcome units.

*The study's own checks change first*, in the PR and before the declaration. Without this the run stops at its first comparison:

| check | edit |
| --- | --- |
| `first_run.py`, `check`: the primary, `dr_known_4k`, `dr_both_4k` and `ctmle_points_4k` must equal the run at `c566a4c2` to 1e-9 | only `ctmle_points_4k` is compared, and its fits run under `recorded_limit()`. On main it fails already without that: X337's outcome floor moves 6 of 8 draws by up to 9.3e-9. The docstring says why the others changed, and the study page shows the old and new summary of each side by side |
| `projection_methods_properties.payloads`, `projection_methods_pilot.py` | on a `pilot` stream the request sets the number of draws; today it is cut to the group's run size, so 10,000 would give 5,600. `requested_replicates` follows. Every other stream keeps the cut, and the keys of the registered groups do not change. The new group's pilot has its own raw folder and summary file, and its size is read from its three arms alone. A design test counts 10,000 distinct seeds |
| `projection_methods_limit.csv`, `projection_methods_probes.parquet` | the probes of the new code are written as new blocks, before the declaration, beside the old blocks, which keep their numbers and gain the commit they came from |
| `test_a_probe_replicate_refits_to_its_committed_row` | reads the new blocks |
| `test_equation_10_moves_the_conservative_ratio` (pinned to 1.12 to 1.16) | reads the new limit fits at 200,000 rows and asserts what it is for: their mean lies above the gate, 1.07, and below the 1.189 of guard `("Q",)`. The one-pass prototype gives 1.141, 1.135, 1.182, 1.171 there (lim.py (`rows/X359/evidence-review/lim.py`)). Single fits differ because `g_r2` is noise, so no narrower band is stated |
| `test_the_d_star_reading_adds_back_a_live_correction` | the mean of `D*` alone equals `M⁻¹` times the stored `point_correction`, and is not zero |
| `PLANNING_RATIO`, `pooled_ratio()`, `planning_rungs()`, the spread constant, the quotes on the study page | keep reading the old blocks: they are the history of the registered sizes, which stay. The new blocks give the pass probability of the new run |
| the group set, pilot groups and mutations in `test_projection_methods_design.py` | gain the new group |
| the study docstring and the `d_star_reading` text | describe the corrected form for `dr_known_4k`, without equation (10) |

These are edits of a study whose estimator changed, not of a bar: no margin, gate or size moves.

*The few-cluster study* (`few_cluster_point_estimands`, fit `drtmle_known`, option `projection_difference`). Changed numbers alone are no reason to rerun it (about 54 CPU hours). Its recorded cells are far from their bars: at 20 clusters coverage 0.935 to 0.956, the lowest lower limit 0.927 against 0.90, the largest upper SE ratio 1.142 against 1.20, and 1.171 as X313's screen reads it for later code. The probe is a copy of the X313 screen (`tests/diagnostics/x313_later_code/run.py`) with its own text. It fits the base and the head on the study's law, sizes and seeds: seven laws, both coefficients, 400 draws at 20 clusters and 200 at 30 and 39, about 1.6 CPU hours.
It adds the paired change to X313's reading of coverage and SE ratio, not to the first record, and reads the study's own bars. X313 reads the bias only at 8,000 draws. This change moves every point, so the probe reads the study's bias gate at every size: `|b + m|/q + 2.576/√8,000` must be below 0.25, where `b` is the recorded standardized bias, `m` the mean paired change of the estimate in standard deviations of the base, and `q` the spread of the estimates of the head over that of the base. The SE ratio is divided by the same `q`. A cell whose 99% bootstrap end of either reading crosses its bar is refitted with more draws before it is read. The base fits of the same draws stand in for the 100 audit draws. A test moves every head estimate of a cell by 0.25 standard deviations, away from zero on the side of `b`, and the cell must fail. A withheld interval is a miss on both sides, and a lost fit is read by hand. If every cell stands, the study's row in `recorded-before.md` and the page's note gain this change. If one fails, it is refitted with more draws, as the screen does. If it still fails, the row stops and asks the owner for the rerun. `point-floors-registered.csv` is not edited.
The probe runs before the PR merges. The prototype loses 0.014 of coverage or less from 1,000 rows, but up to 0.037 at 100, and 20 clusters are a small sample. The probe starts at 20 because the interval has a few-cluster label below that.

*The prediction for the registered cells* is in 2a.1: each cell's reading keeps its side of its gate, with a wide margin except the `dr_glm_4k` intercept (1.134 against the bound 1.07, SD 0.0063 at 17,600). The design test computes the joint pass probability from a pilot of the new code before the declaration, and it must reach 0.90. The range 0.95 to 1.05 is a stop for the pilot only; the gates are 0.93 to 1.07 for the SE ratio and 0.92 to 0.98 for coverage.
*The red-cell reading, declared now*: a red calibration arm means that the interval is not shipped as `supported`, and the row stops. No margin, law or size changes after the run.
*Trees, splines and cross-fitting*: no study claims them and the label stays `experimental`.
*Budget*: 7.0 CPU hours for the declared run at the registered seconds a fit, up to 1.8 more if the new group needs its largest size, 1.5 for its pilot, about 0.5 for the control's `guard=()` fits, 1.6 for the few-cluster probe and about 0.55 for each law and count that needs 2,000 draws, and the study's own probes, whose cost the first run's manifest gives. It runs in a cloud session.

## 6. Plots and assessment

No estimand, family or engine is added. The key of a declared fit holds the guard in force, so `T49.drtmle.known` and the new row below both take the option `guard=("Q",)`; without that every declared projection would lose `supported`. A test holds that the default guard and `("Q",)` both match. The limits text of `T49.drtmle.known` changes: the interval no longer needs consistent reduced regressions, on the condition of section 2, and the text names low-degree polynomials of the index. It also says that the study has no site or group of rows that lacks an arm, where the interval can cover too little; the new row says the same. The third limits text, "another guard reads `experimental`", is shared with `T49.drtmle` and is split, since it is false for `("Q",)` with declared probabilities. The new group has a continuous outcome, which that row does not cover, so if it passes it licenses one new support row, `T49.drtmle.known.continuous`, in sample and with declared probabilities, with the three-term basis in its limits. `KINDS` in `_capability_sweep_support.py` needs no new kind.

| operation | answer |
| --- | --- |
| `curve.plot()`, coefficient and forest plots | unchanged, they read estimates |
| `score_check`, `correction_check`, `validate()`, `summary()` | the rows of section 3.9; a test renders each for both forms |
| the learner assessment of reduced regressions | the declared form has no `g_r` slot, and its page says so |
| truncation curves, refutations, bootstrap | run through the refit entry. Simulated confounding stays refused for a projection coefficient |
| omitted-variable bound | reads the returned submodel's columns, which stay the projection's own `p`; tested |

## 7. Docs

`conditional-effects.md` ("The DR-TMLE projection": both forms, why the interval needs no consistent reduction, with its condition, why (10) is absent, that the estimate is a TMLE plus one correction, and that a wrong declaration is not repaired; the sentence that an inconsistent reduction misstates the variance goes), `dr-tmle/targeting.md` and `dr-tmle/theorem.md` (the projection leaves the alternation; the case-table row for declared probabilities), `dr-tmle/diagnostics.md` (the subtracted term),
`nuisance-learners.md` (slots not fitted), `user-guide/conditional-effects.md` (`method="drtmle"`; a flexible reduced learner needs cross-fitting; leave a doubtful probability column out), `user-guide/methods-learners.md` and `user-guide/settings.md` (`update_order=`, `max_outer=`), `dr-tmle/supported-estimands.md`, `scope-and-refusals.md` (the two refusals), `evidence.md`, `method-evidence/validation-grid.md` (the new row), `projection-methods.md`, `few-cluster-point-estimands.md`, the support limits, and what `tests.docs_impact` lists. The PR body names the fits whose numbers change.

## 8. Order

1. The declared form, its curve and records. 2. The span helper and the one-pass form. 3. Routes, guard in force, label. 4. The few-cluster probe. 5. The study's checks, the pilot, the declaration, the run. 6. Docs. One PR.

| row | how they fit |
| --- | --- |
| [X356](plan.md), same code, plan stage | **build X359 first.** X356 exists for two causes. D2, the alternation reading raw columns, disappears here together with the bars, the stall rule and most of the record mapping of its section 3.4. D1 stays: a tree fitted to `φ_j · residual` depends on the coding, so its canonical basis is still needed as the target of `fit_reduced`, a much smaller change. With declared probabilities and reductions that are linear in their targets the corrected form no longer depends on the coding at all, so X356 matters there for trees only. If X356 is built first, that mapping is written and then deleted. X356 rev 3 states the opposite order; its thread has paused it, and it returns to planning when this plan is final |
| X351, merged | this row drops its override of `free_basis` for projections (section 3.4) and the sentence that `DRTMLE` projections read raw steps |
| X333, merged (cleverly-tmle 1344, 1356) | its refusal of an unidentified update of (8) keeps running before any learner, in both forms. The span step is for (9) and (10) only and never hides a rank failure of (8) |
| X343, merged (1363) | it withholds a coefficient whose deciding rows show one outcome value, inside the function that section 3.3 changes. It must run in both forms and before the label |
| X337, merged | each solve takes `floor=` (section 3.4) |
| X313, merged | gives the screen that section 5 copies |
| [X361](../X361/scope.md), open | takes E2 to arm means. The corrected form, the nearest index and the label of a spline reduction all apply to it |

## 9. Settled in review

1. The projection coefficient of `C` is not estimated. That would add up to `2p` coefficients where the sample is small, which is where the form is weakest, for a gain of at most 6%.
2. `guard=("Q",)` with declared probabilities reads `supported` through the guard in force, on the equality test of section 4. `("g",)` reads what `guard=()` reads, by the same rule.
3. No linear program or separation rule is added for the declared form: it solves only the ordinary (8), whose separation record exists. The estimated form's joint solve keeps today's record, and its interval is withheld.
