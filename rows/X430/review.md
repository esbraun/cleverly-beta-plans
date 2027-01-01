# X430: independent review of the closing

**Verdict: the reason for closing does not hold. 1 major.** All three [probes](probes/) reproduce their numbers at `ce2f794c`. The review's own are in [review-probes](review-probes/).

## Major: the 92 and 264 shortfalls are today's rule, not the union's

The report says that even the true union, capped at today's amount, falls short in 92 and 264 of the 384 laws. That amount is the union or today's, whichever is smaller, so it falls short of the union only where today's does. [today_short.py](review-probes/today_short.py) counts both:

| fitted chances | today's rule below the union | counted union below it | below the shift, where today's rule is not | mean allowance saved |
|---|---:|---:|---:|---:|
| true (1/2, 2/(s+t)) | 0 | 0 | 0 | 28% |
| 3/4, 2/(s+t) | 92 | 92 | 0 | 9% |
| 3/4, 8/[3(s+t)] | 264 | 264 | 0 | 2% |
| 1/4, 2/(s+t) | 0 | 0 | 0 | 49% |

The shortfalls come from wrong treatment chances, and today's rule has every one of them. They say nothing against narrowing.

## The union does not have to be estimated

The first trial failed because it estimated the shared people from the followers' weights. But when the plans read only baseline columns, or are fixed, the fit knows each person's treatment at every visit under both plans, whether the person followed or not. The record already holds it (`PolicyRecord.chances`). The people in both groups can be counted.

**Rule.** Pay `min(today, max(full level, earlier groups, union))`, with the union counted from the plans.

- It lies between the full allowance and today's amount, in both orders (point 2 of the scope).
- With the true chances it covers the 8-row law and all 384 laws (point 3).
- It pays less than the union only where today's rule does, whatever the fitted chances are. This follows from the formula.

In the 240-row fit of X385 the groups hold 40 and 40 people and the union 60 ([count.py](review-probes/count.py)). Today's allowance is 77.8, the counted one 58.5, and the largest hidden shift 54. So it is 25% smaller and still enough.

**Not settled.** These laws have one follower in each constant group. With more followers the two groups have different bounds per person, and a plan must say how the union adds them. When a plan reads a column measured after baseline, a person who left it has no known later treatment. Count such a person as not shared, which gives today's amount.

## Is it worth building?

Today's interval is too wide, never too short, so nothing is wrong for a user. The gain is where the report found it: fits of about 240 people with rare events, 3% to 9% of the width on average and up to 44% in one fit. That count takes only pairs whose two groups are the same people, so it is a lower bound. X385's screen had a median standard error 1.45 times the one from the larger allowance alone.

I recommend keeping the row open at S3, after every S1 and S2 row, with this rule as the start of its plan. If the owner would rather not have a further rule for that gain, close it for that reason and not for the one in the report.

Run the probes with `PROBES` set to the absolute path of `review-probes` and cleverly-tmle at `ce2f794c` on the path.
