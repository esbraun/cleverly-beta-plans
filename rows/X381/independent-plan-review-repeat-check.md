# X381: check of the second independent plan review

Reviewed: [plan rev 2](https://github.com/esbraun/cleverly-beta-plans/blob/6959732b/rows/X381/plan.md). Review: [independent-plan-review-repeat.md](independent-plan-review-repeat.md). Checked by the author of the plan at cleverly-tmle `fcae02df`. The scripts `right`, `gate`, `registry`, `t8`, `mutant`, `level` and `mask` of [evidence-review/repeat](evidence-review/repeat/) were rerun. `gate` and `registry` repeat byte for byte, and the others to rounding. The largest move of `mask` under a new row order is 1.4e-8 here and 9.5e-9 in the report.

**The blocker, all four majors and the minor are confirmed. Nothing is disputed or downgraded.** [Rev 3](plan.md) answers them.

| # | finding | severity | verdict | answer in rev 3 |
| --- | --- | --- | --- | --- |
| 1 | the fit can discard the paired direction | blocker | confirmed | the comparison is refused when the fit lost the difference (2, "When the difference is lost"; 3 item 11; T15) |
| 2 | the ordinary-fit gate needs a rank comparison | major | confirmed | 2a.4 covers estimates, with both spans full, and counts changes of rank apart |
| 3 | scores on rows of weight 0 affect the check for a fitted curve | major | confirmed, today too | 3 item 8 and T16 |
| 4 | T8 misses the stated mutation | major | confirmed | T8 has $1+10^{-4}S$, and the fault is one of the 24 |
| 5 | missing replay rows keep committed values | major | confirmed | the comparison is strict, and the replay passes it |
| 6 | row order does not preserve bits | minor | confirmed | a tolerance is promised, not equal bits |

From round one the report leaves open the study stop, which is finding 5 here, and T8, which is finding 4.

## 1. The lost difference

**Confirmed.** With right regressions and scores 1e-11 apart the trial read `supported` in 40 of 40 fits. 32 intervals missed on the log ratio and 31 on the difference scale, with an error of about a sixth of the true one. Today's code has the same fault with 32 and 33 misses.

**The answer is a refusal, not the repair that the report tried.** The report puts the normalized difference in place of the second targeting column. That works at 1e-11. It also changes the columns of every pair, or needs a switch, for scores that agree to ten digits. The rule of rev 3 reads two things, and only when the fit has dropped a direction: the part $\delta$ of the paired clever covariate that the span does not hold, and the paired equation against the threshold of every other equation.

**Why both.** With right regressions the equation holds by chance in all of 12 draws on the difference scale and in 7 of 12 on the log ratio, while $\delta=1$ and the error is a third of the true one. With a wrong regression and 4,000 rows $\delta=.08$ leaves the equation at 11 times its threshold, and at 20,000 rows 30 times.

**Why a refusal and not a withheld interval.** The point is not targeted either. A refusal has the form of today's answer to two equal scores, and needs no new status. Each score alone is still assessed.

**What it costs.**

- Registered draws of the study: none. 204 of 17,200 paired log-ratio draws dropped a direction, with $\delta$ at most 1.9e-3 and the equation at most .04 of its threshold. The rule does not read the others.
- Ordinary fits: none of 2,288. Their comparison was rerun, and it equals that of rev 2.
- Pairs of the sweep: 101 of 5,000, all copies with noise of 1e-9 or less. 19 of them read `supported` today.

The 19 gains of `supported` at noise 1e-11 that the report found too narrow are among the refused. The sweep now gains 552 and loses one label, with today's version taken at `fcae02df`.

**Beside the line** coverage is within .006 of that of the same draws with scores 1e-6 apart, with right and wrong regressions and with uneven treatment probabilities.

## 2. The gate

**Confirmed, with the same counts**: 1,689 pairs with the full span in both versions, no estimate over 1e-6, 123 errors over it. All 123 are the paired row. No error of a score's own rows moves by more than 3e-7. So the gate also holds the errors of the scores' own rows, and leaves out only the paired row, whose digits rev 2 repaired. In 435 pairs the trial keeps a direction that today drops, and the estimates move by up to .39 of a standard error. They are reported and are not a stop.

## 3. The check for a fitted curve

**Confirmed.** A change on 100 excluded rows turns the refusal into an acceptance, today and on the trial. It is not a fault of the coordinates, but the same rule on rows of weight 0 covers it, so it goes into this row.

## 4. T8

**Confirmed.** At $1+10^{-4}S$ the right form is off by 2.6e-11 and raw coordinates by .25, at a limit of 1e-8.

## 5. The replay

**Confirmed.** The comparator printed failures and went on. It now builds the expected draws from the declared groups and caps, and stops on a failed or missing draw and on any difference between the rows it got and the committed rows of those draws. The replay passes: 43,400 draws, 229,000 rows, draw 977 among them with its refitted record. Coverage and rejections enter the verdicts, and none of the 49 changes. The report could not see the replay files, so the build's own replay goes through the strict comparison again.

## 6. Row order

**Confirmed.** Changing the value on an excluded row at a fixed order leaves every bit. A new order moves results by up to 1.4e-8 of a standard error, and T4 allows 1e-4 for its pair 2e-6 apart.

## Two existing tests

The new refusal met two existing tests. One breaks the span on purpose and now switches the rule off. The other asks for the paired row at a distance of 1e-10 and now expects the refusal on the log-ratio scale. A first form of the rule also read fits that dropped no direction. It refused four more tests of deliberate faults, and is restricted to dropped directions for that reason.
