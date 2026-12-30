# X356 plan: reduced regressions that do not depend on where a modifier starts

Rev 4, 2026-12-30, after the [independent review](independent-plan-review.md) of rev 3 and its [check](independent-plan-review-check.md): 5 blockers, 5 majors, all confirmed. The rule is new and much smaller. Rev 3 is in git at `e9edc62ea`.
Code read at cleverly-tmle `fcae02df9`. It builds on [X359](../X359/plan.md) rev 5, which is final and being built. **S2**, statistical ([early challenge](../../guide/early-challenge.md)): it changes the estimate and standard error of guarded `DRTMLE(effect_modification=)` fits whose reduced learner is not linear in its target.

## 0. Sources

| source | locator read | what it gives |
| --- | --- | --- |
| [X359 plan](../X359/plan.md) rev 5 | sections 1 to 5 | the two forms this row changes, their argument, and their conditions |
| cleverly-tmle `docs/technical-reference/conditional-effects.md` | "The DR-TMLE projection" | each term is a known-weight mean of an arm regression |

No paper is needed: section 2 uses only that the treatment probabilities are declared, or claims no interval.

## 1. Scope

**Is the row still needed after X359? Yes, for one of its two causes.**

| cause | after X359 |
| --- | --- |
| D2, the alternation reads raw columns | gone with the alternation. Bars, stall rule and the record mapping of rev 3 go with it |
| D1, one reduced regression for each basis column as the user coded it | stays. A tree or a boosted learner fits other functions to `(V + c)·r` than to `V·r` and `r` |

**Why D1 is a fault and not a matter of taste.** A slope is one number whatever the origin of `V`. With `V` recorded at mean `m`, the slope's correction is the fit for `V·r` minus `m` times the fit for `r`. Two trees that split at different places then leave an error multiplied by `m / SD(V)`: 5 for age, 35 for serum sodium, 109 for body temperature in °F.

**What ships.** `fit_reduced` weights its targets by `Z = φT` in place of `φ`, where `T` makes the columns orthonormal under the analysis weights, the constant first and then the declared order. The fitted values are mapped back by `T⁻¹` at once. Everything outside `fit_reduced` keeps the user's columns.

**What it promises,** for each split and when the primary regressions predict the same numbers:

1. The unit and the origin of a modifier do not matter, to 1e-6 of a standard error. The same holds for each recoding that adds earlier terms to later ones, so for products and powers declared after their factors.
2. A negative unit does not matter either when the learner answers the target `−t` with the negative of its answer to `t`. Least-squares trees, forests and boosting do. A shape-constrained tree or a quantile regressor does not.

**What it does not promise,** named in the docs: another reference level or another order of the terms (a median move of 0.03 to 0.1 standard errors under trees, 0.6 at most in section 2a); the intercept of a repeated fit at another origin, which is another parameter whose median over splits is taken by itself, as for every projection; simultaneous bands, which depend on the set of coefficients; designs that the rank check refuses ([X388](../X388/scope.md)).

**Unchanged, bit for bit:** `guard=()`, arm means, every other estimator. Reduced learners that are linear in their targets move by rounding only.

## 2. Theory

**The transform.** Weights `w` with mean 1. Put the constant column first when there is one, keep the declared order otherwise. Scale each column to unit weighted length, take `R` from the QR factors of `√(w/n) φ` with a positive diagonal, and `T = R⁻¹` with the scales. If `φ' = φB` with `B` upper triangular and a positive diagonal, then `R' = RB` and `φ'T' = φT`: the same columns. No division by a weight, so a row of weight zero is evaluated and takes no part. No eigenvector, tie, sign rule or rounding.

**Declared probabilities.** With `Q̃_r,a` fitted to `Z(Y − Q̄¹)`, the fit reads `Q_r,a = Q̃_r,a T⁻¹` in `C`. X359's argument asks nothing of `Q_r` but that it is a function of `W` and the training rows with an `L_2` limit, right or wrong, cross-fitted or in a Donsker class: `E[1{A = a} − g_0,a | W] = 0` gives `P_0 C = 0` for each such function. So the point, the curve and the remainder keep their form, and the linear-remainder condition holds because the probabilities are declared.
`T` adds one thing. It reads all rows, held-out ones too, through `p(p + 1)/2` weighted means of products of the basis. These converge, and `T` is a smooth function of them when the terms are not collinear, so it has a fixed limit. With cross-fitting this is a second vector that every fold shares, beside the coefficients of (8). X359's condition covers both: a vanishing change of the shared vectors may move `Q_r` only by a vanishing amount in `L_2`. It holds for regressions that are linear in their targets and is an assumption for trees, as X359 says already.

**Estimated mechanism.** `Q_r` and `g_r2` are mapped back in the same way. If the reductions are consistent for one basis they are for the other, since `E[φ_j r | ·]` is linear in `φ`. (9) and (10) are solved on the span of their columns, which `T⁻¹` does not change. The interval stays withheld.

**Why this basis.**

| choice | verdict |
| --- | --- |
| rev 3: axes from fourth moments | also free of the reference level, but it needs rules for ties and signs, and rounding noise decided them for a balanced factor (check, B1, B2). Against this rule it gains nothing measurable in spread or coverage |
| centring each term | does not undo an origin inside a product |
| one learner for all terms | changes which learners a user may give |
| state the dependence and change nothing | leaves a slope whose spread, with declared probabilities, is up to 2.5 times (trees) or 3.5 times (boosting) what the same data give at another origin |

## 2a. Early challenge

Prototype: the corrected form of X359 with the nearest index, Q_r on the user's columns or on `Z` ([after359.py](evidence/after-X359/after359.py)), and its one-pass form ([est356.py](evidence/after-X359/est356.py)). All numbers: [results.txt](evidence/after-X359/results.txt). The modifier age is recoded to have mean and SD of the named measurement, so the data are the same in each row.

1. **Can it work at all?** Slope of the continuous modifier, trees with 40 rows a leaf, 1,000 rows, in sample; spread relative to the TMLE projection, and the mean SE over the spread:

   | law, outcome (draws) | centred | sodium, 140 ± 4 | body temperature, 98.2 ± 0.9 °F | orthonormal, every origin |
   | --- | --- | --- | --- | --- |
   | `score`, binary (1,500) | 0.99, 0.97 | 1.31, 0.93 | **1.64, 0.83** | 0.99, 0.97 |
   | `score`, continuous (1,000) | 0.92, 0.94 | 1.11, 0.92 | **1.49, 0.79** | 0.92, 0.94 |
   | `two`, continuous (1,000) | 0.97, 0.93 | 1.71, 0.70 | **2.47, 0.51** | 0.97, 0.93 |
   | `score`, binary, 4,000 rows (400) | 0.99, 1.00 | 1.51, 0.94 | **2.33, 0.80** | 0.99, 1.00 |

   It does not fade with the sample. Single fits move by up to 48 standard errors. Coverage of the slope stays at 0.92 to 0.96, because few fits carry the large errors. The harm is a point that is sometimes far off and a standard error as low as half the spread, not lost coverage.
   *Boosting* with the settings of the library's default learner is hit in most fits, because its slow learning leaves a remainder that the origin multiplies. Law `two`, 1,000 rows, 120 draws: spread 0.95 centred, 1.48 at sodium, **3.47** at °F, with a standard error that follows it, so the interval is about four times as wide. The estimate moves by 2.2 standard errors in the median fit. Orthonormal: 0.95. In law `score` the effect is small (0.86, 0.87, 0.97).
   *The default Super Learner* in the reduced outcome slot, same law, only 8 draws because one fit takes half a minute: the slope moves by 0.75 standard errors at °F in the median fit and by 2.3 at most. Orthonormal: 0.002 at most.
   *Five folds*: trees 0.98 centred, 1.87 at sodium, 2.27 at °F in law `two` (600 draws); boosting 0.97 and 2.76 (24 draws). Orthonormal: 0.98 and 0.97.
   *Linear and cubic reductions* do not move at any origin.
   *Estimated mechanism, law `two`*: the point moves with the origin, by a median of 0.14 (trees, 400 draws) and 0.64 (boosting, 48 draws) standard deviations at °F. No basis is more precise there: root mean square error of the slope 1.01 and 1.00 under trees, and 1.15 orthonormal against 0.93 at °F under boosting. The repair gives this form one answer in place of many and no gain in accuracy.

2. **Which routes reach the code?** All through `fit_reduced`, whose only caller with a basis is `drtmle.py:1697`.

   | route | answer |
   | --- | --- |
   | in sample, `"pooled"`, `"foldwise"` slabs | the slabs' targets take the same `Z`, and their fitted values the same `T⁻¹`. Test |
   | weights, zero weights, clusters | `T` reads the weights. Test |
   | bootstrap, cluster deletion, replicate weights | each refits with its own rows and weights, so with its own `T`. One test each. A refit without rank is refused before, in `EffectModificationSet.evaluate` |
   | `retarget`, truncation curves, simulated confounding | refit the reductions through the same door. Test |
   | `repeats=` | each split alone; section 1 names the limit |
   | a pair of more arms | one `T` for all arms. Test |
   | kept learners, `kept_as(term=…)` | the key is an integer. It now counts the columns of `Z`. Docs |
   | `target_weights=True` | the targeting keeps the user's columns, so it is not touched |
   | strata, missing outcomes, log ratio, bivariate, `one_step`, `evaluation=` | refused today, unchanged |

3. **Which input would break the rule?**
   - A balanced factor of 3, sorted or cycled, 600 to 60,000 rows, shifts of 2 to 300, permuted rows, weights with zeros: at most 5e-12 ([basis.py](evidence/after-X359/basis.py)). The designs that broke rev 3 are among them.
   - A modifier and a near copy of it at reciprocal condition 1e-14, past what the rank check admits: 2e-9.
   - Trees split at ties, so rounding could flip a split. In 800 fits, with (8) solved again in each coding, the largest move is 9e-10 standard errors, and at most 5e-10 in 32 fits with boosting ([gsinv.py](evidence/after-X359/gsinv.py)). It can still happen with few distinct index values and tied gains. The tests use continuous indices, and the docs say "to rounding".
   - A learner that is not antisymmetric in its target: promise 2 excludes it.
4. **What ends the row?** Before any change, the coding test of section 4 runs on main with X359 merged. If trees at 98.2 ± 0.9 then stay within 0.1 standard errors of the centred fit on its ten seeds, the fault is gone and the row closes. If the probe of section 5 moves a registered cell by more than 1e-6 standard errors, a path was missed and the row stops until it is found.

## 3. Code

1. `effect_modification.py`: `orthonormal_terms(design, weights) -> (columns, transform)`, pure `numpy`, as in [basis.py](evidence/after-X359/basis.py), `gs`.
2. `estimators/reduced.py`, `fit_reduced` (`:471`): `terms` (`:641-645`) becomes the first output, for `Q_r` and `g_r2`. `np.stack(term_values, 1)` and `np.stack(term_slabs, -1)` (after `:843`) are multiplied by `T⁻¹` on the term axis with a triangular solve. `ReducedSet`, its slabs and every reader keep the user's columns. The docstring of `basis` says it.
3. Nothing else. `drtmle.py` passes the same design.

## 4. Tests (`tests/unit/test_drtmle_projection_coding.py`)

- *Transform.* `Z` orthonormal under weights with zeros; equal under unit, shift and triangular recodings on the designs of `basis.py`; the constant first when it is declared last; a constant basis gives the arm-mean set to 1e-12. Mutations: unweighted; declared order without the constant first; no positive diagonal.
- *Coding.* Trees and boosting, a modifier at 0 ± 1, 140 ± 4, 98.2 ± 0.9, units 1/1,000 and 1,000, a negative unit, and a product after its factors, with primary learners that do not see the coding: each mapped coefficient, standard error, interval limit, label, exit and every pass decision of `score_check` and `correction_check` agree, numbers to 1e-6 SE. Both forms, two and three arms, each route of 2a.2. Mutation: the user's columns, which must fail at 98.2 ± 0.9.
- *A monotone tree* agrees at each positive unit and origin. No claim at a negative one.
- *Mapping.* Three correlated terms, a learner that is linear in its target: `qr` and `gr2` equal those fitted on the user's columns to 1e-10, in the rows and in each slab. Mutations: `T` for `T⁻¹`; its transpose; slabs left unmapped.
- *`P_0 C = 0`* on X359's exact law with a wrong, nonzero, nonlinear `Q_r` and a basis with a nonzero origin.
- *Nothing else moves*: `guard=()` and arm means, byte for byte.

*Existing tests.* `test_reduced_projection.py` compares with closed forms through a saturated learner, which is linear in its target, so its values hold at 1e-12; an exact comparison becomes a tolerance and is listed in the PR body. X359's comparisons with a hand-written computation under trees take the same transform in the reference.

## 5. Studies

No new study and no rerun. Both registered studies that fit this estimator use reductions that are linear in their targets (`projection-methods` cubic, `few_cluster_point_estimands` linear).

*Probe, before the docs and before the PR*: the DR groups of `projection-methods`, its ladder and X359's new group, and the `drtmle_known` cells of the few-cluster study, 200 draws a cell (20 above 4,000 rows), main against head on the same draws. It compares each coefficient, the reported and the plug-in standard error, the interval limits, whether an interval is shown, the label and the exit. An exception or a missing cell fails. Bar: 1e-6 standard errors, with equal labels and exits. Negative control: the same script with the reported standard error doubled must fail. If it passes, both studies' rows in `recorded-before.md` gain this change.

*What no study covers*: trees and boosting as reduced learners. Their fits read `experimental` or withhold the interval, before and after. No label or claim changes.

## 6. Plots and assessment

No result class, option, family, estimand, engine or support-key value is added. Every plot and check reads the same fields in the same columns as before. The omitted-variable bound and the learner assessment read the returned set, which stays in the user's columns.

## 7. Docs

`conditional-effects.md` ("The DR-TMLE projection": the targets are weighted by the orthonormal terms, what that promises and its limits; the condition gains the second shared vector), `user-guide/conditional-effects.md` (`method="drtmle"`: one sentence on reference levels under trees), `nuisance-learners.md` (the kept key `term`), the docstring of `fit_reduced`, the method-evidence pages of both studies, and what `tests.docs_impact` lists. The PR body names the fits whose numbers change.

## 8. Order

1. The coding test, red on main after X359. 2. The transform and `fit_reduced`. 3. Routes. 4. The probe. 5. Docs. One small PR.

| row | how they fit |
| --- | --- |
| [X359](../X359/plan.md), final, being built | **lands first.** On today's main the alternation reads the columns too and would hide the gain. X359 needs no edit for this row: its plan, tests and studies use a centred modifier or reductions that are linear in their targets, and its label for trees is `experimental` |
| [X388](../X388/scope.md), free | any order, better after this row. It will admit body temperature in kelvin and calendar years, whose origins are 600 SDs away, where the fault is largest |
| [X361](../X361/scope.md), free | arm means have no basis. No overlap |

## 9. Open questions

1. Should the row be folded into X359's build? Recommended: no. X359's plan has passed two rounds and its build is under way. This change is about 20 lines behind it and needs its own review.
2. Should reference levels be made free as well? Recommended: no. It takes rules for ties and signs, which failed twice, for a move that is a tenth of a standard error in the median.
