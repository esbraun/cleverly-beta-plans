# X356 plan: a doubly robust projection in a basis of its own

Rev 1, 2026-12-28. Code read at cleverly-tmle `581e1a3a`. S2, statistical ([early challenge](../../guide/early-challenge.md)): it changes the
estimates, standard errors and intervals of every guarded `DRTMLE(effect_modification=)` fit.

## 0. Sources

| source | locator read | what it gives |
| --- | --- | --- |
| cleverly-tmle `docs/technical-reference/conditional-effects.md`, "The DR-TMLE projection" | whole section | each term `E[φ_j(V) Q(a,W)]` is a known-weight mean of an arm regression, so Theorem 1 of Benkeser and others (2017) holds term by term |
| the registered study `projection-methods` | its page and `tests/studies/projection_methods.py` | the cells behind labels `T49.drtmle` and `T49.drtmle.known` |

Benkeser and others (2017) was not read again. This plan uses only the statement of the repository's page, that the theorem runs with any known bounded weight.

## 1. Scope

A guarded projection fits one reduced regression `Q_r` and one `g_r2` for each arm and basis term, on the targets `φ_j(V)·residual`, and then alternates three equations.
Both parts read the basis as the user coded it.

| | what reads the coding |
| --- | --- |
| D1 | the reduced regressions. A learner that is not linear in its target (a tree, a penalised fit, a super learner) fits other functions when `φ` becomes `φB` |
| D2 | the alternation: its relative and absolute bars on raw columns (`_solved`, `_negligible_bar`, `targeting.py:202-248`), the stall rule, and the equations it solves with nearly collinear columns |

The repair: run the reduced regressions and the alternation in a *canonical basis* `φ̃ = φT` that depends on the span of `φ`, the weights and the rows, and not on the coding. Report everything in the
user's columns. Nothing is refused and no option is added.

**Unchanged, bit for bit:** `guard=()`, arm means, every other estimator, and every `DRTMLE` fit without `effect_modification=`. `DRTMLE` refuses `msm=`, the log ratio, strata, missing outcomes, `one_step` and `evaluation=` for
projections, so no other route has the fault.

**What the row does not promise.** Freedom from the coding holds when the primary regressions predict the same numbers at both codings. The modifier is also a covariate of those regressions. A solver
tolerance there can change the predictions by 1e-4 to 1e-6, and the alternation can turn that into a move of a standard error or more. Some fits do so at 1e-12. That is a fault of the alternation and not of the basis, and it has its own row ([X359](../X359/scope.md)).
Until X359 is done, the docs say so.

## 2. Theory

**The canonical basis.** Let `w` be the analysis weights with mean 1, and `⟨a, b⟩ = P_n w a b`.

1. Take an orthonormal basis `U` of the columns of `φ` (each column scaled to unit size, then QR).
2. If the constant lies in the span (its projection has squared length 1 within 1e-10), it is the first column. Let `Z` be an orthonormal basis of the rest, or of all when it does not.
3. The other columns are the eigenvectors of `M = P_n w ZᵀZ‖Z‖²`, in ascending order of the eigenvalue. The sign makes the weighted third moment positive.
4. Eigenvalues within 1e-8 of each other, relative to the largest, share a block. A block, and a column whose third moment is below 1e-8, is settled by the first rows of the data that span it: Gram-Schmidt on their evaluations, positive at the row that
   sets it.
5. The columns are rounded to 10 decimals.

*Why it is free of the coding.* Another basis of the same span gives `ZO` with `O` orthogonal, because `‖Z‖²` at a row is a function of the span. Then `M` becomes `OᵀMO`, and the function `Z v` of an eigenvector is the same. The sign rule and step 4 read only values of functions.
Step 5 gives the learners the same bits, except where a value sits on a rounding edge.

*Why not another choice.* An orthonormal basis alone is unique only up to a rotation, and trees see the rotation. Pivoting on the row with the largest leverage would hang the basis on one extreme row. A matrix that
reads the outcome would carry it across the folds. Axes from the mechanism are all equal in a trial with one known probability. The constant first keeps the meaning of the arm means: with `φ = 1` the fit is the arm-mean contrast.

**Estimand and estimator.** `β = Tβ̃` with `β̃` the projection on `φ̃`. The span is the same, so the estimand is the same function. `T` depends on `(V, w)` only and tends to a fixed `T_0` at rate root-n, apart from exact ties.
The theorem holds term by term for each known bounded weight, and all statements about `β̃` are linear in the weight, so they hold for `φ̃` as for `φ`. Under H1, "`φ_j(Q_0 − Q)(a,·)` is a function of `g_0` for every `j`" is a statement
about the span, so it is the same condition in either basis.

At an exact tie `T` does not converge to one rotation, but each rotation gives a valid estimator, and the limit of the curve is linear in `φ̃`. With learners that find the same limits in each rotation the limit is the same. The reduced
regressions are consistent for `E[φ̃ R | ·]`, which rotates with `φ̃`.

**Influence curve, remainder, status.** As on the page: `β` has the curve `T·IC(β̃)`, which is the shipped formula with `Q_r = Q̃_r T⁻¹` and `g_r2 = g̃_r2 T⁻¹`. The remainder is linear in one error, as before. The interval is withheld with an estimated mechanism
(`reduced_regression_plugin`) and kept with a declared one. No label rule changes.

**Exit bars.** All rules of the alternation, and `step_bound=`, `stopping=` and `iterate="best"` of its outcome equation, read the canonical columns. Each has unit weighted mean square, so a bar means the same for every term. This also closes for `DRTMLE` the gap that
[X351](../X351/plan.md) leaves: its flag `free_basis` stays off in these loops and is not needed.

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
   | cross-fitted with `reduced_crossfit="pooled"` and `"foldwise"`; both update orders; weights; clusters; declared mechanism; `step_bound=`; `scaled_var` | covered: the user's basis moves by up to 2.9 SE, the canonical one by at most 4e-16 |
   | a pair of a multi-arm treatment | covered, the same design for each arm |
   | bootstrap, `retarget`, truncation curves, sensitivity sweeps | covered: each passes the loop, and builds `T` from its own rows and weights |
   | `repeats=` | covered: `T` does not read the split |
   | a loaded result | reads stored arrays in the user's columns, as now |
   | an unconverged alternation | same warning, now the same at every coding |
   | strata, missing outcomes, log ratio, `one_step`, `evaluation=`, bivariate reduction, `target_weights=True` with 2 terms | refused today, unchanged |

3. **Which input would break the rule?** Exact ties: [ties.py](evidence/ties.py) draws 200 random recodings of ten designs with and without weights. Balanced factors of 3 and 6 levels, two balanced binaries and a symmetric `V` agree to 5e-11, a cubic to 3e-12, a calendar year
   under recodings of condition up to 1e6 to 7e-8. For that last one a rounding edge is likely, so two codings can hand the learners columns that differ in the tenth digit. The estimate then moves as much as the alternation makes of such a change: nothing where it is stable, more where X359 applies.
   The other limits are a rank near the refusal of `check_projection_rank` and data in another row order with an exact tie.
4. **What ends the row?** If the canonical basis moves an estimate of the registered study by more than 0.01 of a standard error, the study no longer covers the shipped fit and the plan must be sized with a rerun. [study_law.py](evidence/study_law.py), 4 draws of each of its four
   DR cells at 4,000 rows: at most 7e-8 against the study's own coding. If a fit with bit-identical primary predictions and canonical columns still moves with the coding, a path was missed and the row stops until it is found.

## 3. Code

1. `effect_modification.py`: `canonical_basis(design, weights) -> (columns, T)` beside `EffectModificationSet`, pure `numpy`, steps 1 to 5. [canon.py](evidence/canon.py) is the prototype.
2. `estimators/drtmle.py:1718`: `_fit_reduced_at` passes the canonical columns as `basis`. `fit_reduced` does not change.
3. `estimators/targeting.py`, `solve_with_reduction` (`:1883`): when `nuisance.reduced.n_terms` is set, the loop works on `nuisance` with the canonical `EffectModificationSet`. At its exit one helper maps the record to the user's columns, and nothing downstream changes:
   `Q_r` and `g_r2` by `T⁻¹` on the right; each `epsilon` by `T`; each score, its first value and its scale recomputed in the user's columns by `score_columns` and `score_scale`; the submodel rebuilt from the user's design. The returned `Q*` and `g*` are arrays without a basis.
   `converged`, `exit_reason`, `trace` and `rule_ratio` stay as the loop judged them, and the docstring says so.
4. `ReducedSet` is stored in the user's columns everywhere outside the loop, so `nuisance.reduced` maps on entry (`T`) and on exit. The slabs of the foldwise construction (`_Companion.slabs_of`) map in the same helper.
5. `kept_as(term=…)`: the kept learners of the reduced regressions belong to canonical columns. The record names them `canonical 1..p`, with `T` beside them.

## 4. Tests (`tests/unit/test_drtmle_canonical_basis.py`)

- *Basis.* Orthonormal; the constant first; equal over random recodings on the designs of `ties.py`; a constant basis gives 1 exactly. Mutations: no sign rule, no tie rule, `M` replaced by the Gram matrix (all eigenvalues equal).
- *Coding.* The basis recoded by shift, scale and a full mix, the primary predictions held by a learner that does not see the modifier: equal estimate, standard error and exit reason at 1e-9 of a standard error, for linear and tree reduced learners, and on each covered route of 2a.2. Mutations: raw columns in `fit_reduced`; raw columns in the loop; no rounding.
- *Mapping.* `β` and its curve equal those of a fit that is handed `φ̃` as the user's basis, mapped by `T` in the test. The stored `Q_r` equals `Q̃_r T⁻¹`, and equations (8) to (10) recomputed from the record in the user's columns are solved. Mutation: `T` for `T⁻¹`, `Tᵀ` for `T` on a non-symmetric `T`.
- *Nothing else moves.* `guard=()`, an arm-mean fit and a stratified fit, byte for byte.
- `test_reduced_projection.py` and `test_drtmle_projection.py` are read one by one. Exact-law tests on `fit_reduced` keep their form, since its interface does not change.

## 5. Studies

No new study and no rerun. The estimator stays in the family that `projection-methods` measured, and on that study's law and learners the repair moves the slope by at most 7e-8 of a standard error in 16 fits. That study's row goes in `tests/canonical/recorded-before.md` with this probe, extended to 200 committed draws a cell.
If one of them moves by more than 0.01 of a standard error, the DR cells rerun.

The study says nothing about tree or super learner reductions, before or after this row, and no label claims it.

## 6. Plots and assessment

No result class, option, family, estimand or support-key value is added. `correction_check` reports one row per arm, term and equation in the user's columns, from the mapped record. `score_check` and `summary()` read the same record. A test renders each.

## 7. Docs

`conditional-effects.md` ("The DR-TMLE projection": the canonical basis, why, and what is not promised), `dr-tmle/targeting.md` (the loop's basis and its bars), `point-treatment-tmle.md` where X351 says that `DRTMLE` keeps raw steps, the docstrings of `fit_reduced` and `solve_with_reduction`, and what `tests.docs_impact` lists.
The PR body names the fits whose numbers change: every guarded projection.

## 8. Order

1. `canonical_basis` and its tests. 2. The loop and the mapping. 3. Routes. 4. The probe for `recorded-before.md`. 5. Docs. One PR.

| other row | overlap |
| --- | --- |
| X351 | it clears `free_basis` in the same loops. Either can merge first. The second one deletes the sentence that `DRTMLE` still reads raw columns |
| X333 | its R2 refuses an unidentified update before any learner, on the user's design. Rank is a property of the span, so the two do not interact |
| X359 | it repairs the alternation itself and builds on the canonical columns, so it comes after this row |

## 9. Open questions

1. Should the repair wait for X359? Recommended: no. This row removes the larger, systematic part, and X359 needs a basis with a fixed scale for its bars.
2. Should the fit warn when an exact tie was settled by row order? Recommended: no, the docs say it. The estimate is valid under each choice.
