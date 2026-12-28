# X340 check of the independent plan review, second repeat

Checked: the changes of plan rev 15 (`1f367c78`). The report is [independent-plan-review-repeat-2.md](independent-plan-review-repeat-2.md).

**Recommendation: correct two places in the text, then the code of the reach may start, once the owner has accepted its coverage. No further plan review is due.** The blocker of the last
repeat is closed: the new definition catches both witnesses, and a second random run with a new seed gives the numbers of the first.

| finding | their rating | verdict | checked severity | before code |
| --- | --- | --- | --- | --- |
| the variance bound of section 2 is false | major | confirmed | **major** (text; no rule reads it) | yes |
| test 13 does not pin its five-fold draw | minor | confirmed | minor | yes |

## The variance bound

The arithmetic was redone by hand. Ten followers of 1,000 have the fitted probability .008 and the bound .01, so their weights are 100 and not 125. All residuals have the same
size, so the standard error at the raw weights is 125/100 = 1.25 times the reported one. The plan allows at most 1 + .632/√10 = 1.20.

The step that fails: the plan puts the mass of the reach, 1 - .008/.01 = .20, where the omitted weight of the followers belongs, 10 × 25 / 1,000 = .25. The two agree only on average.

**Change.** Delete the sentence "by Cauchy-Schwarz the standard error at the raw weights is at most ..." with the definition of *k* and the sentence after it, and the last sentence of the paragraph, which reads
coverages off the bound. Put in their place: "The bound also hides variance. No limit for it is claimed here: with few clipped followers the raw standard error can be a quarter larger and more. The
measured coverage of the added intervals, .80 to .87 with a dozen or fewer followers or clusters, includes this." The page for users takes the measured numbers too.
Deleting is better than repairing. The repaired bound needs a mass that the rule does not record, and it covers neither clusters nor raw zeros.

## Test 13

Use the draw that the report names: law `groups`, 20,000 rows, bound .1, five folds, `thin=4 D=4 p1=.006 g1=.065 p2=.004 g2=.05`, seed `[344,4]`. It gives .6003 with the
mutation and .6877 without, on the two sides of .65. Assert both. The implementer confirms the values when the reach exists.

## The random run

| folds | laws under .90, first run and new seed | laws under .85 | shown |
| --- | --- | --- | --- |
| 5 | .003 / .0037 | .000 / .0009 | .452 / .453 |
| 10 | .003 / .0027 | .000 / .0000 | .469 / .469 |

The worst law with five folds covers .833. Section 2a may therefore not say that no law falls under .85.

## The hold

The blocker is closed, so the ban on the code of the reach ends. The hold keeps one part: cleverly-tmle PR 1329 does not merge until the finished change has its independent review.
