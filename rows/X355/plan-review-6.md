# X355 plan review 6: the bound before a tilt, in rev 8

This is the reading that `row.md` asks for. It covers finding 1 of the [fifth review](plan-review-5.md) as rev 8 of [plan.md](plan.md) takes it over. Nothing else was reopened. All numbers come from scripts written for this review.

**The hold of `row.md` can be lifted: the formula is right and can be built as written, and finding 1 below is a text edit that needs no further reading.**

| # | finding | severity | fix |
| --- | --- | --- | --- |
| 1 | "The move is linear between the two ends, so the larger one is safe" (2.2) holds only if the earlier regression passes on between none and all of the error in each covariate group. A main-effects regression can carry the error into a group that has little of it itself. The move is then above both ends, and no part of the plan says so | minor | change the sentence and add a limit to 2.6 (texts below) |
| 2 | T5 asks that $U$ "equals the move" under a bound. That is true only if the earlier regression passes the error on in full | nit | say in T5 "with an earlier regression that has the interactions" |
| 3 | No mutation in T5 or T8a drops the second end. It is needed: with odds of .2 the raw end is -.0138, the other -.0294, and the move is -.0294 when nothing is passed on | nit | add the mutation "the raw end only", with such a case |
| | 2.2, its working-model form, 2a, code item 1, T5, T8a, section 16 and `proto3.py` against finding 1 of the fifth review | none | they say the same. The maximum is taken per visit, history, level and sign, after the mean over units |

## Derivation

Take two visits. Let $d_i=q_{ia}$ in the empty cell and 0 elsewhere, and let $e_i$ be what the refitted earlier regression passes on. From `_recursion`, with a treatment model that fits, the move is on average

$$\frac1n\sum_i\bigl[W^b_i d_i+(W_i-W^b_i)\,e_i+W^b_i r_i(1\{A_i=a\}-d_i)\bigr].$$

- $e=d$ gives $s^{\text{raw}}$ and $e=0$ gives $s^{\text{bd}}$.
- **Different fractions in different groups are safe.** A lower bound gives $W\ge W^b$, so with $e_i=\lambda_id_i$ and every $\lambda_i$ in $[0,1]$ each unit moves the sum the same way. The sum stays between the ends. The same holds over more visits.
- **It fails when $e_i>d_i$ where the bound cuts.** The miss is the mean of $(W-W^b)(e-d)$. It is 0 without a binding bound.

## Own case

Known policy (.5), then a tilt; level 1 is empty after A1 = 0. $X$ drives the bound: P(A1 = 0) is .16 at $X=0$ and .013 at $X=1$. The tilted share is high at $X=0$ and low at $X=1$. n = 2,000, bound .1, default logistic treatment model. $B$ is in standard errors.

| earlier regression | tilt 3: ends | $U$ | move | $B$: $U$, move | natural course: $U$, move |
| --- | --- | --- | --- | --- | --- |
| with interaction | .0043, .0018 | .0043 | .0045 | .23, .25 | .0008, .0009 |
| passes nothing on | the same | .0043 | .0018 | .23, .10 | .0008, 0 |
| only $X=1$ passes on | the same | .0043 | .0052 | .23, .29 | .0008, .0012 |
| **main effects only** | the same | .0043 | **.0478** | .22, **2.5** | .0008, **.0170** |

Small differences in the other rows are sampling error of the weights. With the default bound the main-effects row has $B=.25$.

## How often, and does it harm

Random laws of this kind, main-effects earlier regression, n = 1,000 or 2,000, odds 1 to 3, only samples with the empty level. "Missed" means that $U$ shows the interval and the real move would withhold it.

- Explicit bound (.05 or .1): 18 of 2,909 with the true treatment probabilities and a level empty by chance (one with a move above 1 standard error), and 119 of 2,458 with a default logistic model and an impossible level (14 above 1).
- Default bound: 6 of 2,747, none above 1.

The missed intervals can be poor, but the empty cell is not the reason. In two of the worst laws the prediction in the empty cell was replaced by the right one:

| law, bound .1, main effects | samples | coverage | with the cell repaired |
| --- | --- | --- | --- |
| level empty by chance, treatment model true, n = 1,000 | 1,029 | .59 | .62 |
| the own case, tilt 3, n = 2,000 | 676 | .17 | .10 |

What is left is the bias of a cut weight together with an earlier regression that does not fit. This rule does not claim to find that. So the gap needs an explicit bound and a wrong earlier regression, and it is no blocker.

## Texts for finding 1

- **2.2:** "The move lies between the two ends when the earlier regression passes on between none and all of the error in each covariate group, so the larger one is then safe."
- **2.6:** "**A bound that cuts, and an earlier regression without the needed interactions.** It can carry the error into units whose weight is cut and who have little of it themselves. The move can then be above $U$ (2.5 against .2 standard errors in the sixth review's case). With the default bound this was rare and stayed below one standard error."

## Not checked

The working-model form under a bound was read and not run. Three visits were derived and not run. No test suite was run.
