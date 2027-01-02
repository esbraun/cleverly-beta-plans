# Does the allowance fall short with unequal groups?

Independent reviewer, 2027-01-02. Question from the second plan of X430 (`rows/X430/plan-report-2.md` at `efedd1ab`): with true treatment chances and groups of 4 and 27 people, the allowance is 14.43 and a risk of .55 could move the sum by 16.5, with a chance of .041 to see no event. **Answer: the amount stays. One paragraph in the docs says when it can fall short.**

**What the three cases are.** The argument is right, for one assignment of treatment. In all three, 2 or 3 people follow a plan that applies to 26 or 27, where 6.5 or 6.75 are expected. So few occur with chance .026 (2 of 26) and .067 (3 of 27), before the chance of .04 to .09 to see no event. The full allowance counts the weights of the followers, 8 or 12, and not the people they stand for. Any bound built on observed weights does this, and so does the estimate. Over the assignments the weights are right on average. The limit of 2.5% was never promised for each assignment.

**Coverage of the public interval.** [screen.py](screen.py) draws treatment at random and fits the public estimator, with fresh seeds: six sets of group sizes, three risks each (the chance of no event at the average number of followers is .04, .2 or .5), 600 samples each ([output](screen.out)). One run of 60 samples a setting came first to check the script.

| pairs | shown | misses | coverage |
| --- | ---: | ---: | ---: |
| that regained their interval | 4,201 | 32 (14 above, 18 below) | .992 |
| lowest of the 18 settings (4 of 121 missed) | 121 | 4 | .967 |
| ordinary | 2,359 | 84 | .964 |

The published sizes, 4 against 27, miss 1 of 656. Five times as many people miss 6 of 985. With the sizes the other way round, 135 in the early group and 20 at the level, 21 of 668 miss (.969).

**For X430.** The stop rests on the same conditional cases. They count against the sum of today as much as against the union, so they are no reason to prefer today's width. Two conditions would be enough for a narrower rule: no shortfall that today's amount doesn't have, and coverage in screens like this one. That is for the reviewer of X430 to decide. It changes nothing here.
