# X326: check of the second-pass review of Part A

Code: cleverly-tmle `cc6681e8`, the change since `e9bc7c70`. Theory: plan rev 7, section 2.
Method: derivations, and small probes through the shipped functions (Python 3.13, scikit-learn 1.9.1). No study and no full suite was run. "Half-width" is the value of `moved_mean_half_width`.

| # | finding | verdict | reviewer | severity here | known before |
| --- | --- | --- | --- | --- | --- |
| 1 | the search can take the smaller of two maxima | confirmed | blocker | **minor**, fix before merge | no; review d saw a 1.3e-6 shortfall and did not name its cause |
| 2 | a combined bias error of exactly 0 skips the floor | confirmed for the function; not reachable in any fit I could build | blocker | **minor** | no; the test beside it stops at 2^-40 |
| 3 | the first-order claim is too broad | partly confirmed | major | **minor**, text | in part; review d calls the cut "conservative", the plan and page do not |
| 4 | the paired gate leaves out a covariance | partly confirmed: algebra right, effect always conservative | major | **minor**, text | yes, the covariance and its sign; the zero-count point in part |
| 5 | the written ellipse is unbounded at correlation -1 or 1 | confirmed | minor | **nit**, text | no |

No blocker and no major. Findings 1 and 2 need a small code change each. No gate decision changes on the stored readings.

## 1. The search can take the smaller of two maxima

**Confirmed. Minor.** `src/cleverly/sensitivity/_limits.py:79-86`: `_farthest` refines only the best of 257 angles.

**Reproduced through the shipped function** (psi .02, errors .014 and .4b, directed correlation -.9, level .95):

| b | shipped | every grid maximum refined |
| ---: | ---: | ---: |
| .02224688 | .008100407973 | .008100407973 |
| .02224689 | .008099769108 | .008100409137 |

- The outward distance falls by 6.29e-7 as the strength rises. With every maximum refined it rises by 1.1e-8.
- At fixed b, raising z from 1.644853627 to 1.644854 lowers the half-width from .0081004080 to .0080997646.
- The mirror image (psi .98, upper end) gives the same numbers.

**How large the miss can be.** The loss is relative to the half-width, after the carried floor.

| inputs | number | largest loss |
| --- | ---: | ---: |
| random, outer side (means near 0 to near 1, relative bias error .02 to 2.7, correlation to 1e-6 of 1 in size, four levels) | 122,826 | 4.0e-6; 1 input above 1e-9 |
| random, inner side (harnesses only) | 40,856 | below 1e-13 |
| searched for ties, outer side | 6,794 | 3.3e-4 (99th percentile 1.5e-4) |
| searched for ties, inner side | 2,300 | 2.6e-3 (99th percentile 2.5e-4) |

The loss exists only where two maxima agree to within the grid's error, about the square of the step. Away from a tie the search is exact to rounding.

**Real fits reach it.** Logistic fits, `ey1` and `ey0`, both ends, n = 500 to 2,000, eight laws, 1,436 combinations of end and level over 40 strengths, with a bisection at each switch of angle:

- Competing maxima, and a loss, occur at the lower end in the rare law (mean near .02 to .04) and in the law with nearly all outcomes in one arm. The largest loss is 9.6e-5 of the half-width.
- The six other laws, poor overlap among them, lost nothing. High risks also lost nothing in this sample.
- In 32 fits of the one-arm law at n = 500, 5 have a strength at which the limit steps inward, by at most 6.4e-5 of the estimate's standard error. The same 32 fits with the outcome reversed give the same count at the upper end. A scan of the level at four strengths found no reversal.

**Reading.** Coverage cannot move visibly by 1e-4 of a half-width. But `inference.md:208-209` says that a higher level or a stronger confounder "always" moves the limit outward, and plan section 2 says that the robustness value is one root. Both are false at these points. The root can be ambiguous only within a step of this size.

**Is refining every local maximum enough?** Yes, on everything tried:

- Against 8,193 and 16,385 starting angles, all maxima refined, the largest shortfall is below 1.5e-14 on 163,682 random and 9,094 tie inputs.
- At 3,000 tie inputs no reversal in the strength or in the level is left. The shipped search reverses in the strength at 628 of the same inputs.
- Cost: .49 ms a call against .39 ms.
- The 113 closed-form, nesting, first-order and several-split tests pass with the shipped search and with this one. So they do not see the defect.

**A cheaper exact form?** I found none. The curve is smooth between the angles where a part changes sign or passes the tangent, but the stationary points solve an equation that mixes a logistic and an exponential term. A fixed set of angles with no refinement would be exactly convex in the strength, because each angle's move is linear in it. It would give up accuracy, and it does not guarantee the level order.

**Smallest fix.** In `_farthest`, refine each circular local maximum of the first grid (at most 5 seen) and return the largest. Test both reviewer inputs, by strength and by level, at each end. The oracle `tests/unit/_moved_mean_support.py:70-79` also refines one grid point only, so give it the same repair, or the new tests can compare two searches that share the flaw.

## 2. A combined bias error of exactly 0 skips the floor

**Confirmed for the function. Minor.** `_limits.py:164-165` returns the estimate's own distance when `bias_std_error` is 0, whatever the end's error is.

**Reproduced** with the package's `_median_rule` on the reviewer's five splits. The medians are .01, 0 and .03.

| combined bias error | half-width |
| ---: | ---: |
| 0 | .016443 |
| 1e-300 | .049328 |
| 1e-12 | .049328 |
| 1e-6 | .049328 |

The jump at 0 is real, and the value at 0 is the wrong one: the limit is a third of `d se_end / se_psi`, which the docstring promises as a minimum.

**Can repeated splits of a fit give it?** The median variance is 0 only if a majority of the splits have both a bias curve that is 0 on every row and the same bias term. For those splits the end's error equals the mean's. So the two medians can differ only if the mean's own error also differs between splits, threefold in the example. For an arm mean:

- The bias curve is 0 only if the squared residual and the representer's score cancel row by row. By hand, one case does this: a constant mechanism, no outcome in the other arm, and exactly half the outcomes in this arm, with no covariate effect. A data set built this way gives 1.0e-8 in sample, not 0. With five repeats of 2 folds it gives 4.2e-4 to 1.7e-3 a split, because the folds do not repeat the half exactly.
- 2,718 ends of ordinary repeated fits (5 repeats of 3 folds, n = 150 to 500, rare, common and one-arm outcomes): the smallest combined bias error is .045 of the bias term.

This is not a proof, but I know of no fit that reaches it. Hence minor, not a blocker.

**The test.** `test_no_bias_term_or_no_error_in_it_gives_the_estimates_own_limit` (`test_moved_mean_limits.py:228-248`) passes `end_std_error=OWN`, so it cannot see this. The case at line 726 uses 2^-40.

**Smallest fix.** Return the own distance only when `bias` is 0. When `bias` is positive and its error is 0, return `max(own, own * end_std_error / std_error) + beyond`, with a guard for `std_error == 0`. On one split the two errors are then equal, so nothing changes there. Add the five-split input, and its limit from a small positive error.

## 3. The first-order claim is too broad

**Partly confirmed. Minor, text only.**

**The algebra is right.** The implied correlation is (.000016 - .0004 - .0009) / .0012 = -1.07. After the cut the linear distance is z |.03 - .02|, against z (.004): 2.5 times. Through the shipped function (mean .5, bias .3), the ratio to `z se_end` is 3.16, 2.56, 2.506 and 2.50006 as the three errors shrink by 1, .1, .01 and 1e-4.
In general the first-order width is `z max(se_end, |se_psi - se_b|)`. It is never less than `z se_end`, so the limit is long there and never short. Above the sum of the parts the growth ratio restores `z se_end` (1.000005 at 1e-4).

**What the texts claim.**

- Plan section 2, line 106: distance 1 "is z se(phi_s) (1 + O(1/sqrt(n)))", with no condition. That is a relative claim, so it needs se(phi_s) of the order 1/sqrt(n). At exact cancellation it fails: with equal errors .02 and an end error of 0 the distance is .058 of `z se_psi`, and .0055 when the errors shrink tenfold. It is of order 1/n, so the claim holds in absolute terms.
- The docstring (`_limits.py:117-119`) and `inference.md:206` say "to first order" with no condition. The docstring's note and `inference.md:213-214` state the cut, but not that it breaks this equality.

**Why it is not major.** The example keeps a fixed conflict between the three errors as n grows. If the splits share one limiting curve and their displacement is smaller than 1/sqrt(n), which is the usual ground for a median over splits, the three median errors converge to those of that one curve, and they obey the triangle inequality. The 2,718 ends above had implied correlations of -.955 to .956; none was cut, and the first-order ratio was 1 in all. The coverage claim survives, because the departure only lengthens the limit.

**Smallest fix.** Plan and docstring: "for a fixed mean inside its range and an end whose variance does not vanish, on one split, or on several whose errors agree to first order. Where the correlation is cut at -1 the limit is longer." One sentence in `inference.md`. An assertion of the 2.5 ratio in `TestSeveralSplits` is optional: the case below the difference is tested at line 700.

## 4. The paired gate leaves out a covariance

**Partly confirmed. Minor, text only.**

**Derivation.** X is old coverage, D the change, N the committed draws, m the probe's, a subset of the N. Only the m shared draws contribute, so Cov(mean of X, mean of D) = m Cov(X, D) / (N m) = Cov(X, D) / N, and

    Var = Var(X)/N + Var(D)/m + 2 Cov(X, D)/N.

The reviewer's formula is right. At m = N it reduces to Var(X + D)/N, the variance of the new coverage. Their example is right too: .00629 without the covariance and .00526 with it. A simulation of 200,000 repeats gives .00526.

**The sign is fixed.** With g the share of gains and l the share of losses, E[XD] = -l and E[D] = g - l, so

    Cov(X, D) = -l - c (g - l) = -[ l (1 - c) + g c ] <= 0.

This holds for gains, for losses and for any mixture, and for one-sided and two-sided coverage. So leaving it out is conservative for every rule. A rule that widens limits adds gains, which carry the larger weight c, so the omission becomes more conservative and not less.

**The script.** `rows/X326/evidence/paired_read.py` computes `max(var(D), 1/m)/m + c(1 - c)/N`. That is the plan's two variances, with a floor on the first. It leaves out the covariance.

**On the stored cells** (238 readings of the four `paired-*.csv` files; gains and losses recovered from each interval's width):

| file | readings | largest covariance | standard error with it, over without: least, median |
| --- | ---: | ---: | --- |
| study D, families | 120 | 0 | .952, .980 |
| study D, primary | 16 | 0 | .963, .9995 |
| learned rule, properties | 92 | 0 | .803, .939 |
| learned rule, primary | 10 | -.0010 | .908, .964 |

No covariance is positive. The interval always shrinks, so no accepted cell can cross an edge because of it.

**Zero discordant draws.** The reviewer could not see the script, and it does not plug in a variance of 0. The plan does not mention the floor. The floor is weak: it gives +/- .0026 at m = 1,000, where the exact 99% bound on the discordant share is .0053.
As a stress test I replaced the normal term by exact 99% bounds on gains and on losses, added to the committed interval end by end. All 120 readings of study D's families still pass. The tightest is .95501 against .955, a cell with gains. The tightest cell with no change is .9565 against .955. So no decision turns on it.

**Limits of this check.** The stored files are readings of the rule before rev 7. The probe of the present rule was not available, so its cells still have to be read. The sign argument covers them in advance; the margins do not carry over.

**Known.** `independent-review-check.md:247` has the covariance, its sign and the word "conservative". `plan-review-3.md:75-77` saw that the sum overstates the error when every draw is taken, and the plan reads the study's own gate there. The plan's line 290 never took up the first point.

**Smallest fix.** Add to plan section 5: "The covariance of the two is never positive, so leaving it out widens the interval. Where no draw changes, the change is given an exact bound." Use that exact bound in the reader before the new probe is read. A joint variance is optional and can only narrow the intervals.

## 5. The written ellipse is unbounded at correlation -1 or 1

**Confirmed. Nit, text only.** Plan line 99 and `inference.md:187-188` define the region by x^2 - 2 rho x y + y^2 <= z^2 (1 - rho^2). At rho = 1 this reads (x - y)^2 <= 0, the whole line x = y, and at -1 the line x = -y. On such a line the bias term can grow without bound, so the maximum in the text does not exist.
The code is right: it moves over (cos t, rho cos t + sqrt(1 - rho^2) sin t), which at |rho| = 1 is the segment |x| <= z, the limit of the ellipses.
Only a cut correlation or exactly proportional curves reach the case, but both texts tell the reader to cut there. The docstring says "the ellipse of the pairs within z standard errors" and needs no change.

**Smallest fix.** Add in both places: "and |x| <= z", which every ellipse with |rho| < 1 already satisfies. At |rho| = 1 it leaves the segment.

## What to do

1. Code: refine every local maximum (finding 1), and keep the floor at a zero bias error (finding 2), each with its test. Repair the test oracle too.
2. Text: the conditions of the first-order claim (3), the sign of the covariance and the zero-count bound (4), and |x| <= z (5).
3. The change of finding 1 is at most 3.3e-4 of an outer half-width, and only at ties. It is no reason to repeat a probe or a study.
