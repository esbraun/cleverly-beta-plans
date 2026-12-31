# Reading of the amendment to the X396 and X384 plan

**Cleared for the build** · 0 blockers, 0 majors, 1 new minor, fixed in the plan

Read: the changes from rev 1 to rev 2 at plans main `e2a87308`, with the [check](independent-plan-review-check.md) and the new files in [evidence/](evidence/). The first review is [here](independent-plan-review.md).

## The six findings

| finding | closed by |
| --- | --- |
| 1, the screen cannot see the added variance | yes. Three fault laws, read over all shown fits, with main's interval on the same draws as the control. In 120 development draws main covers 85 to 101 and the repair 117 to 120. A build that adds nothing now fails |
| 2, static arms | yes. In scope, with a boundary test at .3, the effect on users in the docs, and 66 replayed fits of the other studies, of which only the known law D cells move |
| 3, the price | yes. Same table as in the review |
| 4, a contrast of two contrasts | yes. Test E also fails a reader that looks only at `_added` |
| 5, the band of a median | yes. The stored base sets the critical value, and test D has two names |
| 6, limits of the screen | yes. The confirmation is on fresh draws and is not pooled |

All ten fault comparisons clear at 1,000 draws with a chance of at least .768, so plan for the confirmation run. That is a matter of cost and not of the rule.

## New finding, minor: rounding can decide the added variance

The check could not explain why one example gives a standard error of .0058 there and .0050 here. The cause is the order of the cuts. In that group no follower has an event, so the fitted predictions are 0 up to a solver residue of about 1e-11, which differs by fold and by computer. Ties are relative, at 1e-9, so 0 and 1e-11 count as different risks. The residue then cuts the group into folds, and one of these cuts can win.

[noise.py](evidence-review/noise.py), the plan's first law, 60 fits a form ([output](evidence-review/noise.txt)):

| | `targeted` | `one_step` |
| --- | ---: | ---: |
| fits where the residue as fitted changes the standard error | 2, by up to 10% | 2, by up to 10% |
| fits where random residues of up to 1e-11 change it | 14 | 23 |
| largest over smallest standard error in those, median and most | 1.34, 1.63 | 1.35, 1.89 |
| the same with predictions below 1e-8 set to 0 | 1.00 | 1.00 |

The error only adds variance, so it costs length and not coverage. **Fix, now in the plan:** set the initial predictions of `AdaptiveIPTW` below 1e-8 to 0 before the cuts (section 2, step 3), with a test (section 4, B). Near 1 the relative tie already works. The line is mine, so the builder reads it before building and says so if it is wrong.

I did not check whether the predictions of `TMLE` can meet the same case under X334's rule on `main`. The builder should look, and open a row if so. This row does not change X334's cuts.

## Ruling on the reading of my line

The [reading](line-reading.md) is right, and both answers are now in the plan.

1. **The tie replaces the step to 0.** Neighbouring predictions tie within the larger of 1e-10 and 1e-9 times the larger one. My line also merged real risks of 1e-9 and 9e-9 and made a jump at 1e-8. The tie covers the residue that I measured, up to 1e-11: the added variance stayed the same in 120 of 120 fold orders. I read that script and did not run it again.
2. **No row for `TMLE` on main.** The case needs an unpenalized fit with a very tight tolerance, it only widens the interval, and ordinary differences between folds move the result as much. The plan says so in one sentence.
