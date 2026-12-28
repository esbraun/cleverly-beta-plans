# X339: check of the independent review of the finished change

Checked: [independent-review.md](independent-review.md), written at `555522f0`, against the newer head `011e89d3` and the merge base `581e1a3a` ("main" below). The head already holds the row's own review fixes (`9f92801b`). Scripts are in `evidence-review/`: `finished_fits.py`, `finished_natural.py` and `finished_same.py`. `X339-finished-fix.patch` is a **tried prototype, not a reviewed change**.

**Recommendation: the change can merge. No blocker and no major is left.** Take the two small repairs of M1 and m1 with their tests, or record why not.

| finding | their rating | verdict | checked severity | new or older | must close before the merge |
| --- | --- | --- | --- | --- | --- |
| B1 a shift hides a site-level term | blocker | the numbers are right, not a defect | minor (wording) | new, and main has no check here | no |
| B2 the joint-arm check drops a small site contrast | blocker | the numbers are right, not a defect | minor (the same wording) | new, and main has no check here | no |
| M1 a shifted copy reads as a site direction | major | confirmed on contrived input only | minor | new | no, but the fix is two lines |
| M2 a row of weight zero moves the share | major | confirmed at `555522f0`, **already fixed** at the head | minor, closed | older, from `LTMLE` | closed |
| M3 the sparse-arm sentence is missing when both apply | major | the facts are right, but main prints the same | minor | older | no |
| m1 the .75 bound is not inclusive in arithmetic | minor | confirmed, and its test cannot see it | minor | new here, older in `LTMLE` | no, but the fix is one line |

## B1 and B2. Site parts near 1e-10

Both tables reproduce. Neither shows a wrong result, because a site part of that size does not reach the coefficient.

| model | site part | floor at the head | largest move of any estimate or standard error when the site part is set to exactly zero |
| --- | --- | --- | --- |
| B1, shift 1 | 1e-10 | 30 | 1.1e-11 |
| B2 | .1 | 40 | 1.9e-3 |
| B2 | 1e-6 | 40 | 3.2e-8 |
| B2 | 1e-10 | 30 | 3.2e-12 |
| B2 | 1e-12 | 30 | 3.2e-14 |

- **The entry is right there.** With b = 1e-10 the B2 fit is the study's own model `(1, a, W, aW)` to 11 digits, so its interval covers what that model's interval covers. Reading 40 would be the odd answer. In the B1 pair, the reading at shift 0 is the strict one: there the site part is all that the column holds.
- **How natural it is.** Both need a modifier whose value depends on the arm, and whose arms differ by a relative 1e-10. A measured covariate has no such digits. A difference of that size comes from computing one column in two ways, which is rounding.
- **Why a covariate shared by both arms cannot hide one.** The fit refuses a Gram matrix with a condition number above 1e10, so a term, or a combination of terms, that a coefficient reads has a relative size of 1e-5 or more. The cutoffs are 1e-9 and 1e-8. Only a difference between arms is unbounded, as the comment on `_COPY` now says.
- **Tried on natural designs.** `finished_natural.py` takes six models (row and site covariates, plain and centred interactions, a rescaled copy in one arm, a combined site part down to 3e-5) at 1,280 and 100,000 rows, with shifts from 1 standard deviation up. An uncentred covariate shifted by more than a few hundred is refused by the fit itself. Of the 2,870 designs that a fit accepts, the check is wrong on none.
- **The report's fix for B2 would do harm.** A cutoff at the rounding error reads rounding as a site term, which is the failure of M1.

**Suggested wording**, one clause in the site condition of `inference.md`: a part smaller than about 1e-8 of a term's spread counts as rounding.

## M1. A shifted copy across arms

Reproduced: `U0 = 1.1 + 2^-25 W` beside `U1 = W` reads 40, and with shift 1.0 it reads 30. The mean of a shifted column rounds at the size of the shift, and dividing by a spread of 3e-8 makes that error a constant direction. It needs a shift of more than 1e7 spreads in one arm and an ordinary term in the other. The natural designs above never meet it. The error is on the cautious side: status and floor, no number.

**Fix, tried.** Take the first counted row off before the mean. With it the check no longer fires at any shift or scale of the report, and the refitted model reads its entry. Verdicts are equal on 3,000 ordinary designs (`finished_same.py`), 58% of them with a site direction.

## M2. A row of weight zero

`9f92801b` closes it as the report proposes: the columns are scaled over the rows that count. Its test `test_a_row_of_no_weight_sets_no_scale` fails when the repair is taken out. With positive weights the shares are bit-identical to those before the repair, so no `LTMLE` reading moves except on such rows. In the report's fit the status hid the floor on both commits.

At the head, the report's fit still reads 30 and 40 with an ignored value of 1 as with 1e9.

## M3. The sparse-arm sentence

The fit with eight rows a site reproduces: all four coefficients meet both conditions and the text and HTML summaries print only the few-rows sentence. **Main prints exactly the same on the same data**, because its sparse-arm status also names the few rows first. With ten rows both print both sentences, for the same coefficients. So the change loses nothing that main says, which is what E1 asked. `estimate.support.reason` holds both facts, and the report confirms it.

- The few-rows sentence is the more useful one: it says what cleverly did to the interval.
- The retarget of the ten-row fit has no sparse sentence for `msm[a]`. A bare `retarget` is an internal step. On main it returns `influence_curve` for all four coefficients, with no warning at all, because the sparse label is set later. No summary prints from it.

No change is needed. Printing both sentences would be a separate change of wording for every sparse estimate.

## m1. The bound

Confirmed for 4, 12 and 32 clusters. It needs clusters of equal size and a balanced modifier in exactly three of four, so few data sets meet it, and it errs on the cautious side. But `test_the_share_bound_is_inclusive` replaces the computed share by .75, so it passes while the code fails its own rule.

**Fix, tried.** Compare with .75 times (1 - 1e-12) in both estimators. The shares themselves do not change.

## The patch

`X339-finished-fix.patch` applies to `011e89d3`: the two repairs and seven test cases. Without the source change six of the seven fail (the seventh is the shift of 1.0, a control). With it, the 282 tests of `test_estimand_floors.py` and the floor snapshot pass, and of all the fits of `finished_fits.py` only the two that it aims at move.

## What the report missed

Nothing of weight. The site-level check was searched hardest: shifts and scales, centred interactions, large samples, collinear site parts and observation weights. The published conditions match the code, apart from the clause on rounding.

## Is a repeat due?

Not for this review: no blocker or major was confirmed. If the row takes the patch, it moves the floor reading of rounding-level inputs only, and this check has read and run those lines. A different repair of the site-level check needs a short look by a fresh session.

## Not checked

The `LTMLE` side was compared through the shared functions and the existing tests, not in fits. No coverage was simulated, because the disputed site parts move no estimate or standard error by more than 1.1e-11. CI and the documentation build were not run.
