# X356 repeat plan review, rev 2

**Verdict: amend then implement.** Both blockers are closed. What is left is text, two rows of the field table and one condition on a study. No further repeat of this review is needed if the remedies are taken as written; the independent challenge is next.

Read: plans `ccfd07064`, code `581e1a3a`. New findings: **0 blockers, 2 majors, 5 minors, 1 nit.**

Only the fixes and the sections they touched were checked. Runs: one thread, 2 processes, scratch copies of `evidence/*.py`, now deleted. `trip.py`, `orders.py` and `few.py` were read and compared with `results.txt`, not run again.

## Earlier findings

| finding | status |
| --- | --- |
| 1 storage of the reductions | closed. The canonical arrays stay as the learners returned them, and the mutation is in the tests |
| 2 row order at a tie | closed. The rule reads no row. Own inputs below |
| 3 random `T` | the main case is now argued; one bullet claims too much: finding 13 |
| 4 field table | the fields are listed; two rules cannot be carried out: finding 15 |
| 5 second study | closed, with a condition: finding 16 |
| 6 zero weights | closed |
| 7 rounding and near ties | closed, except the wording in finding 18 |
| 8 to 12 | closed |

**Tie rule, own inputs** (600 rows, largest difference of the rounded columns):

| change | difference |
| --- | --- |
| origin of `V` in `(1, V, V²)`, symmetric `V` or an equal grid −1, 0, 1 | 0 |
| balanced 2×2 with product, codes 0/1 against 1/2 or −1/1 | 0 |
| the same with the product declared before its factors, 0/1 against 1/2 | 0.6 |
| cell means of a balanced binary, no intercept, units | 0 |
| `V` against `−V`, symmetric `V`; first dummy of a balanced factor of 3 reversed | the sign of a column flips, nothing else |
| balanced factor of 3, weights tilted by 9e-6 or 1e-6 | 0 for units; up to 3 for any recoding |

The sign flip is harmless for the learners tried: in 30 fits with tree reductions at 1,000 to 16,000 rows the estimate has the same bits.

**Readers of `NuisanceEstimates.reduced`.** No reader breaks. In `src/`, only the DR-TMLE loop and its refits read its columns. The other uses read `g_bounds`, `reduction`, `n_terms` or the type (`drtmle.py:967`, `:1451`; `targeting.py:1479`, `:2056`). The curve, `correction_check` and `score_check` read the mapped record.
The slabs in `_Companion` stay canonical inside the loop, as they should. Two tests of `test_drtmle_projection.py` (`:439`, `:656`) read columns of the stored set per term. They only ask for nonzero values, but should read `in_terms()` to keep their meaning; section 4 already goes through that file.

## New findings

### 13. Major: "consistent reductions" do not make the curve free of the rotation when equation (10) is solved with a declared mechanism

Section 2, second bullet, says that with consistent reductions, or with a learner that is linear in its target, the solutions of equations (8) to (10) are the same for each `O`, and a random `T` changes nothing at first order. For linear learners this holds. For consistent learners that are not linear it fails where the interval is shown.
With a declared mechanism `g_r2` tends to zero, so equation (10) tilts `Q̄` along the *noise* of `g_r2`. The page already says that this moves the limit by an amount that does not vanish with `n`. The noise of a non-linear learner does not rotate with `φ̃`.

*Run.* The law of `cover.py`, declared mechanism, tree reductions with leaf size `n^0.7` (they are consistent), the basis `(1, V, W)` against its rotation by 45 degrees, 5 draws. Move of the two slopes in SE:

| guard | n = 4,000: median, largest | n = 16,000: median, largest | ratio of the SEs |
| --- | --- | --- | --- |
| `("Q",)` | 0.12, 0.50 | 0.04, 0.10 | 0.98 to 1.02 |
| `("g",)` | 0.10, 0.32 | **0.34, 0.73** | 0.95 to 1.04 |

The first shrinks, as a second-order term does. The second does not.

*Fix.* Limit the second bullet to learners that are linear in their target, and to consistent ones under guard `("Q",)`. Put consistent non-linear learners under a guard with `"g"` in the third bullet. Its argument covers them: the curves differ by terms with mean zero given `(V, W)`, so the point stays centred and each curve has its own variance.
Then say what follows for the shown interval. The law of the ratio is a mixture over the rotation and is normal when the variance does not depend on it. The SEs above differ by at most 5%, so the effect is small there. The present sentence "no claim is made for this case" would withdraw the claim for a fit whose interval is shown, so it needs this wording.

### 14. Major: the coverage finding of X359 leaves out that most of the failing fits are flagged

The numbers in the X359 table match `results.txt`. The reading is not complete, and the row's suggested S1 rests on it.

*Run.* The shipped fit of `cover.py`, user's basis, same seeds, 40 draws a cell, split by whether `score_check` passes. Coverage of the three coefficients, Wald interval as in `cover.py`:

| reductions, rows | `score_check` fails | all | where it passes | where it fails |
| --- | --- | --- | --- | --- |
| cubic, 1,000 | **31 of 40** | 0.93, 0.78, 0.78 | 1.00, 0.89, 1.00 (9 fits) | 0.90, 0.74, 0.71 |
| cubic, 4,000 | **18 of 40** | 0.93, 0.98, 0.83 (`results.txt`) | 0.95, 1.00, 0.86 (22 fits) | 0.89, 0.94, 0.78 |
| linear, 1,000 | 2 of 40 | 0.95, 0.88, 0.95 | 1.00, 0.92, 0.97 (38 fits) | 0, 0, 0.5 |

- *Diagnosed, but mostly silent.* In the cubic cell at 1,000 rows, 30 of 40 records carry `failure="max_iter_reached"`, mostly after a "stall" exit, and 2 fits raise a convergence warning. The interval is still shown in 88% to 93% of them. So the defect is an unsolved alternation that shows its interval without a warning. It is not a solved fit that under-covers.
- *Not the shown interval.* `cover.py` computes `1.96 · SD / √n` from the curve. The interval that the library reports has its own corrections and is withheld or marked experimental in some fits. It covers 0.92, 0.78, 0.80 where shown (cubic) and 0.95, 0.90, 0.95 (linear).
- *Linear reductions show no fault.* 0.90 to 0.95 in 40 draws is within noise.
- *"Cubic" is partly linear.* `cubic()` sets two of the three reduced learners. The residual learner falls back to the outcome learner, a linear regression. The registered study sets all three.

*Fix.* Add the split, the shown interval and the learner fact to X359, and reword its heading claim. Add a question to its list: should a guarded fit with `failure` set warn, and withhold its interval? In section 2 of this plan, say that most failing fits of the cubic cells fail `score_check`, and name the statistic as the plain Wald interval.
"The repair neither causes nor cures this" is fair as "not visible in 40 draws".

### 15. Minor: two rules of the field table cannot be carried out

- *`score_initial`.* "Recomputed from the user's submodel at the same `Q` and `g`" needs a state that is gone at the exit. The reduction record holds the first round's score, at that round's reductions, and the closing solve starts from arrays it does not return. A score is linear in the columns, so map it: `S = T⁻ᵀ S̃` on the term axis. Only `score_scale` and `absolute_score_weights` need a recomputation, since they take absolute values.
- *`epsilon_std_error`.* No solve keeps a covariance (`NewtonDetail.observe`, `fluctuation/iterative.py`, stores the root of the diagonal). The rule as written therefore gives `None` in every fit. Keep the covariance in `NewtonDetail`, or say that the field becomes `None` for guarded projections. No reader in `src/` uses it.
- Add the returned `Submodel` to the table: it must be the user's one, since the estimates and the support report read it.

### 16. Minor: the second study's row depends on which change lands first

The reading in section 5 agrees with "When a study reruns": the study already has a reason to rerun, so it stays in `reruns-pending.md`, and the floor stands until then. If that rerun lands *before* this row, the entry is gone and this row's change is recorded nowhere.

*Fix.* Add: if the row of `few_cluster_point_estimands` is gone when this change merges, the study gets a `recorded-before.md` row with the `few.py` probe, read against the registered floor.

### 17. Minor: `evaluate` would build the canonical basis for every estimator

`EffectModificationSet.evaluate` serves `TMLE`, `CTMLE`, the log ratio, the preflight and `study.py:5985`. Filling `canonical` and `transform` there stores a second design on every projection result and adds a step that can fail to fits which section 1 calls unchanged.

*Fix.* Build them once in the guarded `DRTMLE` nuisance step, before the first `fit_reduced`, and leave both fields `None` elsewhere. Test that a `TMLE` projection holds `None`.

### 18. Minor: the promise in section 1 is a little too wide

- A tie is any pair of eigenvalues within 1e-5, not only an exact one. Raked weights can give such a pair (last row of the table above).
- "Units and origins never matter" is stated for a term. For a modifier it holds for products and powers only when each comes after its factors in the declared order (third row of the table above). Say so in the docs.
- `ties.py` draws positive units only. Add a negative one to the test, and compare up to the sign of a column; then test the estimate itself.

### 19. Minor: the test of the random `T`

No test in section 4 rotates the basis at a population tie. Add one: two normal modifiers, linear reductions, declared mechanism, guard `("g",)` where the alternation is stable. A rotated basis gives the same `β` and curve at 1e-9 SE. Mutation: `T` applied to the point and not to the curve.

### 20. Nit

Section 5 says "1 of 11 fits". `results.txt` has 5 of 56 above 0.01 SE, and one at 0.25. Give the count and the largest move apart.

## Remediation in rev 3

All eight findings are taken as written. 13: section 2, three bullets. 14: X359 scope and the text under the coverage table. 15: field table, with the covariance kept. 16 and 20: section 5. 17: section 3.1. 18: section 1, limit 1, and the tests. 19: section 4, *Random `T`*.
