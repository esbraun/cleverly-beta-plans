# X356 plan: reduced regressions that do not depend on where a modifier starts

Rev 5, 2026-12-30, after the second round of the [independent review](independent-plan-review-repeat.md) and its [check](independent-plan-review-repeat-check.md). The rule of rev 4 is unchanged. The promise is narrower, the condition for the interval is sharper, and the numbers of law `two` in 2a.1 are corrected: rev 4 had measured them at a tenth of the stated SD.
Rev 4, 2026-12-30, after the [first round](independent-plan-review.md) and its [check](independent-plan-review-check.md): 5 blockers, 5 majors. It replaced the rule of rev 3 (`e9edc62ea`).
Code read at cleverly-tmle `fcae02df9`. It builds on [X359](x359-plan.md) rev 5, which is final and being built. **S2 today, S3 once X359 has merged** (what is left hits only reduced learners that the user chooses, whose fits read `experimental` or have no interval), statistical ([early challenge](../../guide/early-challenge.md)): it changes the estimate and standard error of guarded `DRTMLE(effect_modification=)` fits whose reduced learner is not linear in its target.

## 0. Sources

| source | locator read | what it gives |
| --- | --- | --- |
| [X359 plan](x359-plan.md) rev 5 | sections 1 to 5 | the two forms this row changes, their argument, and their conditions |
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

**What it promises,** for each split, when the primary regressions predict the same numbers. Order the columns with the constant first and the rest as declared. If two codings satisfy `φ' = φB` with `B` upper triangular and a positive diagonal in that order, each contrast that both can express has the same estimate and standard error, to 1e-6 of a standard error.

- Covered: the unit of any term; the origin of a modifier when the constant is in the basis; the origin inside a product or power when its factors and lower powers are declared before it.
- A negative unit is covered too when the learner answers the target `−t` with the negative of its answer to `t`. Least-squares trees, forests and boosting do. A shape-constrained tree or a quantile regressor does not.
- *Not at a tied split.* A learner that makes a yes or no choice, such as a tree, can choose otherwise when two choices are equally good to rounding. One fit can then move by a large part of a standard error, as it can when the rows are reordered. That needs few distinct probabilities and equal gains (2a.3).

**What it does not promise,** named in the docs:

- a product or power declared before its factors: the interaction coefficient then moves with the origin, by up to 0.03 standard errors in 2a.3;
- a basis without the constant, or without a lower-order term: another origin is then another projection, with another true value;
- another reference level or another order of the terms: a median move of 0.03 to 0.1 standard errors under trees, 0.6 at most in 2a.1;
- the intercept of a repeated fit at another origin, which is another parameter whose median over splits is taken by itself, as for every projection;
- simultaneous bands, which depend on the set of coefficients;
- a pass of `score_check` when (8) was stopped before it was solved. Its bar compares raw scores with the largest standard error, for every projection and also with `guard=()`;
- designs that the rank check refuses ([X388](../X388/scope.md)).

**Unchanged, bit for bit:** `guard=()`, arm means, every other estimator. Reduced learners that are linear in their targets move by rounding only, as far as this transform goes. The separate repair of the pooled training index (`c9936ea6`, [review](independent-review.md)) moves pooled fits with declared probabilities by more, also linear ones.

## 2. Theory

**The transform.** Weights `w` with mean 1. Put the constant column first when there is one, keep the declared order otherwise. Scale each column to unit weighted length, take `R` from the QR factors of `√(w/n) φ` with a positive diagonal, and `T = R⁻¹` with the scales, all in the order with the constant first. If `φ' = φB` with `B` upper triangular and a positive diagonal in that order, then `R' = RB` and `φ'T' = φT`: the same columns. No division by a weight, so a row of weight zero is evaluated and takes no part. No eigenvector, tie, sign rule or rounding.

**Declared probabilities.** With `Q̃_r,a` fitted to `Z(Y − Q̄¹)`, the fit reads `Q_r,a = Q̃_r,a T⁻¹` in `C`. X359's argument asks nothing of `Q_r` but that it is a function of `W` and the training rows with an `L_2` limit, right or wrong, cross-fitted or in a Donsker class: `E[1{A = a} − g_0,a | W] = 0` gives `P_0 C = 0` for each such function. So the point, the curve and the remainder keep their form, and the linear-remainder condition holds because the probabilities are declared.
`T` adds one thing: with folds it reads held-out rows, through `p(p + 1)/2` weighted means of products of the basis. These converge, and `T` is a smooth function of them when the terms are not collinear, so it has a fixed limit `T_0`. A vanishing `L_2` distance between the fitted functions at `T̂` and at `T_0` is not enough by itself, since `T̂` depends on the rows that the sum runs over. What is needed, for each fold `k` and arm `a`, is

`n^{-1/2} Σ_{i in k} w_i (1{A_i = a} − g_0,a(W_i))/g_0,a(W_i) · {q_{-k,T̂}(W_i) − q_{-k,T_0}(W_i)} → 0` in probability.

- *Reductions that are linear in their targets*, with one design and one set of weights for every term: `T` cancels and the display is zero. This covers every fit that reads `supported`.
- *Foldwise reductions, other learners.* Condition on the training rows and on the covariates and weights of fold `k`. Then `T̂` is fixed, since it reads nothing else. If treatments are assigned independently given these, with the declared probabilities, the display has mean zero and a variance of at most `K n^{-1} Σ w_i² {q_{-k,T̂} − q_{-k,T_0}}²(W_i)`, with the probabilities bounded away from 0 and 1. So it is enough that this average over the fold's own rows vanishes. For clusters that are independent of each other, the same holds with the sums of each cluster. For trees that average is an assumption, not a result. A declaration that holds only for the weighted law does not give the independence, and then the display itself is the assumption.
- *Pooled reductions.* Their targets come from fits that saw the fold, so the argument does not apply. X359 claims nothing there for a flexible learner either.
- *In sample.* `Q_r` must lie in a Donsker class that does not depend on `T`. A fixed-degree polynomial does.

The shared coefficients of (8) read outcomes and treatments, so conditioning on the covariates does not cover them. They need the same display with their own vector, whatever this row does. X359 states that condition as a vanishing change in `L_2`, which is too weak in the same way. The docs state the display once, for both vectors.

**Estimated mechanism.** `Q_r` and `g_r2` are mapped back in the same way. The regression functions of two bases are linear combinations of each other, since `E[φ_j r | ·]` is linear in `φ`. The learner must be consistent for the *orthonormal* targets. A class that is closed under linear combinations is so for one basis when it is for the other; a monotone learner is not. (9) and (10) are solved on the span of their columns, which `T⁻¹` does not change in exact arithmetic. X359 drops directions below 1e-9 of the largest after it scales the user's columns, so two codings can keep different directions when a direction is that thin. In 600 fits none did (2a.3). The interval stays withheld.

**Why this basis.**

| choice | verdict |
| --- | --- |
| rev 3: axes from fourth moments | also free of the reference level, but it needs rules for ties and signs, and rounding noise decided them for a balanced factor (check, B1, B2). Against this rule it gains nothing measurable in spread or coverage |
| centring each term | does not undo an origin inside a product |
| one learner for all terms | changes which learners a user may give |
| state the dependence and change nothing | leaves a slope whose spread under trees, with declared probabilities, is 1.3 to 2.3 times what the same data give at another origin |
| sort products behind their factors inside the library | `UserBasis` does not say which column is a product, so it could cover only an `Additive` that lists a `Tensor` first. `Linear`, `Tensor` and the usual order of an `Additive` have the factors first already. The loss is at most 0.03 standard errors |

## 2a. Early challenge

Prototype: the corrected form of X359 with the nearest index, Q_r on the user's columns or on `Z` ([after359.py](evidence/after-X359/after359.py)), and its one-pass form ([est356.py](evidence/after-X359/est356.py)). All numbers: [results.txt](evidence/after-X359/results.txt). The modifier is recoded to have the mean and SD of the named measurement, so the data are the same in each row. Every coding in the tables passes the rank check in every draw (smallest reciprocal condition 7e-9).

1. **Can it work at all?** Slope of the continuous modifier, trees with 40 rows a leaf, 1,000 rows, in sample; spread relative to the TMLE projection, and the mean SE over the spread:

   | law, outcome (draws) | centred | sodium, 140 ± 4 | body temperature, 98.2 ± 0.9 °F | orthonormal, every origin |
   | --- | --- | --- | --- | --- |
   | `score`, binary (1,500) | 0.99, 0.97 | 1.31, 0.93 | **1.64, 0.83** | 0.99, 0.97 |
   | `score`, continuous (1,000) | 0.92, 0.94 | 1.11, 0.92 | **1.49, 0.79** | 0.92, 0.94 |
   | `two`, continuous (1,000) | 0.97, 0.93 | 1.07, 0.96 | **1.34, 0.86** | 0.97, 0.93 |
   | `score`, binary, 4,000 rows (400) | 0.99, 1.00 | 1.51, 0.94 | **2.33, 0.80** | 0.99, 1.00 |
   | `two`, continuous, 4,000 rows (400) | 0.95, 0.94 | 1.20, 0.92 | **1.46, 0.91** | 0.95, 0.94 |

   The spread is no smaller at 4,000 rows than at 1,000. Single fits move by up to 16 standard errors, and the median fit by 0.06 to 0.23 at °F. Coverage of the slope stays at 0.92 to 0.96, because few fits carry the large errors. The harm is a point that is sometimes far off and a standard error that is then too small, not lost coverage.
   *Boosting* with the settings of the library's default learner, 1,000 rows, 120 draws a law: the effect is milder but reaches most fits. At °F the slope moves by 0.34 (`score`) and 0.22 (`two`) standard errors in the median fit and 1.4 at most, and its spread is 0.97 against 0.86, and 1.02 against 0.95.
   *Five folds*, law `two`: trees 0.98 centred, 1.13 at sodium, 1.31 at °F (600 draws); boosting 0.97 and 1.02 (24 draws). Orthonormal: 0.98 and 0.97.
   *The default Super Learner* in the reduced outcome slot, law `two`, only 8 draws because one fit takes half a minute: the slope moves by 0.04 standard errors in the median fit. So the library's default is hardly touched, and users who choose a tree or boosting for this slot are.
   *Linear and cubic reductions* do not move at any origin.
   *Estimated mechanism, law `two`*: the point moves with the origin, by a median of 0.16 standard deviations at °F under trees (400 draws) and 0.51 under boosting (48 draws). No basis is reliably more precise there: under trees the slope's root mean square error is the same, and under boosting it is 1.15 orthonormal or centred and 0.92 at °F, in 48 draws that carry a bias of half a standard deviation. The repair gives this form one answer in place of many and no gain in accuracy.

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
   | partial refits of one family | only the fresh `qr` or `gr2` is mapped. A carried family and `gr1` are not. Test |
   | `guard=("g",)` with declared probabilities | the guard in force is empty, so no transform and no reduced learner runs. Test |
   | omitted-variable bound with `repeats=`, which refits and compares with the stored point at 1e-9 | same rows, same `T`. Test |
   | learner assessment and refutations | they refit through the same door; a refutation on other rows makes its own `T`. Test each |
   | a coefficient withheld because its deciding rows show one outcome value | decided on the user's columns, unchanged. Test that the same contrast is withheld |
   | a capped or unconverged (8) | exit, warning and withholding as before. Test |
   | a direct call of `fit_reduced` with a singular, zero or too wide basis | refused with a `ValueError` that names the basis. Test |
   | strata, missing outcomes, missing treatment, log ratio, bivariate, `one_step`, `evaluation=` | refused today, unchanged |

3. **Which input would break the rule?**
   - A balanced factor of 3, sorted or cycled, 600 to 60,000 rows, shifts of 2 to 300, permuted rows, weights with zeros: at most 5e-12 ([basis.py](evidence/after-X359/basis.py)). The designs that broke rev 3 are among them.
   - A modifier and a near copy of it at reciprocal condition 1e-14, past what the rank check admits: 2e-9.
   - *Tied tree splits.* With a continuous index, 800 tree fits with (8) solved again in each coding move by at most 1e-9 standard errors, and 32 boosting fits by 5e-10 ([gsinv.py](evidence/after-X359/gsinv.py)). A trial built with three probabilities and two exactly equal gains moves by 0.68 standard errors, in 13 of 20 row orders here and 7 of 20 in the review (`s1.py`). It does so today as well (10 of 20). Rounding the targets hides this case and creates others, so nothing is rounded.
   - *A product before its factors* (`1, VU, V, U`, `V` shifted by 5, trees, five folds, three arms): the interaction moves by 0.0002 to 0.028 standard errors in 10 of 10 draws, against 0.004 to 0.55 on the user's columns, and by 0 with the factors first (`s0.py`).
   - *The rank cut of the estimated form*: 600 fits with linear, cubic and tree reductions, solved wholly in the coded columns, keep the same number of directions at each origin and move by at most 2e-10 standard deviations ([estinv.py](evidence/after-X359/estinv.py)). The review gives two columns that differ by 1e-8 where the cut does depend on the coding.
   - A learner that is not antisymmetric in its target: section 1 excludes it.
4. **What ends the row?** Before any change, two fixed witnesses run on main with X359 merged: law `score`, continuous outcome, 1,000 rows, in sample, centred against 98.2 ± 0.9 ([witness.py](evidence/after-X359/witness.py)). In the prototype the slope moves by 0.99 standard errors under boosting at seed 9 and by 1.9 under trees at seed 5; over seeds 1 to 10 boosting moves it by 0.09 to 0.99, with a median of 0.35. Both witnesses must move by more than 0.5. If one does not, first check the fixture and X359's merged form. The row closes only if the median over the ten boosting seeds is below 0.05. If the probe of section 5 moves a registered cell by more than 1e-6 standard errors, a path was missed and the row stops until it is found.

## 3. Code

1. `effect_modification.py`: `orthonormal_terms(design, weights) -> (columns, transform)`, pure `numpy`, as in [basis.py](evidence/after-X359/basis.py), `gs`. When the constant is not declared first, `T` is a triangular matrix with its rows permuted. The function therefore returns the triangular factor, the scales and the order, and one helper maps back with them. A triangular solve on `T` itself would be wrong.
2. `estimators/reduced.py`, `fit_reduced` (`:471`): `terms` (`:641-645`) becomes the first output, for `Q_r` and `g_r2`. `np.stack(term_values, 1)` and `np.stack(term_slabs, -1)` (after `:843`) are multiplied by `T⁻¹` on the term axis by that helper. `gr1` and carried families are left alone. `ReducedSet`, its slabs and every reader keep the user's columns. The docstring of `basis` says it.
3. Nothing else. `drtmle.py` passes the same design.

## 4. Tests (`tests/unit/test_drtmle_projection_coding.py`)

- *Transform.* `Z` orthonormal under weights with zeros; equal under unit, shift and triangular recodings on the designs of `basis.py`; the constant first when it is declared last; a constant basis gives the arm-mean set to 1e-12. Mutations: unweighted; declared order without the constant first; no positive diagonal.
- *Coding.* Trees and boosting, a modifier at 0 ± 1, 140 ± 4, 98.2 ± 0.9, units 1/1,000 and 1,000, a negative unit, and a product after its factors, with primary learners that do not see the coding: each mapped coefficient, standard error, interval limit, label, exit and pass decision of `score_check` and `correction_check` agree, numbers to 1e-6 SE, on fits whose (8) converged and whose scores are below a tenth of their bar. Both forms, two and three arms, each route of 2a.2. Mutation: the user's columns, which must fail at both witnesses of 2a.4.
- *Limits, kept as tests so that the docs stay true.* The product declared first moves the interaction by more than 1e-6 SE and by less than 0.1. The trial with tied gains: either split is accepted, and nothing else. A capped (8) at two units: the same exit and warning, no claim on the pass. The estimated form with a third direction at 1e-6 and at 1e-12 of the largest: solved at both.
- *A monotone tree* agrees at each positive unit and origin. No claim at a negative one.
- *Mapping.* Three correlated terms, a learner that is linear in its target: `qr` and `gr2` equal those fitted on the user's columns to 1e-10, in the rows and in each slab. Mutations: `T` for `T⁻¹`; its transpose; slabs left unmapped; a carried family mapped twice; the constant declared last with a plain triangular solve.
- *`P_0 C = 0`* on X359's exact law with a wrong, nonzero, nonlinear `Q_r` and a basis with a nonzero origin.
- *Nothing else moves*: `guard=()` and arm means, byte for byte.

*Existing tests.* `test_reduced_projection.py` compares with closed forms through a saturated learner, which is linear in its target, so its values hold at 1e-12; an exact comparison becomes a tolerance and is listed in the PR body. X359's comparisons with a hand-written computation under trees take the same transform in the reference.

## 5. Studies

No new study and no rerun. Both registered studies that fit this estimator use reductions that are linear in their targets (`projection-methods` cubic, `few_cluster_point_estimands` linear).

*Probe, before the docs and before the PR*: the DR groups of `projection-methods`, its ladder and X359's new group, and the `drtmle_known` cells of the few-cluster study, 200 draws a cell (20 above 4,000 rows), main against head on the same draws. It compares each coefficient, the reported and the plug-in standard error, the interval limits, whether an interval is shown, the label and the exit. An exception or a missing cell fails. Bar: 1e-6 standard errors, with equal labels and exits. A cell of the declared list that is missing, a number that is not finite, or an interval shown on one side only fails; a zero standard error is compared absolutely. Negative controls: a coefficient moved by 1e-4 standard errors, and the reported and the plug-in standard error doubled, one at a time, must each fail. If it passes, both studies' rows in `recorded-before.md` gain this change.

The probe shows compatibility only. For a reduction that is linear in its target the transform cancels, so a build that never applies it passes. The witnesses of 2a.4 are what show that the change is there.

*What no study covers*: trees and boosting as reduced learners. Their fits read `experimental` or withhold the interval, before and after. No label or claim changes.

## 6. Plots and assessment

No result class, option, family, estimand, engine or support-key value is added. Every plot and check reads the same fields in the same columns as before. The omitted-variable bound and the learner assessment read the returned set, which stays in the user's columns.

## 7. Docs

`conditional-effects.md` ("The DR-TMLE projection": the targets are weighted by the orthonormal terms, what that promises and its limits; the display of section 2 as the condition for both shared vectors), `user-guide/conditional-effects.md` (`method="drtmle"`: what still moves under trees: reference levels, a product before its factors, tied splits), `nuisance-learners.md` (the kept key `term`), the docstring of `fit_reduced`, the method-evidence pages of both studies, and what `tests.docs_impact` lists. The PR body names the fits whose numbers change.

## 8. Order

1. The coding test, red on main after X359. 2. The transform and `fit_reduced`. 3. Routes. 4. The probe. 5. Docs. One small PR.

| row | how they fit |
| --- | --- |
| [X359](x359-plan.md), merged as cleverly-tmle PR #1372 | **landed first.** On today's main the alternation reads the columns too and would hide the gain. X359 needs no edit for this row: its plan, tests and studies use a centred modifier or reductions that are linear in their targets, and its label for trees is `experimental` |
| [X388](../X388/scope.md), free | any order, better after this row. It will admit body temperature in kelvin and calendar years, whose origins are 600 SDs away, where the fault is largest |
| [X361](../X361/scope.md), free | arm means have no basis. No overlap |

## 9. Open questions

1. Should the row be folded into X359's build? Recommended: no. X359's plan has passed two rounds and its build is under way. This change is about 20 lines behind it and needs its own review.
2. Should reference levels be made free as well? Recommended: no. It takes rules for ties and signs, which failed in rev 3, for a move that is a tenth of a standard error in the median.
