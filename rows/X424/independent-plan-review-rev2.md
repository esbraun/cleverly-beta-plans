# X424: second reading, plan rev 2

> **Withdrawn on 2027-01-01** by [a later reading](independent-plan-review-rev2-withdrawn.md). Do not build from this page.

2027-01-01. **Verdict: clear. Build it.** Plan at plans `1b208992`. **0 blockers, 0 majors, 2 minors.** B1 and M1 of the [first review](independent-plan-review.md) are closed. The study design is clear too, and the study starts after the build is reviewed.

## What I checked

| point | result |
| --- | --- |
| the replacement: risk q after only zeros, 1 − q after only ones, both ends when empty | the formula of B1, with the fitted contribution taken from the initial prediction. Right |
| the signed change equals (b ΔB + c ΔO) O/O' | right, derived apart |
| the new condition for a vanishing addition | right. The old mass condition was not enough, as the plan says, because the fitted risk of a cut may differ from its outcomes |
| the denominator guard of eight representable steps | safe. It only drops a candidate at or below zero. The screens met none |
| a learner that shrinks, and an additive truth | two more laws, 250 fits each: coverage .948 and .936, with the same lengths as rev 1 |
| fold averages before the absolute value | right. Its screen of 1,000 covers .932 on the thin law and .958 on the ordinary one |
| coverage at `extrap` | 481 of 500, and 187 of 203 with an empty group. The same as my own run |

## Study design: clear

| cell | expected coverage | chance of the required reading |
| --- | ---: | ---: |
| ordinary | .95 | > .9999 |
| few | .99 | 1 |
| reference | .99 or more | 1 |
| few_slope (must fail) | .91 to .92 | .995 or more |
| extrap | .962 | 1 |
| extrap_slope (must fail) | .60 | 1 |

All six together: .995. The truths are right (.155 and .0925 at `extrap`), and the keys are distinct. Each control turns off the new part only. An empty group at `extrap` is expected near .92 and is not gated.

I read `probes/study.py` with SHA-256 `e7fe15c2…f18084`. If the exact file differs in more than line ends, send me the difference before it is registered.

## May X424 ship without the clustered PAF?

Yes. X424 changes nothing for clustered fits, and holding it back would keep a known fault for everyone else. But the clustered fault is not a question for X426. It is large, and it concerns the PAR too. In `few`, with ids for groups of four independent rows (300 fits, all `supported`, [clustered.py](independent-plan-review/clustered.py)):

| | PAR covers | PAF covers |
| --- | ---: | ---: |
| no ids | 1.000 | .897 |
| with ids | **.310** | **.340** |

This is now [X428](../X428/scope.md), at S1.

## Minors

1. State in the docs that clustered, replicate and t-reference fits do not get this addition, until X428 changes that.
2. In §4, test the addition with a shrinking outcome model, where the initial prediction and the reported mean differ most.

The build goes to the review in a fresh reading of its commit.
