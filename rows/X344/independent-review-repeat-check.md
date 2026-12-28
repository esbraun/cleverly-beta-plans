# X344: check of the repeat of the independent review

Checked: the [repeat review](independent-review-repeat.md) of cleverly-tmle `848d8ce6`, merge base `6c3037ae`.
Environment: Python 3.13, one BLAS thread. Scripts are the `repeat_*` files in [evidence-review/](evidence-review/README.md).

**0 blockers, 1 major, 4 minors. No third patch: replace the special cases by one rule that refuses to count. The rule is written and tested in [repeat-fix.patch](evidence-review/repeat-fix.patch). Taken unchanged, it needs no further review, and the hold goes.**

| finding | their rating | verdict | checked severity | new or older | must close before |
| --- | --- | --- | --- | --- | --- |
| 1 an identity step in front hides the products | blocker | confirmed, low by the treatment's columns | minor | older, missed by the repair | the launch, by the rule |
| 2 exact products of degree three or four of a dose are counted too high | blocker | confirmed, on the safe side | minor | new in the repair | nothing: the rule refuses them too |
| 3 a nonlinear step after products breaks the count | major | confirmed, and wider than reported | **major** | new for doses, older for arms | the launch, by the rule |
| 4 missing width evidence passes the final decision | minor | confirmed | minor | new | the launch, in the patch |
| 5 three width checks can be deleted unseen | minor | confirmed | minor | new | the launch, in the patch |

The previous repair was the one tried in [the first check](independent-review-check.md). Its test grid held no identity step and no nonlinear step after products, so findings 1 and 3 are gaps of that check too.

## The findings

**1.** A public panel fit records 83 for a rank of 84, and the row covers it at 284,000 rows, where 84 is just past the cap (.02426 and .02485 against .0245). The error is one column on every capped row that takes one treatment column. It changes a label only for a fit within one column of the cap, and only with a first step that does nothing. So it is minor, as the one-column error of the declared Cox learner was.

**2.** Confirmed by public fits: exactly 3 reads 12 for rank 10, exactly 4 reads 12 for rank 3, and both fits lose the label. A label withheld from a sound fit is not a wrong result: the estimate and limits still print, with the reason. Main counted no dose at all, so its label there rested on no count. The basis of degree four has three columns and leaves out every main term, which nobody fits on purpose.

**3.** Confirmed, and it is not limited to products that start at degree two. Among 1,400 random pipelines of one to three steps (175 were too large to build), 34 of 1,225 counts were too low at `848d8ce6`:

- products of degree 1 to 3 of a dose, then a `QuantileTransformer`: 46 for 67;
- ordinary `PolynomialFeatures(2)` of a dose, then a `PowerTransformer`: 5 for 7;
- on arms, and on main today: a spline, then a `QuantileTransformer`, 9 for 12; a spline, then a spline, 26 for 28.

The count leaves out columns that repeat others, and a nonlinear step makes them differ. On a dose the label was refused on another axis in the public fit tried, as the review found. I found no wrong label, but the count can be a third too low, so it is a major.

**4 and 5.** Confirmed as described.

## A third patch, the rank, or a refusal

| option | verdict |
| --- | --- |
| patch the count again | No. The right count depends on the order of the steps, on what each does to repeated columns, on the zero atom and on the number of treatments. Two repairs each missed a case, and the next would be checked by the same kind of grid |
| read the rank of the fitted design | No. It needs the design of every fold and candidate, or a synthetic one. The cost grows with the square of the width, the answer depends on a tolerance and on the sample, and the arm rows of main would change their numbers |
| refuse to count what is not simple | **Yes** |

**The rule** (`_unread_expansion`, one function). A model has no count, so it is past every cap, when

1. it reads the treatment, and a product step starts above the first degree; or
2. after a product or spline step comes a step that is neither products nor a linear rescaling.

The two helpers and the `atoms` flag of `848d8ce6` go. The count itself is main's again.

**What it costs.** `PolynomialFeatures((2, 2))` and the like lose their label, on arms too, where main counted the two-arm case correctly. This includes the four-atom fit that the first check wanted to keep. The way out is the ordinary `PolynomialFeatures(2)`, which is counted, holds the main terms and, on that dose, is the same model. The methods page now says so. One expected value in `test_design_width.py` moves from 10 to infinite for this reason; name it in the pull request.

## Evidence for the rule

- **It can only withdraw a label.** In 18,568 combinations of up to three steps, last model and treatment, every count is main's count (7,312) or none (11,256). No case has another number.
- **No count is too low.** The same 1,400 random pipelines give 768 counts and none below the rank. A test in the patch does the same for every order of six steps up to length three, on two arms, four arms and a dose.
- **The review's cases.** The panel, exactly 2, 3 and 4, and products before a `QuantileTransformer` all read infinite and are not licensed. Ordinary degree 2 keeps 9 and its label. The limits of the five dose fits are bit-identical before and after.
- **The study does not move.** One key of each of the 26 cells at 800 rows, with one primary fit, is bit-identical.
- **The tests see the faults.** 60 cases fail on `848d8ce6`. Without any one of the four width comparisons, 6 cases fail.
- Passed with the patch: `test_model_columns.py` (83), `test_design_width.py` (300) and 48 selected tests of `test_calibration_columns_design.py`; ruff, and mypy on `_design_width.py`. `test_crowded_fits_registry.py` has the same 31 failures with and without it, in a checkout without the study files, so CI has to confirm it. `test_model_columns.py` takes about 90 s with two other test runs beside it.

For findings 4 and 5 the patch makes a missing value a fault, stops the rows that cite a one-member cell without records, and tests each field alone on one key of one clock.

## Recommendation

1. Apply `repeat-fix.patch` to `848d8ce6` unchanged and push.
2. The checking session compares the pushed diff with the patch and deletes the hold. No further repeat is due: the rule returns no number that main does not, and only withholds labels. If anything in `src/` or in the declaration differs from the patch, the changed part needs a repeat.
3. Pin the new commit in the [study brief](study-brief.md) and launch. No cell, law, seed, size, threshold or draw count changes.
