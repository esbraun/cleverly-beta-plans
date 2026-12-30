# X381: check of the independent plan review

Reviewed: [plan rev 1](https://github.com/esbraun/cleverly-beta-plans/blob/563565cd/rows/X381/plan.md). Review: [independent-plan-review.md](independent-plan-review.md). Checked by the author of the plan, who ran the reviewer's scripts on both versions at cleverly-tmle `3e2fe8ff`, and on the second trial at `fcae02df` (X345 merged). Every number below was repeated here unless it says otherwise.

**Both blockers and all five majors are confirmed. Nothing is disputed or downgraded.** Rev 2 of the [plan](plan.md) repairs them, and the second trial patch passes the reviewer's inputs.

| # | finding | severity | verdict | answer in rev 2 |
| --- | --- | --- | --- | --- |
| 1 | a supported fit disappears at unit 1 | blocker | confirmed, and older than the plan | the fallback starts from the widest rank seen (3, item 4) |
| 2 | the paired interval collapses to a supported point | blocker | confirmed, today too | the paired row is built from the difference of the scores (3, item 6) |
| 3 | row order changes the fit through rows of weight 0 | major | confirmed | such rows are masked before the span is taken; equal scores are judged on positive weight (3, items 2 and 8) |
| 4 | the line inside the data is unusable at a high level | major | confirmed | the limit is measured and documented (2, 7); T2 asserts the line |
| 5 | coverage with wrong regressions depends on the law | major | confirmed | the claim is qualified, and [X392](../X392/scope.md) has the numbers |
| 6 | T8 rejects correct results | major | confirmed | T8 compares in the score's own unit |
| 7 | the replay cannot decide the stop | major | confirmed | all 32,400 log-ratio draws refitted, matched by key, and judged by the study's own code |
| 8 | the comparator can lose support unseen | minor | confirmed, and it hid a fault of the second trial | all seven rows and both statuses are counted |
| 9 | several mutants test another defect | minor | confirmed | mutants rewritten; one step of the design that no test needs is gone |

## 1. The rank rule

**Confirmed.** At offset .00001 today supports 30 of 30 and the first trial 28, with one `experimental` and one failure.

**The looser cut does not repair it. It moves the failures to other offsets.** Two scores a constant apart have one direction of the span that is as thin as any cut at some offset. Beta moves that direction across the cut between two rounds, and the rounds cycle. [sweep.py](probes/fourth/sweep.py), 200 further draws of the same design (seeds 30 to 229), supported / experimental / failed:

| second score | today | first trial, cut 1e-10 | first trial, cut 1e-9 | second trial, cut 1e-10 |
| --- | ---: | ---: | ---: | ---: |
| S + 1e-4 | 196/3/1 | 195/5/0 | 196/3/1 | 198/2/0 |
| S + 3e-5 | 195/2/3 | 195/5/0 | 196/3/1 | 200/0/0 |
| S + 1e-5 | 194/6/0 | 196/3/1 | 198/2/0 | 200/0/0 |
| S + 3e-6 | 186/14/0 | 196/3/1 | 200/0/0 | 200/0/0 |
| S + 1e-7 | 167/33/0 | 200/0/0 | 200/0/0 | 200/0/0 |

So the defect is in today's code as well, at other offsets than the reviewer's.

**The cause is the fallback, not the cut.** When the rounds cycle, the fallback drops one direction from the rank of the *last* round. Seed 26 cycles between ranks 6 and 5 and ends at 5. The fallback then tries 4 and 3, never 5, and fails. Rev 2 starts it from the widest rank that any round had. It then holds 5 and settles. The shared tolerance stays as it is.

**The label.** Seed 21 settled in the fallback already, with every numerator within 5e-10 of the span, and read `experimental` for it. The usual cut drops directions that thin all the time and reads `supported`. Rev 2 lets one rule judge both: the fit reads `experimental` when a numerator lies more than 1e-8 outside the span, however the direction was dropped. This also is the residual check on automatic cuts that the review asks for.

**Scores that really are redundant.** Two binary scores of one split (ranks 4 of 8), three-valued scores with an affine or a square copy, and copies with noise of 1e-3 to 1e-11. That is 28 pairs with 30 draws at 240 rows and 20 at 1,000, and 200 more draws of 18 of them. The second trial fails in none, and gives the truly redundant pairs the same rank as today in every draw. Against today, one of the 5,000 fits loses `supported`: seed 165 with noise of 1e-8 on a binary score, which keeps a seventh direction that today's cut drops. 594 gain it, nearly all because the paired row of two close scores no longer loses its digits (finding 2).

The five draws of the reviewer's second paragraph repeat on both versions. They are the dependence on the unit that the plan describes.

## 2. The paired row

**Confirmed** on both versions, five of five on each scale, standard error 0 and `supported`.

**Repaired.** The loss, the loading and the plug-in term of the pair are formed from s − z before any correction, and corrected in a column of their own, divided by its largest value. Its deciding vector is that column. At 1e-20 the point and error divided by the unit are −.54216 (.07941) and −.13554 (.01987), equal to unit 1 on both scales, down to 1e-29. A pair whose losses differ by one amount on every row is refused, since its spread is 0.

**A trap on the way.** The first form of this repair solved the second risk as the first less the pair. That loses the second risk when the first score is in a much larger unit: with S times 1e12 and Z over 1e12, the risk of Z lost its interval in 118 of 300 draws. The primary status did not show it. Counting all seven rows, as finding 8 asks, did. A column for each of the three terms left 2 of 300, at 1e4, because the correction drops a variance that is small beside the largest. Each column is now divided by its largest value, none is lost, and T13 pins both.

## 3. Rows of weight 0

**Confirmed**: rank 5 or 6 and slope −1.23557 or −1.16162 by row order. **Repaired** by a mask on both arms before the span is taken, on both scales. Both orders give rank 6 and −1.16162. Replacing every score value on 200 such rows by noise of size 1e9 changes no digit, in eight draws on both scales. The two scores that differ only on such rows are refused in all ten cases.

## 4. The line at a high level

**Confirmed**: −.0039, 0 and .0195, or their like. The points and curves themselves are right. What fails is the sum g'Vg of a reported 2 by 2 covariance, whose terms cancel. [zw.py](probes/fourth/zw.py) measures the relative error of that variance against the level over the spread:

| level / spread of S | 200 | 2e3 | 2e4 | 2e5 | 2e6 | 2e7 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| largest error in three draws | 3e-11 | 2e-9 | 2e-7 | 3e-5 | 3e-3 | .3 |

No code can repair a contraction that the user does from rounded numbers. No route of the library reads the calibrated line from this covariance. A stored centre and a second set of curves would be a new public field for one reading of a table. Rev 2 documents the limit instead, with the way out: subtract a constant from the score before the call, and the intercept then is the line at that constant. T2 asserts the line up to a level of 2,000 spreads. The 16 spacings and the range of 30 powers are described as policy. A score whose only other value has a weight of 1e-3 to 1e-40 of an ordinary row stops in the targeting step, on both scales, with its own message.

## 5. Coverage with a wrong regression

**Confirmed**, digit for digit: reported over true spread .613, coverage .73 to .81 at both units. The plan's claim of right coverage with wrong Q held for its two laws only. Rev 2 says so, and corrects the sentences at `EC:2450` and in the technical reference. X392 stays its own row at S4, because the log ratio with known probabilities reads `experimental` and with fitted ones the documented condition asks for both nuisances. Its scope now has this law.

## 6. T8

**Confirmed.** In the score's own unit the largest gap on the second trial is 1e-12, and today's code fails at both extreme units.

## 7. The replay

**Confirmed.** The comparator took the smallest gap over the estimates, skipped failures and computed no verdict. It also hid that the committed *standard errors* are older than today's, by the corrections that `tests/canonical/recorded-before.md` records.

**Repaired, and stronger than asked.** The reviewer asked for a bound on the draws that no replay touches. Instead all 32,400 log-ratio draws of the study were refitted, and 11,000 on the difference scale. The new comparator matches every row by key, stops on a missing one, and lets the study's own code compute all 49 cells. No verdict changes and no fit fails ([plan](plan.md), section 5).

It was worth it. The first full replay found one fit, draw 977 of `paired_crr_dr_4k`, that settles today and failed in the trial. The fallback has a bound on the distance from the span, relative to the length of a column, and centring makes the risk column shorter. The same distance reads up to 2.6 times as large. The bound goes from 1e-3 to 3e-3, and T14 keeps that draw.

**Added after rev 2: the replay stands at the new bound.** It ran before the bound changed, so the question is which other draws the bound can move. None can. Of the 43,400 refits, 43,169 never use the fallback, and 219 pass with one direction dropped, so a larger bound gives the same fit. Only a fit that dropped two directions could now stop at one. There are 12: draw 977, and 11 that give the same rows to the last bit at 1e-3 and at 3e-3 ([bound_draws.py](probes/fourth/bound_draws.py)). No distance but that of draw 977 lies between the two bounds. It is 2.3e-3, and the next largest is 8.5e-4.

## 8. All rows

**Confirmed**, and useful beyond the count (finding 2). The probes now compare the seven rows and both statuses.

## 9. Tests and mutants

**Confirmed.** T5 pins 16 against 17 spacings and both ends of the range, for each of the two scores. There are 20 mutants, one for each step of the design, and each fails at least one test. The mutant that took the mean without an anchor passed all tests, also at 17 spacings, so the anchor is gone from the design. A plain weighted mean is off centre by at most .3 of a spread at a million rows, which the map takes into account.

## Not findings, taken over

- "In every unit" is qualified: at a calibrated slope of 0 the limiting risk pair is the slope pair, and the rank falls from 4 to 3 at 1e-12.
- The routes that rev 1 left out were run ([routes4.py](probes/fourth/routes4.py)): arms 2 and 1 of three, known and clipped mechanisms, a continuous outcome with and without bounds, and few rows in the second score only. The calibration rows of both scores move by at most 1e-13 of their error from 1e-12 to 1e12, with equal statuses, labels, ranks and degrees of freedom.
