# X334: check of the repeat of the independent plan challenge

Checked: plan rev 9 at `189f025f`, against the library at `0c2e4d0b`. The repeat is [independent-plan-review-repeat.md](independent-plan-review-repeat.md) at `f06098e4`.
The scripts are in [evidence-review/](evidence-review/). They hold **prototypes and no reviewed change**.

**Recommendation: go on. No blocker is left, so the hold is cleared.** Two majors must be in the plan before code. Both have a repair below, tried here.

**No further repeat is due if the plan takes the repair of finding 1 unchanged**, because this check tested it. Another rule for the order needs a new repeat. The review of the finished change reads both repairs again.

| finding | their rating | verdict | checked severity | new with the plan or older | must close before code |
| --- | --- | --- | --- | --- | --- |
| 1 the order before the bound can remove the added variance | blocker | confirmed, and it costs coverage | **major** | new in rev 9 | **yes** |
| 2 the pilot of `two_stochastic` uses cell means | major | confirmed as a fact; the result and the control hold with fitted regressions | minor | new | no |
| 3 the first 200 replicates cannot settle a verdict | major | confirmed | **major** | new in rev 9 | **yes** |
| 4 pointwise positivity is not enough | major | confirmed; a uniform bound is meant | minor | new | no |

The repeat closed B1, the algebra of B3 and the inventory of M4. This check found nothing against that.

## 1. The order of the node weights

Confirmed. Rev 9 orders by the treatment chance before the bound. When the gaps differ, a few followers with a tiny chance and a small gap can move ahead of the part that decides the contrast. One event among them hides that part.

**Coverage** ([orders.py](evidence-review/orders.py), one node, known mechanism, one common risk per arm in S and an outcome model that knows this, so there is no bias). "Bounded" is the order of rev 8, "before" that of rev 9, "both" reads both and keeps the larger reach.

| law (`search`, seed 1), bound .05, 20,000 draws | today | nothing added | bounded | before | both |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1276 | .590 | .678 | .942 | **.755** | .942 |
| 20 | .707 | .585 | .929 | **.711** | .930 |
| 1018 | .230 | .268 | .666 | .427 | .672 |
| 1153 | .231 | .261 | .735 | .460 | .768 |

At the report's own example the loss is small when one risk holds in both parts (risks .08, bound .05: .970 bounded, .963 before, .981 both). It is larger when the risks are .04 and .5 and the outcome model misses that: .979, .855, .990. There the bound also biases the estimate by about one SD.

**Search**, 2,500 laws, 1,500 draws each, seed 2, the same model. Laws under .93 and the lowest coverage, by the share of rows whose chance lies under the bound:

| share under the bound | bound | laws | today | bounded | before | both |
| --- | --- | ---: | --- | --- | --- | --- |
| to 5% | default | 18 | 16, .629 | 0, .941 | 0, .941 | 0, .941 |
| 5% to 25% | default | 85 | 77, .105 | 0, .940 | 1, .907 | 0, .940 |
| over 25% | default | 269 | 253, .023 | 106, .629 | 105, .703 | 104, .703 |
| to 5% | .025 or .05 | 237 | 174, .141 | 32, .327 | 29, .327 | 28, .327 |
| 5% to 25% | .025 or .05 | 379 | 354, .007 | 207, .211 | 194, .211 | 187, .211 |
| over 25% | .025 or .05 | 778 | 752, .000 | 610, .105 | 596, .105 | 587, .105 |

The order before the bound helps more laws than it harms (188 against 74 by over .01), so it should stay beside the old one and not be dropped. With no chance under the bound the orders are the same, and none of the 472 such laws of seed 1 is under .93 (lowest .941). With a cell-mean outcome model the prediction cuts do most of this work: over the same 2,500 laws the new order loses over .01 at 14, by at most .041 in the 1,500 laws of seed 1.

**Through the package** ([orders_package.py](evidence-review/orders_package.py), `TMLE`, fitted chances and the fit's own predictions, 300 fits a line, standard error up to .03):

| law, bound, outcome model | label | today | bounded | before | both |
| --- | --- | ---: | ---: | ---: | ---: |
| 1276, .05, common risk | experimental | .460 | .883 | .787 | .887 |
| 1276, .05, main effects | experimental | .477 | .880 | .827 | .880 |
| 20, .05, common risk | experimental | .700 | .947 | .750 | .947 |
| 20, .05, ridge | experimental | .860 | .987 | .847 | .987 |
| 423, default, main effects | experimental in 299 | .430 | .923 | .953 | .953 |
| 73, default, main effects | experimental in 297 | .373 | .800 | .800 | .800 |
| 643, default, main effects | experimental | .577 | .773 | .773 | .773 |
| 685, default, main effects | experimental | .593 | .910 | .960 | .960 |

**Why major and not blocker.** Every weak law that was fitted reads `experimental` already (all but 4 of 3,000 fits): the library says so for a bound above its default, and for weights that sit on few rows. With the default bound and up to 25% of the rows under it, the loss was seen at one law, 292 of seed 2 (.978 bounded, .907 before, .980 both). Its 600 package fits all read `experimental`, and both orders cover best there (.963 and .903). The rule stays far better than today's.

**Repair, tried.** Order the node weights twice, by the bounded chance and by the chance before the bound, and keep the larger reach in set 1. Weights, V and the curve keep the bounded chance. [both_orders.patch](evidence-review/both_orders.patch) is the change of the reference, and [both_orders_test.py](evidence-review/both_orders_test.py) fails without it: the report's example must give a reach of .01424736. It is bit-identical where no chance lies under the bound. The added part is never smaller than with either order. It costs little: the SE factor of the median law with a chance under the bound is 3.49, against 3.32 (bounded) and 3.46 (before).

For T11: the example, with a mutation for each order that is left out. For [X352](../X352/plan.md): its section 2 takes the order from X334, so it needs the same sentence.

**Also correct a sentence of rev 9.** Section 2 gives .87 as the lowest coverage where chances lie under the bound, from 18 laws. The table above goes down to .70 with the default bound and to .11 with a larger one. The cause is not the added part: the outcome mean of a part rests on fewer rows than its bounded weights say. Today's interval is worse there (.02 and .00). Write that the interval cannot be trusted where many rows lie under the bound, and that these fits read `experimental`.

## 3. The first 200 replicates

Confirmed. The ceiling of a calibration group passes at 3,895 covered of 4,000 and fails at 3,896. No event in 200 replicates still allows about 2.6% of the rest (99% limit), or some 100 replicates.

**Repair.** The added part only widens, about one estimate. So it can change only a replicate that **misses** (coverage) or that **rejects** (power, rejection). The rest need no refit.

1. Recompute the new rule without the added part from the committed columns, for every replicate of the 97 groups. If a column is missing, refit all replicates of the group.
2. Coverage gates: refit every replicate that still misses. That is about 5% of a group, or 200 of 4,000, so it costs what the plan's prefix costs, and it is exact.
3. Power and rejection gates: refit the replicates that still reject. Stop early only when the verdict stands even if every one not yet refitted turns.
4. Length and SE gates: refit all replicates.

`asymmetric_refit.py` already finds a replicate by its key. It needs a filter by replicate in place of "the first k".

## Findings rated minor

- **2.** [two_stochastic_fitted.py](evidence-review/two_stochastic_fitted.py) repeats the pilot on 1,000 of its fits. It fits the regressions again with the noise covariates, and counts the residuals of both nodes. The rule of rev 9 covers 1.000 with either calculation. Plain squares cover .678 with cell means and .689 with the regressions, so the control still fails its floor by far. The interval is longer with the regressions (mean SE factor 78 against 57; the factor is large because the curve is almost 0 without the part). The regressions are the untargeted ones, so the rebuilt curve is not the package's. Name the pilot's calculation in the plan, and let T11's fitted fixture be the check.
- **4.** The example is right under pointwise positivity: with a chance of X on (0, 1), the part below `n^-1/2` has no treated row with probability .61, and its reach is of order `n^-1/2`. Write "chances bounded away from 0, uniformly, for treatment and for being observed at every node", with bounded density ratios for a continuous treatment. The conclusion stands under that, also with both orders, since the larger of two reaches has the same rate.

## Limits

The searches have one node and up to three parts. They draw chances from .0025 to .4, which is harsher than most data. The repaired order was not run in fits with several nodes. The audit's new steps were not run.

## Remediation, plan rev 10

| finding | answer | where in the plan |
| --- | --- | --- |
| 1 | adopted unchanged: the patch is applied to the reference, `both_orders_test.py` passes, and T11 has the example with a mutation for each order. The sentence on chances under the bound is corrected | 2, 2a.2, 2a.3, T11 |
| 2 | adopted: the plan names the pilot's calculation and gives the numbers with fitted regressions | 2a.3 |
| 3 | adopted: the replicates that can turn are refitted, and all of them for length and SE gates | 5 |
| 4 | adopted: chances bounded away from 0, uniformly | 2 |

The repair of finding 1 is taken as the check tested it, so no repeat is due.
