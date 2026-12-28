# X344: check of the independent review of the finished change

Checked: the [review](independent-review.md) of cleverly-tmle `fcc4c4cb`, merge base `9055fced`.
Environment: Python 3.13, one BLAS thread. Scripts are the `change_*` files in [evidence-review/](evidence-review/README.md). [change-fix.patch](evidence-review/change-fix.patch) was tried on a scratch copy and is not reviewed code.

**0 blockers, 1 major, 4 minors. The hold stays until the fix of finding 3 has its short repeat. After that the study can start as designed.**

| finding | their rating | verdict | checked severity | new or older | must close before |
| --- | --- | --- | --- | --- | --- |
| 1 the study can pass with the wrong width | major | confirmed; every declared cell fits its width today | minor | new | the launch, because it is part of the declaration |
| 2 a declared Cox learner loses a column | blocker | confirmed; the error is one column at most | minor | new for Cox, older for arms | the merge, a sentence |
| 3 products of a dose without main terms are undercounted | blocker | confirmed, and wider than reported | **major** | new for doses, older for arms | the launch, with a repeat |
| 4 a panel with two decisions counts redundant squares | minor | confirmed, conservative, no row covers it | minor | new | the merge, a sentence |
| 5 the equality test runs 6 keys and not 20 | minor | confirmed; all 20 keys agree | minor | new | the merge |

## 1. The recorded width decides nothing

Confirmed. 3,000 planted records of S5 with 16 columns and 150 rejections read "pass" on both curves, and `final_outcome` reads only `passed`.

It is not a major, because nothing in the declared run can produce it today. One fit of each of the 14 one-member cells **at its declared rows** gave the declared width on every fold and clock, S5 included (32 of 32 columns, 10 models), and the expected number of models. A library of one member has nothing to select. The width is also stored with every key, so a wrong one could be found after the run without a refit, and plan test 8 is to read the recorded configurations.

It closes before the launch all the same. What makes a cell valid evidence belongs in the declaration, and a rule added after the results are seen is worth less.

**Fix tried:** `width_faults(records)` lists every reading of a one-member cell whose `columns_min`, `columns_max`, model count or member differs from the declaration on any key. It is empty for the right records, and names S5 for 16 columns or for nine models. Default-library cells are left out, since their width varies by design.
Still to do by the row: `final_outcome` must take this list and give `STOP` for the rows of a test when a cell that they cite, or its control, is in it. The patch holds the function and its test, not that step.

## 2. A Cox learner with a product and no treatment column

Confirmed by a public fit: `W1, W2, W3, A W1` with the declaration `p` has rank 4, records 3 and is licensed at 2,000 rows, where the cap is 3.

It is minor. A hazard design has one treatment column, so the count is low by one at most: 4 for 3 today, 17 for 16 at the new cap. The pilots at 20 columns and 2,000 rows rejected .017 to .052 (600 fits or more each, plan section 0), below the ceiling of .075, so one column cannot turn a sound reading into an unsound one. I did not measure this learner's own rejection rate. It also takes a class of the user's own, that declares its family and its width, crosses the treatment with a covariate and leaves out the treatment itself.

No code can tell this class from an ordinary one: main terms declare the same numbers, 4 columns with the treatment and 3 without. Charging the full width to every declared class, as the review suggests, would take the label from ordinary main-terms classes at the cap. **Fix:** say it in the contract, where `cleverly_design_columns` is documented (`methods-learners.md`, `inference.md`, the docstring of `design_columns`):

> Count one column for the treatment, or one for each group beyond the first, also when your class fits products of the treatment and leaves the treatment itself out.

The arm rows read declarations the same way on main, so the sentence serves both.

## 3. Products of a dose without main terms

Confirmed, and it is the finding that matters. `PolynomialFeatures((2, 2), interaction_only=True)` on a dose with declared atoms gives **the same fitted model** as `PolynomialFeatures(2, interaction_only=True)`. The limits agree to 13 digits, but the counts and labels differ:

| rows, atoms | basis | recorded | rank beyond the atoms | licensed |
| --- | --- | ---: | ---: | --- |
| 2,000, 4 | degree 2 | 9 | 9 | yes |
| 2,000, 4 | exactly 2 | 4 | 9 | yes |
| 3,000, 7 | degree 2 | 15 | 15 | no |
| 3,000, 7 | exactly 2 | 7 | 15 | **yes** |

The cause: the design holds the dose and the indicator of every atom. Their products with each other are the indicators again, and the indicators sum to one, so the main terms come back.

**Wider than reported.** [change_counts.py](evidence-review/change_counts.py) compared 6 designs and 24 bases with the rank. 49 counts were too low:

- With squares too: exactly 2 on 7 atoms reads 15 for 17.
- Exactly 3 products on 7 atoms read 2 for 19, degrees 2 to 3 read 13 for 21.
- On arms, also on main: exactly 2 with four arms reads 4 for 7, and degrees 2 to 3 with **two** arms read 3 for 4. The capped arm rows take two arms, so there the error is one column.

**Severity.** It is a wrong label by the row's own rule, so it is above minor. It is not a blocker:

- Main licenses all these dose fits with no count at all. The change is never worse than main.
- The limits still cover. The outcome model is wide, the mechanism has main terms, and each limit has nominal coverage .95 (Monte Carlo errors about .005):

| rows, atoms | outcome model | recorded; true | lower limit | upper limit | fits |
| --- | --- | --- | ---: | ---: | ---: |
| 3,000, 7 | main terms | 2; 2 | .964 | .961 | 2,000 |
| 3,000, 7 | exactly 2 | 7; 15 | .959 | .959 | 2,000 |
| 8,000, 13 | exactly 2 | 13; 27 | .948 | .964 | 2,000 |

  Every one of these fits was licensed, so coverage among the limits shown is the same number. This is one law. At 8,000 rows and 13 atoms the exact-3 basis was refused on another axis in all 1,000 fits.
- The basis is unusual. A user has to ask for products and leave out the main terms.

**Fix tried** (53 added lines, `_design_width.py` only): with atoms, a product step counts from degree one; with arms, a basis of products alone has no treatment column to subtract. After it no count of the 6 designs is too low. The exact-3 products of a dose read two or three columns too many, which is safe. Two tests hold it: 10 of their 12 cases fail without the fix, and the other two are two-arm cases that were right already.
All 54 tests of `test_model_columns.py` pass. The limits of the six dose fits above and one key of each of the 26 cells at 800 rows, with one primary fit, are bit-identical. `test_design_width.py` and `test_crowded_fits_registry.py` give the same 31 failures with and without it, in a checkout without the study files they read, so CI has to confirm them.

Reading such bases as infinite on a dose, the review's proposal, is sound too, but it takes the label from the four-atom fit in the table, which is the studied model.

The arm rows change by this fix as well: a two-arm fit of degrees 2 to 3 gains one column. Name that in the pull request.

## 4. Two decisions

Confirmed: 18 recorded, rank 16. The count is too high, so it is safe, and the capped panel rows take one decision. **Fix:** a sentence in the docstring of `node_columns` that a square of a treatment counts when there is more than one decision.

## 5. The equality test

Confirmed: plan section 5 says 20 keys per estimator and T1 runs 6. I ran 20 keys of T1 at 600 units. All are bit-equal and none has a missing p-value. **Fix:** raise the count to 20, or record this result in the plan and keep 6.
The review also asks for stored reference values between revisions. I advise against them: a last-digit change of a library would break them. Its own comparison of the two revisions found no difference, and that is the evidence plan test 13 asks for.

## Recommendation

1. Fix finding 3 with its tests, and add the width check of finding 1 to the declaration. Findings 2, 4 and 5 can go in the same push.
2. A **short repeat is due** for finding 3, because the fix changes a label ([early-challenge.md](../../guide/early-challenge.md)). It reads only the fix. The width check can be read with it.
3. Then delete the hold, pin the new commit in the [study brief](study-brief.md) and launch. No cell, law, seed, size, threshold or draw count changes. The study's fits do not read the count: the keys above are identical before and after.

## Answers of the row, cleverly-tmle `848d8ce6`, merge base `6c3037ae`

| finding | answer |
| --- | --- |
| 1 | `width_faults` as tried. `final_outcome` now takes the records and gives `STOP` to every row that cites a cell on that list, or whose control is on it. Declared in the module's docstring, with planted tests |
| 2 | the sentence is in `methods-learners.md`, `inference.md` and the docstring of `design_columns` |
| 3 | the fix as tried, with its two tests. The pull request will name the extra column of a two-arm fit of degrees 2 to 3 |
| 4 | the sentence is in the docstring of `node_columns` |
| 5 | T1 keeps 6 keys in the test, because 20 take about four minutes on every pull request that runs it. The 20 bit-equal keys above are the evidence that plan section 5 asks for |
