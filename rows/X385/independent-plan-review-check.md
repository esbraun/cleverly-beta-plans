# X385: answers to the independent challenge of plan rev 1

By the plan's session, 2026-12-30. The [report](independent-plan-review.md) read plan rev 1 (`ad95a998`) and cleverly-tmle `3447345d`. All its scripts were run again on Linux at that commit. Every number came out the same, up to rounding in the last digits. `iso.py` and `pool.py` print nothing, as the report says: they look for a case and find none.

**The answer to the verdict.** Every finding is confirmed, and none is disputed or downgraded. Plan rev 2 answers each one. The failing draws were run again with a [prototype of rev 2](probes/rev2/results.md), and each now gets the right answer.

| finding | verdict | where it goes |
| --- | --- | --- |
| Blocker 1: a natural visit inside an intervention hides the error | confirmed: 47 of 47 shown and none covers, in both orders | rev 2, 2.2: every categorical visit up to the horizon, unless the plan is the observed course at all of them. T4, T7. The observed course keeps its interval by convention, and section 1 now says that it has the same weakness |
| Blocker 2: the floor replay can turn decisions around and keep a wrong floor | confirmed from `few_cluster_sequential.py:47-49`, `:417-444` and `few_cluster_floor.py:2120-2134`, and `locks.py` gives the same counts | rev 2, section 5: both studies, their own code from the first look on, the count above the highest failure, moments with the control rows, lost draws apart, missing draws made, `MODEL_ENTRY_RAISES` for coefficients. The rule is written before any draw is read, and it is called a second reading |
| Blocker 3: the stacked regression has other zeros | confirmed: 124 of 124 shown, none covers | rev 2, 2.2, lines 1 and 1a, T3. The prototype withholds all 124 and no varying draw among the first 61 seeds |
| Major 1: separable effects read the union of two arms | confirmed | rev 2, 2.2 and line 3. The builder's own check (`separable.py:1639-1652`) already judges each arm by its event, so the level rule leaves these fits alone. T3 has both controls |
| Major 2: one identity policy, two answers | confirmed | rev 2, 2.2 and lines 2 and 7: one function, by the map on every level and before the outcome filter. T7 |
| Major 3: the price table measures another interval | confirmed, and it matters more than the report says | rev 2, sections 1 and 2.3; see below |
| Major 4: the point refitters are missing | confirmed: one refit of 750 rows costs the jackknife | rev 2, 2.2 and line 6, T6 |
| Major 5: a count of flags cannot certify a study | confirmed | rev 2, section 5: a status-only replay through each study's own reader and gates before any code, and the four hazard readers as candidates |
| Major 6: T9 and T10 ask for impossible cases | confirmed from the code | rev 2, scope item 3, T9 and T10 |
| Minor 1: an earlier empty visit excuses a level | confirmed (`supp.py`) | rev 2, 2.2, line 3, T11, and the tolerance over the scored rows |
| Minor 2: the text claims too much | confirmed | rev 2, 2.1, 2.2, section 7 and question 1 |
| Test and route audit | taken | T1 to T11 and the route table. For `isotonic=True` rev 2 states the rule: a pooled value reads each horizon of its block |

**Major 3, further.** The same mistake was in the evidence against leaving yes/no outcomes alone. With the interval that users see, ordinary yes/no laws cover .86 or more and most of them .93 to 1.00. The ".61 for rare events" was 1.96 standard errors, and the shown interval covers 217 of 217 there. What stays is the sparse group with a high risk: .664 and .619, checked with `ci`. So the reason to withhold yes/no intervals is narrower than rev 1 said, and the price is higher. The rule stays, as the report recommends, because the outcomes do not tell the two apart. [X387](../X387/scope.md) gets the corrected figures and the ceiling share as a first candidate, and the coordinator was told, since the order of the two rows was chosen on the old figures.
