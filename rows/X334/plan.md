# X334 plan: the interval of a contrast between two means that share rows

Rev 8, 2026-12-28

Code is cited at cleverly-tmle `0c2e4d0b`. Scripts and their data are in [evidence/](evidence/). "Correlation", or r, is the correlation of the two estimated means, as `implied_correlation` reads it. Two means **share rows** when some row has a positive weight in both at any node. Rows are compared by their index in the whole data, so a stratum and the whole sample share rows. Two static arms never do. Two policies nearly always do.

## 0. Sources

| source | read | gives |
| --- | --- | --- |
| Library docs, `docs/technical-reference/inference.md`, "Small-sample scale" | yes | the shipped MOVER and skew-widened t rules, and the note that MOVER's limits can fail to widen above r of about .87 |
| `docs/technical-reference/method-evidence/asymmetric-wald-intervals.md` and its committed draws | yes | the study behind both rules. Its MOVER cells all have r near 0 |
| Library code and docs of the node-variance supplement: `src/cleverly/inference/node_variance.py`, `longitudinal-tmle.md`, "A node with no event", and its registered study `boundary-node-ltmle` | yes | the variance that a node without events leaves out of the curve, bounded by the exact binomial limit for zero events |
| Tang (2021), arXiv:2110.12636, display (1); DiCiccio and Efron (1996), display (6.6) | **not read by this row** | cited as the library's references page already cites them. This plan adds no claim that rests on them |

No source is claimed for MOVER at a high correlation. Section 2 derives what is needed.

## 1. Scope

**Ships.** A bounded, unclustered difference of two means of one fit takes its interval by one of two rules that the library already has:

- the means share no row and r is at most .3: correlated MOVER, as today;
- every other difference: the skew-widened t of the difference's own influence curve (`skew_widened_ci`). It is called the new rule below.

The p-value inverts the same interval, as it does now for both rules. Point estimates and influence curves do not change. A standard error changes only where the variance below is added.

**An added variance.** The rows where two policies differ decide their contrast. When the rows that weigh most at one treatment level all show the same outcome, or there are none, the curve leaves out their variance. The library meets the same fault at a longitudinal node without events, and adds a bound on the missing variance there. The new rule adds such a part too (section 2). No interval is withheld for it, and no support row changes.

**Reaches** every builder that records `components`: point TMLE contrasts (`ate`, strata, policies, tilts), longitudinal contrasts, two-phase fits, and `result.contrast()`.

**Out of scope.** Ratios, transformed contrasts, clustered estimates, estimates with their own t reference and contrasts without components never reach MOVER. A simultaneous band uses no MOVER limits, today or after this change. No composition is newly refused, and no interval is newly withheld. The ratio of two policies has the same missing variance and goes to [X352](../X352/scope.md). So do contrasts of two means that record no components, such as the population attributable risk. A contrast of two contrasts records no components. It keeps the identity interval and its `experimental` label, and the docs say that it carries no added variance.

**Not repaired.** MOVER stays for two static arms with r at most .3.

## 2. Theory

**The estimand and the remainder are untouched.** Only the map from a curve to limits changes. The linear-remainder question does not arise, because no nuisance and no index changes.

**What a second-order correct limit needs.** Let D = I1 - I0 be the curve of the difference and sd its SE. The first correction to a normal limit is proportional to `sd` times the standardized third moment of D, and

`E D^3 = E I1^3 - 3 E I1^2 I0 + 3 E I1 I0^2 - E I0^3`.

**MOVER cannot supply it.** Its inputs are two arm intervals and r. The arm intervals carry no cross moment. Two laws with the same arm intervals and the same r can have different cross moments, so no function of these inputs can be right for both. This answers question 2 of the [scope](scope.md): another combination of the same arm limits cannot repair it.

- **Curves that do not overlap** (static arms, weak covariates): the cross moments are small. MOVER then removes most of the skewness error, and overshoots. Its shift is `z^2 / 2` times the arm's skewness factor where `(2 z^2 + 1) / 6` is right. On exact binomial sums at a risk of .1 ([second_order.py](evidence/second_order.py)) the tail imbalance is .45 for Wald, -.15 for the logit limits and .00 for a corrected shift. MOVER stays there because of what was measured, not because it is exact.
- **Curves that nearly coincide:** what should cancel does not. Each lower half-width is, to second order,

  `z sd sqrt((1 - rho^2) + (rho - kappa)^2)`, with `rho = (s1 - s0) / sd` and `kappa = z s^2 (1 - 2p) / (p (1 - p) sd)`,

  and the upper one has `rho + kappa`. Here s is the arms' SE and p the mean. With sd much smaller than s, kappa is large. For rho near 0 both sides are too long. For rho near 1 and kappa near rho the lower side shrinks toward 0 while the upper one grows.

**An identity that MOVER breaks.** With a known constant treatment chance g and no covariates, the curve of a tilt contrast is `(m - g)` times the curve of the average effect, for a known constant m. An interval should scale by the same constant. MOVER's does not. The rule below does, because it reads D alone.

**The new rule.** Each half-width is `sd max(t, t + c)`, with `c = -a (2 z^2 + 1)` below and `+a (2 z^2 + 1)` above, where a is the acceleration of D. Three facts follow.

1. It contains the normal interval on every sample, so it covers at least as often as Wald.
2. Both limits widen with the level, because t and `|a| (2 z^2 + 1)` do. That settles question 3 of the scope where the new rule is read.
3. At a fixed law it agrees with Wald to first order whatever the ratio of sd to s, because a vanishes as rows grow. MOVER does so only while kappa vanishes. The rows that count are those where the two curves differ. When one side of them shows a single outcome value, the curve holds no trace of that side's variance, so the variance needs a term from outside it.

**The added variance: groups.** At one treatment node, let `gap_a(i) = p1(a | i) - p0(a | i)` be the difference of the two policies' chances to give unit i the level a. A group is a level a and a sign of the gap. Its part of the contrast is `sum_i w_i |gap_a(i)| Q_a(i) / sum_i w_i`, with w the observation weights and Q_a the outcome risk at that level.

With several nodes, let `s_k(i)` be the product over the nodes j before k of `min(p1_j, p0_j)` at the treatments that the unit took, divided by the bounded mechanism there and by the chance to be still observed. (Chances are densities for a continuous treatment.) It is the share that both policies still have in common. The contrast is then exactly the signed sum over nodes k and groups of the mean of `s_k |gap_ka| Q`, where Q follows after node k the policy with the larger chance of a. Policies that part for good at node k have `s = 0` afterwards. A group is therefore a node, a level and a sign, and one node is the case `s = 1`.

**The added variance: the reach.** For unit i of the group of level a at node k:

- the mass is `M_i = w_i s_k(i) |gap(i)|`, whatever level the unit took;
- the node weight is `c_i = M_i / g_a(i)`, with the bounded mechanism, and also over the chance to be observed when the outcome can be missing;
- a **follower** took the level a and then, at every later node, a treatment that has a positive chance under the policy with the larger chance of a, and its outcome is known. A unit whose event, or competing event, ended its follow-up stays a follower with that outcome, and its later factors are 1. A censored unit is none;
- the full weight of a follower is `H_i`: c_i times, at each later node, the followed policy's chance of the treatment taken over the bounded mechanism and the chance to be still observed. It is 0 for all other units;
- the prediction `P_i` is the fit's own initial outcome prediction for the unit at level a, before targeting, and from the fold that predicts the unit. With later nodes it is the sequential regression at node k under the followed policy;
- `e_i` is H_i times the outcome residual, plus the residuals of the later nodes at their own partial weights. It is what the group adds to the curve from node k on. It is 0 for units that are not at level a.

Outcomes are read on the unit scale. Three sets of cuts are read.

1. **By node weight.** Order all units of the group by c_i, ties together. At each cut, let m be the number of followers at or above it. The cut is hidden when their outcomes take one value, or m is 0. Its reach is `R = q d sum M_i / sum_i w_i` over the units at or above the cut.
2. **By full weight**, only when nodes remain after k or the treatment has no discrete levels. Order the followers by H_i. A cut is hidden when the m outcomes at or above it take one value. Its reach is `R = q d sum H_i / sum_i w_i` over them.
3. **By prediction.** Order the units of the group by P_i, ties together. Upward, a cut is hidden when every follower at or below it has the outcome 0. Downward, it is hidden when every follower at or above it has the outcome 1. The reach is that of set 1. Where set 2 is read, its followers are also ordered in these two ways by the outcome prediction of their last node, with the reach of set 2.

Here `q = 1 - (alpha/2)^(1/m)`, and 1 when m is 0 (`hazard_bound`), and d is the larger distance from the one value to 0 and to 1, so 1 for a binary outcome and for m of 0. The group adds

`max(0, (R_max / z)^2 - V)`, with R_max the largest reach of all sets and `V = n^-2 sum_i e_i^2`.

z is the normal quantile of the fit's alpha. So each group's variance is raised to at least `(R_max / z)^2`, and stays as it is when the curve already shows that much. The groups' parts are summed, because outcomes of different rows are independent given treatments and covariates. [hidden_variance.py](evidence/hidden_variance.py) is a reference implementation for one group.

**Why this form.** q is the exact upper limit for the chance of another outcome value after m rows without one, so R is the largest error that these rows can hide at that limit. With m of 0 the outcome model extrapolates, and an outcome in [0, 1] can move the contrast by the whole mass. The order is by weight because the variance of a row grows with the square of its weight: the first cuts hold the rows that decide the contrast, and light rows with events cannot stand in for them. The second set exists because later weights differ too. The unlikely followers of a stochastic policy, or the followers of a part with a high later chance, may show events while the heavy followers show none. The third set exists because weights can tie, or carry no information on the risk, as with a constant treatment model in a randomized trial. Then a part of the group with a high risk shows events, and the order by weight cannot set it apart from a part that shows none. The outcome model has set them apart already: a part that shows only zeros has the lowest predictions.

What follows:

1. A hidden part alone is reached by the interval even when the hidden chance is at its exact limit, because z times the group's SE is at least R.
2. At a fixed law with finitely many weights, a cut of fixed share is hidden with a probability that falls exponentially. With continuous weights the highest cuts are always hidden, but there R is of order 1/n, while V is of order 1/n for each group of fixed share. `(R / z)^2` is then of order `1/n^2`, and V exceeds it once the group shows a few outcomes of each kind. The limit theory does not change.
3. In a group with equal weights, a hidden cut of all rows raises the variance to that of about 3.5 events. A group that shows more outcomes of the rarer kind at comparable weights gets nothing.
4. A group of small mass adds almost nothing, so no threshold is needed.
5. The part carries no skewness. It is computed at the fit's alpha and stays when the interval is read at another level, as the boundary-node supplement does. A test and an interval therefore read one variance. At 99% the interval then reaches at least .91 of its own limit.

Five limits are stated in the docs. The count m ignores unequal observation weights. The third set is as good as the outcome model: a part that neither the weights nor the predictions set apart stays hidden, and so does a part without any row of the level when its weight does not show that. A static contrast of those rows has the same weakness. Without discrete levels a group is a sign of the difference of the two weights, only the cuts over followers are read, and an empty group cannot be seen. When two policies differ on fewer than about 25 rows, the number of those rows is itself uncertain, and the interval can be too short although the label is `supported`.

**Means of different outcomes or populations.** The sum compares two policies on one outcome and one population. A record therefore names its outcome (time and cause) and its population. When two records differ in either, as for one regimen's risk at two times or an overall mean less a stratum's, nothing is added. Such a contrast reads `experimental`, as it does today. When it takes the new rule, the reason says that the check could not be made.

**Why sharing rows decides.** MOVER fails for two reasons, and both come from shared rows. The cross moments of the two curves are large, and the arms' intervals read events in rows that say nothing about the difference. r does not find these pairs: a policy can share many rows with another and still have r of .1, because the rows where they differ carry most of the variance. Over 727 such pairs with r at most .3, MOVER covers under .93 at 134 (section 2a.3).

**The limit .3 for two means without shared rows is a choice, not a theorem.** Below it MOVER keeps the study that supports it, and more power with sparse arms than the skew-widened t (section 2a.1). Limits of .3, .5 and .7 were compared ([strat.py](evidence/strat.py)): the lowest coverage is .9305, .9305 and .924.

## 2a. Early challenge

### 1. Can it work at all?

Yes. Seven intervals were compared on one set of draws, and the chosen one reaches the target with estimated SEs, so no version that knows the truth is needed.

1,184 laws with r above .3 ([grid.py](evidence/grid.py), [grid_reachable.py](evidence/grid_reachable.py)), 20,000 draws each. Draws in which the package withholds the interval are left out: at most 23% at a law.

| interval | lowest coverage | laws under .93 | largest one-sided miss | median length over Wald | longest | mean chance to reject no effect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Wald | .912 | 85 | .073 | 1.00 | 1.00 | .513 |
| MOVER (today) | .823 | 42 | .176 | 1.32 | 29.3 | .381 |
| MOVER joined with Wald | .921 | 7 | .056 | 1.33 | 29.3 | .380 |
| Cornish-Fisher shift | .918 | 33 | .057 | 1.00 | 1.00 | .526 |
| shift by `3 z^2 a` | .876 | 76 | .124 | 1.00 | 1.00 | .531 |
| skew-widened, normal | .942 | 0 | .037 | 1.02 | 1.21 | .506 |
| **skew-widened t (chosen)** | **.945** | **0** | **.031** | **1.03** | **1.46** | **.499** |

These laws have events in the rows that decide the contrast. Section 2a.3 covers those that do not.

At the 296 laws of two static arms (r at most .3), MOVER covers .947 or more with a mean rejection chance of .515, against .498 for the skew-widened t. On the committed draws of the shipped study ([stored.py](evidence/stored.py)), law D1, MOVER covers .955 at 1.055 times Wald's length and the skew-widened t .962 at 1.147. That is why MOVER stays there.

**Through the package** ([package.py](evidence/package.py)):

| contrast with the natural course | fits | MOVER | new rule | length over Wald, MOVER and new | rejects no effect, MOVER and new |
| --- | ---: | ---: | ---: | --- | --- |
| odds x2, 20,000 rows, risks .0091 and .00091, known mechanism | 400 | .862 | .958 | 1.08 and 1.04 | 1.00 and 1.00 |
| odds x2, 4,000 rows, risks .045 and .0045, known mechanism | 600 | .875 | .970 | 1.08 and 1.03 | 1.00 and 1.00 |
| the same, fitted mechanism | 500 | .870 | .960 | 1.09 and 1.04 | 1.00 and 1.00 |
| odds x1.05, 1,000 rows, risks .4 and .3, known mechanism | 800 | .999 | .954 | 1.87 and 1.00 | .44 and .93 |
| the same, fitted mechanism, cross-fitted | 300 | 1.000 | .940 | 1.90 and 1.00 | .36 and .85 |

The test agreed with the interval on every fit.

### 2. Which routes reach the code?

| route | state |
| --- | --- |
| tilts, policies, regimens, strata, static arms | covered, T2 and T3. Two deterministic policies that differ on every row share no row and read as two static arms |
| `result.contrast()` | covered, T3 |
| in sample, stacked, cross-fitted | covered: the rule reads the reported curve, T3 |
| fold-evaluated value | covered where the fit records components, and untouched elsewhere |
| median over repeated splits | untouched: it records no components |
| clusters, replicate weights, any `reference_df`, `curve_t_reference` | untouched: MOVER already leaves them. T4 pins it |
| observation weights | covered: the curve holds them, T3 |
| two-phase fits, stratum embedding, tilt sensitivity | each rebuilds the difference through `with_components`, so the choice is made again from the new curves, T5 |
| arm leverage correction | covered. The choice reads the arm variances that MOVER itself reads (`_arm_variance`). A fit's own arms share the difference's multiplier, so r does not move. The means of a user contrast can carry their own, T4 |
| a stopping rule's margin, `variance="policy_weighted"` | covered: both are added in the skew branch as in MOVER's, T4 |
| sensitivity bounds (`interval_reference`) | covered. **It needs a change** (section 3, item 4), T5 |
| saved results | the choice is computed when the interval is read, so a loaded result takes the new rule. The means of an older artifact carry no record of weights, and need none: no compatibility is kept |
| an arm with one outcome value, an estimate on its bound | untouched: the interval is withheld first |
| a constant or empty side of the rows that decide a contrast, at any node, with equal or unequal gaps and weights | covered: the added variance, T11 |
| SE of 0 (two policies that coincide on the sample) | the choice keeps MOVER there, as today: r is 1, but the curve of the difference is 0 and gives no df or acceleration. The identity interval would be (0, 0) with no p-value. A spread that is only rounding counts as 0 (section 3, item 2), T9 |
| unconverged fits | the same rule reads the same curve; status and warnings do not change |

### 3. Which input would break the rule?

- **Two policies that differ on few rows.** This is the hardest input. "Treat all" is compared with "treat all except in S". Each mean rests on many events, and the difference on the outcomes in S alone. Without the added variance the new interval fails there. Package fits ([pilot_reach.py](evidence/pilot_reach.py)), risk .20 outside S:

  | law | fits | MOVER (today) | new rule, nothing added | new rule | mean length over nothing added |
  | --- | ---: | ---: | ---: | ---: | ---: |
  | 6,000 rows, S 10%, 10% treated, risks in S .03 and .05 | 4,000 | .986 | .841 | .998 | 1.42 |
  | the same, against a policy that treats .99 outside S and nobody in S | 4,000 | .989 | .850 | .998 | 1.39 |
  | 6,000 rows, S has a part of 1% with chance .5 and risks .30, and a part of 2% with chance .05 and risks .10 and .20 | 3,869 | .980 | .865 | .996 | 2.44 |
  | 6,000 rows, S .8%, 5% treated, risks .40 and .10; one side is often empty | 4,000 | .999 | .483 | .998 | 5.77 |
  | 6,000 rows, S 1.67%, 5% treated, risks .50 and .20, known mechanism | 1,000 | .910 | .848 | .995 | 1.84 |
  | the same, fitted mechanism | 978 | .927 | .878 | .993 | 1.64 |
  | 1,000 rows, S 10%, 50% treated, risks .15 and .10 | 4,000 | .958 | .959 | .960 | 1.002 |
  | two rules that differ on 40% of 2,000 rows one way and on 2% the other way | 4,000 | .958 | .958 | .959 | 1.015 |
  | "treat all except in S" against the natural course, r of .10: 4,000 rows, S 20%, 5% treated, risks .01 and .10 outside S and .40 and .01 in S | 3,945 | .857 | .901 | .997 | 1.28 |
  | tilt of odds x10, 95% treated outside S and 10% in S, risks in S .03 and .05 | 927 | .942 | .950 | .976 | 1.08 |
  | tilt of odds x2, one normal covariate, 2,000 rows, risks .075 and .05 | 525 | .952 | .960 | .960 | 1.001 |
  | two `LTMLE` regimens that differ at node 2 in S, 6,000 rows | 1,000 | .992 | .756 | .986 | 2.54 |
  | two `LTMLE` regimens that differ at node 1 in S, S .8%, 5% treated | 966 | 1.000 | .291 | .999 | 21.1 |

  Risks in S are given for treated, then untreated. Fits that the library withholds are left out. Five more laws with two unlike parts in S were fitted ([reach_package.py](evidence/reach_package.py), 400 fits each, `supported` in 97% or more): MOVER covers .890 to .990, nothing added .628 to .910, and the new rule .995 to 1.000.

  Two regimens that part at node 1 and share node 2 ([pilot_follow.py](evidence/pilot_follow.py), 6,000 rows, 1,000 fits a law):

  | node 2 | MOVER | nothing added | without the cuts over followers | new rule |
  | --- | ---: | ---: | ---: | ---: |
  | treat with chance .99, observed chance .10 | .993 | .899 | .899 | .999 |
  | treat with chance .95, observed chance .10 | .975 | .891 | .891 | .999 |
  | treat with chance .90, observed chance .50 | .995 | .804 | .964 | .994 |
  | always treat; S holds two parts with chances .60 and .05 there | .839 | .850 | .975 | .975 |

  The misses without the added part sit in the samples where one side of S has no event or no row. MOVER's cover there is luck: it reads the shared rows, which say nothing about the difference. In the last row MOVER is 27 times as long as the rule with nothing added.

  **The search** ([reach.py](evidence/reach.py)): random laws with four strata, each with its own share, treatment chance (.05 to .95) and risks (.007 to .95), 1,000 to 20,000 rows, and 4,000 draws each. The policies differ one way or two ways, on one or two strata each way, from the natural course, by unequal amounts (a stochastic policy against "treat all"), or by a tilt of the odds of .2 to 5. The mechanism is known. Samples that the library withholds are left out, and samples with an empty side are in. Laws under .93, laws under .92, and the lowest coverage, at both seeds that were run (`reach.py 4900 1` and `reach.py 4900 2`):

  | rule | r at most .3: 362 and 365 laws | r above .3: 4,517 and 4,505 laws |
  | --- | --- | --- |
  | MOVER (today) | 74, 46, .526 and 60, 42, .763 | 997, 793, .195 and 1,025, 797, .315 |
  | new rule, nothing added | 29, 21, .550 and 24, 18, .692 | 817, 680, .199 and 801, 667, .168 |
  | **new rule (chosen)** | **0, 0, .935 and 0, 0, .939** | **12, 7, .786 and 15, 7, .881** |

  The part multiplies the SE by 1.006 in the median law, by 1.2 at the 75% point and by 3.3 at the 95% point. On 796 further laws whose smaller side expects 1.5 to 12 rows ([reach_small.py](evidence/reach_small.py)) the lowest coverage is .937, where nothing added leaves 300 under .93 and MOVER 61. On 4,729 laws in which S holds two or three parts with one common treatment chance and unlike risks ([reach_ties.py](evidence/reach_ties.py)) no law is under .93 and the lowest is .930. MOVER leaves 57 and nothing added 637.

  **What the 27 laws are** ([reach_static.py](evidence/reach_static.py)). At 15 of them the policies differ mostly on 5 to 26 rows; the lowest coverage there is .780. Each was also set beside the static contrast, treated against untreated, of the rows where the policies differ most, with MOVER as today. At 11 of the other 12 that contrast covers under .93 too. The lowest of the 12 covers .886. One of the 15, seed 2 law 724 with 9 such rows of 1,000, was fitted 1,500 times through the package. 1,388 fits read `supported`, and there the new rule covers .856, MOVER .632 and nothing added .344. The user guide states this limit.

  **Two parts of S with one treatment chance, through the package** ([pilot_ties.py](evidence/pilot_ties.py)). The chance is .1 for everybody, and the risk outside S is .20. All fits read `supported`.

  | law | treatment learner | fits | MOVER (today) | nothing added | without the third set | new rule |
  | --- | --- | ---: | ---: | ---: | ---: | ---: |
  | 6,000 rows, parts of .33% and 5% with risks .95 and .04 | constant | 4,000 | .994 | .745 | .790 | .996 |
  | the same | L1 logistic, C .02 | 1,000 | .984 | .737 | .798 | .994 |
  | 6,000 rows, parts of .33% and 5% with risks .80 and .04 | constant | 1,000 | .978 | .824 | .899 | .993 |
  | 10,000 rows, parts of .2% and 3% with risks .95 and .04 | constant | 1,000 | .994 | .771 | .811 | .998 |

  **The cost where nothing is hidden** ([reach_cost.py](evidence/reach_cost.py), [pilot_reach_covariates.py](evidence/pilot_reach_covariates.py)). For tilts with a normal covariate the median factor on the SE is 1.000 for risks of .05 and more from 1,000 rows on (95% point 1.31 at .05 and 1,000 rows). With rare events it is not free: a tilt of x2 at a risk of .01 has a median factor of 1.98 with 1,000 rows (10 events), 1.13 with 4,000 and 1.00 with 16,000. For the two longitudinal policies below the mean factor is 1.05, and for the static pair 1.000. With 15 events in the deciding rows of the same longitudinal law, it was 1.31, at a coverage of .989. Two nearly static policies also pay: "treat all" against a rule that treats 2% of the rows, with r of .01 ([pilot_nearstatic.py](evidence/pilot_nearstatic.py)). With 4,000 rows and a risk of .02 the new interval is 1.47 times as long as MOVER's (coverage .992 against .948), and with a risk of .10 1.02 times. The docs and the changelog say so.

  **Variants that were tried.** Reading a group only as a whole covers .842 at the law of the second row. Ordering by the gap alone covers .65 to .92 at the laws with unlike parts in S. Leaving out the third set leaves 90 of the 9,749 laws under .93 in place of 27. Discounting light rows in V changes the count of weak laws little and costs length. Adding the reach without subtracting V costs up to 1.55 for a tilt with a risk of .05. A bound on the variance, `p (1 - p)` at the limit p, leaves a side of 2 to 5 rows short, because the hidden error is the risk itself.

  **Other answers do worse.** A label or a refusal when the df of the difference's curve is low misses the failures, because a hidden side leaves the df high. Withholding the interval whenever a side is constant also takes it away where the side carries 1% of the variance: 2,234 of 4,667 laws lose it in over 10% of samples ([hidden.py](evidence/hidden.py) with arguments 6000 and 1). Asking for 2 or more events on each side selects on the outcome and lowers the coverage of the samples that pass.
- **Sparse arms.** With 8 and 7 expected events the new rule covers .979 and Wald .924.
- **A strong covariate** ([strat.py](evidence/strat.py), 1,692 laws with r above .3, 6,000 draws each). The lowest coverage is .9305, and the largest one-sided miss .065. Wald reads .907 at the worst law. MOVER's lowest is .912, with a one-sided miss of .075. The hardest static contrast has 500 rows, 20% treated and about 21 events in the smaller arm: .936 against .912 for MOVER and .909 for Wald.
- **Estimates on both sides of .3.** An ATE whose r has median .334 and runs from .22 to .45 over the draws covers .9545 over 4,000 fits ([pilot.py](evidence/pilot.py)). Choosing by the sample's r does no visible harm.
- **Two longitudinal policies,** median r of .78, 3,000 rows: .963 over 4,000 fits. The misses are .013 below and .025 above. Wald has .038 above and MOVER .033.
- **Limits that do not widen with the level.** Over 400,000 random inputs with r at most .3, MOVER failed to widen on 4%, but on none of the 195,004 whose two logit SEs are under .5 ([mono.py](evidence/mono.py)). The docs keep the caveat for the rest.
- **Limits outside (-1, 1).** The new rule can pass a bound, as Wald can. MOVER cannot. It needs a contrast near a bound together with r above .3, and no law here tests that. The limit is not clipped, and the docs say so.

### 4. What ends the row?

A red cell is diagnosed first, on its committed draws: lost fits, bias, SE against SD, and which side misses. With a correct rule the chance of any red gate is under .02. After a confirmed shortfall:

- `rare_tilt`, `rare_tilt_down`, `small_tilt`, `thin_tilt` or `subset_pair`: no merge, and a new plan. The limit .3 is not moved after the run.
- `policy_pair` or `static_pair` only: contrasts of that route that take the new rule read `experimental` until a new row repairs them.
- `hidden_side`, `empty_side`, `graded_pair`, `two_parts`, `tied_parts`, `low_correlation` or `two_ways`: the added variance does not do its work, so no merge and a new plan for it.
- The implementation finds a committed cell whose verdict turns red under the new rule: diagnose it before the study is declared.

## 3. Code

All in `src/cleverly/inference/influence.py` unless named.

1. **Constant** `MOVER_MAX_CORRELATION: Final = 0.3`, with the reason of section 2.
2. **The choice is computed, not stored.** Split `_mover_arms` (2860). A private `_difference_arms` keeps all its present checks. `_mover_arms` returns those arms when the variance of the difference is at most 1e-12 times the larger arm variance. Otherwise it returns them only when the two means share no row and the correlation that `_mover_interval` reads is finite and at most the constant. Sharing is read from the records of item 6: some row has a positive weight in both means. Without records, r alone decides, and item 6 sets the label. The correlation uses `_default_variance` and `_arm_variance`, so it depends on no level and no null, and an interval and its test cannot read different rules. A stored field could go stale on a copy with other components.
3. **Readers.** `_takes_skew` and `_unclustered_df` accept an estimate whose `_difference_arms` exist while `_mover_arms` is `None`, beside `skew_interval`. `interval_scale` then reads `"skew_t"` with no further change.
4. **`interval_reference` (4583).** When the estimate reads the new rule, build the end point with `components=None` and `skew_interval=True`, whether or not `components` are passed. The end then keeps the rule and reads its own curve when one is given. Its added part is the one of the estimate it starts from, and is added to the square of a `std_error` that the caller computed from the end's curve. For any other estimate, the check that raises unless the end reads `"mover"` asks instead whether the end has valid `_difference_arms`. An end with valid means is never `transported`: with means that share rows, or r above the limit, it reads the new rule from its own curve. `sensitivity/_limits.py` needs no change.
5. **Words.** `_summaries.py` and `_summary/_estimates.py` choose the cause of the skew note. Add one for this case: the two means share rows, or are strongly correlated. The MOVER note stays for the contrasts that keep it.
6. **The added variance.** Reuse `hazard_bound` (`inference/node_variance.py:69`) and follow the record of `NodeVariance` beside it.
   - Each mean of a fit carries a private record: its policy's chance of each level at each node, with one shared copy of the treatments, the outcome, the bounded mechanism, the chance to be observed, the observation weights, who is still followed, the outcome (time and cause) and population it is about, and the weighted residuals of the fit's own nodes. The predictions belong to the mean and not to the shared copy, because the regression at a node depends on the policy that is followed afterwards: each record holds its own prediction for every unit at each node and level that its policy can give, and that of the last node at the treatment taken. A point fit can share them. One function, `hidden_variance(record1, record0, alpha)`, computes the sum of section 2 from two records. [X352](../X352/row.md) extends it to two slopes for the log scale, so it takes the two records and forms the gaps itself.
   - `with_components` computes the sum when it records the arms, so every route that rebuilds a difference recomputes it. The two-phase rebuild, the stratum embedding and tilt sensitivity pass the record of each mean on.
   - The difference holds the curve's variance and the added variance as two parts. MOVER, the acceleration and the df read the curve alone, and r reads what `implied_correlation` reads today. The new rule reads the sum, with the leverage multiplier on the curve's part only. `variance` holds the curve's part, and `std_error` is the root of the sum whenever the estimate reads the new rule. `variance_source` names it, and `to_dict` gives both parts, as for a boundary node.
   - An estimate that already carries the boundary-node supplement bounds some of the same outcomes twice. It takes the larger of the two parts and not their sum.
   - **Bands.** The half-width reads the sum. The critical value standardizes each curve by the curve's own SE, as it already does for the switched variance. With the sum there, one wide member would lower the critical value of all the others.
   - **Covariance.** `estimate_covariance` promises a diagonal that agrees with each reported SE. The part is added to the diagonal, after the leverage scaling, so the diagonal is the square of `std_error`. A contrast that reads MOVER adds nothing. The entries off the diagonal stay the curves', and the docstring says that the part is not shared between contrasts. A contrast of two such contrasts carries no added part (section 1).
   - A bootstrap cannot see this variance. A contrast with an added part takes the note that `BOUNDARY_NODE_BOOTSTRAP_NOTE` gives today, reworded for both cases.
   - A difference whose means carry no record reads `experimental` through `experimental_for`, with the reason that the check could not be made. The implementation lists such routes, and none may be a `supported` one.
7. **Docstrings** of `components`, `interval_scale`, `effective_df`, `with_components`, `mover_ci` and `ci`.

## 4. Tests

New file `tests/unit/test_correlated_contrast_interval.py`, in the tier that runs on every interpreter.

| test | witness | fails when |
| --- | --- | --- |
| T1 scale identity | tilt contrast with a known constant g and no covariates: the interval equals `(m - g)` times `skew_widened_ci` of the ATE curve, to 1e-12, and `mover_ci` misses it by over 5% | MOVER is read at high r |
| T2 both faults | two fixed fits, one rare with x2 and one with x1.05: each half-width is at least Wald's in the first, and the length is under 1.05 of Wald's in the second | either fault returns |
| T3 routes | tilt, policy, regimen, stratum, weighted, stacked and `contrast()` fits: the scale is `skew_t` for every pair that shares rows and for a static pair with r above .3, and `mover` for the other static pairs. The regimens (1, 1) and (1, 0) share rows at node 1. An overall mean and the mean of a stratum of 5% share rows by their index and read `skew_t`; the fixture asserts r of at most .3. The means of two separate strata share none and read `mover`. Mutation: compare rows by their position | a builder skips the choice |
| T4 options | leverage, stopping margin, policy union, clusters, reference df: each against a hand formula | a branch drops a term or takes the rule by mistake |
| T5 bound ends | at strength 0 the omitted-variable limits equal `ci`; at another end with its curve they equal `skew_widened_ci` there; tilt sensitivity at tilt 0 equals `ci`; a static pair with r of .28 takes an end with means of r .32, whose limits equal `skew_widened_ci` there. A fixture with an added part keeps it at strength 0 and at an end with its own curve and SE | the end falls back to the identity interval, or loses the added part |
| T6 inversion and widening | p below alpha exactly when the null is outside, on a grid of levels and nulls; the limits widen with the level | the test and the interval read different rules |
| T7 sign | reversing the contrast mirrors the interval, and a positive acceleration widens the upper side | the skew sign is flipped (mutation) |
| T8 the choice | built curves without a shared row, with r of .29 and .31; the same with one shared row and r of .1; and mutations that delete either test, reverse the comparison, or read one arm's variance twice | the guard is wrong |
| T9 zero spread | two known policies that agree on every row: MOVER's limits and a p-value of 1. The same with a tilt of odds 1 + 1e-12 | the choice reads r of 1 as the new rule |
| T10 live choice | `replace(e, components=None)` restores the identity interval, and replaced components are read again | the choice is stored |
| T11 added variance | the sum against a hand formula, on each route of item 6: a constant side, its mirror with only events, an empty side, m of 1 to 6, two directions, three levels, observation weights, missing outcomes, and a bounded outcome that is constant at .3. Light rows with events beside heavy rows without: by the gap (a stochastic policy) by the weight (two parts of S with unlike chances), and by the prediction alone (two parts with one chance, one with only events, and the mirror). Two means of different times, which add nothing and keep `experimental` with the reason. Two regimens with an empty side at node 1; two that share a stochastic node 2 whose unlikely followers show the events, and the same with equal full weights, where only the last node's prediction sets the followers apart; two stochastic regimens that differ at both nodes; and a survival contrast whose events end follow-up at node 1. More outcomes of the other kind among the heavy rows remove the part. `ci`, `pvalue` and `std_error` agree with it, and r does not move. Mutations: drop one sign, read all rows, use the observed level only, read each group as a whole, order by the gap, leave out V, leave out the third set or either of its directions, order the followers by the prediction of node k, leave out the share `s`, leave out the second set of cuts, drop the units whose event ended follow-up, add it to a contrast that reads MOVER | a route skips the term, or reads the wrong rows |
| T12 bands and covariance | four contrasts, three of them with an added part: the critical value equals that of the four curves alone, the fourth member's limits do not move, and each half-width is the critical value times `std_error`. The diagonal of `covariance()` equals each `std_error` squared | the band standardizes by the summed SE, or the matrix loses the part |
| T13 both supplements | an estimate with a boundary node and a hidden side takes the larger part, not the sum | the same outcomes are bounded twice |

`test_asymmetric_default.py::test_a_p_value_below_alpha_always_means_outside` asserts that some MOVER limits turn. Its 40 fixtures have r of .968 to .987, so they will read the new rule, whose limits never turn. Rebuild that witness on `mover_ci`. Other shared tests that pin `"mover"` change only where the means share rows or r exceeds .3, and the PR lists each one.

## 5. Study

**`correlated-contrast-interval`**, gated. New laws and seeds, each cell its own stream.

| cell | law | rows | role |
| --- | --- | ---: | --- |
| primary and `rare_tilt` | A by a known chance of .5, risks .045 and .0045, odds x2 against the natural course | 4,000 | the short side |
| `rare_tilt_down` | as above, risks .0091 and .00091, odds x.5 | 20,000 | the other side |
| `small_tilt` | risks .4 and .3, odds x1.05 | 1,000 | the excess length |
| `policy_pair` | two-node law of [pilot.py](evidence/pilot.py): always treat against treat at node 2 when L2 exceeds -.4, `LTMLE` in sample | 3,000 | another estimator, r of .78 |
| `static_pair` | the ATE law of [pilot.py](evidence/pilot.py), one strong covariate | 2,000 | estimates on both sides of the limit |
| `thin_tilt` | A by a known chance of .05, risks .07 and .021 (14 expected treated events), odds x1.25 against the natural course | 4,000 | the skew widening: Wald misses above |
| `subset_pair` | treat all against treat all except in S, S 10% of rows, A by chance .5, risks .15 and .10 in S and .20 elsewhere, fitted mechanism | 1,000 | two policies that differ on few rows, 5 expected events |
| `hidden_side` | the same with S 10%, chance .10, risks .03 and .05 | 6,000 | the added variance for a constant side: 1.8 expected treated events in S |
| `empty_side` | the same with S .8%, chance .05, risks .40 and .10 | 6,000 | the added variance for an empty side |
| `graded_pair` | the law of `hidden_side`: treat all against a known stochastic policy that treats .99 outside S and nobody in S | 6,000 | gaps of unequal size: light rows with events must not hide the heavy rows |
| `two_parts` | treat all against treat all except in S. S has a part of 1% with chance .5 and risk .30, and a part of 2% with chance .05 and risks .10 and .20. Chance .10 and risk .20 elsewhere | 6,000 | the same for weights of unequal size |
| `tied_parts` | treat all against treat all except in S. S has a part of .33% with risk .95 and a part of 5% with risk .04. Chance .10 for all, fitted by a constant. Risk .20 elsewhere | 6,000 | the same for equal weights, where only the outcome model sets the parts apart |
| `low_correlation` | treat all except in S against the known natural course, S 20%, chance .05, risks (treated, untreated) .40 and .01 in S and .01 and .10 elsewhere | 4,000 | two means that share rows at r of .10 |
| `two_ways` | treat when X is under .4 against treat when X is over .98, X uniform, chance .5, risks .13 and .10 | 2,000 | a small constant side that must cost almost nothing |

**Nuisances.** Correct parametric models, except that `policy_pair` fits a linear model to the bounded node 1 regression, with a correct treatment model. The rule reads the reported curve and no learner, so no adaptive arm is claimed.

**Gates,** on 4,000 fits per cell, and on 4,000 for the primary. A lost or withheld fit is a miss.

- Coverage: the 99% Clopper-Pearson interval lies within [.92, .98]. The count passes from .931 to .97375.
- Tails: each side's 99% lower end is at most .040. A side passes up to .04825.
- `hidden_side`, `empty_side`, `graded_pair`, `two_parts`, `tied_parts` and `low_correlation`: the coverage floor alone, a 99% lower end of at least .92. The bound makes these intervals too wide by design, so a ceiling or a tail gate says nothing there. Control on the same draws: the rule with nothing added fails the floor. At `low_correlation` MOVER fails it too.
- `hidden_side`: the mean length is at most 1.5 times that of the rule with nothing added. The prediction is 1.42 with a standard error of .016. A reach that is 1.25 times too large gives 1.57 and fails.
- `two_ways`, beside the coverage and tail gates: the mean length is at most 1.03 times that of the rule with nothing added. The prediction is 1.019. A reach 1.5 times too large gives 1.057 and fails.
- The skew part, paired on the draws of `thin_tilt`: the upper misses of Wald exceed those of the new rule by more than .015, and the upper misses of the rule with the sign of a reversed exceed them by more than .010, each by the 99% lower end. Without these two the study would pass with plain Wald.
- Controls, read on the same draws: MOVER fails its lower tail at `rare_tilt` and its upper tail at `rare_tilt_down`, and MOVER is over 1.5 times as long as the new rule at `small_tilt`.

| cell | predicted coverage | below, above | chance to pass | control |
| --- | ---: | --- | ---: | --- |
| `rare_tilt`, primary | .955 | .019, .026 | over .999 each | MOVER .859, .139 below: fails with chance over .999 |
| `rare_tilt_down` | .957 | .025, .018 | over .999 | MOVER .912, .083 above: fails with chance over .999 |
| `small_tilt` | .951 | .024, .025 | over .999 | length ratio 1.87 |
| `policy_pair` | .964 | .013, .024 | over .999 | none |
| `static_pair` | .955 | .024, .022 | over .999 | none |
| `thin_tilt` | .964 | .016, .021 | over .99 | above: Wald .052 and the reversed sign .043, against .021. Each paired gate passes with chance over .99 |
| `subset_pair` | .960 | .024, .016 | over .999 | none: MOVER covers .958 too |
| `hidden_side` | .998 | .000, .002 | over .999. Length ratio 1.42 | nothing added .841: fails with chance over .999 |
| `empty_side` | .998 | .000, .002 | over .999 | nothing added .483: fails with chance over .999 |
| `graded_pair` | .998 | .000, .002 | over .999 | nothing added .850: fails with chance over .999. Reading each group as a whole adds nothing there and fails too |
| `two_parts` | .996, and .963 with the withheld fits as misses | .000, .004 | over .999 | nothing added .865: fails with chance over .999 |
| `tied_parts` | .996 | under .003 each | over .999 | nothing added .745, and .790 without the third set: each fails with chance over .999 |
| `low_correlation` | .997, and .983 with the withheld fits as misses | .001, .002 | over .999 | MOVER .857 and nothing added .901: each fails with chance over .999 |
| `two_ways` | .960 | .020, .020 | over .999. Length ratio 1.019 | none |

The first three rows come from 200,000 numpy draws ([size.py](evidence/size.py)), whose estimate and SE equal the package's to four decimals on the fits compared. The others come from 4,000 package fits each ([pilot_reach_covariates.py](evidence/pilot_reach_covariates.py) for `policy_pair` and `static_pair`, [pilot_added_cells.py](evidence/pilot_added_cells.py) for `thin_tilt`, [pilot_ties.py](evidence/pilot_ties.py) for `tied_parts`, [pilot_reach.py](evidence/pilot_reach.py) for the rest). All gates together pass with a chance above .95.

**Comparator.** None is known for this rule on a TMLE curve. The truths are exact or by quadrature.

**Budget.** Under 2 core-hours. For the reading of a red cell, see section 2a.4.

**Registered studies.** One stored or refitted fit was read for each of 1,237 contrast groups that record components. In 326 of them r exceeds .3, over 30 studies ([list](evidence/committed-correlations.csv)).

- Classification: *stands*. The new interval contains Wald on every sample, so a study recorded with Wald limits keeps its coverage floor.
- The ceilings, the length gates, the power and rejection gates, and any study recorded with MOVER limits need a check. 22 power or rejection groups in six studies have r above .3 (`deterministic-regimes`, `hazard-mtp`, `incremental-interventions`, `longitudinal-mtp`, `policy-point-mtp`, `stochastic-regimes`). The implementation extends `tests/studies/evidence/asymmetric_audit.py` and `asymmetric_refit.py`, which recompute MOVER today, to the new rule. It then recomputes the limits from the committed estimate, SE, acceleration and df, and reads each verdict again. `tests/unit/_inference_status_support.py:267` rebuilds the expected interval by scale and changes too.
- The groups with r at most .3 whose means share rows also change rule. The list above does not hold them, and the implementation finds them with the same reader.
- The added variance only widens, so coverage floors stand. It cannot be recomputed from committed columns. Where the rows that decide a cell's contrast expect under 10 outcomes of the rarer kind on a side, refits show how often it is added, and the ceilings, length gates, power gates and rejection gates are read again.
- Where a study stored no acceleration, it says so and argues from containment.
- Each study that moves gets its row in `recorded-before.md`. A verdict that turns red goes to section 2a.4.

## 6. Plots and assessment

No estimator, engine, target family, estimand, support-key value or result class is added, so `KINDS` and the plot result matrix gain no entry. The added variance answers as below.

| operation | answer |
| --- | --- |
| every plot that draws `ci` | unchanged: it reads the property, and no plot branches on `"mover"` |
| influence and support plots | unchanged: the curve does not change |
| bootstrap | a contrast with an added part takes the note of section 3, item 6 |
| refuters | unchanged: they read the estimate, or the test through `_z_clause` (`refute.py`), which handles both rules |
| omitted-variable, tilt and marginal bounds | supported, T5 |
| simultaneous bands | supported, symmetric on their own scale, as today. The half-width reads the sum and the critical value the curves alone, T12. The nesting table in the docs gains the case. A boundary-node estimate keeps its refusal |
| `covariance()` | supported: the part is added to the diagonal, T12. A boundary-node estimate keeps its refusal |
| coverage studies (`CoverageStudy`) | unchanged: they read `ci` |

## 7. Docs

- `docs/technical-reference/inference.md`: "Small-sample scale" (the two rules and why), the widening caveat, and the band nesting table.
- The same page: line 172, which says the arms of a difference are nearly uncorrelated on the registered laws, and the added variance, with its link to the boundary-node supplement.
- `docs/user-guide/inference.md`: the `interval_scale` words, and why a contrast of two policies can have a wide interval when few of the rows where they differ had the event, and why a contrast that rests on fewer than about 25 rows should not be trusted.
- `method-evidence/asymmetric-wald-intervals.md`: the limits table, on MOVER's scope and on a correlation near 1.
- `longitudinal-tmle.md:2523`, and the study pages that say a policy contrast takes MOVER: `stochastic-categorical-longitudinal-tmle.md`, `cross-fitted-weighted-end-of-study-longitudinal-tmle.md` and `mtp-density-tails.md`. The shared **Recorded before** text on MOVER as well.
- `docs/technical-reference/point-treatment-tmle.md`, `cv-tmle.md` and `collaborative-tmle.md`, where they say a difference takes MOVER; `validation-methods.md`, where it describes the bound ends; `docs/references.md`, where it says what MOVER is used for.
- A method-evidence page for the study, a **Recorded before** note per moved study, and a changelog entry that says which intervals change and why.
- `docs/roadmap.md`: check the line that mentions MOVER (about 2791). `python -m tests.docs_impact` settles what is left.

## 8. Order of work

1. Plan review, then the independent challenge, then its check. No library code before that.
2. Code and tests of sections 3 and 4.
3. The recomputation of the committed cells.
4. Implementation review, then the independent review of the finished change.
5. The study, its design review first; registration, docs, PR.

It waits for no row. [X331](../X331/row.md) and [X332](../X332/row.md) also edit `influence.py`. Whichever merges later resolves the text conflict.

## 9. Open questions

1. **Use the skew-widened t everywhere and drop MOVER?** Recommended: no. For static arms with r at most .3 MOVER covers .947 or more at the 296 static laws, rejects no effect more often there (.515 against .498), and has its own study.
2. **Withhold `supported` from contrasts of two policies until the study passes?** Recommended: no separate step for the general case, because the repair is small and its PR waits for the study anyway. The sparse case carries its added variance in this row.
