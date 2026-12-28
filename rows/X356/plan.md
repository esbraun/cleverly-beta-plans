# X356 plan: a doubly robust projection in a basis of its own

Rev 3, 2026-12-28 (fixes every finding of the [plan review](plan-review.md) and its [repeat](plan-review-r2.md)). Code read at cleverly-tmle `581e1a3a`. S2, statistical ([early challenge](../../guide/early-challenge.md)): it changes the
estimates, standard errors and intervals of every guarded `DRTMLE(effect_modification=)` fit.

## 0. Sources

| source | locator read | what it gives |
| --- | --- | --- |
| cleverly-tmle `docs/technical-reference/conditional-effects.md`, "The DR-TMLE projection" | whole section | each term `E[φ_j(V) Q(a,W)]` is a known-weight mean of an arm regression, so Theorem 1 of Benkeser and others (2017) holds term by term |
| the same page | "Under H2 the reported curve also needs `Q_r,j,a` consistent" | with a declared mechanism an inconsistent reduction misstates the variance and leaves the point unbiased |
| the registered study `projection-methods` | its page and `tests/studies/projection_methods.py` | the cells behind labels `T49.drtmle` and `T49.drtmle.known` |

Benkeser and others (2017) was not read again. This plan uses only the statement of the repository's page, that the theorem runs with any known bounded weight.

## 1. Scope

A guarded projection fits one reduced regression `Q_r` and one `g_r2` for each arm and basis term, on the targets `φ_j(V)·residual`, and then alternates three equations.
Both parts read the basis as the user coded it.

| | what reads the coding |
| --- | --- |
| D1 | the reduced regressions. A learner that is not linear in its target (a tree, a penalised fit, a super learner) fits other functions when `φ` becomes `φB` |
| D2 | the alternation: its relative and absolute bars on raw columns (`_solved`, `_negligible_bar`, `targeting.py:202-248`), the stall rule, and the equations it solves with nearly collinear columns |

The repair: run the reduced regressions and the alternation in a *canonical basis* `φ̃ = φT` that depends on the span of `φ`, the weights and the data, and not on the coding. Report everything in the
user's columns. Nothing is refused and no option is added.

**Unchanged, bit for bit:** `guard=()`, arm means, every other estimator, and every `DRTMLE` fit without `effect_modification=`. `DRTMLE` refuses `msm=`, the log ratio, strata, missing outcomes, `one_step` and `evaluation=` for
projections, so no other route has the fault.

**What the row promises.** Three limits go in the docs.

1. *Units and origins* never matter: rescaling a term, or shifting it when the constant is in the span, changes nothing. For a modifier with powers or products this needs each of those terms declared after its factors.
   *Any other recoding* of the same span (another reference level, rotated terms) changes nothing either, unless the design has a tie: two eigenvalues of step 3 within 1e-5, as a factor with equal groups, or with weights raked to equal groups, has. At a tie the declared order of the terms and the reference level still matter, as today.
   No rule that reads only the span and the weights can remove that, since the levels of a balanced factor are exchangeable.
2. The promise holds when the primary regressions predict the same numbers at both codings. The modifier is also a covariate of those regressions, and a solver tolerance there can change the predictions by 1e-4 to 1e-6.
   The alternation can turn that, and even 1e-12, into a move of a standard error or more. That is a fault of the alternation, with its own row ([X359](../X359/scope.md)).
3. A canonical value can land on a rounding edge (about 1 row in 20,000 between Celsius and Fahrenheit). Two codings then differ by 1e-10 in that row, with the effect of point 2.

## 2. Theory

**The canonical basis.** Let `w` be the analysis weights with mean 1, and `⟨a, b⟩ = P_n w a b`. `Z(i)` is a row vector.

1. Scale each column of `φ` to unit size. Take `R` from the QR factors of `√w φ`, and `U = φR⁻¹`, twice, so that an ill-conditioned coding stays orthonormal. No step divides by a weight, so a row of weight zero is evaluated and takes no part in a rule.
2. If the constant lies in the span (its projection has squared length 1 within 1e-10), it is the first column. Let `Z` be an orthonormal basis of the rest, or of all when it does not.
3. The other columns are the eigenvectors of `M = P_n w ZᵀZ‖Z‖²`, in ascending order of the eigenvalue. The sign makes the weighted third moment positive.
4. Eigenvalues within 1e-5 of each other, relative to the largest, share a block. In a block the axes come from the user's terms in their declared order: project each on the block, and orthogonalise in turn. A single column whose third moment is below 1e-8 takes its sign from the first term with a nonzero projection.
   This reads no row order.
5. The columns are rounded to 10 decimals.

*Why it is free of the coding.* Another basis of the same span gives `ZO` with `O` orthogonal, because `‖Z‖²` at a row is a function of the span. Then `M` becomes `OᵀMO`, and the function `Z v` of an eigenvector is the same. The third moment is a value of a function.
Step 4 reads directions of the terms, which a change of unit or origin leaves alone. Step 5 gives the learners the same bits, except on a rounding edge. The bar of 1e-5 keeps the rounding error of an axis near 1e-11, below the tenth decimal.

*Why not another choice.* An orthonormal basis alone is unique only up to a rotation, and trees see the rotation. Gram-Schmidt in the declared order is simpler and has no ties, but another reference level or term order moves it by 0.2 to 4.4 standard errors under trees in every design; these axes confine that to exact ties.
Settling a tie by the first rows (rev 1) made the estimate depend on the order of the file, by up to 4.2 standard errors. A matrix that reads the outcome would carry it across the folds. Axes from the mechanism are all equal in a trial with one known probability. The constant first keeps the meaning of the arm means: with `φ = 1` the fit is the arm-mean contrast.

**Estimand and estimator.** `β = Tβ̃` holds exactly for each `T`, with `β̃` the projection on `φ̃`. The span is the same, so the estimand is the same function, and a random `T` moves no target. The theorem holds term by term for each known bounded weight. Under H1,
"`φ_j(Q_0 − Q)(a,·)` is a function of `g_0` for every `j`" is a statement about the span, so it is the same condition in either basis.

**`T` is random, and need not settle.** `T` depends on `(V, w)` only. Two or more jointly normal modifiers, correlated or not, are an exact tie in the population: the whitened fourth moment is a multiple of the identity. The sample has no exact tie, so noise sets the axes at every `n`. This is a common case, so the
argument is made for it. Write `T = T_1 O` with `T_1` convergent and `O` in the compact group of rotations, of fixed dimension.

- *Uniformity.* The expansion of the theorem at a fixed rotation holds uniformly over `O`. The weights `φ_1 O` are bounded linear combinations of `p` fixed functions, so each empirical-process term and each remainder is a maximum over `p` terms times a constant, given reductions that converge uniformly over the weights `φ_1 O`.
- *Reductions linear in their target* (under every guard), *and consistent ones under guard `("Q",)`*: the limits for `φ_1 O` are those for `φ_1` times `O`, and so are the solutions of the equations. The curve of `β` is the same for each `O`, and a random `T` changes nothing at first order.
- *Consistent reductions that are not linear, under a guard with `"g"` and a declared mechanism.* `g_r2` tends to zero, so equation (10) tilts `Q̄` along its noise, which does not rotate with the basis. The page already says that this moves the limit of `Q̄*` by an amount that does not vanish. So the curves of two rotations differ:
  by terms `(1{A = a} − g_a) f(V, W)` and `1{A = a}(Y − Q_0) h(V, W)`, with mean zero given `(V, W)`. The part of the curve that reads `(V, W)` only is the same at each rotation. `T` is a function of `(V, w)`, so the error stays centred, and the reported variance is the one at the realised rotation.
  The studentised error is normal when that variance does not depend on the rotation, and a mixture over it otherwise. The [repeat review](plan-review-r2.md) measured it (finding 13): a turn of 45 degrees under trees with growing leaves moves the slopes by a median of 0.34 SE at 16,000 rows, and the standard errors by at most 5%. The interval stays shown, as today, and the docs name this case.
- *Inconsistent reductions* (trees with a fixed leaf size): the page already says that the variance is then misstated and the point is not biased. That stays the status, and by the argument above `T` adds no bias.

[cover.py](evidence/cover.py) tries it: `V`, `W` independent normals, basis `(1, V, W)`, a declared mechanism, an outcome regression that is wrong. The plain Wald interval, not the one with the library's own corrections. The canonical and the user's basis give the same coverage within the noise of 40 draws a cell, at 1,000 and 4,000 rows:

| reductions | rows | user's basis | canonical |
| --- | --- | --- | --- |
| linear | 1,000 | 0.95, 0.88, 0.95 | 0.95, 0.88, 0.95 |
| cubic | 1,000 | 0.93, 0.78, 0.78 | 0.88, 0.70, 0.88 |
| tree | 1,000 | 0.45, 0.80, 0.63 | 0.48, 0.80, 0.73 |
| linear | 4,000 | 1.00, 0.85, 0.93 | 1.00, 0.88, 0.93 |
| cubic | 4,000 | 0.93, 0.98, 0.83 | 0.95, 0.95, 0.83 |

Several cells of the *shipped* fit are below 0.95, while the TMLE projection covers at 0.95 to 1.00 and the arm mean of `DRTMLE` with linear or cubic reductions at 0.97 to 1.00 on the same draws. Most of the failing cubic fits also fail `score_check`: their alternation did not solve. No effect of the repair on this is visible in 40 draws. X359 takes it up.

**Influence curve, remainder, status.** As on the page: `β` has the curve `T·IC(β̃)`, which is the shipped formula with `Q_r = Q̃_r T⁻¹` and `g_r2 = g̃_r2 T⁻¹`. The remainder is linear in one error, as before. The interval is withheld with an estimated mechanism
(`reduced_regression_plugin`) and kept with a declared one. No label rule changes.

**Exit bars.** All rules of the alternation, and `step_bound=`, `stopping=` and `iterate="best"` of its outcome equation, read the canonical columns. Each has unit weighted mean square, so a bar means the same for every term. This also closes for `DRTMLE` the gap that
[X351](../../archive/closed/2026-12-28-X351.md) leaves: its flag `free_basis` stays off in these loops and is not needed.

## 2a. Early challenge

1. **Can it work at all?** [coding.py](evidence/coding.py) recodes the basis alone (`φB`), so that every other input is the same bits. 600 rows, in sample, guard `("Q", "g")`, spread of the last coefficient over 3 or 4 codings in standard errors, 9 cells of 3 draws a learner ([all output](evidence/results.txt)):

   | reduced learners | user's basis: medians, largest | canonical basis, largest |
   | --- | --- | --- |
   | linear | 8e-5 to 0.52, **5.1** | 3e-13 |
   | tree | 0.5 to 2.1, **3.8** | 3e-13 |

   The reported standard error changes by a factor of up to 8.8 with the coding under trees and 3 terms.
   Accuracy, 24 draws, slope with truth 1, [truth.py](evidence/truth.py), root mean square error:

   | law | learners | TMLE | user's basis, coded `V`, `50 + 10V` | canonical |
   | --- | --- | --- | --- | --- |
   | both right | linear | 0.210 | 0.244, 0.245 | 0.261 |
   | both right | tree | 0.210 | 0.207, 0.215 | 0.242 |
   | mechanism wrong | linear | 0.182 | 0.118, 0.119 | 0.118 |
   | mechanism wrong | tree | 0.182 | 0.315, 0.277 | 0.178 |

   With 24 draws none of the differences between the bases is established. No basis is right here and another wrong: the choice was arbitrary, and the repair makes it once.

2. **Which routes reach the code?** ([routes.py](evidence/routes.py), one draw each)

   | route | answer |
   | --- | --- |
   | cross-fitted with `reduced_crossfit="pooled"` and `"foldwise"`; both update orders; weights; clusters; a pair of three arms; declared mechanism; `step_bound=`; `scaled_var` | run: the user's basis moves by up to 2.9 SE, the canonical one by at most 2e-15 |
   | weights of zero ([orders.py](evidence/orders.py)) | run: units move the user's basis by up to 3 SE and the canonical one by at most 2e-13 |
   | bootstrap, `retarget`, truncation curves, sensitivity sweeps, `repeats=`, `iterate="best"`, `target_weights=True` with one term and guard `("Q",)` | not run. Each passes the same loop. The first four of them read the stored canonical set, so section 4 tests each |
   | a loaded result | reads stored arrays |
   | an unconverged alternation | same warning, now the same at every coding |
   | strata, missing outcomes, log ratio, `one_step`, `evaluation=`, bivariate reduction, `target_weights=True` with 2 terms | refused today, unchanged |

3. **Which input would break the rule?** [ties.py](evidence/ties.py): 13 designs, unweighted, weighted and with zero weights, 200 draws each. Largest difference of the canonical columns:

   | change | designs without a tie | designs with an exact tie (balanced factors of 3 and 6, two balanced binaries, symmetric `V`) |
   | --- | --- | --- |
   | unit and origin of each term | 5e-13 | 2e-12 |
   | order of the rows | 4e-13 | 2e-12 |
   | any recoding of the span, condition up to 1e6 | 9e-8 (calendar year), else 4e-12 | not free, as section 1 says |

   [orders.py](evidence/orders.py): balanced factor of 3 under trees, move over row orders at most 2e-13 SE in the canonical basis. With linear reductions and zero weights the row order moves both bases by up to 0.1 SE, through X359.
   Two more inputs break a naive build. *Storing the reductions in the user's columns* and mapping them back on entry leaves a rounding error that depends on the coding: [trip.py](evidence/trip.py), 24 fits, up to 5 SE and above 0.01 SE in 13, against 2e-13 when the canonical arrays are kept. Section 3 keeps them.
   *Dividing by the root of a weight* fails at zero; step 1 does not.
4. **What ends the row?** If the canonical basis moves an estimate of the registered study by more than 0.01 of a standard error, the study no longer covers the shipped fit and the plan must be sized with a rerun. [study_law.py](evidence/study_law.py), 4 draws of each of its four
   DR cells at 4,000 rows: at most 7e-8 against the study's own coding. If a fit with bit-identical primary predictions and canonical columns still moves with the coding, a path was missed and the row stops until it is found.

## 3. Code

1. `effect_modification.py`: `canonical_basis(design, weights) -> (columns, T)`, pure `numpy`, steps 1 to 5. [canon.py](evidence/canon.py) is the prototype. `EffectModificationSet` gains two fields, `canonical` (rounded columns) and `transform` (`T`), `None` by default. The nuisance step of a `DRTMLE` with a guard fills them once, before the first `fit_reduced`; `evaluate` does not, so a `TMLE` or `CTMLE` projection holds `None`.
   `subset` slices `canonical` and keeps `transform`. A refit inside the loop reads the stored columns and never builds them again.
2. `estimators/drtmle.py:1718`: `_fit_reduced_at` passes `canonical` as `basis`. `fit_reduced` does not change.
3. `NuisanceEstimates.reduced` holds the canonical set bit for bit as the learners returned it. `ReducedSet` gains `transform: FloatArray | None` (`None` for arm means) and `in_terms()`, which returns the set in the user's columns (`Q̃_r T⁻¹`, `g̃_r2 T⁻¹`, `transform=None`). The docstring of `result.nuisance.reduced` says which one it is.
   The foldwise slabs stay canonical in the same way.
4. `estimators/targeting.py`, `solve_with_reduction` (`:1883`): with `nuisance.reduced.transform` set, the loop takes its submodel, bars, scores and refits from `canonical`. One helper at the exit writes the record in the user's columns. `Q*` and `g*` carry no basis.

   | field of the record | rule |
   | --- | --- |
   | `ReductionFluctuation.reduced` | `in_terms()` |
   | `epsilon` of the outcome, mechanism and reduction records | `T` on the term axis |
   | `score`, `score_initial` | `S = T⁻ᵀ S̃` on the term axis, since a score is linear in the columns. The state behind `score_initial` is gone at the exit |
   | `score_scale`, `absolute_score_weights` | recomputed from the user's submodel at the exit state by the functions that make them today, since they take absolute values |
   | the returned `Submodel` | the user's, which the estimates and the support report read |
   | `thresholds` (both records) | recomputed from the user's columns with the rule of `stopping=` |
   | `epsilon_std_error` | root of the diagonal of `T Σ Tᵀ`. `NewtonDetail` (`fluctuation/iterative.py`) keeps only the diagonal today and gains the covariance `Σ` |
   | `converged`, `exit_reason`, `trace`, `rule_trace`, `rule_ratio`, `hessian_condition`, `ill_conditioned` | as the canonical solve judged them, and the docstrings say so |

   The mechanism record is laid out by term at two arms and by arm above two (`validation/drtmle.py`, `_term_rows`); the helper reads the layout from the same function as `correction_check`.
   `validation/score.py`, `_ratio_bar`: a row whose user-column ratio does not reproduce `rule_ratio` says that the rule was judged in the canonical columns.
5. `kept_as(term=…)`: the key stays an integer. It now counts canonical columns, and `ReducedSet.transform` maps them.

## 4. Tests (`tests/unit/test_drtmle_canonical_basis.py`)

- *Basis.* On the designs of `ties.py`: orthonormal; the constant first; free of units, origins and row order, a negative unit up to the sign of a column; free of any recoding without a tie; a constant basis gives 1 exactly; one term that is not the constant; zero weights, with other values in those rows. Mutations: no sign rule; no tie rule; the first-rows tie rule; `M` replaced by the Gram matrix; division by `√w`.
- *Coding.* The basis recoded by shift, scale and a full mix, the primary predictions held by a learner that does not see the modifier: equal estimate, standard error and exit reason at 1e-9 of a standard error, for linear and tree reductions, a negative unit included, on every route of 2a.2 with the ones not run there. Mutations: raw columns in `fit_reduced`; raw columns in the loop; no rounding;
  the reductions stored in the user's columns (linear reductions, guard `("Q",)`, where it fails; trees do not show it).
- *Row order.* A balanced factor of 3 under trees, permuted rows: equal at 1e-9. Two balanced binaries would pass for the wrong reason, since the rows only permute their axes.
- *Mapping.* With three terms and correlated modifiers, so that `T` is not symmetric: `β` and its curve equal those of a fit that is handed `φ̃` as the user's basis, mapped by `T` in the test. `in_terms()` equals `Q̃_r T⁻¹`, and equations (8) to (10) recomputed from the record in the user's columns are solved. Mutations: `T` for `T⁻¹`, `Tᵀ` for `T`.
- *Record.* Each field of the table in section 3.4 against a recomputation, at two and three arms, with and without `stopping=`; the support report, `score_check` and `correction_check` read it. Mutation: each field left canonical.
- *Random `T`.* Two normal modifiers, a declared mechanism, guard `("g",)`, linear reductions: the canonical basis turned by 45 degrees gives the same `β` and curve at 1e-9 SE. Mutation: `T` applied to the point and not to the curve.
- *Nothing else moves.* `guard=()`, an arm-mean fit and a stratified fit, byte for byte. A `TMLE` projection holds no canonical columns. The two tests that read the stored set by term (`test_drtmle_projection.py:439`, `:656`) read `in_terms()`.
- `test_reduced_projection.py` and `test_drtmle_projection.py` are read one by one. Exact-law tests on `fit_reduced` keep their form, since its interface does not change. If the `drtmle_known | projection` entry of `tests/unit/_estimand_floor_snapshot.json` moves, the PR body lists the edit.

## 5. Studies

No new study and no rerun is caused by this row. Two registered studies fit the estimator.

| study | evidence | where it is recorded |
| --- | --- | --- |
| `projection-methods` | its cubic reductions are linear in the target, so their fixed point does not depend on the basis. 16 fits move by at most 7e-8 SE. The committed probe has 200 draws a cell, with the ladder cells above 4,000 rows at 20 draws. If a fit moves by more than 0.01 SE, the DR cells rerun | `tests/canonical/recorded-before.md` |
| `few_cluster_point_estimands`, fit `drtmle_known`, option `projection_difference` | linear reductions and 8 clusters: [few.py](evidence/few.py), 56 fits, the median move is below 1e-6 SE, 5 fits move by more than 0.01 SE and the largest by 0.25 SE. Those are fits in the reach of X359, and neither basis is the right one | its row in `tests/canonical/reruns-pending.md` (fix 6), which already reruns these cells. The row gains this change, so the rerun runs on the new code. If that rerun merges first and the row is gone, the study gets a row in `recorded-before.md` instead, with this probe extended to 200 draws and read against the registered floor |

The reading of the second study is declared now: its registered floor stands until that rerun, and the rerun's own gates decide it. Moves above 0.01 SE in 5 of 56 fits, the largest 0.25 SE, are no strong reason to think its passing result false.

What they cannot see: every cell of both has a basis of two terms, where the canonical basis has no axes to choose. Steps 3 and 4 rest on the exact argument of section 2 and the tests. The `recorded-before.md` row says so. No study covers tree or super learner reductions, before or after this row, and no label claims it.

## 6. Plots and assessment

No result class, option, family, estimand or support-key value is added. `correction_check` reports one row per arm, term and equation in the user's columns, from the mapped record. `score_check` and `summary()` read the same record. A test renders each.

## 7. Docs

`docs/technical-reference/conditional-effects.md` ("The DR-TMLE projection": the canonical basis, the random `T`, the reductions for which the interval's variance depends on `T`, and the three limits of section 1; no sentence that suggests that the repair makes tree reductions precise), `docs/user-guide/conditional-effects.md` (`method="drtmle"`: one sentence on what still depends on the coding),
`nuisance-learners.md` (the kept key `term`), the method-evidence pages of both studies, `dr-tmle/targeting.md` (the loop's basis and its bars), `point-treatment-tmle.md` where X351 says that `DRTMLE` keeps raw steps, the docstrings of `fit_reduced` and `solve_with_reduction`, and what `tests.docs_impact` lists.
The PR body names the fits whose numbers change: every guarded projection.

## 8. Order

1. `canonical_basis` and its tests. 2. The loop and the mapping. 3. Routes. 4. The probe for `recorded-before.md`. 5. Docs. One PR.

| other row | overlap |
| --- | --- |
| X351 | it clears `free_basis` in the same loops. Either can merge first. The second one deletes the sentence that `DRTMLE` still reads raw columns |
| X333 | its R2 refuses an unidentified update before any learner, on the user's design. Rank is a property of the span, so the two do not interact |
| X359 | it repairs the alternation itself and builds on the canonical columns, so it comes after this row |

## 9. Open questions

1. Should the repair wait for X359? Recommended: no. The fault is large under trees, where X359 does not act at 1e-12, and X359 needs a basis with a fixed scale for its bars.
2. Should the fit warn at an exact tie? Recommended: no. The estimate then depends on the declaration as it does today, and the docs say it.
