# X339 plan rev 2: review 2 (repeat)

**Verdict: implement.** Fold the four minor amendments below into the plan or the first code commit. They need no third review.

Plans commit read: `5161c639` (rev 2), with its diff from `e1be5261`. Code read at cleverly-tmle `45645f68`.

Counts: **0 blockers, 0 majors, 4 minors, 2 nits.**

Method: a scratch prototype of conditions T and A to D was patched over `point_estimand_kind` at the call in `tmle.py`, and real
fits were run through it (`hard.py` draws, 32 clusters of 40 rows). "Prototype" below means that run. It is not the implementation. Scratch is deleted.

## The 14 findings of review 1

| finding | state | check |
| --- | --- | --- |
| 1 major, one term with three strata | closed | Today `msm[1]` reads 30, `influence_curve`. With T it reads 40, `unmeasured_estimand_plugin` |
| 2 major, skewed covariates | closed | `results.md` holds the cells by share, and sections 1, 2a and 9 agree with it |
| 3 major, indicator in 2 clusters | closed | In 6 of 32 clusters all four coefficients read `influence_curve` today, in sample and stacked |
| 4 major, C removable | closed | With C off, `msm[1]` and `msm[a]` go back to 30, so the test fails as planned |
| 5 major, two-phase | closed | `two_phase.py:1057-1070` refuses both models. The stacked jackknife, missing outcome, missing treatment and composite fits run |
| 6 dose | closed | Three arms with A alone acting: equal weights and shares of .96 to 1.00, so only A moves them |
| 7 meaning of `model` | closed, one gap | New finding 1 |
| 8 observation weights | closed | New finding 5 on the source of the numbers |
| 9 pages | closed | The three page lines and the three code comments that section 7 and section 3 now cite are right |
| 10 shared files | closed, one wrong statement | New finding 2 |
| 11 fixture strips entries | closed | Section 4, first paragraph |
| 12 fit-level status | closed | Section 6 and test 10 |
| 13 unread axes | closed | Section 7 |
| 14 Kish count | closed | Section 2 |

## The five checks

1. **Text against code.** No finding beyond those below.
2. **The bound .75.** No finding on the choice. In all five cells the .65 to .75 band is at .904 to .923. For the t covariate the gap to the
   band above is .032 with SE .011. For the lognormal, three of the four gaps are .021 to .034 and the fourth, the CATE, is zero (.923 and .923).
   The plan says that D narrows the shortfall and does not end it, which is the right claim. The price of 1% to 8% matches the table (.009 to .078). It falls on
   the two W1 coefficients only: the intercept stayed above .75 on all 9,600 draws that I made of the two laws. One number does not match (finding 3).
3. **T with the name count.** No finding. T stops one-, two- and three-term models whose stratum names fill the count, reported in part or in full, and the same
   for a projection. The name count keeps a four-term stratified fit at 40, as today. A four-term fit whose strata are all unreported keeps its entry, as today.
   So no model gains an entry, and none loses one except by T or A to D.
4. **Interface.** Implementable. `nuisance`, `prepared` and `family` are all in reach at the call, `msm=` with `effect_modification=` is refused, so there is one
   model per fit, and the projection's design is `(n, p)` without weights, as the plan assumes. Findings 1 and 2.
5. **Tests.** Prototype results:

   | test | result |
   | --- | --- |
   | 1 | `msm[1]` 40. Without T, 30 |
   | 2 | weights by arm and by row read 40 on every coefficient |
   | 3 | site V: every coefficient 40. The intercept's share is above .75 on 91% of 300 draws at 32 clusters (79% at 20), so a seed is easy to fix. Combined V + W beside W: C fired on 300 of 300, and the intercept's share was above .75 on all |
   | 4 | over 200 draws the shares of `msm[1]` and `msm[a]` are .932 to .969, and of `msm[V]` and `msm[aV]` .204 to .232. The two pairs never cross .75. `DRTMLE` and both projections separate too |
   | 5 | 40 for `msm` and for one pair |
   | 7 | the point fit keeps 30 with the unequal weight on a row of weight 0, and reads 40 when that row counts. The `LTMLE` half was not run |
   | 8 | `DRTMLE` with a declared mechanism runs at 40 rows a cluster in under 2 s |
   | 9 | jackknife, missing outcome, missing treatment and composite pass the scope. A missing treatment is refused with cross-fitting, so those two are in-sample cases |
   | 10 | for one fit the numeric columns of `to_frame` are identical. Only support text and the `inference` column differ |
   | 11 | finding 4 |

   Not run: tests 6 and 12, and `save` then `load` of a scoped fit.

## New findings

### 1. Minor. The scope for a fit without a family or clusters has no builder

Section 3, item 2 gives `point_model_scope` two results: a record with reasons, or `None` when there is no model. Item 3 needs a third, "a scope
that sets no reason", for a working model without a family or clusters. `None` there would raise `RuntimeError` on an ordinary unclustered `msm=` fit.
The text also says that the call "skips the classifier's model branches". It does not: the link and name count still run, and only the
scope's reason is absent.

**Remediation.** Name it, for example a classmethod `PointModelScope.unread()` with no whole-model reason and an empty reason mapping, and read a term with
`.get(term)`. Correct the "skips" sentence. Add one unclustered `msm=` fit and one `repeats=2` fit with clusters to test 9: both must run, with the floor and
status that they have today.

### 2. Minor. "Change the import alone" is wrong for `longitudinal/estimator.py`

Section 3, item 1 turns the shared functions' arguments into arrays. `longitudinal/estimator.py:6974` calls `cells_read(msm_fit.model, data)`, inside
`_msm_estimates`. So that call changes as well as the import at `:395`, in the function that X336, X337, X338 and X340 also edit. Section 8 tells the X340 merge to
"change the import alone", and says of X338 that this row "only moves the helper". A merge done by that text raises `TypeError` on every
`LTMLE` working model with the measured term count.

**Remediation.** List `:6974` in item 1 and correct both rows of section 8. Or keep a thin `cells_read(model, data)` in `_lkinds` that unpacks the arrays, and then
neither the call nor the import moves. The second is simpler for the merges.

### 3. Minor. Test 11 quotes a number that the evidence does not hold

Test 11 says "at .85 it is 31% or more". `results.md` gives .32 to .36 and .42 to .60 at .85, so the least value is .32.
**Remediation.** Write 32%, or add the run that gave 31% to `results.md`.

### 4. Minor. Test 11's limit is close to the true rate for 200 draws

At 9 clusters on `unequal_informative` the true rate is about .078, and 200 draws have an SE of .019 against the limit of .10. Eight blocks
of 200 draws gave .055 to .110, and one of the eight failed. The test is deterministic once its seeds are fixed, but the seeds would then be chosen to pass.
Section 2a, question 4 uses the same 10% as a stop condition.

**Remediation.** Use 1,000 draws a cell (SE .008) with the seeds declared before the run. The check needs the design only and no fit: 9,600 draws took under 14 s. The .85 mutation
still fails by a wide margin.

### 5. Nit. The observation-weight numbers have no source in the evidence

Section 1 gives 46%, 87%, 6%, 19%, .932 and .957. They come from finding 8 of [review 1](plan-review.md), not from `results.md`. Cite the review there.

### 6. Nit. Stale test numbers

In section 2a the rows on missing outcomes and treatments and on the jackknife cite test 7. Both cases are in test 9. Section 6 says that test 2 asserts
`estimate.support`, and the row of test 2 does not list it.

## Remediation (rev 3)

All six are adopted: 1 in section 3, items 2 and 3, and test 9; 2 by the thin `cells_read` in `_lkinds`; 3 and 4 in test 11; 5 in section 1; 6 in
section 2a and test 2. No rule, bound or scope changed, so no further review of the row's own is needed.
