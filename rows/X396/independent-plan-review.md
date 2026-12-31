# Independent review of the X396 and X384 plan

**Amend, then implement** · 0 blockers, 2 majors, 4 minors

Read: [plan.md](plan.md) rev 1 at plans main `b31af92c`, library `145084bb`. Scripts and outputs are in [evidence-review/](evidence-review/). They run beside a copy of [probes/](probes/), with the library checkout on `PYTHONPATH`.

The rule is right and should be built. Neither major touches it: one is about the screen, the other about which fits change. No choice is left for the owner, because no ordinary user loses an interval or a supported label.

## The price

**The wider interval is right, and the caution alone would not do.** The factor of 263 measures how far too short today's interval is.

[price.py](evidence-review/price.py) compares the repaired median with today's median, with what `main` prints for one split of the same data, and with the length that the true standard error gives (3.92 times it). 100 fits a law, same seeds as the plan.

| median (least to most) of the repaired length over | two decisions, three splits | one decision, three splits |
| --- | ---: | ---: |
| today's median | 6.1 (1.9 to 298) | 1.6 (1.2 to 5.2) |
| `main`'s first split | 1.00 (.53 to 1.85) | 1.00 (.67 to 1.45) |
| the length from the true standard error | 4.3 (2.5 to 9.5) | 1.6 (1.1 to 2.4) |
| today's median over that true length | 1.03 (.009 to 2.3) | .93 (.37 to 1.7) |

- 32 of the 100 fits with two decisions grow by more than 50 times. In all 32 today's interval has at most 5% of the true length, and it misses. The largest factor is 298, at seed 24, and not 263.
- The repair gives a repeated fit the length that one split already has on `main`. Without it, asking for more splits makes the interval up to 298 times shorter.
- The interval is too long with two decisions: about four times the ideal length. That is the price of X334's bound, already accepted for one split. This row does not add to it.
- **Ordinary data pay little.** At the plan's ordinary laws the median length grows by 0.4% (one decision, 200 fits) and 4.8% (two decisions, 1,300 fits), and the plan finds 4% for `AdaptiveIPTW`. The standard error stays within 2% of the true spread.
- **In between, 9 to 14%.** At the plan's thin laws, where today's interval covers .935 to .95, the repaired one covers .965 to .98. This part is the skew-widened t, which `TMLE` takes in the same place.
- **With the caution alone** the interval still covers .68 to .85 at the plan's laws and .60 to .84 at mine (below). The owner's rule also calls a missing part of the variance a defect whatever the coverage ([cautions](../../guide/cautions.md), section 4).

## The rule holds on inputs of my own

I derived the per-key curve `I (T - R) / G + R - psi`, the credit `sum [w I (L1 - L0)]^2 / W^2` and the complete split variance before reading section 2, and they agree. [own.py](evidence-review/own.py) runs 150 one-split fits a law. The groups that decide the contrast are 7% and 3% of the rows.

| law | main covers | repaired | SE over true spread, main and repaired | length over main, median and 90% |
| --- | ---: | ---: | --- | --- |
| weights of 1 and 8, `targeted` | .70 | 1.00 | .95, 1.71 | 2.5, 5.4 |
| the same, `one_step` | .70 | 1.00 | .95, 1.42 | 1.6, 5.1 |
| chances of .5, .15 and .03, real effects | .77 | 1.00 | .88, 1.24 | 1.7, 3.8 |
| risks near 1 | .84 | 1.00 | 1.06, 1.42 | 1.6, 4.7 |
| two stochastic policies, `targeted` | .81 | 1.00 | .88, 1.70 | 2.7, 6.0 |
| the same, `one_step` | .80 | 1.00 | .92, 1.69 | 2.5, 5.9 |
| risk of .02 in the deciding groups | .61 | 1.00 | .83, 2.44 | 6.8, 12.5 |
| 600 rows, about 6 deciding followers | .60 | 1.00 | 1.03, 2.09 | 3.1, 10.6 |

It never fails here. It is conservative in these thin samples, as X334's bound is.

## Findings

### 1. Major · The screen cannot see the variance that this row adds

Section 5, "Screen". At its thin laws the added part is almost never above 0, and today's interval passes. [screen.py](evidence-review/screen.py), 200 fits a law on seeds of my own:

| thin law of the screen | fits where any split adds variance | main covers | repaired |
| --- | ---: | ---: | ---: |
| `AdaptiveIPTW` `targeted`, rule against never | 4.5% | .935 | .965 |
| the same, stochastic against never | 6.5% | .945 | .980 |
| one decision | 0% | .940 | .975 |
| two decisions | 12.5% | .950 | .970 |

Main's interval passes the floor of .90 at all four, so a build that adds nothing at all would pass the screen. Reading only the fits without a caution makes this worse, since the added part appears where few events decide.

**Smallest fix.** Keep both laws and add a third for each route: the law where the plan found the fault (S of 5% and risk .1 for `AdaptiveIPTW`, `hidden_side`, `two_stochastic`). Read it over all shown fits and not only the silent ones. The repaired interval must cover .925 or more. Main's interval on the same draws is the control, and its upper 95% Wilson limit must be under .90. At 1,000 draws that limit is about .88 when main covers .86, the highest rate measured there (600 fits, [scope](scope.md)). By the plan's 100 fits the repaired rate is .98 to 1.00. The third law costs about half a block more, .5 CPU-hours.

### 2. Major · Ordinary treated-against-untreated estimates change, though the plan says they do not

Section 2a.2 lists static arms as untouched. The rule in section 3, item 3, takes every X334 difference with `_difference_arms()` and no `_mover_arms()`. That includes the plain `ate` of a repeated `TMLE` when the covariates predict the outcome well, because the correlation of the two means then passes .3. These fits read `supported`. [static3.py](evidence-review/static3.py), 40 fits a law, 5 folds and 3 splits:

| rows, slope, intercept, share treated | every split takes the skew-widened t | any split adds variance | length over main, median and most | `supported` |
| --- | ---: | ---: | --- | ---: |
| 1,000, 2, 0, .5 | 7% | 0% | 1.000, 1.002 | 100% |
| 1,000, 3, -2, .5 | 100% | 0% | 1.001, 1.003 | 100% |
| 500, 3, -3, .3 | 82% | 3% | 1.012, 1.034 | 70% |
| 1,000, 3, -5, .1 | 3% | 3% | 1.000, 1.343 | 0% |

The change is harmless, and one split has this rule on `main`. But a builder cannot tell which of the two sentences to follow, and the count of 16 moved cells comes from replaying four studies only. The law of `repeated-crossfit-tmle` does not move: all three splits take the other rule in 12 of 12 fits.

**Smallest fix.** Include static arms, because a repeated fit should follow the rule of one split. Say so in sections 1 and 2a.2 with these numbers, and add a static `ate` with a correlation over .3 to test C. Then replay a few draws of each other repeated study that reports a difference of two static arms or regimens, and list the cells that move in `recorded-before.md`. No rerun: the interval only grows, by about 1% in the median.

### 3. Minor · State the price against the right yardstick

Section 2a.3 gives 263 without saying that today's interval is about 1% of the true length there. Add the first table above, correct the largest factor to 298, and let the docs page say that a repeated fit now has about the length of one split.

### 4. Minor · A contrast of two contrasts

With three policies, `contrast(ate[d], ate[h])` and `contrast(ey[d], ey[h])` give the same number. After the build only the second gets the added variance: its standard error goes from .0011 to .0050 at seed 4 ([two.py](evidence-review/two.py)). Item 2 of section 3 implies this, and the notice of a dropped part must then show on the first. Test it for `AdaptiveIPTW`, for one split and for a median, whose own `_added` is 0 after this change (`results.py:1100`, `:1794`).

### 5. Minor · The band of a median

`_critical_std_error` (`multiplier.py:1537`) removes the added part only where `_added` is set. A median will hold it inside `variance`. The repeated band reads the splits and is right. A direct `simultaneous_bands()` on two or more medians divides the curves by the larger number: the critical value falls from 2.20 to 1.96 on one fit ([band.py](evidence-review/band.py)). Let it read the stored base of section 3, item 3, and give test D two names, because one name always gives 1.96.

### 6. Minor · Ordinary laws and the limits of the screen

A standard error ratio within .93 to 1.07 is met: 1.02 at the ordinary law with two decisions (1,300 fits) and .99 with one (200). At 1,000 draws the 95% interval of the ratio is about .045 to each side, so a ratio outside .975 to 1.025 already reads "inconclusive" and goes to the confirmation. Say so before the run, so that it is not taken for a fault.

## Claims checked

| claim | verdict |
| --- | --- |
| the per-key curve and the two forms (`iptw.py:755`) | right |
| the median reads curve variances only (`influence.py:6182`, `results.py:1852`) | right, and these are the only two readers |
| call sites of the median in section 3, item 5 | complete by a search of `src/` |
| the hits of the plan's `long` and `point` cases, 68 and 75 to 100 | reproduced |
| complete split variances, and not a mean of roots or a factor | right: the other two can take parts from different splits |
| no registered study, a screen instead | agrees with [cautions](../../guide/cautions.md), section 4, which names this row |
| X352 first | right. Its plan already takes complete variances for one decision |

Not checked: the pairing study's R side, and the 222 support cases, which I read in the output only.
