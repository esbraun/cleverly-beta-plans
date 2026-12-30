# X381: check of the closing read of plan rev 3

Reviewed: [plan rev 3](https://github.com/esbraun/cleverly-beta-plans/blob/19f9da4b/rows/X381/plan.md). Report: [independent-plan-read-rev3.md](independent-plan-read-rev3.md). Checked by the author of the plan at cleverly-tmle `fcae02df`.

**The blocker is confirmed. Nothing is disputed or downgraded.** [Rev 4](plan.md) answers it, and the hold stays until an independent review finds it repaired.

## The blocker

**Confirmed.** The rule of rev 3 measures the lost part before it meets the outcome residual. In the report's law .9% of the clever covariate holds 98.8% of the variance. Rev 3 kept such fits, and their error was about a seventh of the true one.

**The condition that was proposed** is $\rho=\mathrm{SD}(V)/\mathrm{SD}(U+V)\le10^{-2}$ over the units, with the paired equation in the SD of $V$. I derived the bound again from the expansion of the estimate, not from the proposal. It agrees, and rev 4 differs in three ways:

1. **One number.** $\tau=\{|P_nV|+2\,\mathrm{SE}(V)\}/\mathrm{SE}(\text{pair})\le.02$ holds the length and the shift together. The bias left is $PV$. Its sample mean $P_nV$ has to be small too, not only its error. The threshold of the equation grows with the sample and is not in units of the interval, so it is no longer used.
2. **The error of the row itself.** Both errors come from the variance rule of the row: rows, clusters or the replicate design. Two units of one stratum with opposite noise show the difference (T15).
3. **SE(pair) holds the whole curve**, with the score's own variation, because that is the interval the user reads.

$\delta\le10^{-2}$ stays. It catches a lost cell whose residuals are 0.

**Before or after the corrections.** The rule reads the first-order curves, before the leverage correction and the rules for silent cells. A forest grown to single rows without cross-fitting, whose residuals are far too small, is one of the laws. All its kept fits agree with the control within .0011 of a standard error.

## What was run

- **The report's scripts on the new rule.** `bounded.py`: 60 of 60 refused at 1e-12, and 57 of 60 cover at 1e-8. Its wrong regression: 15 of 15 refused. `cubic.py`: 30 of 30. `omit.py`: 30 of 30. The sign pair of `probe.py`: 160 of 160. In the third run below no kept fit has an error under .97 of its control.
- **New laws** ([laws.md](probes/fifth/laws.md)), limits committed before each run. Three runs were made, and the first two did not meet the limits as written:
  - Run 1: 82 of 2,127 kept fits were further from the comparison fit than allowed, nearly all in two laws. The distance was the same where nothing is lost.
  - Run 2: the reference that was to remove this was missing in most laws, by my mistake. Of the 190 fits that could be read 3 were too far. In these the comparison fit had moved, and the near copy had not.
  - Run 3: every limit holds in 1,952 kept fits.
  - The rule and its limits .01 and .02 were the same in all three. Coverage equalled the comparison's within one or two fits a law in each.
- **Practical comparisons:** 1,200, 2,288 and 2,750 fits and the 204 study draws. None refused.
- **Tests:** 56 cases pass, and each of 28 faults fails at least one. Five are new, all on this rule. The four nearby test modules pass, 286 tests.

## What it costs

In the sweep of 5,000 fits 106 are refused, 5 more than in rev 3, all copies with noise. Two of the five are at gaps of 1e-7 and 1e-5, in one draw of 240 rows whose rounds settle one direction short, with $\tau=.0208$. In [pair_cover.py](probes/fourth/pair_cover.py) the refusals on the log ratio rise from 359 to 581 of 3,000 at 1e-9 and from 4 to 117 at 3e-9. Those fits were not wrong: the bound is one of the worst case.
