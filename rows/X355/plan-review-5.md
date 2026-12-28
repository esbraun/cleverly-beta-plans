# X355 plan review 5: the tilt formula of rev 7

This is the short repeat that the [check](independent-plan-review-repeat-check.md) asked for. It reads the tilt formula of [plan.md](plan.md) rev 7 (2.2, 2.6), its working-model form, code items 1, 2, 4 and 5, tests T2, T5 and T8a, and section 5. The move of the estimate was derived from `ipsi.py` before the fix was read. Every number is from scripts written for this review, unless it says "read".

**Statement: the hold cannot be lifted on the text as it stands.** There is one blocker with a narrow reach. The formula is right when no bound cuts the weights. When a bound does, it puts the raw weight on a term that the library multiplies by the bounded one, and $U$ can be exactly 0 while the estimate moves by several standard errors. One more weight in the formula closes it. The corrected form was run here against refits and agrees. There is no major finding, and the other findings are text.

| # | finding | severity | fix |
| --- | --- | --- | --- |
| 1 | At a fitted tilt after a visit with a bounded weight, $s_{ika}$ uses the raw weight for both parts. The term for the treatment model has the bounded weight, so it takes back less than the formula says. $U=0$ on a natural course whatever the bound does. The interval is shown, also with a correct treatment model | blocker, narrow reach (mostly an explicit `g_bounds`; the default bound can do it) | two weights in $s_{ika}$, and the larger of two ends (below). Code item 1, T5 and one line in 2a follow |
| 2 | An error at a later visit also passes through the terms of the earlier visits. This vanishes when their treatment model fits. When it does not, $U$ can be exactly 0 at a tilt while the estimate moves (.019, or .8 standard errors, for one history of the survival law) | minor: 2.2 and 2.6 say that a wrong treatment model makes $U$ wrong | say in 2.6 that at a tilt $U$ can then be 0, and that a coefficient that compares baseline groups is hit harder |
| 3 | No test has a tilt with a bound that binds, or three visits with a tilt | minor, part of 1 | add the two cases to T5 and one to T8a |
| 4 | T8a: "has none of its shift `IPSI(msm=)` with one tilt" lacks a full stop. Code 5, "The registry": the last sentence ends in "and `PARAMETER_STATUSES`", which belongs to the list before it | nit | punctuation and order |

## Finding 1: the bound

**Derivation.** With $W$ the raw weight, $W^b$ the bounded one and $r=\delta_A/D$, `_recursion` averages

$$\bar m_1+\sum_t W^b_t\,(Z_{t+1}-m_t)+\sum_{t\ \text{tilt}}W^b_{t-1}\,r_t\,(m_t(A_t)-\bar m_t).$$

Move $m_k(h,a)$ by one unit where no follower holds $a$.

- $\bar m_k$ moves by $q_a$. It reaches the estimate through the residual of visit $k-1$ with $W^b_{k-1}$, and through the refitted earlier regression for the rest. With a flexible earlier regression the two add up to the **raw** weight. That is the plan's own reason in "The weight before its bound".
- The term for the treatment model moves by $r\,(1\{A=a\}-q_a)$. Nothing passes it on. It keeps the **bounded** weight $W^b_{k-1}$ (`ipsi.py`, `term = weights.weights[time - 1] * derivative`).

So the unit's part is $W q_a+W^b r\,(1\{A=a\}-q_a)$. Rev 7 has $W$ in both places. The two agree only without a binding bound. On a natural course where nobody holds $a$, rev 7 gives 0 and the move is the mean of $(W-W^b)\,q_a$. The library gives `IPSI` no truncation status (read: the `g_bounds` text of `IPSI`), so nothing else withholds the interval.

**Against refits** (the outcome model moved only in the empty cell; "corrected" is the fix below):

| case | bound | rev 7's $U$ | corrected | real move | $B$: rev 7, move |
| --- | --- | --- | --- | --- | --- |
| known policy, natural course, level possible (.1) and empty by chance, **learner returns the truth**, n = 2,000 | auto | 0 | .0118 | .0118 | 0, .13 |
| | .05 | 0 | .0420 | .0420 | 0, 1.9 |
| | .1 | 0 | .0460 | .0460 | 0, 3.1 |
| the same with a tilt of 2, n = 5,000 | **auto** | .0083 | .0490 | .0491 | .16, .96 |
| known policy, then two tilts, three levels, one impossible, main-effects logistic treatment model | auto | 0 | 0 | 0 | 0, 0 |
| natural course | .1 | 0 | .0341 | .0340 | 0, 1.5 |
| factors 1, 4, 2 | .1 | .0044 | .0243 | .0242 | .18, 1.0 |
| factors 1, 1, 4 | .1 | .0435 | .1009 | .1006 | 1.6, 3.8 |
| natural course, five folds, n = 3,000 | .1 | 0 | .0370 | .0355 | 0, 1.8 |
| every holder of the level censored, natural course | .15 | .1512 | .1513 | .1513 | 11.2, 11.3 |

**Harm.** Known policy (.5) at visit 1, then a tilt. The treatment learner returns the truth, and the risk after the missing level is .4 higher, about one standard deviation. Only samples where the level is empty are counted (about 12%, 1.5% and 7% of all samples in the three laws). All intervals read `influence_curve`. 60 samples per row, 40 at n = 5,000. The Monte Carlo error of a coverage is at most .08.

| n, share untreated first | tilt | bound | shown by rev 7 | they cover | shown when corrected |
| --- | --- | --- | --- | --- | --- |
| 2,000, .01 | 1 | .05 | 100% | .30 | 0 |
| | 1 | .1 | 100% | .18 | 0 |
| | 2 | .05 | 100% | .20 | 0 |
| 2,000, .02 | 1 | .05 | 100% | .45 | 0 |
| | 2 | .05 | 100% | .30 | 0 |
| 5,000, .005 | 1 | .05 | 100% | .15 | 0 |
| | 2 | auto | 98% | .54 | 5% |

`LogisticRegression()` with its default penalty gives nearly the same coverage. At a tilt of 2 rev 7 then withholds more, for example 52% at n = 2,000, .01 and a bound of .05.

In a law where the hole is structural, so that every sample has it (three visits, last visit natural, main-effects treatment model, n = 2,000, 100 samples), rev 7 shows all 100 intervals with a bound of .1. They cover .58, and the correction withholds all of them. With the default bound the estimate has no such bias, coverage is .98, and both forms show every interval. There the treatment model does not fit, so 2.6 covers part of this case. It does not cover the table above.

Some of the missing coverage is the ordinary cost of a rare first treatment under a bound. The finding is that the rule reads "no shift possible" where a refit moves by up to 5.7 standard errors. It is the same fault, with the same reach, that the [fourth review](plan-review-4.md) rated a blocker for policies.

**Fix for 2.2.** Let $W^b_{i,k-1}$ be the weight that the fit uses (`step.clever`). For a fitted tilt form two values:

$$s^{\text{raw}}_{ika}=W_{i,k-1}\,q_{ia}+W^b_{i,k-1}\,r_i\,(1\{A_i=a\}-q_{ia}),\qquad s^{\text{bd}}_{ika}=W^b_{i,k-1}\bigl[q_{ia}(1-r_i)+1\{A_i=a\}\,r_i\bigr].$$

For each visit, history and level (and each sign of the loading), take the larger of the absolute values of the two sums.

- The first is the move when the earlier regression is flexible, the second when it passes nothing on. The move is linear between them, so the larger end is safe. The first alone can cancel to 0 while the second does not.
- Without a binding bound both are rev 7's formula, so none of the plan's tilt numbers without a binding bound changes.
- For a policy, rule or declared tilt the larger end is $W q$, as now.

**What follows in the plan:**

- **Code item 1** returns two columns per empty level at a fitted tilt after a visit where a bound can bind. The function that sums takes the larger end per history, level and sign.
- **2.2, "The weight before its bound"**: add "At a fitted tilt the term for the treatment model keeps the bounded weight".
- **2a, row of `IPSI`**, says "before the bound". It needs both weights.
- **T5**: a known policy, then the natural course, with a bound that binds and a level that is empty although the fitted probability is positive: $U$ equals the move and is not 0. Mutation: the raw weight in both parts. Add three visits with a tilt at each.
- **T8a**: the same with `msm=`. Mutation: the same.
- **`proto3.py`**: `cells_steps` and `shift`.

## Finding 2: what the earlier visits pass on

The move $\varepsilon_t$ of an earlier regression enters its own terms as

$$W_{t-1}(1-r_t)\,\bar\varepsilon_t+(W_{t-1}r_t-W_t)\,\varepsilon_t(A_t)$$

at a tilt, and as $W_{t-1}\bar\varepsilon_t-W_t\,\varepsilon_t(A_t)$ elsewhere. Both have mean 0 when the treatment and censoring models are right. **So $W$ alone is enough then, for any number of visits.** Otherwise they do not vanish.

| case | treatment model | $U$ | real move |
| --- | --- | --- | --- |
| three tilts (3, .3, natural), three levels, unequal weights, three empty levels | constant | 0 | .0057 ($B$ .20) |
| | logistic | 0 | .0023 ($B$ .08) |
| | logistic with interactions | 0 | .00003 |
| survival: policy, tilt 3, natural; the cell after (0, 1) alone | constant | 0 | .019 ($B$ about .8) |
| | logistic | 0 | 0 |
| coefficient of $z:W$, policy first | constant | .0094 | .141 |
| | logistic at visit 1 | .0084 | .0085 |

This is the stated limit, and no change of the rule is asked.

## Designs that the check did not use

**Three visits, a tilt at each, three levels at the last visit.** Holes: level 2 after (0, 1), level 1 after (0, 0), level 0 after (1, 0). Observation weights between .4 and 4.8, 5% of them 0, n = 3,000. $U$ and the sum of the absolute moves:

| tilts | constant learner | main-effects logistic | logistic with interactions |
| --- | --- | --- | --- |
| 2; .5; (1, 4, 2) | .0648, .0667 | .0320, .0308 | .0735, .0735 |
| 4; 3; (1, .3, 5) | .1263, .1234 | .0352, .0350 | .4572, .4572 |
| natural course | 0, 0 | 0, 0 | 0, 0 |

Each cell also agrees in sign and size, one by one. The first row on five folds (n = 2,000) gives .0650 and .0665 (constant), .0293 and .0284 (logistic). With main-effects outcome regressions it gives .0649 and .0663, .0292 and .0296.

**Survival, three visits, horizons 2 and 3 in one fit,** dropout at every visit, unequal weights, n = 4,000. Nobody starts after (0, 1), everybody continues after (1, 0), and all who start at visit 3 after (0, 0) are censored there. $U$ and the move at horizon 3 with a logistic treatment model:

| plan | default bound | bound of .2: rev 7, corrected, move |
| --- | --- | --- |
| tilts 2, .5, 3 | .0399, .0395 | the same, it does not bind |
| policy, tilt 3, natural | .0340, .0333 | .0340, .0358, .0302 |
| tilt 3, policy, tilt 4 | .0210, .0208 | the same, it does not bind |

$U=0$ at horizon 2, where no level is empty. With a constant learner $U$ is .074, .048 and .054 for moves of .060, .060 and .044 (finding 2).

## The working-model form

- **Without a fitted tilt it is the former formula.** All $s\ge 0$, so the two sums over the signs of $\ell$ add up to the mean of $|\ell_i|u_i$. A random loading gives .172722 both ways.
- **One error for each sign is a safe rule** for an error that is constant within a history, a level and a sign. Errors that differ between covariate groups of one sign are not covered, which 2.6 says for a history.
- **It inherits finding 1.** A policy, then a tilt or the natural course at visit 2, a treatment model that fits at visit 1 only. The columns are for the terms one, $z$, $W$ and $z:W$:

| bound | shift of rev 7 | move under opposite errors | corrected |
| --- | --- | --- | --- |
| auto | 0, .0039, 0, .0084 | .0001, .0039, .0001, .0085 | 0, .0039, 0, .0084 |
| .2 | 0, .0039, 0, .0084 | .048, .038, .075, .051 | .048, .059, .172, .215 |

The corrected shift is on the safe side for $W$ and $z:W$, because the earlier regression has main effects only.

## Agreement inside the plan, and the check's edits

- The three formulas and the wording for section 5 are in the plan word for word (compared by script).
- Carried over as asked: the head, all places in 2.2, the three limits in 2.6, the row in 2a, code items 1, 2, 4 and 5, T2, T5, T8a, the 14-cluster row and the floors of section 5, the notes in 13 and 14, section 15, and the functions of the prototype. **Nothing is missing.**
- One place differs from the check's text on purpose: T2 now names the new status under a ratio trim. The check left that choice open, and code item 5 agrees with it.
- Code item 1, T5, T8a and section 5 agree with each other and with the formula of rev 7. T5 has a mutation for each part of the formula except the bound (finding 1).
- Section 5 has no conflict with the formula. Finding 1 changes a tilt only where a bound binds and a level is empty, and section 5 reports no possible history with fewer than 10 rows in the incremental studies.

## Checked and right

- "No residual moves": true in every case, with censored holders and with five folds.
- Units censored at the visit: $U$ equals the move with and without a bound.
- Declared probabilities: `ipsi.py` leaves the term out at a known visit, so $q_a$ counts in full.
- Observation weights enter once, and rows of weight 0 do not make a level non-empty.
- Horizons: each has its own recursion, and the risk set leaves out units with an event.

## Not checked

The hazard paths, the ratio trim and the cluster counts were only read. Repeated outcomes, repeats and imputations were not run with a tilt. No test suite was run.

## When the hold can go

After finding 1 is in the plan. It is a text edit of 2.2, code item 1, 2a, T5 and T8a, and the corrected form has been run here against refits. The other findings do not hold the row. The project's own rule asks for a reader who did not write a fix when the theory changes. This fix was written here, so that reading can be limited to the two lines of the formula and the table of finding 1.
