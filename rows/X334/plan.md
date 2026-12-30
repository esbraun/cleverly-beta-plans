# X334 plan: the interval of a contrast between two means that share rows

Rev 20, 2026-12-30: `thin_tilt` gets 20,000 replicates, the chance to pass rests on every fit at hand of the same law, and `mtp-policy-variance` runs complete ([second design review](design-review-2.md)). No rule, limit, floor or seed changed. Rev 19, 2026-12-29, was the final rule. Rev 16 brought the flag: with several treatment nodes only a flagged fit gets the added variance, and it reads `experimental` ([the flag](#the-flag-with-several-treatment-nodes), [how its limit was set and tested](#how-the-limit-of-the-flag-was-set-and-tested)). Rev 17 and 18 answer the two rounds of the independent challenge: [first](independent-challenge-rev-16.md) ([check](independent-challenge-rev-16-check.md)) and [second](independent-challenge-rev-17.md) ([check](independent-challenge-rev-17-check.md)). The rule and its limit did not change in either. The limit failed its test on fresh draws, on two of four clauses. Eric accepted that on 2026-12-29, with the limits stated in the docs.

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

- the means share no row and r is at most .3, or no row tells the two policies apart: correlated MOVER, as today;
- every other difference: the skew-widened t of the difference's own influence curve (`skew_widened_ci`). It is called the new rule below.

The p-value inverts the same interval, as it does now for both rules. Point estimates and influence curves do not change. A standard error changes only where the variance below is added.

**An added variance.** The rows where two policies differ decide their contrast. When the rows that weigh most at one treatment level all show the same outcome, or there are none, the curve leaves out their variance. The library meets the same fault at a longitudinal node without events, and adds a bound on the missing variance there. The new rule adds such a part too (section 2). No interval is withheld for it. With one treatment node it is added to every fit. With several nodes it is added only where it is large, over 1.3 times the SE, and the contrast then reads `experimental`. Elsewhere nothing is added ([the flag](#the-flag-with-several-treatment-nodes)).

**Two labels.** A contrast of two policies that agree on every row of the sample reads `experimental`, with the reason that no row tells them apart (section 3, item 2). A flagged contrast reads `experimental`, with the reason of section 3, item 7. No registered support row changes: both labels are set per fit.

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
- the node weight is `c_i = M_i / g_a(i)`, and also over the chance to be observed **at level a** when the outcome can be missing, for units that took another level too (section 3, item 6, says where a fit holds it). It only orders the units, and it is formed twice: with the bounded mechanism, and with the mechanism before its bound. The first is the weight that the curve holds. The second sets units under the bound apart, which would otherwise tie;
- a **follower** took the level a and then, at every later node, a treatment that has a positive chance under the policy with the larger chance of a, and its outcome is known. A unit whose event, or competing event, ended its follow-up stays a follower with that outcome, and its later factors are 1. A censored unit is none;
- the full weight of a follower is `H_i`: c_i times, at each later node, the followed policy's chance of the treatment taken over the bounded mechanism and the chance to be still observed. It is 0 for all other units;
- the prediction `P_i` is the fit's own initial outcome prediction for the unit at level a, before targeting, and from the fold that predicts the unit. With later nodes it is the sequential regression at node k under the followed policy;
- `e_ig` is H_i times the outcome residual, plus the residuals of the later nodes at their own partial weights. It is all that group g adds to the curve from node k on, with the bounded mechanism as in the curve. It is 0 for units that are not at level a.

Outcomes are read on the unit scale. Two values tie when they differ by at most 1e-9 of the larger, with no absolute tolerance. A gap of at most 1e-12 of the larger of the two chances counts as 0. Three sets of cuts are read.

1. **By node weight.** Order all units of the group by c_i, ties together, once for each of the two forms of c_i. At each cut, let m be the number of followers at or above it. The cut is hidden when their outcomes take one value, or m is 0. Its reach is `R = q d sum M_i / sum_i w_i` over the units at or above the cut.
2. **By full weight**, only when nodes remain after k, the treatment has no discrete levels, or the chance to be observed was left out of c_i. Order the followers by H_i. A cut is hidden when the m outcomes at or above it take one value. Its reach is `R = q d sum H_i / sum_i w_i` over them.
3. **By prediction.** Order the units of the group by P_i, ties together. Upward, a cut is hidden when every follower at or below it has the outcome 0. Downward, it is hidden when every follower at or above it has the outcome 1. The reach is that of set 1. Where set 2 is read, its followers are also ordered in these two ways by the outcome prediction of their last node, with the reach of set 2.

Here `q = 1 - (alpha/2)^(1/m)`, and 1 when m is 0 (`hazard_bound`), and d is the larger distance from the one value to 0 and to 1, so 1 for a binary outcome and for m of 0. Let R_g be the largest reach of all sets of group g, and z the normal quantile of the fit's alpha. The added part is formed in three steps.

1. **The credit.** A unit can sit in one group at node 1 and in another at node 2. Its contributions can then cancel in the curve. Let `t_i = sum_g sign_g e_ig` be what all groups together add for unit i, with `sign_g` the sign of the gap. Then

   `V_g = n^-2 sum_i f_i e_ig^2`, with `f_i = min(1, t_i^2 / sum_g e_ig^2)`, and 1 when the sum is 0.

   So the groups together never credit more than `n^-2 sum_i t_i^2`, which is what the curve holds.
2. **The group.** It adds `T_g = max(0, (R_g / z)^2 - V_g)`. Its variance is raised to at least `(R_g / z)^2`, and stays as it is when the curve already shows that much.
3. **The sum.** The groups of one node hold different followers, whose outcomes are independent given treatments and covariates. Their parts add as variances. A unit can be a follower at two nodes with one and the same outcome, so the nodes' totals add as standard errors. The added variance is `(sum_k sqrt(sum_{g at k} T_g))^2`.

With one node every `f_i` is 1 and the sum is plain. [hidden_variance.py](evidence/hidden_variance.py) is the reference implementation (`added`), for any alpha and any outcome in [0, 1].

**Separable effects.** A plan is a pair of levels (a_D, a_Y). The first sets the hazard of the cause counted first, D, and the second the hazard of Y among those free of D. Two plans can use the same levels in swapped roles, so the gap of the chances says nothing. The groups are formed per factor instead, and the rest of the rule is unchanged:

- One unit at one visit up to the horizon is one **trial** of factor D, or of factor Y. A **group** is a factor, the level a that it is read at, and a sign of the gap. The factor takes the place of the node.
- The **gap** of a trial is `N1 - N0`. N is the plan's weight of that factor's hazard at that visit in the risk that is reported. In the notation of `longitudinal/separable.py`, `N_Y(k) = S~(k-1) (1 - lam_D(k | a_D)) c_Y(k)` and `N_D(k) = S~(k-1) (c_D(k) - h_Y(k | a_Y) c_Y(k))`: the numerators of its two covariates, with their sign, from the targeted hazards of the curve. N is 0 when the plan reads the factor at another level, and after the horizon.
- The **mass** is `w |gap|`, for every unit and visit. The **node weight** is the mass over the chance to be in the trial at level a: `g(a) G_k(a) S(k-1 | a)`, and for Y also times `1 - lam_D(k | a)`. That is the denominator of the covariate. It is formed twice, with `g G_k` bounded and before its bound.
- A **follower** took level a and is at risk at that visit, and for Y also free of D there. Its outcome is whether the factor's event happens at that visit, so m counts trials. Censored visits are no followers. The sums of masses are still divided by the sum of w over units, not over trials.
- `P` is the initial hazard of the factor at that visit and level. `e_ig` is the sum over the unit's visits in the group of the node weight (bounded) times event less targeted hazard. Set 2 is not read, because each trial ends at its own visit.
- The groups of one factor add as variances, and the totals of the two factors add as standard errors.

The gaps times the hazards' errors are the whole first-order error of the contrast, and the signed `e_ig` sum to the hazard part of its curve (to 1e-14 on a fit of G49). Every case follows from the one definition. sep10 (Y at 1, D at 0) against sep01 has four groups of levels: each factor at each level. sep10 against static 0 has Y at 1, Y at 0, and D at 0 with only the difference of the two weights, which is small. It is not dropped, because the plans weigh the same deaths differently. A static arm in such a contrast is the pair (a, a). When no trial has a gap, as for the risk of D at the first visit under two plans with one a_D, no row tells the plans apart (T9). Two plans whose level sets are disjoint share no row, and r decides as elsewhere.

**Why this form.** q is the exact upper limit for a common chance of another outcome value after m rows without one. For followers of equal weight, R is therefore the largest error that these rows can hide at that limit, also when their chances differ. For unequal weights the true limit is the largest `sum w p` with `prod (1 - p)` of at least alpha / 2. It exceeds R by at most 22% ([bound.py](evidence-review/bound.py)): 2% to 5% for smooth weights, and 22% for one heavy row above many equal ones. So R is a chosen measure, at least .82 of the limit, and its coverage rests on the searches of section 2a.3. With m of 0 the outcome model extrapolates, and an outcome in [0, 1] can move the contrast by the whole mass. The order is by weight because the variance of a row grows with the square of its weight: the first cuts hold the rows that decide the contrast, and light rows with events cannot stand in for them. The second set exists because later weights differ too. The unlikely followers of a stochastic policy, or the followers of a part with a high later chance, may show events while the heavy followers show none. The third set exists because weights can tie, or carry no information on the risk, as with a constant treatment model in a randomized trial. Then a part of the group with a high risk shows events, and the order by weight cannot set it apart from a part that shows none. The outcome model has set them apart already: a part that shows only zeros has the lowest predictions.

What follows:

1. A hidden part alone, of equal weights, is reached by the interval even when the hidden chance is at its exact limit, because z times the group's SE is at least R. With unequal weights at least .82 of it is reached.
2. The limit theory does not change. The conditions are chances bounded away from 0, uniformly, for treatment and for being observed at every node (for a continuous treatment, bounded density ratios), bounded observation weights, a contrast whose curve has a positive variance at the fixed law, and an order that does not read the treatment taken: a function of the covariates that comes from other folds or from a class of bounded complexity. Then the masses are bounded, and a cut with m followers holds at most of order `m + log n` units, at all cuts at once. Since `m q <= log(2 / alpha)`, every reach is of order `log n / n`, and that of set 2 of order `1 / n`. The added variance is then at most of order `log^2 n / n^2`, against 1/n for the contrast. This needs no other outcome value to be possible, so it holds for a part with a structural risk of 0 too. An outcome model that overfits in sample can break the last condition. The interval is then longer, not shorter.
3. In a group with equal weights, a hidden cut of all rows raises the variance to that of about 3.5 events. A group that shows more outcomes of the rarer kind at comparable weights gets nothing.
4. A group of small mass adds almost nothing, so no threshold is needed.
5. The part carries no skewness. It is computed at the fit's alpha and stays when the interval is read at another level, as the boundary-node supplement does. A test and an interval therefore read one variance. Read at 99%, the interval of a 95% fit then reaches at least .915 of its own limit. For a fit at 90% or 80% that share is .885 or .873.

### The flag with several treatment nodes

The form of rev 15 adds T to every fit. With several nodes that is too much at ordinary laws. The largest full weights of a sample often belong to 3 to 11 followers. With a high or a low risk these followers all show the same outcome by chance, and there are many nodes, levels, signs and cuts to find such a set in. At `hazard-time-varying-multinode`, whose rows are `supported`, the SE becomes 1.3 to 1.45 times too large ([reading](registered-reading.md)). Eric chose the repair on 2026-12-29 from five forms: widen only the fits where the check fires, and mark them `experimental`.

**The rule.** Let V be the variance that the contrast reports without the added part: that of its curve, or the policy-weighted one where the fit reports that. Let T be the sum of the three steps above. The factor of a fit is `sqrt(1 + T / V)`: how much larger the SE would become. The interval need not grow by the same factor, because it also holds the normal interval of a policy-weighted variance.

- **One treatment node:** as in rev 15. T is added, whatever its size, and the label does not change.
- **Several treatment nodes:** a fit is **flagged** when its factor is over F = 1.3. A flagged fit keeps T and reads `experimental`. Any other fit adds nothing and reads what it reads without the check.

The number of nodes is the number of **treatment decisions** up to the time of the outcome. It is a property of the design and the contrast, and not of the sample. So the risk at the first visit of a longer study has one node, and so does a contrast of separable effects, which has one treatment at baseline. A design that holds one baseline treatment over all visits has one too: its later visits are identity nodes and do not count. Two regimens that differ at one decision of three have several. A decision that both plans treat alike counts as well, although one without any effect changes neither the curve nor T. That is a choice: such a decision usually does change the weights, and a rule that asked which decisions matter would read the sample or the law.

**What it does to the claims.** An unflagged fit reports the interval of the curve alone. Under the conditions of item 2 above, T / V goes to 0, so the chance of a flag goes to 0 at every fixed law, and the label costs nothing in the limit. In a finite sample there are three facts that the docs state.

1. The flag reads the outcomes, so the unflagged fits are a selected sample. Their estimates are shifted, toward the side where the heavy followers show both outcomes. At the registered laws below the shift is .4 to .55 SD, and at one of them all misses of the unflagged fits lie on one side. No equal tails are claimed, and an unflagged estimate is not free of selection bias.
2. Where most fits of a law are flagged, the few others can cover too little although the interval without T is right for all fits together. It was seen at every F of the grid, also at F = 1. There is no bound on how low it can go. The challenge built laws where 90% to 95% of the fits are flagged and the others cover .86 to .73, with every miss on one side, while the interval without T covers .94 to .97 over all fits ([trial.py](evidence-review/rev-16/trial.py), rerun with the same numbers). These laws contrast two stochastic policies over 30 to 50 treatment levels, a kind of contrast that reads `experimental` in any case.
3. Between 1 and F nothing is added. A hidden part of that size stays hidden.

Swapping event and no event (q to 1 - q) changes neither T nor V. A law with high risks is therefore covered by its mirror with low risks.

### Limits

Six limits of T are stated in the docs. Those of the flag are in section 2a.3. The count m ignores unequal observation weights. The third set is as good as the outcome model: a part that neither the weights nor the predictions set apart stays hidden, and so does a part without any row of the level when its weight does not show that. A static contrast of those rows has the same weakness. Without discrete levels a group is a sign of the difference of the two weights, only the cuts over followers are read, and an empty group cannot be seen. When two policies differ on fewer than about 25 rows, the number of those rows is itself uncertain, and the interval can be too short although the label is `supported`. Where many rows have a treatment chance under the bound of the mechanism, the interval cannot be trusted. The outcome mean of such a part rests on fewer rows than its bounded weights say, and the added part repairs only some of that. With over 25% of the rows under the default bound, 104 of 269 random laws cover under .93 and the lowest covers .70. With a bound of .025 or .05 the lowest covers .11. Today's interval is worse there (.02 and .00). Of 3,000 package fits of such laws all but 4 read `experimental` ([check](independent-plan-review-repeat-check.md)).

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
| separable effects (`Separable`), against each other or a static arm | covered: groups per factor and level, one trial a visit (section 2), T11. The label stays that of the study |
| repeated splits | the median (`median_estimates`) records no components, in the point and the longitudinal estimators alike, so its interval is untouched and no histories are combined. With several nodes it takes a label of its own (section 3, item 7), because the flags of the splits can differ, and unlike labels make the median raise. Each split's own estimates are covered as single fits. One route does record them: the mean over splits of a learned rule (`mean_over_splits`). It is covered (section 3, item 6), T11 |
| clusters, replicate weights, any `reference_df`, `curve_t_reference` | untouched: MOVER already leaves them. T4 pins it |
| observation weights | covered: the curve holds them, T3 |
| two-phase fits, stratum embedding, tilt sensitivity | each rebuilds the difference through `with_components`, so the choice is made again from the new curves, T5 |
| arm leverage correction | covered. The choice reads the arm variances that MOVER itself reads (`_arm_variance`). A fit's own arms share the difference's multiplier, so r does not move. The means of a user contrast can carry their own, T4 |
| a stopping rule's margin, `variance="policy_weighted"` | covered: both are added in the skew branch as in MOVER's, T4 |
| sensitivity bounds (`interval_reference`) | covered. **It needs a change** (section 3, item 4), T5 |
| saved results | loading runs no constructor, so a loaded result keeps the added part, the flag and the label that were saved. No compatibility is kept: a result of an older version needs a new fit to get the new rule |
| a replay at another truncation bound | the flag is formed again from the records of the replay (section 3, item 7), T14 |
| an arm with one outcome value, an estimate on its bound | untouched: the interval is withheld first |
| a constant or empty side of the rows that decide a contrast, at any node, with equal or unequal gaps and weights | covered: the added variance, T11 |
| two policies that agree on every row of the sample | the interval stays MOVER's, as today: the curve of the difference is 0 and gives no df or acceleration. The label becomes `experimental` (section 3, item 2). Without it, two policies that differ on 5 expected rows of 4,000 cover .000 in the 1% of samples without such a row, with a p-value of 1 beside `supported` ([coincide.py](evidence-review/coincide.py)), T9 |
| two stochastic policies that differ at several nodes | covered: a patient can sit in two groups whose weights cancel, T11 and the cell `two_stochastic` |
| treatment chances under the bound of the mechanism | covered: the node weights are ordered by the bounded chance and by the chance before the bound, T11. With many rows under the bound the interval stays too short (section 2) |
| several treatment nodes | the flag: T only over 1.3 times the SE, with `experimental`, T14. A held baseline treatment is one node. Longitudinal contrasts, survival contrasts at a time after the second treatment, and the mean over splits read it. Estimates without components do not |
| an estimate that sits at 0 or 1, and one whose working model is decided by rows of one outcome value (both new on main) | untouched: the library withholds that interval first, so there is no flag |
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

  **The search** ([reach.py](evidence/reach.py)): random laws with four strata, each with its own share, treatment chance (.05 to .95) and risks (.007 to .95), 1,000 to 20,000 rows, and 4,000 draws each. The policies differ one way or two ways, on one or two strata each way, from the natural course, by unequal amounts (a stochastic policy against "treat all"), or by a tilt of the odds of .2 to 5. The mechanism is known. Samples that the library withholds are left out, and so are samples in which no row tells the policies apart. Samples with an empty side are in. Laws under .93, laws under .92, and the lowest coverage, at both seeds that were run (`reach.py 4900 1` and `reach.py 4900 2`):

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

  These numbers order the zeros by cell averages. With the fit's own initial predictions and mechanism the coverage holds, over 1,000 `supported` fits each ([predictions.py](evidence-review/predictions.py)): .995 at the first law and .997 at the third. The interval is longer than the table suggests. The SE factor is 2.93 in place of 2.18, and 2.42 in place of 1.90, because an overfitted noise covariate sorts the zeros first. Five cross-fitted runs of 200 fits, with saturated, main-effects and boosted outcome models, cover .995 or 1.000.

  **A patient in two groups.** With plain squares in V and one sum over all groups, two stochastic policies can cover far less than today. Laws under .93, laws under .92 and the lowest coverage, with a known mechanism, 1,000 to 8,000 rows and 1,000 to 2,000 draws a law:

  | policies | laws | MOVER (today) | nothing added | plain squares, one sum | **new rule** |
  | --- | ---: | --- | --- | --- | --- |
  | 2 nodes and a covariate between them, any two stochastic policies | 2,498 | 604, 419, .323 | 120, 95, .385 | 0, 0, .935 | 0, 0, .936 |
  | the same, a tilt of the odds | 2,500 | 326, 193, .716 | 34, 24, .629 | 3, 2, .907 | 0, 0, .934 |
  | the same, one path has equal chance under both, seed 1 | 2,499 | 451, 324, .359 | 111, 86, .460 | 3, 3, .875 | 1, 0, .929 |
  | the same, seed 2 | 2,499 | 416, 309, .648 | 94, 72, .622 | 0, 0, .930 | 0, 0, .934 |
  | 2 nodes without a covariate, four sets | 5,434 | 878, -, .353 | 225, -, .314 | 14, -, .733 | 0, 0, .932 |
  | 3 nodes, three sets | 2,398 | 601, -, .293 | 139, -, .535 | 1, -, .913 | 0, 0, .930 |
  | 4 nodes, two sets | 410 | 136, -, .550 | 45, -, .468 | 2, -, .875 | 1, 1, .903 |

  The first four rows are [nodes_covariate.py](evidence/nodes_covariate.py), whose fits also have residuals of the node 1 regression, and the last three [nodes_search.py](evidence-review/nodes_search.py). The last weak law has about 8 rows a path. The credit does most of the work. Adding the nodes as standard errors lifts single laws (.918 to .937 at three nodes), and without it the independence claim would be false. It costs little in the median law (SE factor 1.001 to 1.026 in place of 1.000 to 1.014) and more in the tail (95% point 1.48 to 3.21 in place of 1.19 to 2.72).

  **Chances under the bound.** Ordering the node weights by one of the two chances alone can lose the added part. At one law with a bound of .05 the bounded chance gives a coverage of .942, the chance before the bound .755, and both together .942. At package fits of another the three cover .910, .960 and .960 ([orders.py](evidence-review/orders.py), [orders_package.py](evidence-review/orders_package.py)). The larger of the two reaches is never smaller than either, and nothing changes where no chance lies under the bound.

  Through the package ([pilot_two_stochastic.py](evidence/pilot_two_stochastic.py), `LTMLE`, 3,000 rows, 4,000 fits, all `experimental`): two policies that treat with chances .72 and .58, and .58 and .72, at the two nodes. MOVER covers 1.000, nothing added .682, plain squares .682 and the new rule 1.000, at less than half of MOVER's mean length. The pilot forms the added part from cell means. With regressions fitted on the noise covariates too, 1,000 of these fits cover 1.000, and .689 with plain squares ([two_stochastic_fitted.py](evidence-review/two_stochastic_fitted.py)). All these fits read `experimental` because the registered rows measured stochastic plans against a static one.

  All other package fits and searches of this section have one node where the policies part, so the repair leaves them unchanged.

  **Separable effects** ([separable.py](evidence/separable.py)): 80 random laws, 1,000 or 3,000 rows, three visits, four strata, censoring, 200 draws a law. Half of the laws have almost no events in the main stratum. Laws under .93, laws under .92, and the lowest coverage:

  | contrast, risk of | nothing added | new rule | SE factor, median and 95% point |
  | --- | --- | --- | --- |
  | sep10 against sep01, D | 31, 25, .613 | 3, 1, .900 | 1.72, 5.6 |
  | sep10 against sep01, Y | 25, 24, .555 | 1, 1, .915 | 1.64, 5.4 |
  | sep10 against static 0, D | 18, 14, .442 | 1, 0, .925 | 2.46, 18.0 |
  | sep10 against static 0, Y | 27, 22, .555 | 1, 0, .920 | 1.60, 5.3 |
  | sep01 against static 0, D | 31, 26, .613 | 2, 1, .890 | 1.65, 5.5 |
  | sep01 against static 0, Y | 26, 20, .503 | 1, 1, .900 | 2.13, 13.1 |

  The simulation error of one cell is .015. Four of the laws, the two lowest among them, were rerun with 2,200 draws: the lowest coverage is .9395. The factors are large because these laws are built to hide events. On one draw of the G49 study (4,000 rows) the part is 0 in all 17 contrasts that have a gap.

  **The cost where nothing is hidden** ([reach_cost.py](evidence/reach_cost.py), [pilot_reach_covariates.py](evidence/pilot_reach_covariates.py)). For tilts with a normal covariate the median factor on the SE is 1.000 for risks of .05 and more from 1,000 rows on (95% point 1.31 at .05 and 1,000 rows). With rare events it is not free: a tilt of x2 at a risk of .01 has a median factor of 1.98 with 1,000 rows (10 events), 1.13 with 4,000 and 1.00 with 16,000. For the two longitudinal policies below the mean factor is 1.05, and for the static pair 1.000. With 15 events in the deciding rows of the same longitudinal law, it was 1.31, at a coverage of .989. Two nearly static policies also pay: "treat all" against a rule that treats 2% of the rows, with r of .01 ([pilot_nearstatic.py](evidence/pilot_nearstatic.py)). With 4,000 rows and a risk of .02 the new interval is 1.47 times as long as MOVER's (coverage .992 against .948), and with a risk of .10 1.02 times. The docs and the changelog say so.

  **Variants that were tried.** Reading a group only as a whole covers .842 at the law of the second row. Ordering by the gap alone covers .65 to .92 at the laws with unlike parts in S. Leaving out the third set leaves 90 of the 9,749 laws under .93 in place of 27. Discounting light rows in V changes the count of weak laws little and costs length. Adding the reach without subtracting V costs up to 1.55 for a tilt with a risk of .05. A bound on the variance, `p (1 - p)` at the limit p, leaves a side of 2 to 5 rows short, because the hidden error is the risk itself.

  **Other answers do worse.** A label or a refusal when the df of the difference's curve is low misses the failures, because a hidden side leaves the df high. Withholding the interval whenever a side is constant also takes it away where the side carries 1% of the variance: 2,234 of 4,667 laws lose it in over 10% of samples ([hidden.py](evidence/hidden.py) with arguments 6000 and 1). Asking for 2 or more events on each side selects on the outcome and lowers the coverage of the samples that pass.
- **Sparse arms.** With 8 and 7 expected events the new rule covers .979 and Wald .924.
- **A strong covariate** ([strat.py](evidence/strat.py), 1,692 laws with r above .3, 6,000 draws each). The lowest coverage is .9305, and the largest one-sided miss .065. Wald reads .907 at the worst law. MOVER's lowest is .912, with a one-sided miss of .075. The hardest static contrast has 500 rows, 20% treated and about 21 events in the smaller arm: .936 against .912 for MOVER and .909 for Wald.
- **Estimates on both sides of .3.** An ATE whose r has median .334 and runs from .22 to .45 over the draws covers .9545 over 4,000 fits ([pilot.py](evidence/pilot.py)). Choosing by the sample's r does no visible harm.
- **Two longitudinal policies,** median r of .78, 3,000 rows: .963 over 4,000 fits. The misses are .013 below and .025 above. Wald has .038 above and MOVER .033.
- **Limits that do not widen with the level.** Over 400,000 random inputs with r at most .3, MOVER failed to widen on 4%, but on none of the 195,004 whose two logit SEs are under .5 ([mono.py](evidence/mono.py)). The docs keep the caveat for the rest.
- **Limits outside (-1, 1).** The new rule can pass a bound, as Wald can. MOVER cannot. It needs a contrast near a bound together with r above .3, and no law here tests that. The limit is not clipped, and the docs say so.

### How the limit of the flag was set and tested

All rules, draws and results are in [flag_search.py](evidence/flag_search.py) and its three logs. "Coverage" is that of the interval with nothing added **among the unflagged fits**. The sums equal those of `hidden_variance.py` to 1e-13. The first rule and the pass rule of the test were committed before their draws. The second rule was written after the first had been read on `fix`, so `fix` cannot confirm it. Only `test` can.

**The laws.** `fix` holds 27,247 laws with two to four nodes: the sets of the table "A patient in two groups" above, and their mirrors. `test` holds 22,118 new laws at new seeds, with kinds that `fix` does not have: a deterministic rule against a stochastic, tilted or static policy, policies that differ at node 1 alone or at node 2 alone, rules that part in 1% to 5% of the rows, two static plans with a common start, and a stochastic against a static plan. A law that looks weak is drawn again with a new stream, and only the new draws count.

**First rule: no limit passes.** Its fallback for that case was F = 1, to flag every fit with an added part. That fallback was not taken, for the reason below. The rule took the largest F of a grid from 1.02 to 2 at which (a) no law with 10% or more unflagged fits covers under .92, (b) at most 1 in 200 of them covers under .93, and (c) at other laws at most 5% of all fits miss without a flag. Clause (a) fails at every F of the grid: 2 to 8 of about 25,000 laws read .898 to .919 up to F = 1.4 ([log](evidence/flag-fix-first.log)).

**Second rule: F = 1.3.** At nearly all of those laws the interval with nothing added covers .95 to .97 over all fits, and 70% to 90% of the fits are flagged. The few that are left were picked by their outcomes. A new run with F = 1 in the grid shows it there too (5 laws under .92, lowest .889). So clause (a) of the first rule failed for a reason that no F of the grid removes, the fallback included, and it could not choose between them. The second rule reads what F does decide. It was committed after the first result and before any draw of `test`:

- (a) no law where at least half of the fits are unflagged covers under .92 (the first rule asked it of laws with 10%);
- (b) at no law more than 7% of all fits miss without a flag. This one counts misses against all fits. It measures harm over all users of a law and not the reliability of an unflagged fit: more flags lower it;
- (c) at most 1 in 200 of the laws with 10% or more unflagged fits covers under .93.

It is looser than the first rule on the rare laws, and that is its cost: the lowest coverage of (c) is a limit that the docs state. It is also looser than the words on which Eric chose this form (unflagged fits cover "about .95 or more"), which is why clause (d) was added to the test and why the result is his to accept. On `fix` ([log](evidence/flag-fix.log)):

| F | fits flagged, mean over laws | (a) lowest | (b) largest share of misses | (c) laws under .93, under .92, lowest | passes |
| ---: | ---: | ---: | ---: | --- | --- |
| 1.00 | 46% | .934 | .063 | 13, 5, .889 | yes |
| 1.05 | 26% | .932 | .067 | 15, 4, .902 | yes |
| 1.10 | 22% | .931 | .067 | 13, 5, .916 | yes |
| 1.20 | 18% | .930 | .068 | 18, 8, .898 | yes |
| **1.30** | **15%** | **.922** | **.069** | **13, 2, .911** | **yes** |
| 1.40 | 14% | .918 | .075 | 9, 6, .916 | no |
| 1.60 | 11% | .900 | .086 | 22, 5, .900 | no |

At F = 1.3 the unflagged fits cover .945 or more at 99.4% of the 25,640 laws that count, with a median of .955. That share is a screened figure: a law that read .945 or more in its first 1,000 fits was not drawn again, so some of those laws lie a little lower. The rule as built covers .932 or more at all laws, nothing added covers under .93 at 1,078 of them (lowest .341), and MOVER at 5,154 (lowest .278).

**The test on fresh draws failed.** Its pass rule was committed before the draws: (a) to (c) as above and (d) at most 1 in 100 of the laws that count covers under .94. At F = 1.3 ([log](evidence/flag-test.log)):

| clause | result | |
| --- | --- | --- |
| (a) | 1 of 18,827 laws covers .909 | **fails** |
| (b) | 4 laws of 22,118 are over 7%, three of them clearly: .071, .075, .091 | **fails** |
| (c) | 17 of 20,773 laws under .93, 8 under .92, lowest .882 | holds |
| (d) | .3% of the laws under .94; .8% under .945 | holds |

The failure stands. F was not moved, no third rule was tried on these draws, and the row went back to Eric.

What failed ([log](evidence/flag-test-failures.log)): four laws with 1,000 rows, where cells of 2 to 13 expected rows hold 38% to 85% of the variance of the contrast. Over all fits the rule as built covers .920 to .934 there, the flag .909 to .929 and MOVER .896 to .914, so no interval of the library is good at them, and the flag costs up to .012 against the rule as built ([laws.py](evidence-review/rev-17/laws.py)). T itself has 7 laws under .93 on `test`, lowest .891, where section 2a.3 found almost none. The other laws under .93 are of the second kind: nearly all fits are flagged and the interval without T is right over all fits.

**What the searches cannot say.** They count laws of a chosen grid, so no share above is a chance for a user's data. They read sums with known chances, and leave out laws where over 20% of the draws are unusable. They use n and not the rows that carry the curve in the df. No search looked for the worst law on purpose. The challenge did, and found more ([binary.py](evidence-review/rev-16/binary.py)): with 2 or 3 expected rows on the deciding path, unflagged fits cover .80 to .86 where 71% to 79% are unflagged, and the rule as built .85 to .87. At two of these laws the package withholds the interval in 65% of 480 fits and marks every other one `experimental`, so there no `supported` interval is wrong.

After the failure the same draws were also read at other limits. At F = 1.05 the lowest coverage of (a) is .930 and the largest share of misses .070, with 25% of the fits flagged. At F = 1.1 they are .913 and .085. That reading chooses nothing here. A stricter limit would need its own fresh test, and at 1.05 it flags 94% of the fits of `rule vs never` at t = 3 of `hazard-time-varying-multinode`, where the interval without T is right.

**The choice.** The plan takes F = 1.3 with its failure stated. Eric accepted this on 2026-12-29. The reasons are statistical. On fresh laws 1 in 1,200 covers under .93 and 1 in 2,600 under .92. The laws that fail (a) and (b) are weak under every interval of the library, and the docs already warn about contrasts that rest on fewer than about 25 rows. The other weak ones come from the selection, which no F removes. A smaller F repairs them only in part and marks more sound fits `experimental`. Against the interval that ships today the gain is large. Over the usable draws of the same 22,118 fresh laws, with no selection, the lowest coverage is .270 for MOVER, .887 for the flag and .891 for T on every fit, and MOVER is under .93 at 4,069 laws. These are computed intervals, and no label was simulated. `supported` has one meaning in this library: a registered study measured this kind of fit and it passed. The two studies of section 5 test that on `supported` fits.

The independent challenge disagrees. It holds that a failed test should end the claim, and that every contrast with several nodes should read `experimental` until a new rule passes a new test. Eric had that option and did not take it. The docs state the failed test and the rare low coverage (section 7).

**At the registered laws,** package fits on pilot draws of their own ([flag_probe.py](evidence/flag_probe.py)), F = 1.3:

| study, contrast | fits | flagged | SE over SD, nothing added | coverage, nothing added | coverage, rev 15 rule | SE over SD, rev 15 rule |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `hazard-time-varying-multinode`, in sample, `rule vs never`, t = 3 | 1,130 | 63% | .965 | .947 | .993 | 1.374 |
| the same, `policy vs never`, t = 3 | 1,130 | 44% | .953 | .950 | .990 | 1.214 |
| the same, seven other contrasts | 1,130 | 0% | .972 to 1.00 | .94 to .96 | the same | .973 to 1.00 |
| `mtp-policy-variance`, `pricing_ltmle_tau5`, policy-weighted | 250 | 48% | 1.054 | .980 | .992 | 1.353 |
| the same, `pricing_sdr_tau5` | 247 | 42% | 1.089 | .979 | 1.000 | 1.365 |

The interval with nothing added is right over all fits at these laws, so most flags there are false. That is what form A costs. The factor of the reading for `pricing_ltmle_tau5` (1.57) divided by the SE of the curve and so held the policy-weighted variance too. Against the reported SE it is 1.30.

### 4. What ends the row?

A red cell is diagnosed first, on its committed draws: lost fits, bias, SE against SD, and which side misses. No chance of a red gate under a correct rule is claimed: section 5 says what is known. After a confirmed shortfall:

- `rare_tilt`, `rare_tilt_down`, `small_tilt`, `thin_tilt` or `subset_pair`: no merge, and a new plan. The limit .3 is not moved after the run.
- `policy_pair` or `static_pair` only: contrasts of that route that take the new rule read `experimental` until a new row repairs them.
- `hidden_side`, `empty_side`, `graded_pair`, `two_parts`, `tied_parts`, `low_correlation`, `two_ways` or `two_stochastic`: the added variance does not do its work, so no merge and a new plan for it.
- `half_hidden` or `none_hidden`: the flag does not do its work, so no merge and a new plan. F is not moved after the run.
- `hazard-time-varying-multinode` or `mtp-policy-variance`: every required row of section 5 must pass, whichever it is. Any red one stops the merge, and the row goes back to Eric. No limit, gate or seed is changed and run again.
- The implementation finds a committed cell whose verdict turns red under the new rule: diagnose it before the study is declared. At a `supported` row a confirmed red verdict stops the merge.

## 3. Code

All in `src/cleverly/inference/influence.py` unless named.

1. **Constant** `MOVER_MAX_CORRELATION: Final = 0.3`, with the reason of section 2.
2. **The choice is computed, not stored.** Split `_mover_arms` (2860). A private `_difference_arms` keeps all its present checks. `_mover_arms` returns those arms when no row tells the policies apart. That is read from the records of item 6: no unit has a gap at any node, or, without discrete levels, the two means give every unit equal weights and equal predictions. It is not read from the variance, because a group without events has a variance near 0 too, and there the new rule must be used. If the curve of such a group is exactly 0, the new rule takes an acceleration of 0 and the df of a curve without excess kurtosis, n - 1. Otherwise `_mover_arms` returns the arms only when the two means share no row and the correlation that `_mover_interval` reads is finite and at most the constant. Sharing is read from the records of item 6: some row has a positive weight in both means. A correlation equal to the constant keeps MOVER. Without records, r alone decides, a variance of at most 1e-12 times the larger arm variance counts as no gap, and item 6 sets the label. **The label:** a difference whose records show no gap on any row reads `experimental` through `experimental_for`, whatever interval it takes, also when it is clustered. The reason says that no row of the sample tells the two policies apart, so the interval and its p-value are no evidence of no effect. A policy set against itself reads the same. The correlation uses `_default_variance` and `_arm_variance`, so it depends on no level and no null, and an interval and its test cannot read different rules. A stored field could go stale on a copy with other components.
3. **Readers.** `_takes_skew` and `_unclustered_df` accept an estimate whose `_difference_arms` exist while `_mover_arms` is `None`, beside `skew_interval`. `interval_scale` then reads `"skew_t"` with no further change.
4. **`interval_reference` (4583).** When the estimate reads the new rule, build the end point with `components=None` and `skew_interval=True`, whether or not `components` are passed. The end then keeps the rule and reads its own curve when one is given. Its added part is the one of the estimate it starts from, and is added to the square of a `std_error` that the caller computed from the end's curve. For any other estimate, the check that raises unless the end reads `"mover"` asks instead whether the end has valid `_difference_arms`. An end with valid means is never `transported`: with means that share rows, or r above the limit, it reads the new rule from its own curve. `sensitivity/_limits.py` needs no change.
5. **Words.** `_summaries.py` and `_summary/_estimates.py` choose the cause of the skew note. Add one for this case: the two means share rows, or are strongly correlated. The MOVER note stays for the contrasts that keep it.
6. **The added variance.** Reuse `hazard_bound` (`inference/node_variance.py:69`) and follow the record of `NodeVariance` beside it.
   - Each mean of a fit carries a private record: its policy's chance of each level at each node, with one shared copy of the treatments, the outcome, the mechanism before and after its bound, the chance to be observed, the observation weights, who is still followed, the outcome (time and cause) and population it is about, and the weighted residuals of the fit's own nodes. The predictions belong to the mean and not to the shared copy, because the regression at a node depends on the policy that is followed afterwards: each record holds its own prediction for every unit at each node and level that its policy can give, and that of the last node at the treatment taken. A point fit can share them. One function, `hidden_variance(record1, record0, alpha)`, computes the sum of section 2 from two records. [X352](../X352/row.md) extends it to two slopes for the log scale, so it takes the two records and forms the gaps itself.
   - `with_components` computes the sum when it records the arms, so every route that rebuilds a difference recomputes it. A copy whose `components` are replaced by other means computes it again from their records, and a copy without components has none. The two-phase rebuild, the stratum embedding and tilt sensitivity pass the record of each mean on.
   - **The chance to be observed in c_i.** It must be the one at level a for every unit of the group. The chance at the treatment that a unit took would let the order read that treatment. Where it depends on the treatment, units of the other level can then come first in one block without a follower, with a reach of their whole mass. Over 120 laws it doubles the median SE factor (4.60 against 2.32, [observed_chance.py](evidence/observed_chance.py)).
     - Point fits with discrete levels: `NuisanceEstimates.missingness[:, a]`, before its bound and from `bounded_missingness(...)`. On a policy fit its columns are the observed treatment and then the policy components, so the column is that of the followed policy's component that gives the unit level a. A declared missing treatment multiplies `treatment_observation`, and an intermediate variable multiplies `intermediate_density(level, ...)` in the same column. These are the factors that the clever covariate divides by.
     - Longitudinal fits, where node k of the followed policy is a static level or a rule: `Mechanism.censoring[k - 1][label]`, with the label of the followed policy. It is evaluated at the plan's own arm, which is a for every unit of the group.
     - Any node in `no_censoring_nodes`, and also in `no_competing_nodes` when the data eliminate competing causes: the factor is 1.
     - Every other longitudinal node: a stochastic or modified policy node, whose `censoring` entry reads the arm taken, and a declared retention (`known_censoring_nodes`, or one read beside weights), which describes the observed history. There the fit has no value at level a. The factor is **left out of c_i for all units of the group**, in both forms of the order, and set 2 is read at that node also when it is the last. The record is kept, and the label does not change. Over the same laws the lowest coverage is .940 (level a: .940, left out without set 2: .922), at a median SE factor of 2.45 against 2.32.
     - A point fit that has missing outcomes but no response model leaves the factor out in the same way.
     - `censoring_observed`, at the history taken, stays right in `H_i`, `s_k` and `e_ig`: there it belongs to the treatment that the unit took.
   - **Separable effects.** The record of a mean holds, for each factor, the level that it is read at, N and the initial hazards at that level, with one shared copy of the trials: at risk, the events, the targeted hazards and `g G_k` at every level, bounded and before the bound. `SeparableState`, `SeparableInputs` and `_covariates` hold all of these except the unbounded `g G_k`. The groups are formed from two records, one factor at a time, and no chance of a level is compared. When a contrast holds at least one plan with two different levels, both of its records take this form. [separable.py](evidence/separable.py) is the reference (`parts`).
   - **An arm difference from a direct Riesz fit** (`RieszTMLE`, rows RZ01 and RZ02). It is a static pair and takes the rule of a static pair. The representer of arm a is 0 on every unit that took another arm, so the two means share no row, and r decides. On 10 fits of the studies' laws at 2,000 and 4,000 rows r is .013 to .053: the contrast keeps MOVER and nothing is added. The label does not change.
     - Above .3 the new rule holds with the representer in place of 1 / chance, so these fits get a record too. The mass is w. The node weight is `w |alpha_a(W_i)|`, with `alpha_star` of the arm's member, which every unit has whatever arm it took. It already contains the chance to be observed when outcomes are missing. There is no version before a bound, so one order is read, and set 3 as usual.
     - A weight of the wrong sign is an estimation error. Its size orders the unit, and `e_ig` keeps the sign, as the curve does. The unit stays in the mass and stays a follower, with its outcome. So followers are found by the arm taken and an outcome that is known, and not by a positive weight.
     - On 1,590 fits of four laws with a strong covariate and 2,000 rows ([direct_riesz.py](evidence/direct_riesz.py)), median r of .34 to .55, the rule covers .962 to .980 (nothing added .942 to .965, predictions alone .957 to .970, MOVER .942 to .962). The median SE factor is 1.00 in three laws and 1.27 in the one with few events in both arms. The signed order in place of the size gives the same to .002. The parts sum to the curve to 5e-13.
   - **A calibrated propensity** (`calibrate_propensity=True`): the mechanism of the record, bounded and before its bound, is the calibrated one, because the curve holds those weights.
   - **A fold-average policy** (a tuned cap or a fitted policy with `target="fold_average"`). The estimate gives every fold 1/V, and each row is read under its own fold's map alone. The record does the same, with the weights that the curve holds:
     - The chance of level a is `r_i p_k(i)(a | i)`, with `p_k(i)` the chance under the map of the row's own fold and `r_i = W / (V W_k)`. W is the sum of w over the rows of the estimate (of the stratum, for a stratum estimate) and W_k the part of it in fold k. For a component c with the weight m_c that reads the rows S_c, it is `sum_c m_c 1(i in S_c) (W / W_c) p_c(a | i)`. This one form holds for randomized policies too, and gives today's chances when every component reads every row. The maps of other folds never enter.
     - For a dose the ratio takes the same factor, in place of `design @ policy_mixing.T`, which divides it by V.
     - r is not dropped when the folds are unequal, by size or by weight. It enters **once**, at the first node, also in the longitudinal records, which leave it out today. The later nodes take it over through `s_k` and `H_i`.
     - The mechanism, its bounds, the observation weights w and the residuals stay as they are, without r. The predictions and the chances to be observed are those of the components that read the row.
     - Whether a row tells two policies apart, or is shared by them, is read from the chances **without** r. Otherwise unequal folds alone would tell a policy from itself.
     - `fold_record`, for `cv_evaluation=True`, is right as built: w has mean one within each fold there, and the factor `n / (V n_k)` makes the shares equal.

     Check of a record: the signed `e_ig` of a contrast, with one residual for both policies, sum to the residual part of its curve. With r they do to 1e-15, on a point fit of levels, one of a dose and a longitudinal node, and as built they miss by .3 to 4.0 ([fold_weights.py](evidence/fold_weights.py)). The added variance moves: from 0 to 3.86e-6 for the levels, from 3.28e-6 to 1.95e-5 for the dose, and from 1.74e-6 to 3.53e-6 at the longitudinal node, on curve variances of 2.9e-5, 2.6e-5 and 2.9e-5.
   - **The mean over splits of a learned rule.** Each averaged mean keeps the records of all splits, in order. The added variance of the difference is `(mean over splits of sqrt(T_m))^2`, with T_m the sum of section 2 for split m, because the hidden errors of the splits share their rows and an average of errors is at most the average of their sizes. Two means share rows when they do in any split, and no row tells them apart when that holds in every split. Without a record in some split there is none. Over 100 laws with 5 splits the lowest coverage is .946, against .631 with nothing added ([mean_over_splits.py](evidence/mean_over_splits.py)). The record of the first split alone must not stand for all.
   - The difference holds the curve's variance and the added variance as two parts. MOVER, the acceleration and the df read the curve alone, and r reads what `implied_correlation` reads today. The new rule reads the sum, with the leverage multiplier on the curve's part only. `variance` holds the curve's part, and `std_error` is the root of the sum whenever the estimate reads the new rule. `variance_source` names it, and `to_dict` gives both parts, as for a boundary node.
   - An estimate that already carries the boundary-node supplement bounds some of the same outcomes twice. It takes the larger of the two parts and not their sum.
   - **Bands.** The half-width reads the sum. The critical value standardizes each curve by the curve's own SE, as it already does for the switched variance. With the sum there, one wide member would lower the critical value of all the others.
   - **Covariance.** `estimate_covariance` promises a diagonal that agrees with each reported SE. The part is added to the diagonal, after the leverage scaling, so the diagonal is the square of `std_error`. A contrast that reads MOVER adds nothing. The entries off the diagonal stay the curves', and the docstring says that the part is not shared between contrasts. A contrast of two such contrasts carries no added part (section 1).
   - A bootstrap cannot see this variance. A studentized band divides each replicate by the SE of its own curve, without the added part, and its half-width reads the reported SE, which holds the part. A contrast with an added part takes the note that `BOUNDARY_NODE_BOOTSTRAP_NOTE` gives today, reworded for both cases.
   - A difference whose means carry no record reads `experimental` through `experimental_for`, with the reason that the check could not be made. The implementation lists such routes, and none may be a `supported` one.
7. **The flag.** A constant `HIDDEN_FLAG: Final = 1.3` beside `MOVER_MAX_CORRELATION`, with the reason of section 2.
   - `__post_init__` computes T as now. The record counts the treatment decisions: its nodes without the identity nodes of a held design (`is_held_node`), which it holds too today. When there is one, or the record is one of separable effects, `_added` is T, as built. Otherwise `_added` is T when `sqrt(1 + T / variance) > HIDDEN_FLAG` (with a relative tolerance of 1e-9), and 0 when not. `variance` is what `std_error` reads without the part, so it holds the policy-weighted variance where the fit reports that. When it is not positive, a positive T flags the fit.
   - A private field `_hidden` keeps T, also when nothing is added. The study and the tests read it. No public output shows it.
   - A flagged estimate takes `experimental_for`, as the two reasons above it do, so both ways of the function that keep the earlier reason stay. The reason, for a user: "Few of the rows that decide this contrast show both outcomes, so its standard error was raised by a bound. With several treatment times that interval has no coverage evidence." The words can change in review. The facts cannot: why it is wide, and that no coverage is claimed.
   - **Two records, never one.** An estimate holds its ordinary support, without the flag, and beside it the flag with its reason. What a user reads as `support` is formed from both. Every function that combines, compares or copies supports reads the ordinary record, and decides the flag by itself:

     | route | ordinary record | flag |
     | --- | --- | --- |
     | `replace`, a replay at another bound, other components, the return to the fitted bound | as today | formed again from the estimate's own records |
     | a contrast of a contrast, or a transform (`_derived_support`, `smooth_contrast`) | combined as today | set when an input is flagged. The new estimate holds no added part, as in section 1, and says so |
     | the same on a repeated fit (`median_derived`) | each split combined, then the median, with the equality check of today | set when an input's median is flagged |
     | `median_estimates` | as today | the median of the splits' factors, below. It travels with every copy of the median and is formed again only when splits are combined again |
     | the splits of a repeated fit under its report (`carry_support`, `as_reported`) | as today | the split's own. The flag of the median is not copied down |
     | a band, and a band over fewer members (`study.py`, the engine's and the bootstrap one) | the band's own conditions and those of its members | set when a member that is **in** the band is flagged |
     | checks that run after the median (target, width, few events) | change this record alone | stays |

     A withheld interval has no flag, and a status that withholds wins before the splits are combined.
   - T minus an existing boundary-node supplement, as built, is what the flag reads, against the reported variance that holds the supplement.
   - **Mean over splits:** T is `(mean over splits of sqrt(T_m))^2` as in item 6, and the flag is read once, on that T and the reported variance. The splits are not flagged one by one, so the constructor of a split must leave the label open there.
   - **Median over splits** (`median_estimates`): the draws are combined on their support without the flag. The equality check on all other reasons stays. The median is flagged when the median of the splits' factors is over F, with the tolerance used once, on that median. It then reads `experimental`. Its variance holds no added part, today and after this change, so it has a reason of its own: "In at least half of the splits few of the rows that decide this contrast show both outcomes. The interval does not allow for that." The median and not "any split" is read, so that more splits do not mean more flags. With one node nothing changes. **This leaves a gap that this row does not close:** a flagged median is labelled and not widened. At `two_stochastic` with three splits 398 of 400 medians are flagged and .655 cover, where the first split alone covers 1.000 ([median.py](evidence-review/rev-17/median.py)). At one node the median at `hidden_side` covers .82 on 200 fits, all `experimental` ([script](evidence/median_one_node.py)). A median that holds the part needs its own search and study: [X384](../X384/scope.md).
   - **Bound ends** (`interval_reference`, item 4): an end takes the added part and the label of the estimate it starts from. Its flag is not decided again. The limits of one analysis then use one rule.
   - **Another level.** T is computed at the fit's alpha and the flag with it. Neither moves when the interval is read at another level.
   - **A band** with a flagged member carries that member's label, by the rule that bands already follow for labelled intervals.
   - `experimental` on one contrast says nothing about the two means or the other contrasts of the fit.
8. **Docstrings** of `components`, `interval_scale`, `effective_df`, `with_components`, `mover_ci` and `ci`.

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
| T8 the choice | built curves without a shared row, with r of .29, of .3 exactly, of the next number above .3, and of .31; the same with one shared row and r of .1; and mutations that delete either test, reverse the comparison, or read one arm's variance twice | the guard is wrong |
| T9 no row tells the policies apart | two policies that differ only on a level that the sample does not show: MOVER's limits, and `experimental` with the reason. The same with clusters, and with a tilt of odds 1 + 1e-13. One row in S: the new rule. S with 40 rows and no event on either side, with fitted risks of exactly 0 and near 0: the new rule with a positive added part, not MOVER. Mutations: read the branch from the variance; drop the label | the label says `supported` beside a p-value of 1, or a side without events reads MOVER |
| T10 live choice | `replace(e, components=None)` restores the identity interval, and replaced components are read again. The added part is then that of the new means, or none | the choice is stored |
| T11 added variance | the sum against a hand formula, on each route of item 6: a constant side, its mirror with only events, an empty side, m of 1 to 6, two directions, three levels, observation weights, missing outcomes, and an alpha of .10. An outcome constant at .3, and one with the values .2 and .3, are tests of the helper alone, because a point fit of a fractional outcome never takes MOVER. Light rows with events beside heavy rows without: by the gap (a stochastic policy) by the weight (two parts of S with unlike chances), and by the prediction alone (two parts with one chance, one with only events, and the mirror). Two means of different times, which add nothing and keep `experimental` with the reason. Two regimens with an empty side at node 1; two that share a stochastic node 2 whose unlikely followers show the events, and the same with equal full weights, where only the last node's prediction sets the followers apart; two stochastic regimens that differ at both nodes; and a survival contrast whose events end follow-up at node 1. The cancelling path: policies (.8, .2) and (.4, .4), chances .5, 100 rows on each path and 50 events on (1, 1) alone. The expected value is worked out from the path weights by hand: the weight of that path is 0 in the curve, its residuals give no credit, and the added variance is 8.179e-5, against 4.082e-5 with plain squares and one sum. A fit with a residual of the node 1 regression. Two parts of S under a bound of .05 with unequal gaps: 600 rows with chance .04, gap 1 and 24 followers without an event, and 500 rows with chance .004, gap .2 and two followers, one with the event, of 6,000 rows. The largest reach must be `(1 - .025^(1/24)) 600 / 6000 = .01424736`. Weights of 1e-9 and 9e-9, which must not tie. Missing outcomes with a chance to be observed that depends on the treatment, at a point fit, a static or rule node, and a stochastic last node whose factor is left out. A mean over splits against the splits' own parts. Separable effects: 400 rows, no covariate, two visits, treatment chance .5, nobody censored. Of 200 treated, 10 have D at each visit and none has Y. Of 200 untreated, 20 have D and 18 Y at visit 1, then 12 and 15. The order counts D first. For the risk of Y by visit 2, (D 0, Y 1) against (D 1, Y 0) has a difference of -.176, a curve variance of 7.7353e-4 and an added variance of 7.795650e-5. Against static 0 the difference is -.165, the curve variance 6.88875e-4 and the added variance the same. By hand: the deciding cut is visit 1 of Y at level 1, with a mass of .9 and 190 trials, so it is `(.9 (1 - .025^(1/190)) / z)^2`. A cross-fitted `tied_parts` fixture that reads the fit's own fold predictions, with the selected cuts, V and the added SE against the reference. More outcomes of the other kind among the heavy rows remove the part. `ci`, `pvalue` and `std_error` agree with it, and r does not move. A fold-average policy: 1,200 rows in folds of 300, 400 and 500, chance 1/2 of each of two levels, half of each fold at each level. The policy keeps the treatment in folds 1 and 3 and sets it to 0 in fold 2, against always 0. Level 1 has 20 events, all in fold 2. The deciding cut is fold 1 at level 1: 150 followers and a mass of `300 (4/3) / 2 = 200` of 1,200, so `(R / z)^2 = (hazard_bound(150) 200 / 1200 / z)^2 = 4.267261e-6`, less the group's `V_g`. The record as built adds 0. A direct Riesz arm difference: on the fits of RZ01 and RZ02 the interval stays MOVER's and the label stays; a built record with r above .3, one follower of negative weight that shows the only event, and the heavy followers without one: the negative weight counts as an event in every cut that holds it. Mutations: drop followers of negative weight; use the maps of all folds; leave out r; apply r at every node; form the groups of two separable plans from the chances of the levels, which adds 0; read the chance to be observed at the treatment taken; drop set 2 where it is left out; keep the first split's record alone; drop the factor f; form f from the outcome weights alone; add the nodes as variances; leave out the order by the bounded chance, or the one by the chance before the bound; use cell averages for the predictions; drop one sign, read all rows, use the observed level only, read each group as a whole, order by the gap, leave out V, leave out the third set or either of its directions, order the followers by the prediction of node k, leave out the share `s`, leave out the second set of cuts, drop the units whose event ended follow-up, add it to a contrast that reads MOVER | a route skips the term, or reads the wrong rows |
| T12 bands and covariance | four contrasts, three of them with an added part: the critical value equals that of the four curves alone, the fourth member's limits do not move, and each half-width is the critical value times `std_error`. The diagonal of `covariance()` equals each `std_error` squared | the band standardizes by the summed SE, or the matrix loses the part |
| T13 both supplements | an estimate with a boundary node and a hidden side takes the larger part, not the sum | the same outcomes are bounded twice |
| T14 the flag | records with two nodes and a T worked out by hand. With V set so that the factor is 1.3 exactly, nothing is added, and nothing at 1.3 (1 + 5e-10) either. At 1.3 (1 + 2e-9) the part is added, and the label and the reason are set. The same record cut to one node keeps T at any factor and its label. A separable contrast is as before. Two regimens that part at node 1 only of two read the flag. A held baseline treatment over three visits keeps the rule for one node. With `variance="policy_weighted"` a factor of 1.4 against the curve and 1.2 against the reported variance is not flagged. A mean over splits where one split alone is over the limit and the mean is not. An end at a strength over 0 whose own factor would fall on the other side of the limit keeps the part and the label. A fit read at 99% keeps both. A repeated fit with factors 1.2175 and 1.347 returns a median, unflagged, and raises when the flags are left in the supports. One with both over F is flagged with the median's reason and the same interval as before. Twice that contrast, by `result.contrast()`, returns one `experimental` result and does not raise. A median that is flagged does not flag a split that is not. A band narrowed to its unflagged members loses the flag's reason and keeps its critical value and its own conditions, for the engine's band and the bootstrap one. The user text of a flagged median says that nothing was added. A split without an interval withholds the median before any flag is read. Splits with another difference in their supports still raise. A fit with a flag that is replayed at a bound where the factor is under F loses part, reason and label, and one that crosses the other way gains them. Save and load in one version keeps all fields on both sides. A band with one flagged member carries `experimental`, and the interval of an unflagged member does not move. An unflagged fit equals, in every field, the fit with the check removed, but for `_hidden`. Mutations: compare T / V with F; use the curve's variance; flag at one node; drop the label; drop the part and keep the label; decide the flag again at an end; count the identity nodes; keep the flag's reason on a replay; combine the supports that are shown; copy the median's flag to the splits | the flag reads the wrong variance, node count or side, or part and label come apart |

`test_asymmetric_default.py::test_a_p_value_below_alpha_always_means_outside` asserts that some MOVER limits turn. Its 40 fixtures have r of .968 to .987, so they will read the new rule, whose limits never turn. Rebuild that witness on `mover_ci`. Other shared tests that pin `"mover"` change only where the means share rows or r exceeds .3, and the PR lists each one.

## 5. Study

Three studies are declared, each before its run and with fresh seeds: `correlated-contrast-interval`, whose run at `d68f6ab2` read a rule that no longer ships, and the two registered studies that turned red.

### What a flag does to a gate

A contrast with several nodes has two kinds of fits, so one row per cell no longer says enough. The studies read these rows from the same fits:

| row | what it reads | gate |
| --- | --- | --- |
| `<cell>` | the SE and the interval **without T**, on every fit | where it is a positive row: the cell's gates as today (bias, SE over SD, efficiency, root-n rate, slope, coverage, controls) |
| `<cell>__reported` | the interval that the user gets, on every fit | the 99% Clopper-Pearson lower end is at least .92 |
| `<cell>__length` | the reported SE over the SE without T, mean over every fit | the 99% upper end is at most the limit of the cell, below |
| `<cell>__supported` | the reported interval of the fits that read `supported`, over those fits alone | the 99% lower end is at least .92, on at least 2,000 such fits. Fewer fail the row |
| `<cell>__unflagged` | the same over the unflagged fits, where every fit of the cell reads `experimental` for another reason | as `__supported` |
| `<cell>__parts` | the first 200 fits, against a second implementation kept with the study (a port of [hidden_variance.py](evidence/hidden_variance.py), which shares no code with the library) | on each fit, to 1e-8 relative: T, the part that was **applied** (T, or 0 when not flagged), the reported SE and both ends of the interval. The flag, the reason and the label too. For a contrast with one node: the part without flag and reason |

- **What is given up.** As registered, the gates of the two red studies read the interval that a user gets. For the contrasts that can be flagged these checks no longer bind it:

  | check of today | study | what it reads now | the reported interval on the pilots |
  | --- | --- | --- | --- |
  | SE over SD in .93 to 1.07, and under 1.20 at the primary scenarios | hazard | the SE without T | 1.16 to 1.33: fails 1.07 |
  | upper limits on coverage, pointwise and for the band | hazard | the interval and the band without T | .983 to .985 pointwise. The old limit is .98 |
  | efficiency and the slope of the SE | hazard | the SE without T | not read |
  | 99% lower end of SE over SD at most 1.25, and the reading "calibrated" under 1.07 | mtp | the option's SE without T | 1.29 to 1.30: may pass or fail 1.25 |
  | 99% upper end of coverage reaches .95 | mtp | the option's normal interval without T | not read |

  The studies print the old verdict on the reported interval beside each new one, and the method pages say that the reported interval of such a contrast is too long on average. No claim of a calibrated length is made for it.
- **Why the first row reads every fit.** The SE without T is what a `supported` fit reports. Whether it is the right size is a question about the estimator's sampling distribution, and only the full set of fits shows that distribution. The other fits are picked by their outcomes, so the SD of their estimates is not the SD of the estimator.
- **Which row can fail when another passes.** The first and `__reported` cannot see how long the flagged intervals are, so `__length` limits it and `__parts` checks each number. None of these can see misses that gather in the fits a user trusts, so `__supported` reads those alone. `__reported` holds the first row's interval on every fit. Where the first row is a positive one with the floor of .92, `__reported` therefore cannot fail alone, and it is printed for the reader. It decides at `half_hidden`, `two_stochastic` and the primary scenarios.
- **Bands.** For a study with a simultaneous band the row reads three things: the band without T with the gates of today, the reported band with the floor alone, and the bands that read `supported` over themselves, with the floor and 2,000 bands.
- **Printed without a verdict:** the share of flagged fits; for the `supported` fits the mean SE over the SD and over the root mean squared error, the mean shift in SDs and the misses on each side; for the flagged fits the coverage with and without T. On the pilots the SE of the unflagged fits is 1.05 to 1.29 times their SD and .96 to 1.17 times their root mean squared error. At `rule vs never` all their misses are on one side (.041 and 0). The band of .93 to 1.07 would fail for the unflagged fits at three of four contrasts, so no such claim is made.
- A lost or withheld fit is a miss in the first two rows. It has no label, so it is in no conditional row, and the count of such fits is printed.
- **Every gated row must pass** for the row of the support table to stay. No row makes up for another.

### `correlated-contrast-interval`

Gated. New seeds, each cell its own stream.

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
| `two_stochastic` | `LTMLE` in sample, two binary nodes with fitted chances .2 and .3. One policy treats with chances .72 and .58, the other with .58 and .72, so the path (1, 1) has one chance under both. Risks .56, .0007, .0016 and .22 on the paths 00, 01, 10 and 11 | 3,000 | a patient in two groups whose weights cancel |
| `half_hidden` | `LTMLE` in sample, a trial with two binary nodes and chances .3 and .2. One policy treats with chances .3 and .3, the other with .7 and .5. Risks .007, .004, .001 and .006 on the paths 00, 01, 10 and 11 | 3,000 | the flag where T is needed: it fires in about 4 fits of 10 |
| `none_hidden` | the same with three nodes and chances .7. The policies treat with (.7, .6, .9) and (.3, .7, .4). Risks .005, .164, .004, .018, .001, .031, .039 and .03 on the paths 000 to 111 | 3,000 | the flag where T is not needed: a limit on how often it fires |

**Nuisances.** Correct parametric models, except that `policy_pair` fits a linear model to the bounded node 1 regression, with a correct treatment model. The rule reads the reported curve and no learner, so no adaptive arm is claimed.

**Gates,** on 4,000 fits per cell, on 20,000 for `thin_tilt` (rev 20), and on 4,000 for the primary. A lost or withheld fit is a miss.

- The four cells with several nodes read these rows. A dash means that the row is not read.

  | cell | first row, nothing added | `__reported` | `__length`, limit | `__unflagged` | `__parts` |
  | --- | --- | --- | --- | --- | --- |
  | `policy_pair` | positive: coverage and tail gates as below | printed | 1.10 | floor | exact |
  | `none_hidden` | positive: coverage and tail gates as below | printed | 1.25 | floor | exact |
  | `half_hidden` | **control: must fail the floor** | floor | - | floor | exact |
  | `two_stochastic` | **control: must fail the floor** | floor | - | - (about 1% of the fits are unflagged) | exact |

  The last two are built to hide a part, so a long interval is right there and has no limit.
- `none_hidden`: the 99% upper end of the share of flagged fits is at most .45. A reach that is 1.25 times too large flags 62% of the fits and fails. This is the length limit at a law without a hidden part that rev 15 did not have.
- Coverage: the 99% Clopper-Pearson interval lies within [.92, .98]. The count passes from .931 to .97375.
- Tails: each side's 99% lower end is at most .040. A side passes up to .04825.
- `hidden_side`, `empty_side`, `graded_pair`, `two_parts`, `tied_parts`, `low_correlation` and `two_stochastic`: the coverage floor alone, a 99% lower end of at least .92. The bound makes these intervals too wide by design, so a ceiling or a tail gate says nothing there. Control on the same draws: the rule with nothing added fails the floor. At `low_correlation` MOVER fails it too. At `two_stochastic` the added variance with plain squares and one sum fails it as well.
- The two length gates of the added part read the mean over fits of the ratio of the two lengths, not the ratio of the two means (rev 15). The predictions below are of that statistic.
- A lost fit counts as a miss of coverage and of each tail, and never as a miss of a control. A kept fit of a control cell that does not take the new rule stops the reading (rev 15).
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
| `two_stochastic` | 1.000 | under .001 each | over .999 | nothing added .682, and plain squares .682: each fails with chance over .999 |
| `half_hidden` | reported 1.000, unflagged 1.000 | none | over .999 | nothing added .820: fails with chance over .999. Flagged share .43 |
| `none_hidden` | reported .975, unflagged .967 | none | over .99 | share flagged .275, and .615 with the wide reach, which fails with chance over .999 |

The last two rows come from 738 and 1,000 package fits ([flag_cells.py](evidence/flag_cells.py)). All four cells with several nodes read `experimental` for another reason too (stochastic plans or known densities), so they test the flag and not the label `supported`. The two studies below test that. The first three rows come from 200,000 numpy draws ([size.py](evidence/size.py)), whose estimate and SE equal the package's to four decimals on the fits compared. The others come from 4,000 package fits each ([pilot_reach_covariates.py](evidence/pilot_reach_covariates.py) for `policy_pair` and `static_pair`, [pilot_added_cells.py](evidence/pilot_added_cells.py) for `thin_tilt`, [pilot_ties.py](evidence/pilot_ties.py) for `tied_parts`, [pilot_two_stochastic.py](evidence/pilot_two_stochastic.py) for `two_stochastic`, [pilot_reach.py](evidence/pilot_reach.py) for the rest). The chances in the table are per cell, and no joint chance is claimed. The coverage gates of the nine cells whose interval holds almost no T pass together with a chance over .999 at the printed values. For `none_hidden` the first row reads the interval without T, whose pilot values are .966 in all, .016 below and .018 above. On 10,000 pilot fits `thin_tilt` covers .974 and not the .964 of the table, so at 4,000 its ceiling would pass with a chance of about one half. The limit stays, and 20,000 fits decide it (rev 20). Before the declaration the builder resamples the pilots by fit, with lost fits, labels, tails, lengths and controls, and prints the joint chance of the whole study in its design test.

**Comparator.** None is known for this rule on a TMLE curve. The truths are exact or by quadrature.

**Budget.** Under 3 core-hours. For the reading of a red cell, see section 2a.4.

### The two red studies, declared again

`hazard-time-varying-multinode` and `mtp-policy-variance` were registered with an interval that no longer ships for some of their contrasts. Under rev 15 they were red. Under this rule their reported SEs change again. So the reason for the reruns is *invalidated*, and the results at hand are not read a second time: the declaration, with new seeds and the rows above, is committed before the first draw, and the verdict comes from the new draws alone. Laws, learners, sizes, replicate counts and today's margins stay. For the contrasts that can be flagged the gates of today read another SE than the user gets, and new rows read what the user gets. The declaration says so in its first paragraph, with the results under rev 15 and the reported SE over the SD that would still fail.

| study | contrast | first row, pilot: SE over SD, coverage | flagged | reported coverage | unflagged coverage, misses below and above |
| --- | --- | --- | ---: | ---: | --- |
| `hazard-time-varying-multinode` | `rule vs never`, t = 3, in sample | .965, .947 | 63% | .983 | .959; .041 and .000 |
| | `policy vs never`, t = 3, in sample | .953, .950 | 44% | .985 | .976; .019 and .005 |
| | `policy vs never`, t = 3, cross-fitted (200 fits) | 1.074, .970 | 49% | .985 | .971; .029 and .000 |
| `mtp-policy-variance` | `pricing_ltmle_tau5`, option | 1.054, .980 | 48% | .992 | .985; .008 and .008 |
| | `pricing_sdr_tau5`, option | 1.089, .979 | 42% | .996 | .993; .000 and .007 |
| | `boundaries_ltmle_p4`, option (62 fits) | 1.07, .952 | 2% | .952 | .951; .016 and .033 |

- **`hazard-time-varying-multinode`** (seeds 20261902 and 2026190201 are spent). All rows are read at the calibration cells `multinode_rule`, `multinode_policy` and `crossfit_policy` (15,600 fits each). Limits of `__length`: 1.50, 1.35 and 1.40, against pilot means of 1.39, 1.24 and 1.26. The primary `rule` and `policy` contrasts at t = 3 (2,400 fits each) have the law and size of the calibration cells. They read the first row and `__reported`, and print the rest, because 880 `supported` fits are too few for the floor. The other primary contrasts, the ladder `multinode_policy` and the contrasts of the wrong-model cells read the first row and print their flagged share. `simultaneous_coverage` reads the bands as above. In 200 pilot bands of the challenge 67 would read `supported`, so about 5,200 of 15,600 are expected. With T on every member 65 of the 67 cover, which bounds the figure for the flag from above. That floor is a required row like the others.
- **`mtp-policy-variance`** (seeds 20265005 and 2026500501 are spent). `pricing_sdr_tau5__ate__option` reads all rows (6,000 fits). `pricing_ltmle_tau5__ate__option` reads `experimental` on every fit for another reason (its submodel is not that of row G39.ltmle.tau5), so it reads `__unflagged` and licenses no label. `boundaries_{ltmle,sdr}_p4__ate__option` (3,600 fits) read all rows. Limits of `__length`: 1.35 for the two pricing contrasts (pilot 1.24 and 1.22) and 1.10 for the boundary ones (pilot 1.01 on 62 fits of `ltmle`). Three intervals are kept apart, by the formulas of today:
  - the **option normal**, from the option's SE without T. The clause on the SE (the 99% lower end between .93 and 1.25), the nominal clause on coverage and the controls `__inflated_se_control`, `__shrunken_se_control` and `__coverage_floor_control` read it;
  - the **Wald control**, from the SE of the curve without T, unchanged. Its coverage must stay under .95;
  - the **reported** interval of the fit, for `__reported`, `__length`, `__supported`, `__unflagged` and `__parts`.

  The contrasts of `pricing_*_tau2` and of `policy_calibration` have several nodes too and read the same three. They print their flagged share, which is near 0 on the scan, and have no conditional row. The pilot figures of this table are of the interval without T that the library shows, and not of the option normal. The factors 1.16 to 1.18 that the [reading](registered-reading.md) lists for the `p4` contrasts are the policy-weighted variance over the curve's, which the study already holds.
- **Chance to pass.** The conditional floor needs a true coverage of about .94. With 2,000 fits it passes with a chance of .998 at .95 and .82 at .94, and with 5,700 fits with over .999 at both. The expected counts of `supported` fits are 5,700, 8,800 and 8,000 at the hazard cells and 3,400 at `pricing_sdr_tau5`. The pilots give .959, .976, .971 and .993, on 415, 636, 103 and 144 fits, so only the first two are known to better than .01. The boundary contrasts read .951 on 61 fits, and 3,500 expected. No joint chance is claimed for the two studies. The first rows read what the committed runs read: SE over SD of .994, .976 and .984 at the three hazard cells on 15,600 fits, so the 1.074 of the cross-fitted pilot is the noise of 200 fits. The builder computes the joint chance in each design test, from a pilot of at least 1,000 fits for each cell with a conditional row, before the declaration. Rev 20: the first rows are resampled from all fits of the same law, size, learner and estimand, the committed ones included, because the interval without T is the committed one. `boundaries_*_p4` use the pilot fits that exist, with their number named. A lost fit counts in the slopes as in the registered reading: the slope of the survivors, then the accounting of the lost ones.
- **Budget.** `hazard-time-varying-multinode` 17 to 25 core-hours. `mtp-policy-variance` at least 16 core-hours by its last log, which leaves out a phase that was resumed: the builder smokes each phase and puts the figure in the brief before the run. Rev 20: about 45 and 264 core-hours by the pilots' timings. Both run complete.
- Each declaration takes the design review of `guide/studies.md` before its run.

### The other registered studies

One stored or refitted fit was read for each of 1,237 contrast groups that record components. In 326 of them r exceeds .3, over 30 studies ([list](evidence/committed-correlations.csv)).

- Classification: *stands*. The new interval contains Wald on every sample, so a study recorded with Wald limits keeps its coverage floor.
- The ceilings, the length gates, the power and rejection gates, and any study recorded with MOVER limits need a check. 22 power or rejection groups in six studies have r above .3 (`deterministic-regimes`, `hazard-mtp`, `incremental-interventions`, `longitudinal-mtp`, `policy-point-mtp`, `stochastic-regimes`). The implementation extends `tests/studies/evidence/asymmetric_audit.py` and `asymmetric_refit.py`, which recompute MOVER today, to the new rule. It then recomputes the limits from the committed estimate, SE, acceleration and df, and reads each verdict again. `tests/unit/_inference_status_support.py:267` rebuilds the expected interval by scale and changes too.
- The groups with r at most .3 whose means share rows also change rule. The list above does not hold them, and the implementation finds them with the same reader.
- **With several nodes** the reading uses the rule of this revision: a group's SE and interval are those of the flag. The probes of the reading predict:

  | group | mean factor, rev 15 | verdict turns at | with the flag |
  | --- | ---: | ---: | --- |
  | `vector-mtp`, `longitudinal_vector_classifier` | 1.02 (20 draws) | 1.075 | 1.004 on 100 draws, 1 flagged: stands |
  | `hazard-mtp`, `gaussian_classifier` at t = 1 | 1.09 | 1.16 | one node, so as in rev 15: stands |
  | `long-horizon-categorical-ltmle` and `long-horizon-sdr`, `mix vs mixlast` and `respond vs low` | 1.09 to 1.15 | 1.10 to 1.17 | 1.06 for `mix vs mixlast` on 24 draws of the first study, 17% flagged. That is under every limit, but close, so the refit decides |
  | `mtp-pricing`, `price_down` at five nodes | 1.37 | 1.22 | red today for other reasons, and stays red |

  These gates are not declared again. They read the reported SE of every fit, as they were registered, on their committed draws. A verdict that turns is red and goes to section 2a.4.
- **Refits for the added variance.** It only widens, so coverage floors stand, but it cannot be recomputed from committed columns. No group is left out by a count of expected events: a group can expect 100 events in light rows and 2 in the heavy ones. Instead each group was judged by its study's own rule at an endless width ([audit_groups.py](evidence/audit_groups.py)). A group whose verdict stands even there needs no refit. Judged were the 331 groups with r above .3 and 218 with a lower r whose name says that a policy is not static. The verdict can turn at 97 of the 549, in 35 studies ([list](evidence/audit-groups.csv)): 82 calibration groups, 13 power groups and 2 comparisons in `mtp-pricing`. Most need an interval 10% to 25% wider on every fit.
  - The added part only widens, about one estimate. So it can change only a replicate that misses (coverage) or that rejects (power and rejection gates). First the new rule without the added part is recomputed from the committed columns for every replicate of the 97 groups. Where a column is missing, all replicates of the group are refitted.
  - Coverage gates: every replicate that still misses is refitted, about 5% of a group. This is exact, and a prefix of the replicates is not: a gate can turn on one replicate of 4,000.
  - Power and rejection gates: the replicates that still reject are refitted. It stops early only when the verdict stands even if every one not yet refitted turns.
  - Length and SE gates: all replicates are refitted.
  - `asymmetric_refit.py` finds a replicate by its key. It gains a filter by replicate in place of the first k.
  - The script reads coverage and rejections. A gate that reads the SE itself, such as the ratio of the mean SE to the SD, or a length, is found by the implementation before any library code, and its groups join the list.
  - The committed files hold no records of shared rows, so the 218 groups with a low r are open until the refit run. It decides them by the record of a refitted replicate, and the code does not wait for that. One replicate with a shared row settles that the group takes the new rule. One without does not settle the opposite where a plan reads covariates or is stochastic, so such a group is read on 20 replicates. No verdict waits on this for the groups that cannot turn at an endless width, unless their committed rows were written with MOVER's limits. For them it only decides the note in `recorded-before.md`.
  - A verdict that turns red at a `supported` row stops the merge (section 2a.4).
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
| support label | a contrast that no row can tell apart reads `experimental`, T9. A flagged contrast too, T14 |
| simultaneous bands | supported, symmetric on their own scale, as today. The half-width reads the sum and the critical value the curves alone, T12. The nesting table in the docs gains the case. A boundary-node estimate keeps its refusal |
| `covariance()` | supported: the part is added to the diagonal, T12. A boundary-node estimate keeps its refusal |
| coverage studies (`CoverageStudy`) | unchanged: they read `ci` |

## 7. Docs

- `docs/technical-reference/inference.md`: "Small-sample scale" (the two rules and why), the widening caveat, and the band nesting table.
- The same page: line 172, which says the arms of a difference are nearly uncorrelated on the registered laws, and the added variance, with its link to the boundary-node supplement.
- `docs/user-guide/inference.md`: the `interval_scale` words, and why a contrast of two policies can have a wide interval when few of the rows where they differ had the event, why a contrast that rests on fewer than about 25 rows should not be trusted, and what it means when no row tells two policies apart.
- `method-evidence/asymmetric-wald-intervals.md`: the limits table, on MOVER's scope and on a correlation near 1.
- `longitudinal-tmle.md:2523`, and the study pages that say a policy contrast takes MOVER: `stochastic-categorical-longitudinal-tmle.md`, `cross-fitted-weighted-end-of-study-longitudinal-tmle.md` and `mtp-density-tails.md`. The shared **Recorded before** text on MOVER as well.
- `docs/technical-reference/point-treatment-tmle.md`, `cv-tmle.md` and `collaborative-tmle.md`, where they say a difference takes MOVER; `validation-methods.md`, where it describes the bound ends; `docs/references.md`, where it says what MOVER is used for.
- The flag, in `docs/technical-reference/inference.md` and `docs/user-guide/inference.md`: when it fires, that the part is then added and the contrast reads `experimental`, and that with one treatment time the part is added without a label. **A repeated fit is the exception:** its median is labelled and nothing is added, so its interval can be far too short ([X384](../X384/scope.md)). Six limits stand beside it:
  1. The limit 1.3 was set on 27,247 laws and failed its test on fresh ones, on two of four clauses. Of 22,118 laws, 20,773 leave 10% or more of the fits unflagged. These fits cover .945 or more at 99.2% of them by a screened reading, under .93 at 17, and .88 at the lowest. Laws built to break it go lower, to .73, so no lowest value is promised.
  2. The failures are of two kinds: contrasts whose deciding cells hold a few rows, and laws where nearly every fit is flagged, whatever their size.
  3. Unflagged fits are a selected sample. Their estimates are shifted and their misses can lie on one side, so a one-sided reading of such an interval has no support.
  4. A flagged interval is too long at ordinary laws, and has no coverage claim.
  5. The flag can fire often at a sound law: 63% of the fits of one contrast of `hazard-time-varying-multinode`. Two analyses with nearly the same data can fall on either side of the limit, and the SE is then 1.3 times as large in one of them. The interval grows by less where a policy-weighted variance is reported.
  6. With one treatment time the part has no flag, and a `supported` interval can be long for the same reason. At one sparse law of the challenge the SE is 1.4 times as large on average and the interval 1.5 times as long as the normal one, with coverage .994 ([point95.py](evidence-review/rev-16/point95.py)). `variance_source` and `to_dict` name the added part there too.
- The method pages of the two studies: the rows of section 5, the reported SE over the SD, the table of the flagged and unflagged fits, and why the study was run again.
- A method-evidence page for the study, a **Recorded before** note per moved study, and a changelog entry that says which intervals change and why.
- `docs/roadmap.md`: check the line that mentions MOVER (about 2791). `python -m tests.docs_impact` settles what is left.

## 8. Order of work

1. Done: both rounds of the independent challenge, and Eric's answer on the failed test (section 9). The plan is final.
2. Merge main into the build. At main `3447345d` the build at `d68f6ab2` conflicts in `inference/influence.py`, `longitudinal/_memory_guard.py`, `longitudinal/hazard.py` and `longitudinal/hazard_backward.py`. Main now withholds some intervals that the build reads: risks that sit at 0 or 1 on the hazard path, and working models that rows of one outcome value decide. Their contrasts have no flag. Main also keeps the sparse-history label of each contrast on a replay. The label of the flag must survive a replay in the same way.
3. The flag and its tests (section 3, item 7, and T14), then the docs.
4. The recomputation of the committed cells (section 5).
5. The three declarations and their design reviews. Implementation review, then the independent review of the finished change.
6. The three runs. Reading, registration, PR.

It waits for no row. A sharper bound for several nodes, which would flag fewer sound fits, can follow as its own row.

## 9. Open questions

1. **Use the skew-widened t everywhere and drop MOVER?** Recommended: no. For static arms with r at most .3 MOVER covers .947 or more at the 296 static laws, rejects no effect more often there (.515 against .498), and has its own study.
2. **Withhold `supported` from contrasts of two policies until the study passes?** Recommended: no separate step for the general case, because the repair is small and its PR waits for the study anyway. The sparse case carries its added variance in this row.
3. **Accept F = 1.3 although its test on fresh draws failed?** **Answered: yes**, with the limits of section 7 in the docs (Eric, 2026-12-29). The ways not taken are F = 1.05 with a new test, `experimental` on every such contrast with several nodes (what the independent challenge recommends), or a sharper rule first ([the choice](#how-the-limit-of-the-flag-was-set-and-tested)).
