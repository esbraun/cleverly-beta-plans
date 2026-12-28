# X359 plan: the doubly robust projection without its alternation

Rev 1, 2026-12-28. Code read at cleverly-tmle `6c3037aeb`. **S2**, statistical ([early challenge](../../guide/early-challenge.md)): it changes the estimate, standard error and interval of every guarded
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

- **Declared probabilities** (`treatment_probabilities=`): the *shift form*. The mechanism is never moved and equation (10) is not solved. `Q̄` is fluctuated once more so that the projection's score equals the mean of a term whose expectation is known to be zero (section 2).
- **Estimated mechanism**: the *one-pass form*. Equation (8), one fit of `Q_r`, one convex solve of (9) with its columns held at `ĝ`, one fit of `g_r1` and `g_r2`, one joint convex solve of (8) and (10). Every solve works on the span of its columns. The interval stays withheld (`reduced_regression_plugin`).

**Unchanged, bit for bit:** arm means, `guard=()`, missing outcomes, survival, longitudinal drift, and every other estimator. `solve_with_reduction` stays for arm means.

**Refused.** `update_order="benkeser"` and a `max_outer` other than the default, with `effect_modification=`: `invalid_declaration`, "A DR-TMLE projection is fitted in one pass, so `update_order=` and `max_outer=` have nothing to set. Leave them out." Refused before any learner.
`guard=("g",)` with declared probabilities is the ordinary TMLE projection: it runs, and its record says that the declared mechanism leaves equation (10) nothing to correct.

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

**Declared probabilities, the shift form.** Let `g_0` be the declared probabilities and `ḡ` the same truncated by `g_bounds`, which is what the TMLE projection divides by today.

1. Solve (8) at `ḡ`: `P_n φ s(A)/ḡ (Y − Q̄¹) = 0`.
2. Fit `Q_r,j,a`, the regression of `φ_j (Y − Q̄¹)` on `g_0(a | W)` in arm `a`. The index is declared, so it is never refitted.
3. `C = Σ_a s(a) Q_r,a/ḡ_a · (1{A = a} − g_0,a)`, a vector of `p` columns: the truncated probability in the denominator, the declared one in the residual.
4. Fluctuate `Q̄¹` along the same `p` columns until `P_n φ s(A)/ḡ (Y − Q̄*) = P_n C`. This is the same convex fit with the response `Y − h c`, where `P_n h hᵀ c = P_n C` and `h` is the clever covariate.
5. Report `β = M⁻¹ P_n φ τ*` and the curve `M⁻¹(D*(Q̄*, ḡ) − C)`. Its empirical mean is zero by step 4.

*Why it is valid.* `E[1{A = a} − g_0,a | W] = 0`, so `P_0 C = 0` for *every* function `Q_r` of `W`, right or wrong. Where the truncation is inactive, `P_0 D*(Q̄, g_0)` is zero at the true `β` for every `Q̄`. Hence `M(β̂ − β_0) = (P_n − P_0)(D*(Q̄*, g_0) − C)` with no remainder but the one of `M`.
With `Q̄*` and `Q_r` converging in `L_2` to any limits, and either cross-fitted or in a Donsker class, the estimate is asymptotically linear with the reported curve. The interval needs neither `Q̄` nor `Q_r` to be consistent.
This is stronger than what the page says of the shipped fit, whose variance is misstated when `Q_r` is not consistent.

*What `C` buys.* If `Q_r` is consistent for `E[φ_j(Q̄_0 − Q̄) | g_0]`, `C` is the projection of `D*` on the scores of the mechanism along these columns, and subtracting it can only narrow the interval. If it is not, the interval is valid and can be a little wider than the TMLE projection's (6% at worst in the trials, with linear regressions).

*Linear remainder* ([rule](../../guide/science.md#the-linear-remainder-check)): the term is linear in `g_n − g_0`, which is zero here (H2). The interval ships.

*Why equation (10) goes.* Its purpose is the remainder of a wrong mechanism, and that is zero here. Its covariate is `H = 1_a ĝ_r2/g_r1` with `ĝ_r2 = O_P(n^{-1/2})` noise. With a wrong `Q̄` its score `P_n H(Y − Q̄)` is of order `n^{-1/2}` and its information `P_n H²` of order `n^{-1}`, so the coefficient grows as `n^{1/2}` and `Q̄` moves by an amount of order one.
The direction depends on `1_a − g_0` of the same rows, so `Q̄*` has no fixed limit, and the expansion above does not apply to it. Repeated, the regressions are fitted on that moved `Q̄`.

*Why not the tilt of the mechanism.* The published form moves `g` along `Q_r/g` until `P_n C = 0`. Both forms have the same curve to first order when `Q_r` is consistent. The tilt was tried with its columns held at `g_0`, which removes E1.
It fails where a declared probability is near 0 or 1: the tilted value reaches the bound, and some fits at 300 rows end without a finite estimate. Dropping the tilt in such fits (47% of them in law `two` at 1,000 rows) biases the estimate by up to 0.29 standard deviations, because the data choose which fits are dropped. The shift form never divides by an estimated probability.

**Estimated mechanism, the one-pass form.** The theorem asks for three equations solved at consistent reduced regressions, not for a route. The columns of (9) are held at `ĝ`, so it is a logistic likelihood with a concave objective. Against columns at `g*` the equation differs by `P_n Q_r(1/g* − 1/ĝ)(1_a − g*)`, a product of two small terms when the mechanism is consistent.
`D_A` is reported with the same `ĝ` in its denominator, so the equation solved is the one the curve reads. Equations (8) and (10) are one concave fit on `3p` columns, `p` for (8) and `p` per arm for (10). The point solves (8) at `(Q̄*, g*)`, so it is consistent when either nuisance is, as before.
E2 is not removed here: with an estimated mechanism no fit knows that `g_r2` is zero, and dropping (10) would drop the protection the guard names. Its effect on the point is small once nothing is refitted on it (section 2a). The interval stays withheld for the reason it is today.

**The span of the columns.** Each solve takes the singular value decomposition of its columns at unit root mean square and keeps the directions above 1e-9 of the largest. A dropped direction changes the fitted values by at most that share, and its score is a combination of the solved ones up to the same share. The coefficients reported are those of least norm.

**Estimand, identification.** Unchanged.

## 2a. Early challenge

All runs: [results.txt](evidence/results.txt), commands in each block. Laws (all with declared probabilities, in [measure.py](evidence/measure.py)): `trial` 1/2; `strata` 1/3, 1/2, 2/3 by site; `score` a logistic rule; `two` and `strong` two normal modifiers with an interaction the outcome regression omits. Three-term basis, main-effects outcome regression.

1. **Can it work at all?** [fixed.py](evidence/fixed.py), 1,000 draws a cell, Monte Carlo error 0.007. Law `two`, continuous outcome, cubic regressions, coverage of the three coefficients and spread against the TMLE projection:

   | rows | TMLE projection | shift form | its spread over the TMLE's |
   | --- | --- | --- | --- |
   | 1,000 | 0.944, 0.934, 0.927 | 0.940, 0.930, 0.921 | 0.88, 0.88, 0.81 |
   | 4,000 | 0.956, 0.957, 0.940 | 0.951, 0.944, 0.954 | 0.88, 0.91, 0.80 |
   | 16,000 | 0.955, 0.948, 0.933 | 0.950, 0.945, 0.948 | 0.88, 0.90, 0.78 |

   The shipped fit on this law at 1,000 rows covers 0.964, 0.907, 0.896 (193 fits with an interval) with a bias of -0.52 standard deviations on the first slope. With guard `("Q",)` that bias is 0.00, which isolates E2.
   Trees, where the shipped fit covers 0.45 to 0.80 (40 draws, X356): the shift form covers 0.94 to 0.95 at 4,000 rows.
   On the registered study's law and cells ([study_law.py](evidence/study_law.py), 2,000 draws at 4,000 rows): SE ratios 0.985 and 1.014 with declared probabilities; with the correct estimated mechanism 1.134 and 1.026 (registered: 1.128 and 0.979); the slow mechanism biased by -0.90, -1.26, -1.48 and -0.54, -0.66, -0.96 standard deviations at 4,000, 16,000 and 64,000 rows, growing as its control requires.

   *What it costs.* The shipped fit is narrower than the shift form in law `two` (spread 0.69, 0.71, 0.67 of the TMLE's at 4,000 rows, against 0.88, 0.91, 0.80), because equation (10) recalibrates the wrong `Q̄` by accident. A better outcome regression gets that gain honestly. It is not kept, since its interval has no argument behind it.

2. **Which routes reach the code?**

   | route | answer |
   | --- | --- |
   | in sample | covered, run above |
   | cross-fitted, `reduced_crossfit="foldwise"` and `"pooled"` | covered. `Q_r` is out of fold; slabs keep their role for its targets. Prototype with five folds, pooled: 0.93 to 0.95, within 0.009 of the TMLE projection. Foldwise not run; tested in section 4 |
   | weights, clusters, `repeats=` | covered; every mean above is weighted, and `C` is summed in clusters with the curve. Tests |
   | probabilities outside `g_bounds` | covered: step 3 keeps `P_0 C = 0`. The truncation bias of `D*` is the TMLE's, as today |
   | a pair of a multi-arm treatment | covered: `C` sums the two arms; the one-pass form tilts each arm alone, as today |
   | bootstrap, delete-one-cluster, replicate weights, truncation curves, simulated confounding, `retarget` | each refits or retargets through the same entry, tested one by one |
   | `step_bound=`, `stopping=`, `iterate="best"` | apply to (8) in both forms. Thresholds read the curve that is reported |
   | constant probabilities (`trial`), or few values (`strata`) | covered: one to three functions in the span; both in the runs |
   | strata, missing outcomes, log ratio, `one_step`, `evaluation=`, bivariate | refused today, unchanged |
   | estimated weights, replicate design | status unchanged |
   | loaded results | the version warning is the contract |

3. **Which input would break the rule?** Tried: 300 rows with probabilities near 0 and 1 (five binary laws, 15 coefficients: coverage at most 0.013 below the TMLE projection's, and no failed fit; over all sizes and laws the largest loss is 0.021, one slope of law `two` at 1,000 rows, 0.936 against 0.915); exactly collinear columns; trees with 40 rows a leaf; an estimated mechanism that is wrong. For step 4 the target `P_n C` must be attainable, which can fail in a tiny or separated sample. The solve then reports it as an unsolved (8), with today's failure and label.
   Stability of the point under a change of 1e-12 in the estimated logit ([est.py](evidence/est.py), 60 draws a cell), largest move in SE:

   | law, regressions | loop | one pass | error of the loop, of one pass (TMLE = 1) |
   | --- | --- | --- | --- |
   | `score`, cubic | 0.7 | 7e-12 | 0.95 to 1.03, 0.98 to 1.01 |
   | `score`, linear | 2 | 4e-12 | 0.96 to 1.00, 0.98 to 1.01 |
   | `two`, wrong mechanism, cubic | 0.8 | 2e-11 | 1.05 to 1.47, 1.03 to 1.43 |
   | `strong`, trees (change of 1e-6) | 6 | 0.1 | **2.09 to 3.31**, 0.97 to 1.07 |

   So the tree case belongs to this row: the loop amplifies it.
4. **What ends the row?** If the library's fit does not reproduce the prototype at 1e-8 of a standard error on five draws a law, the build is wrong and stops. If the pilot of section 5 puts a declared-mechanism SE ratio outside 0.95 to 1.05, the theory above misses something and the row returns to planning.

**The rank.** S1 needed an interval that reads `supported` and covers too little. The rule was fixed before the run ([severity-rule.txt](evidence/severity-rule.txt)). Law `strong`, binary, fresh draws, intervals that read `supported`: 0.942, 0.920, 0.932 at 1,000 rows (878 fits) and 0.926, 0.959, 0.967 at 4,000 (338). None is below 0.93 by two Monte Carlo errors. The undercovering cells have a continuous outcome or trees, and read `experimental`. S2.

## 3. Code

1. `estimators/targeting.py`: `solve_projection_once(...)`, called by the dispatcher in `tmle.py` where `needs_reduction` holds and the group is `effect_modification`. It has the two forms of section 2 and returns the same `(Submodel, Fluctuation)`. `solve_with_reduction` loses its projection branch (the group test and the per-term shapes that only a projection uses).
2. `fluctuation/_span.py`: `span_basis(columns, weights) -> (reduced columns, back-map)`, the decomposition of section 2. Used by the tilt and by the joint solve. The existing solvers run on the reduced columns.
3. The tilt of the one-pass form is `solve_bounded_mechanism` on the reduced columns built at `ĝ`, called once.
4. The shifted response of step 4 goes through `solve_submodel` with no new argument there. The scores of the record are recomputed against the observed response, and the target is stored.
5. Records.

   | field | declared | estimated |
   | --- | --- | --- |
   | `Fluctuation.mechanism` | `None`: no equation moves the mechanism | the tilt |
   | `ReductionFluctuation.guard` | `("Q",)`: what the curve subtracts | the declared guard |
   | new `ReductionFluctuation.shift` | `P_n C`, `p` numbers | `None` |
   | new `ReductionFluctuation.mechanism_index` | the declared probabilities, for the residual of `C` | `ĝ`, for the denominator of `D_A` |
   | `rounds`, `max_outer`, `trace` | 1, 1, one row | the same |
   | `exit_reason` | `"tolerance"` when every equation is solved, else `"cap"` | the same |

6. `inference/influence.py`, `reduced_correction_parts`: the projection branch reads `mechanism_index` for the denominator and residual that section 2 names. The arm-mean branch does not change.
7. `validation/score.py`: the `effect_modification` row judges the score minus `shift`. `validation/drtmle.py`: with a shift, the `D*_g` rows report the mean of `C` as `diagnostic`, since it is not zero and need not be; the identity check compares it with `shift`.
8. `estimators/drtmle.py`: the two refusals; the declared form does not fit `g_r1` and `g_r2`; `_plan_items` (`:1235`) states one pass, exactly and not as a bound; the docstring.

## 4. Tests (`tests/unit/test_drtmle_projection_once.py`)

- *Against the prototype.* The numbers of `fixed.py` and `est.py` on two draws of each law, in sample, at 1e-8 SE.
- *`P_0 C = 0` for a wrong `Q_r`.* On an exact law with declared probabilities and a deliberately wrong, nonzero `Q_r`: the point is the truth and the curve is the derivative of the estimator. Mutations: the truncated probability in the residual, on a law with an active bound; the sign of an arm; `C` left out of the curve; `C` left out of the target.
- *The curve's mean* is below 1e-10 SE on every law, 300 and 1,000 rows.
- *Collinear columns.* Three terms with cubic regressions, two with linear, a constant probability, three distinct probabilities: solved, and equal to the fit on hand-reduced columns. Mutation: no span step.
- *Stability.* A change of 1e-12 in the declared or estimated logit moves the estimate by less than 1e-8 SE, for each guard. Mutation: the alternation.
- *Equation (10) is absent with declared probabilities*: guards `("Q", "g")` and `("Q",)` agree bit for bit, `("g",)` equals `guard=()` in the point, and no `g_r` learner is called. With an estimated mechanism (10) is solved, on a law where it is nonzero.
- *Routes*: each row of 2a.2, with the foldwise fit checked against a hand-written leave-two-out computation.
- *Nothing else moves*: arm means at each guard and update order, stratified, missing-outcome and `guard=()` fits, byte for byte.
- *Existing tests.* `test_drtmle_projection.py` keeps its exact-law curve tests for the estimated mechanism. Two classes state the old construction and change with the row: `TestTheFiniteSampleWitness` ("equation nine moves the declared mechanism") now asserts that the declared mechanism is not moved and that `C` is not zero, and the record tests of `TestTheCorrectionCheck` read the new fields. The PR body lists each edit.
  `test_reduction_alternation.py` keeps its arm-mean cases.

## 5. Studies

The change moves every guarded projection, so the evidence behind `T49.drtmle.known` and `T49.drtmle` no longer describes the shipped fit. Both registered readings are renewed in this row.

| study | what runs | size |
| --- | --- | --- |
| `projection-methods` | its DR groups and primary at the declared sizes, laws, margins and controls: `dr_known_4k` 5,600, `dr_both_4k` 2,400, `dr_glm_4k` 17,600, `dr_slow_*` 1,000 a rung, primary 2,400. The C-TMLE group is untouched and must reproduce bit for bit | as registered; a rerun keeps its sizes |
| the same, one new group `dr_known_three_4k` | law `two` of `measure.py`: continuous outcome, basis of three terms, cubic regressions, 4,000 rows. Positive: `interval_calibration` of the three coefficients, one arm each. Control: the interval without `C`, whose SE ratio must lie above 1.07 on the third coefficient (predicted 1.26 from the spread of 0.796). It fails if the fit does not subtract `C`, which the registered law cannot see | R from a 3,200-draw pilot and X32a's rule over the three arms, as `dr_known_4k` was sized. At SE ratios of 0.985 and R = 5,600 each arm passes with probability above 0.99 (SD of the ratio 0.0099, 99% half-width 0.0255) |
| `few_cluster_point_estimands`, fit `drtmle_known`, option `projection_difference` | reruns on the new code with fix 6, whose row in `reruns-pending.md` gains this change | registered |

*The prediction for the registered cells* is in 2a.1: each cell's reading keeps its side of its gate, with a wide margin except the `dr_glm_4k` intercept (1.134 against the bound 1.07, SD 0.0063 at 17,600). The design test computes the joint pass probability from a pilot of the new code before the declaration, and it must reach 0.90.
*The red-cell reading, declared now*: a red calibration arm means that the interval is not shipped as `supported`, and the row stops. No margin, law or size changes after the run.
*Trees and cross-fitting*: no study claims them and the label stays `experimental`.
*Budget*: under 6 CPU hours at the registered smoke times (0.3 to 0.55 s a fit), and less in practice since one pass replaces up to 50 rounds. It runs in a cloud session.

## 6. Plots and assessment

No estimand, family or engine is added. `T49.drtmle.known` keeps its key, and its limits text changes: the interval no longer needs consistent reduced regressions. The new group has a continuous outcome, which that row does not cover, so if it passes it licenses one new support row, `T49.drtmle.known.continuous`, in sample and with declared probabilities, with the three-term basis in its limits. `KINDS` in `_capability_sweep_support.py` needs no new kind.

| operation | answer |
| --- | --- |
| `curve.plot()`, coefficient and forest plots | unchanged, they read estimates |
| `score_check`, `correction_check`, `validate()`, `summary()` | the rows of section 3.7; a test renders each for both forms |
| the learner assessment of reduced regressions | the declared form has no `g_r` slot, and its page says so |
| truncation curves, simulated confounding, refutations, bootstrap | run through the refit entry; a test each |
| omitted-variable bound | reads the returned submodel's columns, which stay the projection's own `p`; tested |

## 7. Docs

`conditional-effects.md` ("The DR-TMLE projection": both forms, why the interval needs no consistent reduction, why (10) is absent; the sentence that an inconsistent reduction misstates the variance goes), `dr-tmle/targeting.md` and `dr-tmle/theorem.md` (the projection leaves the alternation; the case-table row for declared probabilities), `dr-tmle/diagnostics.md` (the shifted score row),
`nuisance-learners.md` (slots not fitted), `user-guide/conditional-effects.md` (`method="drtmle"`), `projection-methods.md`, `few-cluster-point-estimands.md`, the support limits, and what `tests.docs_impact` lists. The PR body names the fits whose numbers change.

## 8. Order

1. The span helper and its tests. 2. The declared form, its curve and records. 3. The one-pass form. 4. Routes. 5. The pilot, the declaration, the run. 6. Docs. One PR.

| row | how they fit |
| --- | --- |
| [X356](../X356/plan.md), same code, plan stage | **build X359 first.** X356 exists for two causes. D2, the alternation reading raw columns, disappears here together with the bars, the stall rule and most of the record mapping of its section 3.4. D1 stays: a tree fitted to `φ_j · residual` depends on the coding, so its canonical basis is still needed as the target of `fit_reduced`, a much smaller change. If X356 is built first, that mapping is written and then deleted |
| [X351](../X351/plan.md), built, under review | no conflict: it clears its flag in the DR loops, and the projection loop goes away. The second to merge drops the flag's line and the sentence that `DRTMLE` projections still read raw steps |
| [X333](../X333/plan.md), cleverly-tmle PR 1344 | its R2 refuses an unidentified update of (8) before any learner, and must keep running for both forms. The span step is for (9) and (10) only and never hides a rank failure of (8). Build on its merge |
| [X361](../X361/scope.md) | takes E2 to arm means, and can reuse the shift form |

## 9. Open questions

1. Should the projection coefficient of `C` be estimated, so that the interval is never wider than the TMLE's? Recommended: no. It adds up to `2p` estimated coefficients for a gain of at most 6% in the trials, and only when `Q_r` is inconsistent.
2. Should `guard=("Q",)` with declared probabilities read `supported`, since it is the same fit bit for bit? Recommended: yes, by reading the effective guard in the key, with the equality test of section 4 as its evidence.
