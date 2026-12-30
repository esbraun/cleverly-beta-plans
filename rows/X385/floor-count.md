# How many few-cluster floors plan rev 3 raises, and what measuring them again costs

Asked for beside [plan rev 3](plan.md), section 5. It changes no rule.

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

## What measuring them again would cost

From the committed CPU seconds of the property runs: every key of an entry's design and variant from today's floor up to 39 clusters.
Lines share keys, so they do not add up. Cloud hours are CPU hours / (4 x shards) x 1.6, plus one. The longest key takes 3.2 hours.

| what is measured | entries | CPU hours | cloud hours, 8 shards | 16 shards |
| --- | --- | --- | --- | --- |
| all | 214 | 2,000 | 101 | 51 |
| one outcome at the end | 62 | 350 | 19 | 10 |
| survival | 88 | 555 | 29 | 15 |
| competing events | 64 | 1,095 | 56 | 28 |
| known rules only | 94 | 1,005 | 51 | 26 |
| working models only | 63 | 150 | 9 | 5 |
| end and survival | 150 | 905 | 46 | 24 |

All 281 entries would take 2,080 CPU hours, 105 cloud hours with 8 shards. The pilots, should rev 4 ask for them, are about 430 CPU hours more (157 and 271).

**What a new run would probably give back.** [`rerun_guess.py`](probes/close-check/rerun_guess.py) takes from the committed coverage the flagged draws whose interval covered. It
is a guess: 600 masks and 100 kept intervals per cell, coverage only, not the other gates ([output](probes/close-check/rerun_guess.out)).

| entries raised to 40 | keep about today's floor | a higher floor below 40 | 40 after all |
| --- | --- | --- | --- |
| one outcome at the end, 62 | 55 | 7 | 0 |
| survival, 88 | 23 | 47 | 18 |
| competing events, 64 | 9 | 36 | 19 |
| all, 214 | 87 | 90 | 37 |

The 37 are all means and contrasts of a known rule. So for about 177 of the 214 the raise to 40 is caution and not a measured failure.

## After the closing check

- The two figures of plan section 5 are corrected: 95, 92 and 94 entries, and up to 45% flagged draws of a stochastic plan.
- The [closing check](independent-plan-review-close.md) screened 125 raises from means and contrasts, with 1,000 draws at one count and one size law. The 151 here read every count, size law and draw up to the deciding look.
- With the fixes that it proposes the count is 227 to 251 ([check](independent-plan-review-close-check.md), section 1). Rev 4 settles it.
