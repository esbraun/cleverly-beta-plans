# X356 plan review, rev 1

**Verdict: amend then implement.** The repair idea holds. Two parts of the written design bring a fault of the same size back: the storage of the reductions (finding 1) and the row-order tie rule (finding 2).
Both have a small fix that was run here. A repeat review of the fixes to findings 1 to 3 is due before code, because they change estimates and theory.

Read: plans `7b550ff12`, code `581e1a3a`. Counts: **2 blockers, 4 majors, 5 minors, 1 nit.**

All runs: `OMP_NUM_THREADS=1`, 2 processes, scratch copies of `evidence/*.py` with `Pool(2)`. "SE" is the standard error of the coefficient that moves. Unless stated: 600 rows, in sample, both guards, tree learners with 40 rows a leaf. The scratch scripts are deleted; each finding says how to repeat its run.

## Verified claims

| claim | verdict |
| --- | --- |
| `_negligible_bar`, `_solved` at `targeting.py:202-248`; `solve_with_reduction` at `:1883`; basis passed at `drtmle.py:1718` | true |
| reduced regressions run on `target * phi_j`, one column at a time (`reduced.py`, `_reduced_column` call) | true |
| `guard=()`, arm means and other estimators cannot change | true: `needs_reduction` and `n_terms` select the projection |
| log ratio, bivariate, missing data, strata, `one_step`, `evaluation=` refused (`drtmle.py`, `projection_refusal`) | true |
| `target_weights=True` with 2 terms refused | true (`ValueError` in `weighted_form`). With 1 term and guard `("Q",)` it runs: finding 8 |
| `β = Tβ̃`, `Q_r = Q̃_r T⁻¹`, `g_r2 = g̃_r2 T⁻¹`, `ε = Tε̃` | true: each covariate is linear in the columns, so `HφTε̃ = Hφ(Tε̃)` |
| the estimand and H1 depend on the span only | true |
| the canonical basis is free of the coding when the shipped fit uses it everywhere | true for the prototype, not for the design of section 3: finding 1 |
| `T` tends to a fixed `T_0` at rate root-n apart from exact ties | misleading: finding 3 |
| nothing downstream changes after the mapping | false as listed: finding 4 |
| `projection-methods` is the study on this path | incomplete: finding 5 |
| no rerun of `projection-methods` | justified: neither reason of "When a study reruns" applies, and its cubic reductions are linear in the target, so their fixed point does not depend on the basis |
| X351 can merge in either order; X333 does not interact | no finding |

Reruns of the plan's own scripts:

| command | output |
| --- | --- |
| `coding.py 1 linear,tree` | 18 cells. User's basis moves 8e-5 to 0.52 SE (linear) and 0.51 to 2.1 SE (tree); canonical at most 2.3e-13. Agrees with the plan |
| `routes.py` | user's basis up to 2.9 SE (`step_bound=`, linear); canonical at most 4.1e-16. Agrees |
| `study_law.py 1` | canonical against the study's coding: 1.2e-10, 1.5e-11, 1.2e-9, 6.7e-8 SE in the four cells. Agrees |
| `ties.py` | factor of 3: 2.3e-11; calendar year: 6.5e-8. Agrees |

## Findings

### 1. Blocker: storing the reductions in the user's columns brings the dependence back

Section 3.4 stores `nuisance.reduced` in the user's columns (`Q̃_r T⁻¹`) and maps it on entry (`T`). The product `T⁻¹T` leaves a rounding error that depends on the coding. The first solve of equation (9) reads these arrays, and the plan's own X359 evidence says that a change of 1e-12 there can move the fit by a standard error.
The prototype never makes this round trip, so none of the plan's evidence covers the design that section 3 describes.

*Run.* The prototype with `solve_with_reduction` wrapped so that it receives `(Q̃_r T⁻¹)T` and `(g̃_r2 T⁻¹)T`. Linear reductions, the codings of `coding.py`, laws `both` and `q_wrong`, 2 and 3 terms, guards `("Q",)` and both, 3 draws each, 24 fits. Spread of the last coefficient over codings:

| | largest | fits above 0.01 SE |
| --- | --- | --- |
| canonical arrays kept as they are | 2.5e-13 SE | 0 of 24 |
| stored in the user's columns, mapped on entry | **1.7 SE** | 14 of 24 |

(Wrap the name in `sys.modules["cleverly.estimators.tmle"]`: the attribute `cleverly.estimators.tmle` is a function, and a patch there does nothing.)

*Fix.* Keep the canonical set on the nuisances, bit for bit as the learners returned it, with the canonical design and `T` beside it, and hand those to the loop. Do the same for the slabs. Map once, for the record and for what a user reads.
Compute the canonical basis once for each data and weights, so that a refit inside the loop reads the design of the loop and does not canonicalise it again. Say which object `result.nuisance.reduced` shows. Add the mutation "round trip through the user's columns" to the *Coding* test, with linear reductions and guard `("Q",)`, where it fails.

### 2. Blocker: the tie rule makes the estimate depend on the order of the rows

Step 4 settles an equal-eigenvalue block by the first rows of the data. A balanced factor of three or more levels has such a block, and a shuffle of the rows then rotates the basis. Today the same fit does not change.

*Run.* Balanced factor of 3 coded as two dummies plus an intercept, one further covariate, the same rows in several random orders. Spread of the first dummy's coefficient:

| basis | mechanism estimated, 4 draws, 4 orders | mechanism declared, 3 draws, 3 orders |
| --- | --- | --- |
| user's columns (today) | at most 5e-14 SE | at most 5e-14 SE |
| plan's rule | 2.5, **4.2**, 0.26, 1.5 SE | 3.5, 2.2, 2.6 SE |
| tie settled by the declared terms (below) | at most 7e-14 SE (3 draws, 3 orders) | at most 4e-14 SE |

The plan names the row order only as a "limit" (2a.3) and proposes no warning. It would replace a dependence on the units by one on the row order, of the same size, in a common design. Two balanced binaries do not show it (at most 2e-14 SE), because there the rows only permute the axes and flip signs. A test on that design would pass for the wrong reason.

*Fix.* Settle a block by the user's terms in their declared order: project each term on the block and orthogonalise in turn. Settle the sign of a column with no third moment by the first term with a nonzero projection. This reads no row order, and it keeps the freedom from shifts and scales at a tie (largest move 7e-15 SE over 3 draws).
What remains is that at an exact tie the estimate depends on the order of the terms and on the reference level. No rule that reads only the span and the weights can remove that, since the levels of a balanced factor are exchangeable. State it in section 1 and in the docs. Test: a permutation of the rows on a balanced factor of 3 with trees; mutation: the first-rows rule.

### 3. Major: `T` does not converge for ordinary modifiers, and the theory treats that as an exception

After whitening, a normal or any elliptical law has `E[ZZᵀ‖Z‖²]` proportional to the identity. Two or more jointly normal modifiers, correlated or not, are therefore an exact tie in the population. The sample has no exact tie, step 4 does not act, and the axes are set by sampling noise at every `n`.

*Run.* Basis `(1, V, W)`, a random 10% of the rows dropped, 200 draws. Share of draws in which the first axis turns so far that its correlation with the old one is below 0.9:

| modifiers | n = 600 | n = 4,000 |
| --- | --- | --- |
| two normals, independent or correlated | 4.5% | 8.5% |
| one normal, one exponential | 0% | 0% |

So "`T` tends to a fixed `T_0` at rate root-n, apart from exact ties" fails in the case most users would call typical. There `T` has a random limit that depends on the same sample as the estimator. "Each rotation gives a valid estimator" is a statement for a fixed rotation and does not cover this. The interval with a declared mechanism ships, so the plan must carry the argument.

*Fix.* Write the random rotation as the main case:

- the rotations form a compact set of fixed dimension, and the expansion must hold uniformly over it;
- `β = Tβ̃` holds exactly for every `T`, so a random `T` moves no target;
- with consistent reductions the limit of the curve of `β` is the same for every `T`, and a random `T` is then harmless;
- where the limits depend on `T` (trees with a fixed leaf size, or the limit of `Q̄*` under equation (10), which the page already says does not vanish), the curves of two rotations differ, under a declared mechanism, by terms `(1{A = a} − g_a) f(W)`. These have mean zero given `W`, so they are uncorrelated with the functions of `V` that set `T`. The estimate stays centred, and the variance is the one at the realised `T`.

Also state the moment condition: a root-n rate for `M` needs eight moments of the basis, which a cubic basis of a heavy-tailed modifier lacks. The rate is not needed under the argument above, so the simplest repair is to drop the claim.

### 4. Major: the mapping list leaves out fields that readers use

Section 3.3 maps `Q_r`, `g_r2`, `epsilon`, the scores and their scales. These per-column fields are not on the list:

| field | reader | effect if left canonical |
| --- | --- | --- |
| `Fluctuation.absolute_score_weights` | `_group_score_load` (`sensitivity/positivity.py`) and `assessment.py:4264`, matched to `names` | the support report describes another column |
| `thresholds` on `Fluctuation` and `ReductionFluctuation` | `_rule_bar`, `_ratio_bar` (`validation/score.py`) under `stopping=` | a row shows a user-column score beside a canonical threshold, or falls back to "ratio against 1" when the two do not reproduce `rule_ratio` |
| `epsilon_std_error`, `hessian_condition` | the fluctuation and mechanism records | wrong units. The first cannot be mapped from its diagonal alone |
| the mechanism record, laid out by term at two arms and by arm above two (`validation/drtmle.py`, `_term_rows`) | `correction_check` | a helper that knows one layout mixes arms and terms at three arms |

*Run.* `V` coded `50 + 10V`, linear reductions, `stopping="scaled_var"`. The support report's row `h_em1` reads an effective share of 0.792 in the user's columns and 0.382 in the canonical ones. The thresholds read (0.0252, 1.307) and (0.0252, 0.0351).

*Fix.* List every per-column field, with its rule. Recompute `absolute_score_weights` and `thresholds` from the user's submodel. Say that `rule_ratio`, `converged` and `hessian_condition` describe the canonical solve, and make `_ratio_bar` say so where the two no longer agree. Map `epsilon_std_error` with the full covariance or set it to `None`. Test each reader against a recomputation, at two and three arms and under `stopping=`.

### 5. Major: a second registered study fits this estimator

`few_cluster_point_estimands` fits `DRTMLE(effect_modification=)` with a declared mechanism, foldwise reductions and few clusters (`tests/studies/few_cluster_point_estimands.py:355`, option `projection_difference`). Its `properties.csv` holds 392 rows on `drtmle_known` with `cate_projection`, and `point-floors-registered.csv` holds a registered floor for it. Section 5 does not name it.
Its reductions are linear or logistic, so the theory argument for `projection-methods` applies, but its samples are small and nobody has probed it.

*Fix.* Classify it as well. It already has a row in `tests/canonical/reruns-pending.md` (fix 6), and a study is never in both ledgers, so this change goes in that row and not in `recorded-before.md`. Run the paired probe on its cells with the fewest clusters, and declare the reading against the registered floor before the run.

### 6. Major: a row of weight zero breaks the basis

`canon.py` divides by `sqrt(w)`. Weights of zero are allowed (`data/validate.py:617`), and today the fit runs. With every seventh weight set to zero, the user's basis gives (0.876, 1.119), and the prototype gives a `T` of shape (2, 0) and then `DataError: the basis design must have shape (n, 2)`.

*Fix.* Form the orthonormal columns as `X R⁻¹`, and let rows of weight zero take no part in any rule. Test: a fit with zero-weight rows, its coefficients unchanged when the modifier values of those rows change within the span.

### 7. Minor: rounding to 10 decimals covers less than the text says

- *Near ties.* Factor of 3 with weights tilted by 1e-5, 1e-6 and 1e-7: the canonical columns differ by up to 1e-9, 1e-8 and 1e-7 over recodings, and 91 to 99 of 99 recodings give other rounded columns. Raked weights can produce this.
- *Large n.* `V` against `32 + 1.8V`: 1 row of 20,000 and 7 rows of 100,000 land on a rounding edge.
- *Effect.* One canonical value moved by 1e-10 moves the slope under linear reductions by 2e-2 to 4e-2 SE in 4 of 6 draws, and under trees by at most 4e-12.

*Fix.* Say in section 1 and in the docs that freedom from the coding is exact only up to this event until X359 is done. Raise the tie bar from 1e-8 to a value at which the axes keep 10 digits (about 1e-5), now that the tie rule no longer reads the rows.

### 8. Minor: route evidence and route list

- `results.txt` has no output of `routes.py`. The rerun above confirms the numbers; commit the output.
- `routes.py` does not run the bootstrap, `retarget`, truncation curves, sensitivity sweeps, `repeats=` or `iterate="best"`, which the table marks as covered or which section 2 names. Mark them "to be tested". `test_each_truncation_row_equals_a_refit_at_its_bound` is the one most exposed to finding 1.
- Missing route: `target_weights=True` with one term and guard `("Q",)`. The user's basis reads 1.178779, 1.178723 and 1.178778 at scales 1, 0.01 and −10. The canonical one reads 1.178779 at all three.

### 9. Minor: what the study probe can see

Every cell of `projection-methods` has the basis `(1, W1)`. With two terms the canonical basis has no axes to choose, so the study and its probe say nothing about steps 3 and 4. State this in the `recorded-before.md` row. `study_law.py` also skips the ladder cells above 4,000 rows (`g.n <= 4000`); include them in the committed probe or give the theory argument for them.

### 10. Minor: tests that are missing

- A permutation of the rows (finding 2), zero weights (finding 6) and one term that is not the constant.
- The mutation `Tᵀ` for `T` needs three terms with correlated modifiers. The *Coding* test of the loop needs linear reductions, since trees do not amplify the rounding of finding 1.
- `tests/unit/_estimand_floor_snapshot.json` holds a `drtmle_known | projection` entry. Check whether it moves, and list the edit in the PR body.

### 11. Minor: pages and names that the list leaves out

- `docs/technical-reference/nuisance-learners.md:378` defines the kept key `term` as "the basis term that weights it". It becomes a canonical column. The key is an integer today; keep it one, and name the field that holds `T`.
- `docs/user-guide/conditional-effects.md:316` introduces `method="drtmle"` for projections. It needs one sentence on the remaining dependence.
- The method-evidence pages of both studies.

### 12. Nit

Step 3 of the theory writes `M = P_n w ZᵀZ‖Z‖²`. With `Z` a row, say so, or write the sum over rows.

## Is this basis the best choice?

Yes, with the tie rule of finding 2. The simpler alternative is a weighted Gram-Schmidt in the declared order of the terms. It is smooth, has no ties and reads no fourth moment. It is free of shifts and scales (at most 3e-11 SE) and of the row order (at most 6e-14 SE).
But it depends on the declaration in every design. Under trees, another reference level moves the coefficient by 0.37 to 2.2 SE, and swapping two terms by 0.22 to 4.4 SE. The plan's axes confine that dependence to exact ties.

Neither choice makes tree reductions stable. When one row is dropped (two normal modifiers, 16 fits), the slope moves by a median of 1.36 SE in the user's basis, 0.98 in the canonical one and 0.63 under Gram-Schmidt. Sixteen fits do not rank the three. The docs should not suggest that the repair makes such fits precise.

**Row order in general.** With no tie and tree reductions, a permutation moves nothing in either basis (at most 8e-14 SE). With linear reductions it moves both through X359: up to 1e-2 SE in the user's basis and 1 SE in the canonical one, 3 draws each.

## Open questions

1. *Wait for X359?* No. The fault is large under trees, where X359 does not act at 1e-12. For linear reductions the row delivers its promise only if finding 1 is fixed.
2. *Warn at an exact tie?* Not with the declared-term rule: the docs sentence is enough. With the first-rows rule a warning would not be enough either, because the estimate would change with a shuffle of the file.

## Remediation in rev 2

| finding | done |
| --- | --- |
| 1 | 3.1, 3.3, 3.4: the canonical set is kept bit for bit and the record alone is mapped. Rerun as `evidence/trip.py` |
| 2 | step 4 uses the declared terms. `evidence/orders.py`, `evidence/ties.py`; the remaining dependence is in section 1 |
| 3 | section 2 argues for a random `T`; the root-n claim is gone. `evidence/cover.py` compares the two bases where `T` has no limit |
| 4 | field table in 3.4 and the *Record* tests |
| 5 | section 5; `evidence/few.py` |
| 6 | step 1; `ties.py` and `orders.py` with zero weights |
| 7 | the bar is 1e-5; limit 3 of section 1 |
| 8 | `results.txt` has the output; routes not run are marked and tested |
| 9 | section 5 |
| 10, 11 | sections 4, 3.5 and 7 |
| 12 | section 2 |
