# How many few-cluster floors rule 2 of plan section 5 raises

Asked for beside [plan rev 3](plan.md), section 5. It changes no rule and no line of the plan.

**214 of the 628 registered entries go to 40 clusters.** Of the 628, 470 have a floor below 40 today, and the new
check can reach 281 of those: known rules, stochastic plans and working models. An entry is one kind of estimate, for one design, with or
without cross-fitting. Fixed ("static") plans, "always" against "never" and dose policies are not touched.

A user with fewer than 40 clusters, but at least today's floor, then sees the label "not measured at this
count" on such an estimate. The limits stay as they are. Today's floors of the 214 run from 5 to 39, with median 12.

| entries below 40 today | outcome at the end | survival | competing events | all |
| --- | --- | --- | --- | --- |
| known rule, mean and contrast | 42 of 43 | 26 of 26 | 26 of 26 | 94 of 95 |
| stochastic plan, mean and contrast | 5 of 40 | 26 of 26 | 26 of 26 | 57 of 92 |
| working model, three links | 15 of 46 | 36 of 36 | 12 of 12 | 63 of 94 |
| all | 62 of 129 | 88 of 88 | 64 of 64 | **214 of 281** |

**Which designs.** Every survival and competing-events entry that the check can reach goes to 40. With one outcome at the end, nearly every
rule goes and most stochastic plans and working models stay. The number of visits, two or three treatment levels and censoring
make little difference. At least one entry of 26 of the 28 designs with treatment levels is raised; the other two are at 40 already.

**How often a draw is flagged.** One flagged draw raises an entry. In the first 1,000 registered draws at
today's floor, with equal clusters, the largest share of flagged draws for one estimate of the entry is above 1% in 150
of the 214, and 0 in 32 (their flag comes in a later draw, count or size law).

## What the count rests on

- [`count_floors.py`](probes/rev3/count_floors.py) makes the registered property draws again from their seeds, at today's floor and each higher count,
  up to each cell's deciding look, and stops at the first flag. Its output is [`count_floors.out`](probes/rev3/count_floors.out).
  An entry that stands was read to the end. It ran on cleverly-tmle `3447345d`.
- The floors are the shipped ones, with the raises already made.
- No model is fitted. For a known plan the scored rows are its followers with an outcome. For a working model the script takes
  an entry as flagged when the rows of its rule or its stochastic plan are flagged at any horizon. These models have a continuous
  covariate, so they are not saturated, and it is assumed that some coefficient reads each regimen. The build checks that with the fit.
  Should rule 1 ("a cell whose flags need the fit counts as flagged") be applied to all working models, 245 of 281 go to 40.
- A full new run (rule 3) can only lower the count.

## Two figures of the plan to correct after the closing check

- Section 5 says that 95 entries of a rule, 95 of a stochastic plan and 120 of a working model lie below 40. The shipped table
  has 95, 92 and 94. The plan's figures leave out raises that were already made.
- It says that at most one in fifty draws of a stochastic plan is flagged. For event outcomes the share at today's floor reaches .45.
