# X356 check of the independent review, second round

The [review](independent-plan-review-repeat.md) read plan rev 4 (`df9aed6b1`) at cleverly-tmle `fcae02df9`. Its three scripts were run again ([evidence-review/repeat](evidence-review/repeat/)). `s0.py` and `s2.py` gave every printed number again. `s1.py` gave the same largest move, in 13 of 20 row orders and not 7, since which of two equal splits wins depends on the last bit.

**Result: all 8 findings hold, none is disputed.** 1 blocker, 4 majors, 3 minors, all found by the review. **The rule does not change.** Rev 5 narrows the promise, sharpens the condition for the interval, and corrects numbers.

| finding | verdict | what rev 5 does |
| --- | --- | --- |
| B1 the promise is false for a product before its factors, and without a constant | confirmed, blocker for the text | section 1 promises only recodings that are upper triangular with a positive diagonal, constant first, and compares contrasts that both codings can express. Both exclusions are named. The example is a negative test |
| M1 a tied split breaks the promise | confirmed, major for the text | the promise excludes tied choices, also for negative units; the trial is a test; the docs say that one fit can move by a large part of a standard error. Main does this today too, in 10 of 20 row orders |
| M2 the condition for `T̂` | confirmed, major | the display is stated as the condition. It is zero for linear reductions, reduces to an average over the fold's own rows for foldwise ones by conditioning on covariates and weights, and is not claimed for pooled flexible ones. The conditioning argument was derived again here: `T̂` reads the basis and the weights only, so it is fixed given them, and the treatments of the fold stay independent with the declared probabilities |
| M3 the score check still depends on the unit | confirmed, major for the text, on main for `guard=()` | the promise covers pass decisions of converged fits with a margin only; a capped fit is a test of exit and warning. The first check's line on M3 was too wide |
| M4 consistency and the rank cut of the estimated form | confirmed, major for the text | both are qualified. New: 600 fits solved in the coded columns, none keeps another number of directions, largest move 2e-10 SD ([estinv.py](evidence/after-X359/estinv.py)) |
| m1 scale and admission | confirmed, **and worse than rated** | see below |
| m2 routes | confirmed, minor | the table gains the missing routes, and the transform returns its order, since a plain triangular solve is wrong when the constant is declared last |
| m3 probe and early stop | confirmed, minor | the probe is called a compatibility check and gets three controls. The early stop uses two fixed witnesses with a stated size ([witness.py](evidence/after-X359/witness.py)) |

## The numbers of law `two` in rev 4 were wrong

The recoding assumed a modifier with SD 10. In law `two` its SD is 1, so "98.2 ± 0.9" was 98.2 ± 0.09, which the library refuses (reciprocal condition 9e-11), and "140 ± 4" was 140 ± 0.4. All runs of that law were repeated at the right scale, with the reciprocal condition printed. Law `score` was right.

| slope, spread relative to the TMLE projection at °F | rev 4 | corrected | centred |
| --- | ---: | ---: | ---: |
| trees, 1,000 rows, in sample | 2.47 | 1.34 | 0.97 |
| trees, five folds | 2.27 | 1.31 | 0.98 |
| boosting, in sample | 3.47 | 1.02 | 0.95 |
| boosting, five folds | 2.76 | 1.02 | 0.97 |
| default Super Learner, in sample, 8 draws | 1.38 | 0.92 | 0.91 |

The row is still worth building: trees in law `score` go to 1.64 at 1,000 rows and 2.33 at 4,000, and boosting moves the slope by 0.2 to 0.3 standard errors in the median fit. The claim that boosting widens the interval about four times is withdrawn, and so is the one that the default Super Learner moves by 0.75 standard errors: it is 0.04. The rank falls to S3 once X359 has merged.

## The question of a fixed order inside the library

It would not hold in general. `UserBasis` gives column names and no factors, so the library cannot know that a column is a product. `Linear` and `Tensor` with intercepts already put the factors first. Only an `Additive` that lists a `Tensor` before its `Linear` could be sorted, for a loss of at most 0.03 standard errors. It is not worth the extra field. The docs tell the user to declare factors first.

## For X359

Its section 2 asks that a vanishing change of the shared coefficients moves a cross-fitted `Q_r` "only by a vanishing amount in `L_2`". That is too weak, for the reason in M2. No code, label or study of X359 changes: the fits that read `supported` are in sample and linear in their targets. The sentence in its docs should state the display of X356 rev 5, section 2. X356 writes it if X359 has merged by then.
