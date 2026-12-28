# X359 plan: the doubly robust projection without its alternation

Rev 3, 2026-12-28, after the [plan review](plan-review.md) and its repeat (no blocker, 4 majors, all fixed; its tables say where). Code read at cleverly-tmle `6c3037aeb`. **S2**, statistical ([early challenge](../../guide/early-challenge.md)): it changes the estimate, standard error and interval of every guarded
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

**Refused.** `update_order="benkeser"` and a `max_outer` other than the default, with `effect_modification=` and a guard: `invalid_declaration`, "A DR-TMLE projection is fitted in one pass, so `update_order=` and `max_outer=` have nothing to set. Leave them out." Refused before any learner. `guard=()` accepts both options today and keeps doing so.

**The guard in force.** With declared probabilities the fit uses `("Q",)` of the guard it was given: a declared mechanism cannot be misspecified by a fit, so `"g"` has nothing to guard against. This must not be silent. The record keeps the declared guard and gains the one in force, and the summary says that equation (10) was left out because the probabilities are declared (section 3.9).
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

**Declared probabilities, the shift form.** Let `g_0` be the declared probabilities and `ḡ` the same truncated by `g_bounds`, which is what the TMLE projection divides by today.

A fit whose declared probabilities leave `g_bounds` is refused today (`CapabilityError`, before any learner), so `ḡ = g_0` in every fit, and the code needs one array. The two symbols stay below because the argument holds for both.

1. Solve (8) at `ḡ`: `P_n φ s(A)/ḡ (Y − Q̄¹) = 0`.
2. Fit `Q_r,j,a`, the regression of `φ_j (Y − Q̄¹)` on `g_0(a | W)` in arm `a`. The index is declared, so it is never refitted.
3. `C = Σ_a s(a) Q_r,a/ḡ_a · (1{A = a} − g_0,a)`, a vector of `p` columns: the truncated probability in the denominator, the declared one in the residual.
4. Fluctuate `Q̄¹` along the same `p` columns until `P_n φ s(A)/ḡ (Y − Q̄*) = P_n C`. This is the same convex fit with the response `Y − h c`, where `P_n h hᵀ c = P_n C` and `h` is the clever covariate.
5. Report `β = M⁻¹ P_n φ τ*` and the curve `M⁻¹(D*(Q̄*, ḡ) − C)`. Its empirical mean is zero by step 4.

*Why it is valid.* `E[1{A = a} − g_0,a | W] = 0`, so `P_0 C = 0` for *every* function `Q_r` of `W`, right or wrong. Where the truncation is inactive, `P_0 D*(Q̄, g_0)` is zero at the true `β` for every `Q̄`. Hence `M(β̂ − β_0) = (P_n − P_0)(D*(Q̄*, g_0) − C)` with no remainder but the one of `M`.
With `Q̄*` and `Q_r` converging in `L_2` to any limits, and either cross-fitted or in a Donsker class, the estimate is asymptotically linear with the reported curve. The interval needs neither `Q̄` nor `Q_r` to be consistent.
**The condition matters in practice.** `P_0 C = 0` needs `Q_r` to be a function of `W` that does not follow the row's own `A` and `Y`. An in-sample tree with 5 rows a leaf does follow them, and its interval is too short at every size (section 2a.3). Every text that says that `Q_r` need not be consistent states the condition beside it: cross-fitted, or in a Donsker class such as a fixed polynomial.
*Weights.* A declaration beside weights is the mechanism of the weighted law, and the `"sample"` reading refuses a guard, so the weighted mean of `C` has expectation zero too.
This is stronger than what the page says of the shipped fit, whose variance is misstated when `Q_r` is not consistent.

*What `C` buys.* If `Q_r` is consistent for `E[φ_j(Q̄_0 − Q̄) | g_0]`, `C` is the projection of `D*` on the scores of the mechanism along these columns, and subtracting it can only narrow the interval. If it is not, the interval is valid and can be a little wider than the TMLE projection's (6% at worst in the trials, with linear regressions).

*Linear remainder* ([rule](../../guide/science.md#the-linear-remainder-check)): the term is linear in `g_n − g_0`, which is zero here (H2). The interval ships.

*Why equation (10) goes.* Its purpose is the remainder of a wrong mechanism, and that is zero here. Its covariate is `H = 1_a ĝ_r2/g_r1` with `ĝ_r2 = O_P(n^{-1/2})` noise. With a wrong `Q̄` its score `P_n H(Y − Q̄)` is of order `n^{-1/2}` and its information `P_n H²` of order `n^{-1}`, so the coefficient grows as `n^{1/2}` and `Q̄` moves by an amount of order one.
The direction depends on `1_a − g_0` of the same rows, so `Q̄*` has no fixed limit, and the expansion above does not apply to it. Repeated, the regressions are fitted on that moved `Q̄`.

*Why not the tilt of the mechanism.* The published form moves `g` along `Q_r/g` until `P_n C = 0`. Both forms have the same curve to first order when `Q_r` is consistent. The tilt was tried with its columns held at `g_0`, which removes E1.
It fails where a declared probability is near 0 or 1: the tilted value reaches the bound, and some fits at 300 rows end without a finite estimate. Dropping the tilt in such fits (47% of them in law `two` at 1,000 rows) biases the estimate by up to 0.29 standard deviations, because the data choose which fits are dropped. The shift form never divides by an estimated probability.

**Estimated mechanism, the one-pass form.** The theorem asks for three equations solved at consistent reduced regressions, not for a route. The columns of (9) are held at `ĝ`, so it is a logistic likelihood with a concave objective. Against columns at `g*` the equation differs by `P_n Q_r(1/g* − 1/ĝ)(1_a − g*)`, a product of two small terms when the mechanism is consistent. When it is wrong and `Q̄` is right, `Q_r` is noise and (9) moves `g` by order one, the mirror of E2. The point stays consistent through `Q̄`, and the interval is withheld.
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
   Trees with 40 rows a leaf, where the shipped fit covers 0.45 to 0.80 (40 draws, X356): at 4,000 rows the shift form covers 0.94 to 0.95 in laws `two` and `strong` (`strong` cross-fitted), 0.939, 0.935, 0.945 in `score` and 0.936, 0.929, 0.963 in `trial`, where the TMLE projection reads the same (0.928 on the second).
   The review reran law `two` on 8,000 fresh draws at 4,000 rows: 0.947, 0.942, 0.945, and its own implementation, written from section 2, agrees.
   On the registered study's law and cells ([study_law.py](evidence/study_law.py), 2,000 draws at 4,000 rows): SE ratios 0.985 and 1.014 with declared probabilities; with the correct estimated mechanism 1.134 and 1.026 (registered: 1.128 and 0.979); the slow mechanism biased by -0.90, -1.26, -1.48 and -0.54, -0.66, -0.96 standard deviations at 4,000, 16,000 and 64,000 rows, growing as its control requires.

   *What it costs.* The shipped fit is narrower than the shift form in law `two` (spread 0.69, 0.71, 0.67 of the TMLE's at 4,000 rows, against 0.88, 0.91, 0.80), because equation (10) recalibrates the wrong `Q̄` by accident. A better outcome regression gets that gain honestly. It is not kept, since its interval has no argument behind it.

2. **Which routes reach the code?**

   | route | answer |
   | --- | --- |
   | in sample | covered, run above. A reduced learner that follows single rows needs cross-fitting (2a.3) |
   | cross-fitted, `reduced_crossfit="foldwise"` and `"pooled"` | covered. `Q_r` is out of fold; slabs keep their role for its targets. Prototype with five folds, pooled: 0.93 to 0.95, within 0.009 of the TMLE projection. Foldwise not run; tested in section 4 |
   | weights, clusters, `repeats=` | covered; every mean above is weighted, and `C` is summed in clusters with the curve. Tests |
   | probabilities outside `g_bounds` | refused today, before any learner, also on a truncation curve |
   | a pair of a multi-arm treatment | covered: `C` sums the two arms; the one-pass form tilts each arm alone, as today |
   | bootstrap, delete-one-cluster, replicate weights, truncation curves, simulated confounding, `retarget` | each refits or retargets through the same entry, tested one by one |
   | `step_bound=`, `stopping=`, `iterate="best"` | apply to (8) in both forms. The `scaled_var` threshold reads the score column less `C` (section 3.4) |
   | constant probabilities (`trial`), or few values (`strata`) | covered: one to three functions in the span; both in the runs |
   | strata, missing outcomes, log ratio, `one_step`, `evaluation=`, bivariate | refused today, unchanged |
   | estimated weights, replicate design | status unchanged |
   | loaded results | the version warning is the contract |

3. **Which input would break the rule?** Tried: 300 rows with probabilities near 0 and 1 (five binary laws, 15 coefficients: coverage at most 0.013 below the TMLE projection's, and no failed fit; over all sizes and laws the largest loss is 0.021, one slope of law `two` at 1,000 rows, 0.936 against 0.915); exactly collinear columns; trees with 40 rows a leaf; an estimated mechanism that is wrong. For step 4 the target `P_n C` must be attainable, which can fail in a tiny or separated sample. The solve then reports it as an unsolved (8), with today's failure and label.

   **The input that breaks the interval: an in-sample `Q_r` that follows single rows.** Found by the review ([own.py](evidence-review/own.py), [own_cf.py](evidence-review/own_cf.py), confounded law, 2,000 draws, error 0.005):

   | `Q_r` | rows | TMLE projection | shift form | shift form, `Q_r` cross-fitted |
   | --- | --- | --- | --- | --- |
   | trees, 5 rows a leaf | 1,000 | 0.946, 0.932, 0.933 | **0.897, 0.898, 0.900** | 0.946, 0.932, 0.933 |
   | the same | 4,000 | 0.944, 0.941, 0.941 | **0.905, 0.891, 0.893** | 0.949, 0.935, 0.941 |
   | the nearest row | 1,000 | 0.946, 0.932, 0.933 | **0.684, 0.660, 0.689** | |
   | trees, 40 rows a leaf | 1,000 | 0.946, 0.932, 0.933 | 0.943, 0.933, 0.929 | |

   The shipped loop covers 0.107, 0.153, 0.000 with 5 rows a leaf (150 draws, [ship.py](evidence-review/ship.py)), so the repair is an improvement there too. The fix is cross-fitting, which exists. In sample such a fit already reads `experimental` through the Donsker gate, which reads the reduced learners. A test holds that, and the user guide says it.
   *Small samples.* At 100 rows with cubic regressions the shift form covers 0.876, 0.782, 0.854 against 0.925, 0.846, 0.864 for the TMLE projection, a loss of up to 0.064. In randomized trials of 100 and 200 rows the loss is at most 0.006. The few-cluster study runs this estimator at 8 clusters, so section 5 probes that cell first.
   Not simulated: weights, clusters, a pair of three arms. They rest on the argument of section 2 and the tests.

   Stability of the point under a change of 1e-12 in the estimated logit ([est.py](evidence/est.py), 60 draws a cell), largest move in SE:

   | law, regressions | loop | one pass | error of the loop, of one pass (TMLE = 1) |
   | --- | --- | --- | --- |
   | `score`, cubic | 0.7 | 7e-12 | 0.95 to 1.03, 0.98 to 1.01 |
   | `score`, linear | 2 | 4e-12 | 0.96 to 1.00, 0.98 to 1.01 |
   | `two`, wrong mechanism, cubic | 0.8 | 2e-11 | 1.05 to 1.47, 1.03 to 1.43 |
   | `strong`, trees (change of 1e-6) | 6 | 0.1 | **2.09 to 3.31**, 0.97 to 1.07 |

   So the tree case belongs to this row: the loop amplifies it.
4. **What ends the row?** If the library's point and first-order curve (`_first_order_curves`) do not reproduce the prototype at 1e-8 of a standard error on five draws a law, the build is wrong and stops. Standard errors are not compared: the library's leverage correction adds 0.8% to 1.5% at 1,000 rows. If the pilot of section 5 puts the whole 99% interval of a declared-mechanism SE ratio outside 0.95 to 1.05, the theory above misses something and the row returns to planning.

**The rank.** S1 needed an interval that reads `supported` and covers too little. The rule was fixed before the run ([severity-rule.txt](evidence/severity-rule.txt)). Law `strong`, binary, fresh draws, intervals that read `supported`: 0.942, 0.920, 0.932 at 1,000 rows (878 fits) and 0.926, 0.959, 0.967 at 4,000 (338). None is below 0.93 by two Monte Carlo errors. The undercovering cells have a continuous outcome or trees, and read `experimental`. S2.

## 3. Code

1. `estimators/targeting.py`: `solve_projection_once(...)`, called by the dispatcher in `tmle.py` where `needs_reduction` holds and the group is `effect_modification`. It has the two forms of section 2 and returns the same `(Submodel, Fluctuation)`. `solve_with_reduction` loses its projection branch (the group test and the per-term shapes that only a projection uses).
2. `fluctuation/_span.py`: `span_basis(columns, weights) -> (reduced columns, back-map)`, the decomposition of section 2. Used by the tilt and by the joint solve. The existing solvers run on the reduced columns.
3. The tilt of the one-pass form is `solve_bounded_mechanism` on the reduced columns built at `ĝ`, called once.
4. `solve_submodel` takes the shifted response of step 4. A rule of `stopping=` forms its contributions as `span · w h (Y − h c − Q̄)`, but the solved score is that of `h (Y − Q̄) − C`. `StopContext` gains an optional term `span · w (C − h hᵀc)`, one row by `p` columns, sliced by `StopContext.restrict` (also where it returns early without clusters) and subtracted by `_rule_state`. The contributions are then `span · w (h (Y − Q̄) − C)`. The scores of the record are recomputed against the observed response, and the target is stored.
5. Records.

   | field | declared | estimated |
   | --- | --- | --- |
   | `Fluctuation.mechanism` | `None`: no equation moves the mechanism | the tilt |
   | `ReductionFluctuation.guard` | the guard in force, `("Q",)`: what the curve subtracts | the declared guard |
   | new `ReductionFluctuation.shift` | `P_n C`, `p` numbers | `None` |
   | new `ReductionFluctuation.mechanism_index` | the declared probabilities, for `C` | `ĝ`, for the denominator of `D_A` |
   | `rounds`, `max_outer`, `trace` | 1, 1, one row | the same |
   | `exit_reason` | `"tolerance"` when every equation is solved, else `"cap"` | the same |

6. `inference/influence.py`, `reduced_correction_parts`: the projection branch reads `mechanism_index` for the denominator and residual that section 2 names. The arm-mean branch does not change.
7. `validation/score.py`: the `effect_modification` row judges the score minus `shift`. `validation/drtmle.py`: with a shift, the `D*_g` rows report the mean of `C` as `diagnostic`, since it is not zero and need not be; the identity check compares it with `shift`.
8. `estimators/drtmle.py`: the two refusals; the declared form does not fit `g_r1` and `g_r2`; `_plan_extras` (`:1226`) states the count exactly and not as a bound, and it includes the initial fit of the reduced set that `_nuisances` makes, so the declared form fits `Q_r` twice; the docstring.
9. The readers of the guard and of the reduced set. Each would otherwise fail or say something false:

   | reader | today | change |
   | --- | --- | --- |
   | `ReducedSet.__post_init__` (`estimators/reduced.py`) | refuses a set without `g_r1`, `g_r2` | the pair may be absent, together or not at all, and is `None`. `reduced_correction_parts` and `_term_rows` then give no `D*_Q` row and no `gr1_margin`. No placeholder numbers |
   | `ReducedFit.guard` (`extra["drtmle"]`): summary header, guard note, `GUARD_SENTENCES["g"]` | would say that the equations for a wrong treatment model were solved | it keeps the declared guard, which `_reduction_configuration_refusal` compares, and gains `guard_in_force`, which the texts read. The note says that equation (10) was left out because the probabilities are declared |
   | `group_clipping` (`sensitivity/positivity.py:1262`) | gives no clipping count when a reduction record exists, since the mechanism "was targeted" | reads `Fluctuation.mechanism`: not moved means the count is given |
   | `_in_sample_learners` (`_support.py`) | counts the two `g_r` learners and their fallback | leaves them out when the guard in force does not fit them, for projections only |

10. One method, `DRTMLE.guard_in_force(data)`: `()` or `("Q",)` for a projection with declared probabilities, else the declared guard. These read it in place of `self.guard`; those without `data` today gain the argument:

   | reader | what it decides |
   | --- | --- |
   | the key in `_support.py`, with its `reduced_crossfit` option | the label |
   | `_foldwise` | the leave-two-out designs, the three-fold minimum, the one-step refusal |
   | `_uses_corrections` | `solved_corrections`, which `assessment.py`, `sensitivity/positivity.py` and `_tilt_targeting.py` read |
   | `_inference_status` | the interval withheld under weights declared estimated |
   | `validation/_fit_record.py:493` | "guard Q and g" in the fit record |

   `_reduction_configuration_refusal` keeps comparing declared guards, and gains `data` for its comparison of `reduced_crossfit`, which reads `_foldwise`. The branches on `self.guard` in `_nuisances` read the guard in force, the refusal of untrainable stratum folds included.
   The constructor has no data, so with `effect_modification=` set it leaves the three-fold minimum to the fit (`_check_drtmle`), which asks it with the guard in force. `_uses_corrections` changes its signature on `TMLE`, `AdaptiveIPTW` and `DRTMLE`.

## 4. Tests (`tests/unit/test_drtmle_projection_once.py`)

- *Against the prototype.* The numbers of `fixed.py` and `est.py` on two draws of each law, in sample, at 1e-8 SE.
- *`P_0 C = 0` for a wrong `Q_r`.* On an exact law with declared probabilities and a deliberately wrong, nonzero `Q_r`: the point is the truth and the curve is the derivative of the estimator. Mutations: a truncated probability in the residual, applied to `reduced_correction_parts` directly since no fit reaches it; the sign of an arm; `C` left out of the curve; `C` left out of the target.
- *The curve's mean* is below 1e-10 SE on every law, 300 and 1,000 rows.
- *Collinear columns.* Three terms with cubic regressions, two with linear, a constant probability, three distinct probabilities: solved, and equal to the fit on hand-reduced columns. Mutation: no span step.
- *Stability.* A change of 1e-12 in the declared or estimated logit moves the estimate by less than 1e-8 SE, for each guard. Mutation: the alternation.
- *Equation (10) is absent with declared probabilities*: guards `("Q", "g")` and `("Q",)` agree bit for bit, `("g",)` and `guard=()` agree in the same way, and no `g_r` learner is called. "Agree" covers the point, the curve, the interval, its status and the label, in sample, cross-fitted with five folds, and with two (`("Q", "g")` against `("Q",)` with `reduced_crossfit="pooled"`, since the default refuses both), and with weights declared estimated. The summary is rendered at each guard and its text checked for what was solved. With an estimated mechanism (10) is solved, on a law where it is nonzero.
- *Labels.* An in-sample tree as `reduced_outcome_learner` reads `experimental`; a tree as `reduced_treatment_learner` alone, which is never fitted, does not change the label.
- *Thresholds.* Under `stopping="scaled_var"` the threshold equals the one computed by hand from the score column less `C`, in sample and on a restricted context. Mutation: `C` left out of the rule. `sample_size` reads no curve and is only run.
- *Routes*: each row of 2a.2, with the foldwise fit checked against a hand-written leave-two-out computation.
- *Nothing else moves*: arm means at each guard and update order, stratified, missing-outcome and `guard=()` fits, byte for byte.
- *Existing tests.* `test_drtmle_projection.py` keeps its exact-law curve tests for the estimated mechanism. Two classes state the old construction and change with the row: `TestTheFiniteSampleWitness` ("equation nine moves the declared mechanism") now asserts that the declared mechanism is not moved and that `C` is not zero, and the record tests of `TestTheCorrectionCheck` read the new fields. The PR body lists each edit.
  `test_reduction_alternation.py` keeps its arm-mean cases.

## 5. Studies

The change moves every guarded projection, so the evidence behind `T49.drtmle.known` and `T49.drtmle` no longer describes the shipped fit. Both registered readings are renewed in this row.

| study | what runs | size |
| --- | --- | --- |
| `projection-methods` | its DR groups and primary at the declared sizes, laws, margins and controls: `dr_known_4k` 5,600, `dr_both_4k` 2,400, `dr_glm_4k` 17,600, `dr_slow_*` 1,000 a rung, primary 2,400. The C-TMLE group is untouched and must reproduce bit for bit | as registered; a rerun keeps its sizes |
| the same, one new group `dr_known_three_4k` | law `two` of `measure.py`: continuous outcome, basis of three terms, cubic regressions, 4,000 rows. Positive: `interval_calibration` of the three coefficients, one arm each. Control: the interval without `C`, whose SE ratio must lie above 1.07 on the third coefficient (1.235 on 6,000 fresh draws, [k.py](evidence-review/k.py)). It fails if the fit does not subtract `C`, which the registered law cannot see | 5,600, confirmed by a 3,200-draw pilot under X32a's rule. At the ratios of 14,000 prototype draws (0.986, 0.972, 0.979, spread constant at most 0.72) the arms pass with probability 1.000, 0.979 and 0.998, together 0.977 |
| `few_cluster_point_estimands`, fit `drtmle_known`, option `projection_difference` | reruns on the new code with fix 6, whose row in `reruns-pending.md` gains this change. **Before that is declared**, a probe with the rule below | registered; the probe can move the floor, not the cells |

*The few-cluster probe.* 14 cells: the seven binary laws and the two coefficients of `projection_difference`, at 20 clusters, the floor from which this fit's projection interval has no few-cluster label (`POINT_ESTIMAND_FLOORS`, `cate_projection`). 2,000 draws a cell, the new fit and `guard=()` on the same draws. A cell passes when the upper 99% limit of the paired loss of coverage is below 0.03; with one draw in twenty discordant that limit is 0.013 above the loss. The count passes when all 14 cells do.
If it does not, the study's next counts, 30 and 39, are probed in turn. The first that passes becomes that floor, and 40 (`FEW_CLUSTER_THRESHOLD`) does if none passes. The new floor goes into `POINT_ESTIMAND_FLOORS` and into the study's `point-floors-registered.csv`, which a test holds equal, with the reason. Below it the interval is still shown, under the experimental label `few_cluster_estimand_plugin`. The study's cells do not change: every count keeps its gated `t_reference` cells and its controls, and a red below the floor that the run reads is held under `X54-estimand-floor`, as today. That is a stricter label, set before the run and named in the declaration. After the run the floor is the largest of 20, the probe's count and the count that the study's own rule (`kind_floor`) reads, so the run can raise it and never lower it. Seven laws at two fits of about 0.5 s a draw take about 4 CPU hours.

*The study's own checks change first*, in the PR and before the declaration. Without this the run stops at its first comparison:

| check | edit |
| --- | --- |
| `first_run.py`, `check`: the primary, `dr_known_4k`, `dr_both_4k` and `ctmle_points_4k` must equal the run at `c566a4c2` to 1e-9 | only `ctmle_points_4k` is compared. The docstring says why the others changed. The new and old summary of each dropped group are shown side by side on the study page |
| `projection_methods_limit.csv`, `projection_methods_probes.parquet` | the probes of the new code are written as new blocks, before the declaration, beside the old blocks, which keep their numbers and gain the commit they came from |
| `test_a_probe_replicate_refits_to_its_committed_row` | reads the new blocks |
| `test_equation_10_moves_the_conservative_ratio` (pinned to 1.12 to 1.16) | reads the new limit fits at 200,000 rows and asserts what it is for: their mean lies above the gate, 1.07, and below the 1.189 of guard `("Q",)`. The one-pass prototype on that construction gives 1.141, 1.135, 1.182, 1.171 ([lim.py](evidence-review/lim.py)). Single fits differ because `g_r2` is noise there too, so no narrower band is stated |
| `test_the_d_star_reading_adds_back_a_live_correction` (asserts that the mean of `D*` is zero on `dr_known_4k`) | the mean equals `M⁻¹` times the stored `shift` on the outcome's scale, and is not zero |
| `PLANNING_RATIO`, `pooled_ratio()`, `planning_rungs()`, the spread constant, the quotes on the study page | keep reading the old blocks: they are the history of the registered sizes, which stay. The new blocks give the pass probability of the new run |
| the study docstring and the `d_star_reading` text | describe the shift form for `dr_known_4k`, without equation (10) |

These are edits of a study whose estimator changed, not of a bar: no margin, gate or size moves.

*The prediction for the registered cells* is in 2a.1: each cell's reading keeps its side of its gate, with a wide margin except the `dr_glm_4k` intercept (1.134 against the bound 1.07, SD 0.0063 at 17,600). The design test computes the joint pass probability from a pilot of the new code before the declaration, and it must reach 0.90.
*The red-cell reading, declared now*: a red calibration arm means that the interval is not shipped as `supported`, and the row stops. No margin, law or size changes after the run.
*Trees and cross-fitting*: no study claims them and the label stays `experimental`.
*Budget*: 7.0 CPU hours for the declared run at the registered seconds a fit, 0.5 for the pilot, about 4 for the few-cluster probe, and the study's own probes, whose cost the first run's manifest gives and the declaration states. It runs in a cloud session.

## 6. Plots and assessment

No estimand, family or engine is added. The key of a declared fit holds the guard in force, so `T49.drtmle.known` and the new row below both take the option `guard=("Q",)`; without that every declared projection would lose `supported`. A test holds that the default guard and `("Q",)` both match. The limits text of `T49.drtmle.known` changes: the interval no longer needs consistent reduced regressions, on the condition of section 2: cross-fitted, or in a Donsker class. The new group has a continuous outcome, which that row does not cover, so if it passes it licenses one new support row, `T49.drtmle.known.continuous`, in sample and with declared probabilities, with the three-term basis in its limits. `KINDS` in `_capability_sweep_support.py` needs no new kind.

| operation | answer |
| --- | --- |
| `curve.plot()`, coefficient and forest plots | unchanged, they read estimates |
| `score_check`, `correction_check`, `validate()`, `summary()` | the rows of section 3.7; a test renders each for both forms |
| the learner assessment of reduced regressions | the declared form has no `g_r` slot, and its page says so |
| truncation curves, simulated confounding, refutations, bootstrap | run through the refit entry; a test each |
| omitted-variable bound | reads the returned submodel's columns, which stay the projection's own `p`; tested |

## 7. Docs

`conditional-effects.md` ("The DR-TMLE projection": both forms, why the interval needs no consistent reduction, with its condition, why (10) is absent; the sentence that an inconsistent reduction misstates the variance goes), `dr-tmle/targeting.md` and `dr-tmle/theorem.md` (the projection leaves the alternation; the case-table row for declared probabilities), `dr-tmle/diagnostics.md` (the shifted score row),
`nuisance-learners.md` (slots not fitted), `user-guide/conditional-effects.md` (`method="drtmle"`; a flexible reduced learner needs cross-fitting), `user-guide/methods-learners.md` and `user-guide/settings.md` (`update_order=`, `max_outer=`), `dr-tmle/supported-estimands.md`, `scope-and-refusals.md` (the two refusals), `evidence.md`, `method-evidence/validation-grid.md` (the new row), `projection-methods.md`, `few-cluster-point-estimands.md`, the support limits, and what `tests.docs_impact` lists. The PR body names the fits whose numbers change.

## 8. Order

1. The span helper and its tests. 2. The declared form, its curve and records. 3. The one-pass form. 4. Routes. 5. The pilot, the declaration, the run. 6. Docs. One PR.

| row | how they fit |
| --- | --- |
| [X356](../X356/plan.md), same code, plan stage | **build X359 first.** X356 exists for two causes. D2, the alternation reading raw columns, disappears here together with the bars, the stall rule and most of the record mapping of its section 3.4. D1 stays: a tree fitted to `φ_j · residual` depends on the coding, so its canonical basis is still needed as the target of `fit_reduced`, a much smaller change. If X356 is built first, that mapping is written and then deleted. X356 rev 3 states the opposite order; its thread has paused it, and it returns to planning when this plan is final |
| [X351](../../archive/closed/2026-12-28-X351.md), merged as cleverly-tmle 1349 | no conflict: it clears its flag in the DR loops, and the projection loop goes away. The second to merge drops the flag's line and the sentence that `DRTMLE` projections still read raw steps |
| [X333](../../archive/closed/2026-12-28-X333.md), cleverly-tmle PR 1344 | its R2 refuses an unidentified update of (8) before any learner, and must keep running for both forms. The span step is for (9) and (10) only and never hides a rank failure of (8). Build on its merge |
| [X361](../X361/scope.md) | takes E2 to arm means, and can reuse the shift form |

## 9. Settled in review

1. The projection coefficient of `C` is not estimated. That would add up to `2p` coefficients where the sample is small, which is where the form is weakest, for a gain of at most 6%.
2. `guard=("Q",)` with declared probabilities reads `supported` through the guard in force, on the equality test of section 4. `("g",)` reads what `guard=()` reads, by the same rule.
