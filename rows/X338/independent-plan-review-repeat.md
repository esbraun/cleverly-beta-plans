# X338 reading of the amendment, plan rev 10

**Verdict: implement, once the owner accepts the lost intervals.** 0 blockers, 0 majors, 2 minors. One minor is fixed by a sentence that I added. The other is for the design review of the study.

Read: the difference from rev 9 (`50240ca3`) to rev 10 (`17552a65`), with the [check](independent-plan-review-check.md). Unchanged sections were not read again.

All eight findings of the [first review](independent-plan-review.md) are answered in the plan. The rule and both cuts did not change.

## Three questions from the builder's side

**1. 44 of 100 against 31%.** The two agree. The 100 draws are the first 100 of my 700. By blocks of 100 draws, `d` is withheld 44, 26, 27, 38, 28, 27 and 29 times, 219 in all. The first block is the highest. The plan rightly keeps the larger sample.

**2. Can the reworded 1% stop still stop anything?** Yes for a coefficient of a subgroup, and hardly ever for a slope that reads many plans. [`charge.py`](review/charge.py) fits the stratified law of `evidence/exact.py` with 8,000 rows and 60 draws a line:

| bound, treatment intercept and subgroup shift | term | withheld | chargeable |
| --- | --- | ---: | ---: |
| default, −1.2, −1.3 | `always:S1` | 3 | 3 (5%) |
| default, −1.2, −1.8 | `always:S1` | 5 | 3 (5%) |
| .08, −.15, .8 | `always:S1` | 59 | 4 |

So the stop fires at the default bound where the subgroup is too small to move the plans' own readings. With eight plans there are 28 differences and 8 means that can excuse a loss. In the three-visit design 23 of 70 fits that kept `W` had such a contrast too. The wording came from my first review, and by itself it would let a large loss pass.

*Minor 1, fixed here.* Section 5 now adds: a gross loss above 1% in an ordinary design at the default bound, other than the two designs the owner was shown, goes to the owner before release. It changes no rule, cut or gate. The plan's author or the builder should read that sentence, since a reviewer wrote it.

**3. Cost and gate C4.** The study is 379 CPU-hours with reserve, the audit 30 to 60 with a cap of 100, and the build probes about 8. That is acceptable, and the audit no longer has an open end.

C4 on 1,200 new draws covers 1,125 (.938). With the first probe it is 2,215 of 2,360 (.939), and the predictive pass is .93. If the true coverage is .939, the declared run passes almost surely. But the pilot's own demand of .90 predictive would hold with a chance of only about .70, because a pilot of 6,000 can fall low by luck.

*Minor 2, for the design review.* Decide C4 from its 2,000 build probes, before the gates are frozen. If its predictive pass is under .90 then, change its row count or its pilot size at that point, with disjoint draws. The shortfall is in the small-bound reference, not in the rule, so this hides nothing about the rule. After the freeze nothing may move.

## What stays open

- The owner's answer on the lost intervals. No code before it.
- T4 must test a prefix of several steps numerically. Nobody has yet.
