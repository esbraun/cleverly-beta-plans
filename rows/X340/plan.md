# X340 plan: withhold an interval by what the bound leaves out of it, not by the rows it clips

Rev 15, 2026-12-28, answers the [repeat of the challenge](independent-plan-review-repeat.md) as [checked](independent-plan-review-repeat-check.md) ([answers](plan-remediation-12.md)): the size of the error reads four root mean squares, and the variance bound of rev 14 is deleted, because it was false ([second repeat](independent-plan-review-repeat-2-check.md)). Rev 14 answered the [independent challenge](independent-plan-review.md) as [checked](independent-plan-review-check.md) ([answers](plan-remediation-11.md)): the reach is read only on the routes where its mass is right, and the coverage that it promises is lowered to what was measured. Rev 13 answered [plan-review-10.md](plan-review-10.md) ([answers](plan-remediation-10.md)): three floors of a registered study are given up. Rev 12 answered [plan-review-9.md](plan-review-9.md) of rev 11: the formula and the cut of the reach, and the text that still stated rev 10. Rev 11 added the **reach** (section 2), a second condition, after the [implementation review](implementation-review.md) found a registered study that the ratio alone breaks (finding 12). Rev 10 is dated 2026-12-25. Rev 5 changed raw zeros, the hazard code, the structural model check and the warning, after the census of the registered studies (section 5a). Rev 6 answered [plan-review-4.md](plan-review-4.md). Rev 7 answers [plan-review-5.md](plan-review-5.md): a raw 0 gives $R=0$ again, as in rev 4, and the study cells for it are new. Rev 8 answers [plan-review-6.md](plan-review-6.md): the joint-band cell of a registered study, the list of gated cells that lose intervals, and the tests. Rev 9 answers [plan-review-7.md](plan-review-7.md) (the stop rule) and the [design review](design-review.md) of the study (larger cells, pilot rules). Rev 10 answers [plan-review-8.md](plan-review-8.md): the scope of the stop rule

Code is cited at cleverly-tmle `36e56a91` (main, after PR 1316). `estimator` is `src/cleverly/longitudinal/estimator.py`, `sequential`, `sdr`, `msm`, `hazard`, `hazard_backward`, `separable` and `blip` are its neighbours. `results` and `influence` are the modules of those names in `src/cleverly/inference/`.

**In short.** Today an `LTMLE` or `SDR` estimate loses its interval when the cumulative bound clips more than 5% of a visit's scored rows. This row replaces that count with a ratio $R$ that the fit can compute: its standard error, over the error that the same residuals give at the unclipped weights. An estimate is withheld when $R<.95$ **and** the clipped part of the population is large enough to hide an error that matters. The estimate, its curve and every interval that is still shown keep their values. A contrast that a user derives from the estimates reads its own ratio too. X338 reads the same ratio for coefficients.

## 0. What was checked, and sources

Numbers, laws and scripts are in [results.md](evidence/results.md).

| # | finding | section there |
| --- | --- | --- |
| 1 | The finding is real, and worse than reported. With 1.8% clipped and a wrong outcome model, a plan mean covers .39 at 16,000 rows (.94 with no clipping), and the 5% line shows every such interval | 2 |
| 2 | The share of rows fails in both directions: .1% clipped covers .78, and 61% clipped covers .95 | 2 |
| 3 | Over 71 estimates of 30 configurations, intervals with $R \ge .95$ cover .949, and the unclipped fit covers .950 on the same draws. The intervals that the 5% line shows cover .909 (.948) | 1 |
| 4 | Where the 5% line withholds although $R \ge .95$, 788 intervals cover .951 (.956) | 1 |
| 5 | Under `g_bounds="auto"` the ratio withholds at most .03 of the fits that today's rule shows | 3 |
| 6 | For a working-model coefficient $R$ needs no count of rows read and no loading, and it separates the cases that X338 needed two shares for | 4 |
| 7 | Where a clipped cell holds under about ten followers, $R$ can read near 1 and the interval misses. The unclipped fit misses on the same draws | 5 |
| 8 | Two levels can both have $R\ge.95$ while their contrast does not, when a covariate drives both. There a derived contrast that only inherits statuses covers .82 (.955 unclipped) | 5 |
| 9 | Near the cut, where the estimated ratio picks among draws, 1,128 shown intervals cover .942 and the unclipped fit covers .948 on the same draws | 5 |

Sources: Tango (1998), Statistics in Medicine 17:891-908, gives the paired interval of the study; its statistic is derived in the study module from the restricted likelihood, and four settings agree to 1e-7 with a numerical maximisation of that likelihood. The status, the omitted term and the second trigger are the library's own (`docs/technical-reference/longitudinal-tmle.md`, "Finite-sample choices"; study `cumulative-bound-rate`). No paper was read for this plan. The ratio is a diagnostic derived below from the library's own curve, and the plan claims no published result for it.

## 1. Scope

**Ships.** The first trigger (T1) of `truncated_cumulative_plugin` becomes $R<.95$ together with a reach of at least .65 (section 2; fields `bound_ratio` and `omission_reach`; on the routes where no reach is defined the ratio decides alone), for every plan mean, risk and incidence, and every contrast, of `LTMLE`, `SDR`, `RieszLTMLE` and `SurvivalDRTMLE(guard=())`, with separable effects and learned rules. It also holds for what a user derives from these estimates: `result.contrast()`, `ratio()` and restricted means. It holds on both survival models, with or without folds, fold-average plans, repeats, clusters and weights, under `variance="policy_weighted"`, and in the truncation replay. `bound_ratio` on each of these estimates holds its own $R$. An estimate can also be withheld with its own $R\ge.95$: a contrast or a derived estimate when a level that it reads is withheld, and any estimate by T2. The status warning, which already names each withheld estimate, prints its $R$.

**Unchanged.** Estimates, curves and standard errors. The second trigger (T2, `"auto"` only). The `PositivityWarning` at 5% of rows, which speaks of the mechanism. Estimators whose mode is `"off"`. The `experimental` label of a raised fixed bound.

**Out of scope.** Coefficients of `msm=` and `BlipProjection`: X338 applies the ratio to them (section 8). An interval that stays valid when the bound binds: F33.

## 2. Theory

For a plan at a bound $b$, let $g_t$ be the fitted cumulative probability, $g_{b,t}=\max(g_t,b)$, and $e_t=Q^*_{t+1}-Q^*_t$ the residual at visit $t$. The curve that ships is $D_b=\sum_t I_t\,e_t/g_{b,t}+Q^*_1-\psi$. The **omitted curve** is what the bound removes from it, on the clipped rows alone:

$$O=\sum_t I_t\,e_t\left(\frac1{g_t}-\frac1{g_{b,t}}\right).$$

$D_b+O$ is the curve at the raw weights with the same residuals. Two facts make it the right yardstick.

- **Its mean is the omitted term.** When $g$ is right, $E[O]=E\sum_t\frac{I_{t-1}}{g_{t-1}}(1-g_t/g_{b,t})\,E[e_t\mid H_t, \text{followed}]$, and the last factor is $Q_0-Q^*$. So $\bar O$ estimates minus the term $(1-g/g_b)(Q^*-Q_0)$ of the status text, that is, minus the bias that the clipping leaves. The targeted score is solved at the bound, so $\hat\psi_b+\bar O$ is exactly the one-step estimate at the raw weights with the same residuals. An interval with $R\ge.95$ is therefore centred within .329 of its standard error of that estimate, with a standard error of at least .95 of its own, and it can miss much more often only where the unclipped fit misses too.
- **Its variance is the missing variance.** In a cell with probability $g$ and a correct cell mean as the outcome model, the estimate spreads by $\sigma^2/g$ per row of the cell, and $D_b$ reports $\sigma^2 g/g_b^2$. On the followers $D_b+O$ gives $\sigma^2/g$. A parametric outcome model borrows from other rows, so there $D_b+O$ is too wide and the rule errs toward withholding.

**The ratio.** For an estimate with the curve $D_b$ and the omitted curve $O$, both linear in the estimate's gradient over plans,

$$R=\frac{\widehat{SE}(D_b)}{\sqrt{\widehat{SE}(D_b+O)^2+\bar O^{\,2}}},$$

with $\widehat{SE}$ the square root of `influence_variance`, over cluster sums when the fit has clusters. $R=1$ when no scored row is clipped.

**The reach.** The ratio is noisy where few followers are clipped: two rows with large raw weights can put $R$ at .5 although the bound hides nearly nothing. No reading of the followers' residuals tells this from harm (rejected alternatives). The size of the clipped part of the population does, and the rows *at risk* give it with little noise.

*The identity.* For a static or rule plan with cumulative $g_t$ and $g_{b,t}=\max(g_t,b)$, the bound leaves the error
$$\sum_t E\big[v_t\,(Q^*_t-Q_{0,t})\big],\qquad v_t=I_{t-1}\Big(\frac1{g_{b,t-1}}-\frac{g_t}{g_{t-1}\,g_{b,t}}\Big),\qquad 0\le v_t\le \frac{I_{t-1}}{g_{b,t-1}}\Big(1-\frac{g_t}{g_{b,t}}\Big),$$
(at a categorical policy node with the policy's numerator in the weight and a sum over the arms, because $g_t/g_{b,t}$ never rises from one visit to the next), with $Q_{0,t}$ the true regression, whatever made $Q^*$ wrong, a bad model or too few followers. The error $Q^*_t-Q_{0,t}$ holds the errors of visit $t$ **and of every later visit**. The residual $e_t$ shows only the part of visit $t$, and the parts add up to the error only in the sum over the visits. The identity is exact. What follows puts a size in place of an error that nobody sees, so the reach **stands in** for the error and is not a proven upper limit of it:
$$\text{numerator}=\sum_t m_t\sum_{k\ge t}s_k,\qquad m_t=P_n\big[w\,\omega_{t-1}\,h_t\big].$$
- $\omega_{t-1}$ is the bounded weight at the visit before: $I_{t-1}/g_{b,t-1}$, times the policy's numerator up to $t-1$ where the plan has policy nodes. The mean runs over the rows at risk at $t$ that followed the plan until $t-1$.
- $h_t=(1-g_t/g_{b,t})_+$ at a static or rule node, with $g_t$ the raw probability of the plan's arm. Every such row has it, followed or not. A raw 0 gives $h_t=1$.
- At a categorical policy node $h_t=\sum_a\pi(a\mid H_t)\,(1-g_t(a)/g_{b,t}(a))_+$ over the arms. Here $g_t(a)=g_{t-1}\,P(a\mid H_t)\,P(C_t=1\mid H_t,a)$, with the retention predicted **at each arm** by the fitted retention model. The retention of the observed arm in its place makes the mass 50 times too small when a rare arm drops out often, and the interval that is then shown covers .48 (.96 unclipped).
- $s_t$ stands in for the size of the error that visit $t$ adds. It is the largest of **four** root mean squares of $e_t$. All carry the observation weight and the policy's numerator, and a set with no row or no weight gives 0:
  1. over the followers, by their bounded weight;
  2. over the clipped followers with a positive raw probability, by the omitted weight $1/g_t-1/g_{b,t}$;
  3. over the followers with a raw 0, with no further weight;
  4. over all clipped followers, those with a raw 0 included, with no further weight.

  The second and the fourth guard each other: one follower with a tiny probability and a small residual can carry nearly all of the omitted weight, and many followers just under the bound can hide a few far under it. A raw 0 adds the third and replaces nothing. Up to rev 14 it replaced the second, and with folds and four thin groups one such follower hid the others: .64 of the contrasts were shown and covered .80 (.99 unclipped). Now none is.
  A mean squared residual is the outcome's variance plus the squared error of $Q^*$. On a hazard fit, which has no $e_t$, the inner sum is 1, the largest error that a risk can have. With .5 the same data got an interval on the hazard engine (.47 of the draws, coverage .825) and none on the iterated means.

The reach is $C=\text{numerator}/\widehat{SE}(D_b)$. For a contrast or another derived estimate the numerators add with the absolute slopes.

**Where the reach is read.** It exempts an estimate only when all of this holds:

1. every node of the plan is a static or rule node or a categorical policy node, and at a policy node the retention at each arm can be predicted;
2. the fit is an iterated-mean, `SDR` or hazard fit;
3. the upper bound clips no row at risk that followed the plan until then, at any arm to which the plan gives weight. The identity needs $g_t/g_{b,t}\le1$. With the bounds (.05, .95) and a wrong outcome model, a reach that ignores the upper bound is 0 and shows every draw, and they cover .675 (.950).

Elsewhere the numerator is $\infty$, so $C=\infty$ and the ratio decides alone: continuous doses, modified treatment policies and odds tilts (their numerator reads the fitted mechanism), fold-average plans (they come only from tuned caps, which are such policies), trims, separable effects (the event factor carries composed over factual survival, which the mass does not count), a retention that the user declares at the observed rows or that is fitted pooled over the visits (at policy nodes), and clipping by the upper bound. A derived estimate that gives such a level a nonzero slope has $C=\infty$ too. Every case that rev 13 did not foresee falls on this side.

**The rule.** An estimate is withheld when $R<.95$ and $C\ge.65$.

*Why .65.* $C$ takes every error at its full size and with one sign. An error of $x$ standard errors with a right standard error covers $\Phi(1.96-x)-\Phi(-1.96-x)$. This is .90 at $x=.652$ and .925 at $x=.464$. So at $C=.65$ an interval still covers at least .90 when $Q^*$ errs by all of $s$ on every clipped history. And it covers at least .925 when $Q^*$ errs there by no more than the outcome's own standard deviation, because then the error is at most $s/\sqrt2$, and $.65/\sqrt2=.460$. Both statements need a right standard error and a well measured $C$. A clipped group with one to seven followers gives neither: over 1,229 exact settings with one visit, the draws that the reach adds cover .923 at the median, .907 at the 5% point and .868 at worst (review 10). So the price of the cut is a coverage of about .89 to .92 for the intervals that the reach adds, where the unclipped fit covers .93 to .98, and down to .80 to .87 where a dozen or fewer followers, or clusters, carry the clipped weight. The .925 is the line of this study's gates, and .90 that of the few-cluster floors. Rev 11 asked for .329, the number behind the cut of the ratio. That number is for an *estimated* error. Used for an upper limit it withheld .37 of the draws of an estimate that covers .95 (finding 12).

**So a shown interval rests on one of two arguments.** With $R\ge.95$ it is centred within .329 of its standard error of the one-step estimate at the raw weights. With $C<.65$ the clipped part is too small for an error of the size that the residuals show to cost more than the last paragraph says. The bound also hides variance. No limit for it is claimed here: with few clipped followers the raw standard error can be a quarter larger and more. The measured coverage of the added intervals, .80 to .87 with a dozen or fewer followers or clusters, includes this.

**What the reach can miss.** An outcome model that is far worse on the clipped histories than anywhere else, where no clipped follower shows it. Law Q was built for this: 3% of the rows, treated with probability .03, have the outcome with probability .9 and the rest with .03, and the outcome model is a constant. At 2,000 rows the rule shows .23 of the draws, which cover .21, where the ratio alone shows .20, which cover .09. Those are draws with few or no followers in the group, and there the ratio is near 1 as well. At 8,000 rows neither shows 1%. Few clusters are the other case: on *Mix* with a covariate shared by whole clusters of 10 rows, about 12 of them in the clipped group, the draws that the reach adds cover .821 (.932 unclipped, error .028). A lower cut does not help there (.796 at .46).

**Raw zeros.** A learner that saw nobody follow in some cell of its training rows predicts exactly 0 there, and a held-out row of the cell can still follow. Then $1/g$ does not exist and the followers cannot measure what the bound left out, so $R=0$, and the reach decides, for each estimate that reads a scored follower with a raw cumulative probability of 0. A 0 of the retention counts in the same way. A row that did not follow the plan, or whose event came before the visit, does not count.

- **This is the limit of the rule, not an exception.** As $g\to0$ on a follower with a nonzero residual, $O$ grows without bound and $R\to0$. A saturated logistic regression gives about 1e-9 where a cell mean gives 0, and its ratio is near 0 too. A number put in place of the 0 would treat an exact 0 more leniently than a tiny one.
- **Every number tried in its place hid biased intervals** (rejected alternatives below, finding 10).
- **The cost falls with the reach.** Under rev 10 every such estimate was withheld. Now a 0 on a small part of the population leaves the interval. On law D:.05:.1 the share shown rises from .48 to .89, and those cover .914 (.895 unclipped). The numbers that follow are those of rev 10, an upper limit: in the three registered cells of section 5a, 1,190 estimates in 2% to 13% of the draws, which cover .954 to .976. The user's remedy is another mechanism: fewer strata, larger leaves or a smoother learner for the treatment and the censoring. A lower bound does not help, and the reason text and the docs say so.

**Derived estimates.** The omitted curve combines by the gradient, as the influence curve does. So a contrast, a ratio or a transformed estimate has its own $R$, and a change of scale does not move it.

**Tuned caps.** On a plan with a cap tuned to the population, the curve also holds `tuning_term`, whose derivative reads the clever covariate of the visit before. The omitted curve holds that term at the bound. A tuner at the first visit is not affected. The docs state this limit.

**The cut is .95.** If the shortfall is all variance, an interval with ratio $R$ covers $2\Phi(1.96R)-1$. At $R=.95$ that is .9374. If it is all bias, the same $R$ means a bias of .329 standard errors, which also covers .937. The library already requires .935 of the default bound (`cumulative-bound-rate`, absolute line), and .95 is the smallest two-decimal cut that meets it (.94 gives .9346). It was derived from that line, and the pilots agree with it. It does not move after the study's pilot.

**The linear-remainder check.** The omitted term is linear in the error of the outcome regressions and does not vanish where the bound binds. So no valid interval is claimed for a binding bound. Today's rule tolerates the term on up to 5% of the rows and does not measure it. The new rule estimates the term and tolerates an estimate of up to about a third of a standard error, or a term that the clipped part of the population is too small to make matter. Both are conditions on the quantity that matters. The estimate needs a consistent mechanism. With the mechanism and the outcome model both wrong, no reading helps, and the unclipped fit is biased too.

**What the ratio cannot see.** It reads followers. If a clipped cell holds almost none, $O$ is near 0 although the cell matters (finding 7). The unclipped fit fails on those draws as well. T2 covers part of that under `"auto"`. The docs state it, and the study reports one such cell.

### Rejected alternatives

- **A lower cut for the ratio alone** (finding 12). At .80 it still withholds .06 of the registered 30-cluster contrasts, which cover, and shows .22 of the draws of C5's law at 4,000 rows, which are in the harmful part of the range.
- **Statistical evidence that the ratio is under the cut** (its test statistic $z$, by the delta method). It does not separate: the median $z$ is .3 to .6 in the 30-cluster study, .65 to 1.1 in C5's law and 1.0 in law D with five folds at 4,000 rows. A limit of 1.5 shows .81 of that last law, which covers .51.
- **The 5% line for small samples only.** The harmful laws are as harmful at 1,500 rows as the good ones are good.
- **The reach of rev 11**, $\sum_tm_ts_t$ (review 9). A group that is clipped at visit 1 and then stays on treatment has its mass at visit 1 and its residual at visit 2. At 32,000 rows it showed .69 of the draws, which cover 0. The raw weight at the visit before is right too, but it brings back the noise of the followers.
- **No exemption when one follower holds over half of the omitted weight.** Two quiet followers share the weight and it still shows .27 of the draws of the law built for it, which cover 0. On 39 registered few-cluster readings it takes more than 5% from 23, as the ratio alone does. The four root mean squares take it from 2.
- **An unweighted second root mean square in place of the weighted one** (review 9). The rule reads both. Many followers just under the bound hide a few far under it: it showed .15 of the draws, which cover .42, where the unclipped fit covers all.
- **The larger of the mass and the mass that the followers' weights give**, in place of the retention at each arm. It needs no new prediction, but it is noisy: it withholds .337 of the draws of the largest registered cell, against .200.
- **No exemption for random plans with dropout.** Safe, but 8 registered readings then lose more than 5%, against 2.
- **A two-sided mass** $|1-g_t/g_{b,t}|$ for the upper bound. $v_t$ then needs the shortfalls of two visits, and no default sets an upper bound.
- **A cut of .46**, which meets .925 when the error is all of $s$. It withholds .421 of the largest registered cell, and one key meets the stop condition of section 2a.
- **The ratio alone, with no reach.** On four designs of the registered few-cluster study (1,000 draws each) it takes more than 5% of the intervals from 42 of 98 readings, and in 35 of them the lost intervals cover at least .925. The rule leaves 2.
- **The reach alone, without the ratio.** It withholds nearly right models with many clipped rows: on E1's law it shows .11 where the two together show .44, with the same coverage.
- **The reach with an error of 1 on every engine**, a strict bound on the outcome's scale. It doubles the reach of a binary outcome, and for a continuous one the range is many standard deviations.

- **A lower share, such as 1%.** A cell with .1% clipped misses, and one with 4.5% covers.
- **The ratio beside the 5% line.** It would keep withholding intervals that cover (finding 4), and X338 would need its counts of read rows, its loadings and its two shares for nothing.
- **A cut at .91**, which asks for .925. Fits whose true ratio is a little under the cut then show their luckiest draws: on `law5` at the bound .01, the .19 that it shows cover .79. The user's remedy, a lower bound, costs one refit, so the stricter cut is the better one.
- **Let a derived contrast inherit the statuses of its levels only**, as today. Finding 8.
- **Report the wider interval** from $D_b+O$. The point estimate keeps the bias $\bar O$, and with flexible learners no theory covers the pair. F33 holds it.
- **Refit at a tiny bound and compare.** It doubles the cost, and the difference of the two estimates has the noise of the raw weights that $O$ already has.
- **A number in place of a raw 0.** It would give good intervals back, so three were tried, each on laws built against it.
  - *The pooled share* (rev 5): the share that took the arm among the rows at risk that read a 0. With 8 thin strata beside 26 small ones it shows intervals that cover .39, where the unclipped in-sample fit covers .81 (review 4).
  - *The same learner fitted on every row*: with deep trees it shows 110 of 160 draws, which cover .755 (.927 unclipped).
  - *The smaller of the two* (rev 6): with a treatment tree of 10 rows a leaf and one visit it shows 284 of 300 draws, which cover .824 (.972 for a two-leaf tree without clipping), and .385 at 12,000 rows (review 5). $R=0$ shows none of them.
- **The smaller of the two, with $R=0$ when it is at or above the bound** (review 5, option 1). Not measured. A stand-in a little under the bound still reads a small omission, and an overfitted learner puts it on either side by chance.
- **A stand-in only for learners whose fitted values are rates of fixed cells** (review 5, option 3). It ties an interval to a list of learner classes, and a wrapped or stacked learner is in no class.
- **Leave the rows with a raw zero out of the omitted curve.** A stratum whose followers all read a 0 would then count as fully covered.
- **Average the missing variance over rows at risk** in place of followers. It would see empty cells, but it needs a model of the outcome variance and loses the bias part.

## 2a. The four questions of the early challenge

The row is outside the trial. The questions are answered because they are cheap.

1. **Can it work at all?** Yes: finding 3, and neither these runs nor the first review's own search found a configuration where many intervals with $R\ge.95$ miss while the unclipped fit covers. For the reach, 20 laws were run that try to break it, those of review 9 among them (`sim3.txt`). The intervals that it adds to the ratio cover at least .89 in each law with ten or more of them, .927 on average, and none is added on the laws that broke rev 11. The challenge then broke rev 13 on two routes that these laws did not use, a random plan with dropout by arm and an upper bound. The rule above shows at most .02 of the draws there ([evidence](evidence-review/)). The repeat broke rev 14 with thin groups and folds. The check then drew 12,000 random laws with five folds and as many with ten (one visit, seven groups, three of them thin). The shown intervals cover under .90 in .003 of the laws where the unclipped fit covers, the same as by the ratio alone, against .298 by the 5% line. A second run with a new seed gives .0037 and .0027 (5 and 10 folds), .0009 of the five-fold laws are under .85, and the worst covers .833. More than 5% of good intervals are lost in .36 of the laws, against .65 by the ratio alone. Where the treatment model is 10 to 1,000 times too low in one group, .006 of the laws have shown intervals under .85.
2. **Which routes reach the code?** The table of section 3.
3. **Which input would break it?** A dozen or fewer followers or clusters in the clipped group with a wrong outcome model (section 2). A parametric outcome model that is right loses its interval although it covers (.939 at 100,000 rows with a constant), and no reading of the fit can tell it from the wrong one: with separate cell means the same frames cover .846. Law Q, built against the reach (section 2). Few followers in the clipped cells (law D at 16,000 rows): the .21 of fits that it shows cover .65, and so does the unclipped fit on those draws. No fit works there. A law at the cut: finding 9, and the pool of the review, where cells that show .10 to .35 of their fits cover .944 (.946 unclipped, 425 fits). Pruned trees with five folds: noisy raw weights withhold every fit. Boosted trees with five folds were run on one law only (results, section 6a): under `"auto"` the two rules withhold the same share, .05 of 40 contrasts. A nearly right parametric model: an estimate that covers .955 is withheld in .56 of the draws (law G, a0 1.0, `always`), and a lower bound gives it an interval.
4. **What ends the row?** First, the reach itself has an end. If one more blocker is confirmed in it, in this plan or in the finished change, it is not repaired again. (Code that departs from this definition is an ordinary error and is corrected.) Then the ratio alone ships, the page of the few-cluster study states what that costs and its floors are read again, and a separate row holds the exemption. The same happens if the owner does not accept a coverage of about .90. Second, a "rule keeps" gate fails, or the census finds a gated cell of a registered study that the ratio withholds and the 5% line shows. The plan then reopens. If no cut separates, the row ends as a documented limit with these numbers. **The census did find such cells** (finding 10), and the plan reopened. The answer is to accept them. They are listed in section 5a with what each gate reads. Most is lost to raw zeros of the cell-mean study learner on small cells, and no rule tried could tell these from a thin cell. In `cumulative-bound-rate`, `parametric-gformula`, `survival-ctmle` and `law_s` the ratio alone also withholds some. The gates on estimates, standard errors and coverage read the plug-in numbers of all draws, and the joint band reads the plug-in band over the declared family, so they do not move. The `trigger` and `floor` gates of `cumulative-bound-rate` read the status, and section 5 says what becomes of them.

   **Rev 10 and rev 11 met the stop condition below** in a study that the census had not replayed (finding 12), and the plan reopened. The condition stays as it is, for the rule.

   **Accepted by name: `stochastic_mean` of `few-cluster-longitudinal-designs` on the two designs with three visits and three arms.** On `k3_l3_censored_end`, in sample at 39 clusters, the rule meets the condition below: it newly withholds .212 of 4,125 draws (lower limit .200), which cover .933, and .193 of 1,334 draws with unequal clusters, which cover .926. On `k3_l3_none_end` it does not meet it (.094 and .054, which cover .91), but the coverage with a withheld interval counted as a miss falls under .90 there too. The estimate is the mean under a random plan. A true part of its population is clipped, so the bound could hide an error that matters, and only a right outcome model prevents it. No cut separates these draws: at .75 the first cell still loses .13. The other choice is to end the row, and that would leave intervals with a coverage of .39 to .83 in place for every plan contrast. The cost is stated on the study's page. The three keys (floors 39, 14 and 10) are read again with the rule before the merge and will probably read 40, as the 28 keys do that the 5% line withheld. The page says that the bound withholds here and not the number of clusters, so an estimate can lose its interval above 40 as well. The condition below stands for every other estimate. The replay of all 30 designs found no other key above .05 in 1,313 readings.

   **The criteria of the scope.** The rule does not meet two lines of `scope.md` as they were written, and the scope is amended with the owner's agreement. (a) *Shown intervals cover at least .925 where the unclipped fit does.* This holds for $R\ge.95$. The intervals that the reach adds promise about .90, and less with few followers or clusters. (b) *A clipped fit that covers keeps its interval.* A right parametric model and `stochastic_mean` below can lose theirs. No rule separates these from harm, which is the documented limit that the scope allows, and section 7 lists where the docs state it.

   **The census after the code.** The registered row builder is replayed by estimate name, with the contrasts that the study composes, over all 30 designs. Each reading starts with 100 draws, and one that newly loses more than 1% of them gets 1,000. This would miss a true loss of 7% with a probability under .01 (a reading goes on unless at most one of 100 draws is lost). The list of exceptions is frozen now: it holds `stochastic_mean` on the two designs below and nothing else.

   **What still ends the row.** The rule reads each estimate whose interval, coverage or standard error a gate of a registered study checks as a claim. It is read on at least 1,000 draws of the cell's registered stream. Count the draws in which the estimate reads no raw 0, the 5% line and the second trigger showed its interval, and the rule withholds it. The row ends when they make up more than 5% of all draws (by the lower 95% exact limit of their share) and cover at least .925. This leaves out: the `LTMLE` arms of `survival-ctmle`, which only its comparisons of bias and RMSE read; the arm with the bound .01 of `cumulative-bound-rate`, a control that is declared to fail (the ratio newly withholds .236 of 246 draws there, and they cover .845 and .879); and the ungated `LTMLE` arms of `parametric-gformula`.

   With the reach of rev 11, the first 300 declared draws of C1 with five folds lose no interval, where the ratio alone withholds .09 to .12. The numbers of the next paragraph are those of the ratio alone, so they are upper limits. The estimates nearest the line were those of C1 of `cumulative-bound-rate` under `auto`, at 32,000 rows. On the first 1,000 declared draws of `LTMLE` the ratio newly withholds `never` at t=5 in 40 (.040, lower limit .029) and the contrast in 26 (.026). These draws cover .95 and .85, and the same fits without a bound cover the same. On the first 1,000 declared draws of `SDR` it newly withholds `never` in 41 (.041, lower limit .030) and the contrast in 28 (.028), which cover .93 and .86. So the row goes on, and this cost at the default bound is accepted: the older rules already withhold .20 and .27 there, and the ratio does not know which of the clipped draws are lucky. On `law_s`, .0175 of 1,600 draws are of this kind.

## 3. Code

| where | change |
| --- | --- |
| `sequential`, `RegimenFit` (`:1186`) | a field `omitted_curve_scaled`, `(n,)`, or `None` when no scored row is clipped. `None` never means "not filed": when the mode is not `"off"`, a scored row is clipped and the field is `None`, `_estimates` raises an `AssertionError` that names the engine. It carries the factors of `influence_curve_scaled`: the weights, and on a fold-average plan $n w/(V W_k)$ |
| `sequential`, a new `omitted_curve(steps, unbounded, bounded, factor)` | $\sum_t$ `factor * clever * (bounded/unbounded - 1) * (pseudo_outcome - targeted)` on the clipped followers. Called by `_finish_regimen_fit` (`:5271`), `_finish_fold_average` (`:5420`), `sdr._finish` (`:869`), `sdr._fold_average_sdr` and `msm._cell_fit` (`:1301`). `clever` holds a policy's numerator, so the same line serves policies. A scored follower with a raw 0 gives `inf` when its weight and its numerator are not 0, whatever its residual. That is set once, after the sum over the visits, because two infinite terms can have opposite signs. `omitted_ratio` then returns 0. Learned rules (`learned.py:1065`) and `RieszLTMLE` end in `_finish_regimen_fit` and inherit it. A direct Riesz fit has no mechanism (`nan`), so nothing is clipped. `fit_mechanism` and `Mechanism` do not change |
| `hazard`, `HazardInputs.excess(share)` | the score terms are linear in the clever weight of each row and node. The bound multiplies the raw weight by $g/g_b$ whatever the builder (held design, path slots, a policy's own walk, a trim), so the omitted curve is `_score_terms` at the inputs whose `inverse` (or trimmed `weight`) is multiplied by the share $g_b/g-1$, times the weights. The share is `(n, T)` and comes from the pair at the observed history that every route already holds for its diagnostics (`_run_hazard`). This replaces rev 4's `excess` field in four builders: a share is a number of the row and the node, and a regimen that does not read the row multiplies it by its own 0. A raw 0 has the share 0, and the row's curve is set to `inf` where the regimen scores the row and its observation weight is not 0, so no `0 * inf` arises |
| `hazard_backward` | the panel of node $k$ multiplies every sub-node by the node's clever weight, so the share of node $k$ applies to the whole panel |
| `hazard`, `_Report` (`:4799`) | a third array, the omitted curves. They are computed beside the call of `influence` that fills a report: once for `one_step` (`:4770`), and once **per horizon** for the default `per_horizon` algorithm (`:4790`), which deletes each horizon's state. `_cell_fits` (`:4919`), `target_hazard_msm` (`:5177`), and `_assemble` and `_regimen_fits` of `hazard_backward` file them |
| trimmed hazard fits (`HazardInputs.weight`) | a trim that moves a ratio already withholds (`trimmed_ratio_plugin`), so no ratio decides there. The share comes from the implied mechanism of each regimen before and after the bound (`_trimmed_observed`), so that the assertion holds |
| `separable:1511` | the same share on `SeparableInputs.inverse`, and the omitted curves are its `_terms` there, for every target |
| `influence`, `ParameterEstimate` (`:2241`) | a field `omitted_curve`, on the scale of `influence_curve`, `None` when nothing was clipped, and a stored field `bound_ratio: float` or `None`. It is set where the status is decided, with the cluster codes, which the estimate does not hold. It is `None` where the rule does not run (another estimator, a mode of `"off"`, a coefficient until X338) and 1 where it runs and nothing is clipped. A repeated fit takes the omitted curve of the draw or draws that supply its influence curve (`median_estimates`, `:5339`), and the **smallest** `bound_ratio` over the draws, because the worst draw decides the status. The docstring says that this is the estimate's own $R$, and that a level or T2 can withhold it too |
| `results:952` `smooth_contrast` | combines the inputs' omitted curves with the slopes and the outer factor, as it does the score offset, sets `bound_ratio` from the result and applies the cut. This happens **before** `_derived_support` and `_decided`, which read the status. `ratio_contrast` (`:1897`) does the same in the same order. `linear_functional` (`:2403`) goes through `smooth_contrast`, and `transform_estimate` (`:1256`) scales the curve and copies the ratio. On a repeated fit each draw is judged and the status passes to the median, as now. No other estimator files the field, so their contrasts do not change |
| `estimator:5898` `_cumulative_truncation` | returns the second flag only (a scored row under .01) |
| `influence`, a new function `omitted_ratio(curve, omitted, cluster)` | $R$. `_truncation_status` and `smooth_contrast` call it. It returns 1 when `omitted` is `None` and 0 when it is not finite. The cut is `BOUND_RATIO_CUT = 0.95`, beside it. `_TRUNCATION_WARN_FRACTION` stays for the warning of `estimator:11440` |
| `estimator:5932` `_truncation_status` | takes the omitted curve of the estimate in place of the first flags |
| `estimator:6145`, `:6377` and the two status calls of each | a mean passes its fit's omitted curve, a contrast the difference of the two. A contrast still takes the status of a withheld level, because its bounded interval is built from the intervals of its levels (`with_components`) |
| `estimator:11440` `_warn_on_truncation` | the sentence that the estimates take the status goes |
| `estimator:6830` `_warn_parameter_statuses` | it already warns once for each status, under 5% clipped too, and names the estimates. For this status it now prints each estimate's `bound_ratio`. Rev 4's second warning would have said the same twice. An estimate with a ratio of .95 or more is withheld through a level or T2, and the reason names both. A replay does not warn, as today |
| `structural:5016` `check_model` | the check compares the structural fit with an `LTMLE` contrast and refuses when that contrast is withheld. It keeps its present condition: the bound clips more than 5% of a scored row set, or T2, or any other withholding status. Its internal `LTMLE` is fitted with the mode `"off"`, so the ratio files no status that could hide a later one of the table, and a helper reads the clipped share and T2 from the contrast's fits. The check reads the curve and not the interval, and its registered size was measured under that condition (section 5a, finding 11). The refusal stops recommending more clusters for this status |
| `_inference_status.py:1400`, `:1424`, `:2196`, `:2329` and `_support_rows.py:10571` | the reason, the comments and the `cumulative-bound-rate` note say the new rule, and the reason names `bound_ratio` and the two other ways to the status. The note's study predates the rule |
| `estimator:12256` | the `g_bounds` docstring |

**As built** (`f1fe16cf`). The mass and the sizes live in `longitudinal/_omission.py`, which `with_omission_errors` runs over the fits of a draw, so no engine files them. The field of `RegimenFit` is `omission_error_scaled`, and `ParameterEstimate` holds `omission_error` (the numerator) and `omission_reach`. Every fit gets its error, also one that clips no follower: the clipped group of an arm can hold none, and the contrast then needs that arm's mass. The policy's numerator comes from the plan, because a hazard fit on a held design files none. The predictions at each arm run only where the rule does. On a clustered fit a withheld estimate takes the standard error on the weighted mass, as a shown one does, so the rule moves no standard error (finding 2 of the [independent review](independent-review-check.md)). The [replays with the final code](evidence/final/README.md) show that no gate of another registered study moves, and that three cluster floors of the stochastic mean go to 40.

**The reach.** Where this table and the one above differ, this one holds: no line applies the cut of the ratio alone, and every reader of the rule calls `bound_hides`.

| where | change |
| --- | --- |
| `sequential`, `RegimenFit` | a field `omission_reach_scaled: float \| None`, the numerator on the $[0,1]$ scale, `inf` where section 2 defines no reach. `None` never means "not filed": the assertion of `omitted_curve_scaled` covers it too |
| `sequential`, `_retention_factor` and `Mechanism.retention_by_arm` | at a visit where some plan has a categorical policy node and a retention model is fitted, the same models also predict at one design per arm: the observed earlier history with that arm at the visit. No model is refitted and no other prediction moves (a test compares them bit for bit). `(n, arms)` per visit, `None` where no policy needs it. A retention that nobody leaves is 1 at every arm. With eliminated competing events the retention at an arm is the product of the censoring and the competing factor, as the library multiplies them. Two routes cannot predict it: a declared retention, known at the observed row only, and `hazard_pooling="pooled"`, which never calls `_retention_factor`. There a plan with a policy node files `inf`. `clipped_mass` takes the reason from the plan and not from the `None` alone: `None` at a visit with a policy node and a retention gives `inf` |
| `sequential`, a new `clipped_mass(...)` | the $m_t$ of one plan. `Mechanism.cumulative_with_unbounded(data, plan, bounds)` gives the raw and the bounded probability of the *plan's* arm on every row at static and rule nodes, on every engine, and of the observed arm at a policy node. There `Mechanism.treatment_observed` gives all arms, `Plan` the policy density and the new `Mechanism.retention_by_arm` the retention at each arm. The branch is chosen **at each visit**, so a plan can mix static and policy nodes. It returns `inf` when a visit has a continuous dose or a trim, or when the upper bound clips a row at risk that followed so far. The arrays on a hazard fit's record hold the observed arm and do not serve. The rows at risk come from the data and the plan: not censored, no earlier event, and the plan followed until the node before. A `nan` probability (a direct Riesz fit) is not clipped. A trimmed fit has no reach (`inf`) |
| `sequential`, `sdr`, `msm` finishes | the $s_t$ from the retained steps, and the sum. A fold-average plan uses its row factor in place of the weight |
| `hazard`, `hazard_backward`, `separable` | $\sum_tm_t$ on the first two. A separable target files `inf`: the ratio decides alone |
| `influence`, `ParameterEstimate` | a field `omission_reach: float \| None` on the inference scale, beside `bound_ratio`. It is `None` where the rule does not run |
| `influence`, `bound_hides(ratio, reach, curve, cluster, centring)` | the one place that applies the rule, called by `_truncation_status` and `_derived_omission`. The constant `REACH_CUT = 0.65` sits beside `BOUND_RATIO_CUT` |
| `results`, `_derived_omission` | adds the inputs' reaches with the absolute slopes and the outer factor |
| repeats | each draw is judged by both conditions, and one withheld draw withholds the median. The median reports the ratio and the reach of one draw: among the withheld draws, or among all when none is withheld, the one with the smallest ratio. This replaces the smallest ratio over all draws |
| the warning, the reason text, the docs | print and name both numbers |

The ratio reads the first-order curve, not the reported SE, for the reason T2 does: an enlarged SE (policy-weighted, node supplement, leverage) is not evidence that the bound left nothing out.

**Routes.**

| route | why it could differ | test |
| --- | --- | --- |
| `LTMLE` in sample, five folds, `SDR` | the out-of-fold mechanism; `SDR` has no fluctuation | 1, 2 |
| fold-average plan | its own row factor | 2 |
| hazard: held design, path slots, a policy, the backward pass, competing causes; per horizon and one-step | four builders of `inverse`, one share for all; a state for each horizon | 3 |
| separable effects | its own inputs, walk and records | 3 |
| learned rules, `RieszLTMLE` | they share `_finish_regimen_fit` | 2 |
| tuned caps | the tuning term is held at the bound | 2 |
| `ratio_trim=` | the raw mechanism is the trimmed one, so only `g_bounds` counts | 3 |
| stochastic and modified policies | the numerator | 2 |
| several horizons | each has its own steps | 2 |
| weights, clusters | the factor, and cluster sums | 4 |
| repeats | the status that comes first over the draws | 5 |
| jackknife, replicate weights | they drop a refit whose estimate has the status (`cluster_jackknife.py`, `replicate.py`). An estimate near the cut can lose its refit variance, as one near 5% does today | 5 |
| truncation curve, `refit`, bootstrap | the curve is rebuilt at each bound; the mode is as today | 6 |
| `policy_weighted` | a second body of the same code | 2 |
| `msm=` cells | the field is filed; no coefficient reads it before X338 | 7 |
| `result.contrast()`, `ratio()`, restricted means, transforms | they combine curves outside `estimator` | 11 |
| joint tests, bands, exports | they read the status, unchanged | 1 |

## 4. Tests

In `tests/unit/test_longitudinal_bounds.py`. Each control patches the named piece and must fail.

1. A law with .1% clipped and a ratio near .65 is withheld, for `LTMLE` in sample, with folds, and `SDR`. One with 60% clipped and a ratio near .98 is shown. Control: the 5% count. These replace the two frames of `TestClippedShare`.
2. **The omitted curve is the difference of two curves.** `influence_curve_scaled + omitted_curve_scaled` equals the curve rebuilt by hand from the retained steps at the raw weights, for each iterated-mean and `SDR` route of the table, with a weighted fit, a policy node, a learned rule and `RieszLTMLE`. With a tuned cap at the second visit it equals the curve with the tuning term held at the bound. Controls: drop the weights, the numerator, the fold factor, or one visit.
3. The same on each hazard route and on a separable fit: held design (one-step, and two horizons with `targeting="iterative"`), two causes, treatment paths, a policy, and the backward pass. **The witness does not use the share**: a second fit at a bound that clips nothing gives the raw inverse weights, the shipped influence curve is evaluated at the *first* fit's targeted state with those weights, and the first fit's curve is subtracted. Controls: the bounded `inverse` in place of the share, the last state for every horizon, the share of the wrong node on the backward pass.
   **Cells of a working model.** The cells of an `msm=` fit that clips file the curve of the hand sum, on an iterated-mean and on a hazard fit. The mode is `"off"` there, so the assertion does not guard them. Control: `_cell_fit` or `_cell_fits` without the field.
   **Filed everywhere.** For every engine whose mode is not `"off"`, a fit that clips files the field: the test lists each `RegimenFit(` constructor in `src/` with the fit that reaches it, or the reason that none does, and fails on a new one. Control: the separable builder without the field raises the assertion.
4. **Bias part.** A wrong outcome model where $\widehat{SE}(D_b+O)$ alone gives $R\ge.95$ and the bias term takes it under. Control: drop $\bar O$. **Variance part:** a right model where $\bar O$ is near 0. Control: drop the variance of $O$. **Clusters:** a frame where row sums and cluster sums fall on two sides of the cut. `bound_ratio` of the estimate is the one from cluster sums. Control: row sums.
5. Repeats: one draw under the cut withholds, and `bound_ratio` of the median is that draw's. Control: the ratio of the median curve. On an `msm=` fit that clips, a coefficient has `bound_ratio` `None`. A cluster-jackknife fit at a clipping bound keeps the status.
6. A replay at the fitted bound equals the fit, and the curve moves the status with the bound. `save()` and `load()` keep it.
7. With no scored row clipped, `omitted_curve` is `None`, the ratio is 1 and the status is the one that the other rules give. The change edits no line that computes an estimate, a curve or a standard error, and the golden records of the suite (`test_one_repeat_is_bit_for_bit_today` and its siblings) hold them bit for bit. A second comparison with main would repeat these.
8. **Raw zeros.** On a cross-fitted fit whose cell means read a 0 for a held-out follower, `bound_ratio` is 0 and the status is filed for each estimate that reads the row, at a treatment node and at a retention node, on an iterated-mean fit and on a hazard fit, also when it is the only clipped row. A row of weight 0 does not count on either route, and a residual of 0 does not excuse a row. A row that reads a 0 and does not follow `always` leaves the ratio of `always` as it was, and so does a 0 at node 3 on a row whose event was at node 1. An in-sample fit of the same frame reads no 0. The fit runs with numpy's `RuntimeWarning` as an error, and no entry of the curve is `NaN`, also when a row reads a 0 at two visits. Control: the row left out of the curve, on both routes. A trimmed hazard fit has its own case.
9. The contrast: withheld by its own ratio when both levels are shown, and withheld when a level is. T2 is unchanged: on the frames of `TestSparseAdmittedWeights` (`test_longitudinal_bounds.py:585-660`) the statuses under the new rule are computed first, and a frame whose status rested on the 5% line gets a bound that keeps T2 the only trigger.
10. The status warning prints each estimate's ratio, fires at 2% clipped, and does not fire when nothing is withheld. `summary()` repeats it.
11. **Derived estimates.** On the law of `shared.py`, where a covariate drives both levels, a draw with both levels at $R\ge.95$ and the difference under it: `ate_regimen`, `result.contrast()` and `ratio()` are all withheld, and the first two have the same $R$, support record and `reference_df`. `ratio()` agrees in the same way with `result.contrast(..., scale="ratio")`. The support record is compared with that of `ate_regimen`, which catches a status decided too late. A restricted mean and a transformed contrast read the combined curve. Control: the derived omitted curve dropped. A contrast of a `TMLE` fit is unchanged.
12. **The structural model check.** On a draw of `sp_f10` whose nonparametric contrast has $R<.95$ with under 5% clipped, `check_model` returns the statistic and the p-value that it returns with the ratio switched off, bit for bit. The reviewer found the same on 28 draws of main. With 5% clipped it refuses. Controls: the check that reads `supplies_inference`; and a fit that would have the ratio's status and a constant-node status, which it still refuses.

13. **The reach by hand.** *Stay*, the law of review 9 (a group with a rare first treatment that then stays on it), and *Mix* (many rows just under the bound, few far under it) are withheld on a fixed draw. So are the frame of the repeat's blocker (one quiet follower with a fitted probability of .00004; its contrast has $R=.183$ and misses by 5 standard errors) and one pinned draw with five folds of the law `groups` (`quiet_laws.py`: 20,000 rows, bound .1, `thin=4 D=4 p1=.006 g1=.065 p2=.004 g2=.05`, seed `[344,4]`), whose reach is .6877, and .6003 when a raw 0 replaces the second root mean square. The test asserts both. Controls: the sum over later visits left out; the second root mean square without its weight; the fourth left out; the second dropped when a raw 0 exists. $m_t$ and $s_t$ rebuilt from the frame and the learners' predictions, for a static plan with two visits, a rule, a stochastic policy, weights, a fold-average plan, dropout, an event before the visit, a plan with a static and a policy node, and the hazard engine. **The arms:** on the law of cell P1 the mass is .1556 on the balanced frame and the estimate is withheld on both engines. The test takes the truth of the law and not the library's prediction, and its control is the retention of the observed arm (.0031). **No reach:** an upper bound that clips (the bounds .05 and .95), a separable target, a continuous dose, a trim, a declared retention and pooled retention (on P1's law) each file `inf`, and the estimate is withheld by the ratio alone. Control: the finite mass in its place. Controls for the rest: followers in place of the rows at risk; .5 in place of 1 on the hazard engine; the observed arm in place of the plan's; $\omega$ left out; one visit dropped; the policy's numerator left out of $\omega$; the smallest of the root mean squares; a rule that reads only the first of them on fixed draws of law Q at 2,000 rows.
14. **Both conditions decide.** A draw of the 30-cluster study with $R<.95$ and a reach under .65 is shown, and one of C5's law is withheld. A draw with $R\ge.95$ and a reach over .65 is shown. A contrast adds the **numerators** of its levels and divides by its own standard error: two levels under the line whose contrast is over it, and two whose contrast is under it. A repeated fit whose draws read $(R,C)=(.2,.1)$ and $(.8,.8)$ is withheld and reports the second pair. A raw 0 on one small stratum is shown, and one on a stratum of a fifth of the rows is withheld. Control: each condition removed. The frames of tests 1, 4, 9 and 11 assert first that their reach is over the line.

Test 8 keeps its witnesses for `bound_ratio`; its statuses now follow from the reach. The review's findings M1, M2 and its minors are fixed in `26816f20`, with a test for each mutant.

**Tests that pin the old rule.** Each gets the status that the new rule gives, checked against its $R$, and none loses its control.

| test | what it reads now | change |
| --- | --- | --- |
| `test_longitudinal_repeats.py:1605` | the deleted sentence, and a status from one draw above 5% | the new warning; a frame with one draw under the cut |
| `test_survival_guard_support.py:242`, `:420`, `:540` | a clipping bound withholds every estimate | assert $R<.95$ first; a stronger bound where it is not |
| `test_riesz_longitudinal.py:178` | a clustered panel that clips 9.7% | its ratios are .992 and .994, so it is shown under the new rule. A stronger bound with $R<.95$, asserted first, so that the withheld branch still runs |
| `test_longitudinal_repeats.py:119`, `test_one_repeat_is_bit_for_bit_today[survival]` | a golden record | the record holds warning texts and the statuses. It is regenerated, and the diff may hold only the warning texts and the status, band and critical value of an estimate that the ratio withholds |
| `test_longitudinal_bounds.py`, `TestWorkingModel` | an `msm=` fit that clips warns and withholds nothing | the test stays. Its control `_mode_ignoring_msm` goes: it changed the sentence about the status in the clipping warning, and that sentence no longer exists. X338 brings a new one with its rule |
| `canonical_parametric_gformula.py`, `parametric_gformula_properties.py:710-729` | count withheld `LTMLE` replicates | the census reads this study by name |

The second review ran about 2,300 unit tests with the ratio in place of the 5% line, but without the new warning and with separable, backward and trimmed fits on the old rule. So the list can grow. The whole fast suite runs in CI on the finished change, new warning included, before the implementation review starts.

## 5. Study `cumulative-bound-omission`

A new registered Python study, **gated**, declared after a pilot and its design review.

**The claim it gates.** Where the ratio is under .95 and the reach is .65 or more, the shown interval would miss because of the clipping, and it is withheld. Where the ratio is .95 or more, the interval is shown and covers as the unclipped fit does. Where the ratio is under .95 and the reach under .65, it is shown and covers at least .90 (K4, B1), on the two laws where that was placed and not in general. The 5% line fails both. And where the ratio sits on the cut, so that its noise picks which draws are shown, the shown ones still cover, by themselves and as the unclipped fit does.

**Laws.** *Law D* (`cellp.py`): a binary covariate S with P(S=1)=p, both visits treated with probability g when S=1 and .6 when S=0, a binary covariate at visit 2, a binary outcome. *Law F* (`exactp.py`): W on -1, 0 and 1. On both, every nuisance is a cell mean, so each model is right. *Law G* (`probe.py`): normal covariates and GLM learners, with `q` times a squared covariate that the outcome model leaves out. The truth is a finite sum on D and F and an integral on G. The pilot adds *law K*, a two-visit survival version of D, for the hazard route.

Every configuration is fitted twice on the same draws, at its bound and at $10^{-6}$, with the same seeds. The second fit is its reference. Both read `plugin_interval`.

| cell | fit | estimate | probe: coverage, unclipped, withheld |
| --- | --- | --- | --- |
| C1, C2, C3 | law D, p .2, g .1, bound .05, 96,000 rows: `LTMLE` in sample, five folds, `SDR`. Under 1% of a row set is clipped | `always` | .570, .946, 1.00 for C1 and C3, computed; C2 taken as C1 |
| C4 | law F, bound .25, 4,000 rows | contrast | .833, .953, 1.00 |
| C5 | law G, q .5, a0 .4, slope .8, bound .04, 16,000 rows: bias | `never` | .388, .938, 1.00 |
| C6 | law K at C1's settings, hazard fit | `always` | .594, .946, 1.00, computed |
| K1 | law D, p .2, g .7, bound .37, 12,000 rows: the 5% line withholds | `always` | .947, .950, .010, computed (by the 5% line .99) |
| K2 | law F, bound .08, 4,000 rows | contrast | .955, .960, 0 |
| K3 | law K at K1's settings | `always` | .947, .950, .004, computed |
| K4 | `k2_l3_censored_end` of `few-cluster-longitudinal-designs`, 30 clusters of 40 rows, five folds, `"auto"` | `always` against `never` | .940, .937, 0; by the ratio alone .21 |
| S1 | *Stay*: S with P(S=1)=.035, P(A1=1) .01 where S=1 and .6 elsewhere, P(A2=1) .95 after A1=1 and .3 after A1=0, P(Y=1) .75 where S=1 and .35 elsewhere, a constant outcome model, bound .2, 32,000 rows: the mass at visit 1, the error at visit 2 | `always` | .030, .980, 1.00; by the reach of rev 11 .31 |
| P1 | one visit, two equal strata with one law, treatment probability .02, retention .20 after treatment and 1 otherwise, an outcome of probability .5, right cell means, bound .018, 40,000 rows: a random plan whose rare arm drops out | the plan that treats with probability .20 | .474, .962, 1.00 (1,000 draws); with the retention of the observed arm .03 |
| B1 | *Mix*: one visit, groups of .987, .001 and .012 with treatment .6, .396 and .2, a normal outcome with mean 2 in the last and 0 elsewhere, a constant outcome model, bound .4, 5,000 rows: on the cut of the reach | `always` | .894, .964, .62; the shown intervals cover .916 (.957) |
| E1 | law F, bound .12, 4,000 rows: on the cut, right models | `never` | .932, .948, .588, computed; the shown intervals cover .9373 (.945) |
| E2 | law G, a0 0, slope .3, q .3, bound .10, 8,000 rows: on the cut, wrong model | `always` | .933, .947, .19; by the ratio alone .46 |
| A1 | `law5_nv` of `cumulative-bound-rate`, `"auto"`, 8,000 and 32,000 rows | both of its estimates | at 32,000 rows .600, .800, 1.00 |
| Z1 | law Z, treatment tree with leaves of 10 rows, bound .05, 4,000 rows, five folds: raw zeros. Its reference is an in-sample fit at $10^{-6}$ with a two-leaf tree | `always` | .813, .973, 1.00 (300 draws of review 5) |
| D1 | the law of `shared.py`, bound .04, 16,000 rows | `result.contrast()` of the two levels | on the draws where both levels pass .818, .955 |

| gate | on | statement |
| --- | --- | --- |
| reference | C, Z1, K, E | the unclipped fit covers at least .925 by its lower 99% limit |
| control | C, Z1 | the clipped fit covers under .90 by its upper 99% limit, and at least .03 less than its reference by the paired 99% limit |
| rule withholds | C, Z1 | the share withheld is at least .99, and so is the share with the estimate's own $R<.95$: a contrast also takes the status of a level |
| the old line fails | C1, C2, C3, C5, S1, P1, Z1; K1 | the 5% line shows at least .99 of C and Z1; it withholds at least .90 of K1 |
| rule keeps | K | the share shown is at least .95 |
| shown intervals | K | they cover at least .925 by the lower 99% limit, and at most .015 less than the reference on the same draws by the paired 99% limit |
| **selection** | E | between .15 and .85 of the draws are shown, the shown intervals cover at least .925 by the lower 99% limit, and at most .015 less than the unclipped fit on the same draws by the paired 99% limit |
| rule withholds, `"auto"` | A1 | the share withheld is at least .90, the floor of `cumulative-bound-rate`, and so is the share with $R<.95$, because the second trigger alone withholds nearly every draw |
| decision | every gated cell | no draw with $R<.95$ and a reach of .65 or more is shown; at a level with a fixed bound no other draw is withheld. A contrast can take the status of a level, and `"auto"` has a second trigger, so there only the first half applies |
| price | B1 | between .15 and .85 of the draws are shown, and the shown intervals, and **the added draws alone**, cover at least .90 by the lower 99% limit |
| small reach | K4 | the unclipped fit and the shown intervals each cover at least .90 by the lower 99% limit, at least .95 of the draws are shown, the shown intervals cover at most .015 less than the unclipped fit on the same draws by the paired 99% limit, and **the added draws alone** ($R<.95$, reach under .65) cover at least .90 by the lower 99% limit |
| derived | D1 | on the draws where both levels have $R\ge.95$, the clipped interval covers under .90 by its upper 99% limit and at least .03 less than the unclipped one by the paired limit, and the derived contrast is withheld by its own ratio in at least .99. The unclipped fit covers .93 on this law, which the page says; D1 has no reference gate |

A 99% limit of a coverage is an end of the two-sided exact interval. A paired limit is an end of Tango's score interval.

S1 and P1 are C cells in every gate. About .18 of the draws of K4 are added ones, so some 1,640 of 9,000: at a coverage of .94 their lower limit is .924. In B1 .935 of the shown draws are added ones, and a gate reads them alone: they cover .914 in 52,000 fits, and about 10,540 of them pass with probability .993. K4 is a K cell with other lines, because its unclipped fit covers about .935: its reference and its shown intervals must cover at least .90 by the lower 99% limit, the line of its own study, and its pilot sends it back under .915 in place of .938. It reads that study's law and its t reference with $J-2$ degrees of freedom, on a new stream. B1 has a role of its own, *price*. It sits on the cut of the reach as E1 and E2 sit on that of the ratio: between .15 and .85 are shown, and the shown intervals cover at least .90 by the lower 99% limit, the coverage that section 2 promises there. Its loss to the unclipped fit is reported and not gated, because section 2 allows it. Its pilot line in rule (c) is .90 in place of .92.

On the laws of the other cells the reach is over the line in nearly every draw with $R<.95$, except E2. There the share shown rises from .54 to .81 (4,000 draws), and the shown intervals cover .939 (.947). It still passes its gates, but it is close to the upper end of its range. The pilot reads that share and sends the cell to the design review when it is over .85. The design test computes the hazard cells C6 and K3 and the probability that all gates pass, with the new cells, and that probability must reach .90. **Placed with the library code:** S1 covers .043 clipped and .975 unclipped, and P1 .467 and .946 (1,000 fits each, all withheld). B1 shows .370 of 12,000 fits, which cover .916 (.959). K4 shows all of 9,000 fits, which cover .936 (.936); its 1,724 added ones cover .952. E2 shows .802 of 20,000 fits, which cover .942 (.951). With these numbers all gates pass with probability .988, and B1 is the tightest: its gate *price* passes a true .91 with probability .84. The design review clears the four cells for the pilot. They add about 1 CPU-hour to the pilot and 3 to the declared run. The .997 below is that of the study without S1, P1, K4 and B1. The draws of S1 and P1 are those of the C cells, those of K4 those of the K cells, and those of B1 those of E2. The design review reads the new cells.

**Law Z** (review 5): W uniform on (0, 1), one visit, treatment probability .02 where W < .15 and .4 elsewhere, P(Y=1) = .25 + .3 (W < .15) + .1 A, and an outcome model that is logistic in W and A, which is wrong. The truth is a finite sum.

**Reported, not gated.** On B1, the loss to the unclipped fit. On E, the unclipped fit on the shown draws against the same fit on all draws, which shows whether $R$ picks draws on which both miss. R1, law F at .15, whose ratio lies under the cut. R2, law D at 16,000 rows, with few followers, beside the unclipped fit on the shown draws. R3, law G with q 0. **R4, the cost of the rule for raw zeros:** law D, p .05, g .1, bound .01, 2,000 rows, five folds, with the coverage of the withheld draws that hold a raw 0 beside the in-sample unclipped fit. In the probe .52 of 300 draws hold one and cover .904 (.865). In all these cells 2,000 draws.

**Reading a red cell, declared now.** *Reference:* the law is thin; it gets more rows, and the pilot, review and declaration repeat with new seeds. *Control:* the cell cannot test the rule; back to the design review. *Rule withholds* (Z1 included), *rule keeps* or *shown intervals:* the rule is wrong, the change does not ship and the plan reopens. *Selection:* a share outside its range means that the pilot misplaced the cell, and the cell goes back to the design review; a lost coverage, absolute or paired, means that the ratio picks bad draws, and the plan reopens. *Decision:* the rule or its record is wrong, and the change does not ship. *Price* and *small reach:* a share outside its range sends the cell to the design review; a lost coverage, of the shown or of the added draws, means that the reach shows bad draws, and the plan reopens. *Derived:* the derived route is wrong and the change does not ship. *Old line fails:* the cell does not show the difference, and its claim is dropped from the page. No gate moves after the pilot.

**Sizing.** 6,000 draws a cell, 9,000 for K1 to K3, 30,000 for E1 and E2, and 2,000 for each of the four A1 cells, whose gates read only shares near 1. A true coverage of .945 clears .925 at 6,000 draws with probability above .999, .94 with .98, .935 with .66.

The design review computed the cells whose nuisances are cell means: in sample, such a fit depends on the cell counts alone, so 100,000 and more draws take seconds. This showed that C1, C3 and C6 covered only .935 and .932 without clipping at p .05 and 64,000 rows, and that the study as then designed would pass with probability .07. At p .2 and 96,000 rows the three cover .946. It also placed the shown intervals of E1 at .9373, the value that section 2 derives for an interval at the cut, with a loss of .008. At 30,000 draws, about 12,300 of them shown, E1 passes both lines with .997. E2 is given the same values.

The design test holds every one of these numbers and computes the probability that all coverage, control, share and paired gates pass together: .997. It must reach .90.

**Pilot rules.** 4,000 draws for each C, Z1 and K cell, 6,000 for E1, E2 and B1, 1,000 for D1, 200 for A1 and 500 for the reported cells. A cell goes back when (a) its unclipped fit covers less than .938: *more rows*. This concerns the law and not the rule. The declared gate passes a true .938 with .91, and cells at the coverages above all clear the floor with probability .91; (b) a share gate is red, the control covers too well, a fit raised, or K4 or B1 has no added draw: *design review*; (c) the shown intervals of K1 to K3 or an E cell cover less than .92, or those of K4 or B1, or the added draws of either, less than .90: *the plan reopens*. The pilot's coverage of the shown intervals never moves a cell in any other way. A changed cell gets a new pilot on a new stream, and every pilot is reported. The pilot's files carry a digest of the cell, the stream, the draws and the code, so a changed design never reads old rows. A fit that raises is recorded. The declaration sets `FAILURE_BOUND` for the study.

Z1 has no power problem: every draw of the probe holds a raw 0 for a follower, and its control sits at .81 against the line of .90. Its test mutant leaves the rows with a raw 0 out of the curve, and the gate on the share withheld is then red.

**Cost.** Measured on two draws a cell: 2 to 5 CPU-seconds a pair on C1 to C3, C6 and A1, .1 to .6 on the others. The pilot takes about 19 CPU-hours and the declared run about 38, the new cells included, at up to 330 MB a process, placed by `guide/studies.md`.

**Comparator.** None. No package ships such a rule.

**Registered studies.** The census (section 5a) ran every candidate study, the parametric g-formula study included. No scored row clips in most of them, and there nothing moves (test 7). Where a registered cell clips, its committed estimates, plug-in errors and coverage stand, because the change moves none of them. Only which intervals are shown changes. Three consequences follow. First, each page of a study with a cell in which the new rule withholds an estimate that the 5% line showed gets a **Recorded before** note with the share, and a row in `recorded-before.md`. These are the studies of the list in section 5a. The page of `eliminated-competing-events` also said that the bound never binds, which is true of the true probabilities only; it is corrected. Second, a study module that reads `.ci` or `.std_error` of an estimate raises a `CapabilityError` on a draw that is now withheld (`longitudinal_repeated_crossfit.py:519`, `:532`; `eliminated_competing_events.py:316`, `:328` and its pilot; every module that raised in the census logs). Such a module reads `plugin_interval` and `plugin_std_error` instead, which are the same numbers, so that a later rerun runs. Third, `joint_coverage_rows` reads the band that the fit built, which leaves a withheld estimate out, and raises when the family is not the declared one. The cell `s_ltmle__simultaneous_band` would stop there (draw 2 of its stream does). The helper now rebuilds the band over the declared family from the same plug-in curves, with the fit's own settings and seed (`plugin_family`), when the only reason is this status. On a draw with nothing withheld the rebuilt band is the shipped one, bit for bit. So the cell keeps the reading that its committed rows have, and the page's note says that the library shows a band over fewer estimates on such a draw. Every row builder that reads a joint band (`joint_coverage_rows`, `scale_coverage_rows`, `t_band_rows`) goes through this helper. `cumulative-bound-rate` stands: its gates on estimates, SE ratios and bias read numbers that do not move. Its gates on the status measured the 5% line, which no longer ships. The floor is measured again by A1. The `trigger` gates (every withheld status is explained by T1 or T2) are not repeated: on `law5` at the bound .01 the ratio withholds .26 to .30 of the draws at 5% clipped or less, which that module would call unexplained. Its page says all this in its note. Its module keeps its own copy of the 5% line (`TAU_CLIP`).

**Support rows.** None is added and no label moves: a status withholds beside any label.

**Nuisances.** The rule reads no learner class or setting. The study's cell means and GLMs are study learners.

## 5a. The census

Scripts, tables and how to rerun them: [evidence/census](evidence/census/). One draw of each cell of 149 candidate studies, then 20 draws of each cell of the studies that fit an affected estimator, then all draws of three registered cells and 1,200 of a fourth. The prototype of section 3 reproduces the committed estimates of the first two cells to rounding. `law_s` takes the median of repeated splits, and there only the statuses were read.

**Finding 10: raw zeros.** Cross-fitted cell means read a raw 0 for some follower in registered cells that cover well. Such an estimate has $R=0$. The table gives the coverage of the committed intervals. The last column is what the ratio alone withholds beyond these draws. The rows of one cell read the same draws, so they are not independent evidence.

| registered cell | estimate | all draws | with a raw 0 | withheld by the ratio alone | shown | share withheld |
| --- | --- | --- | --- | --- | --- | --- |
| `eliminated-competing-events`, `ltmle_time_varying_crossfit` | `always`, t=2 | .946 (2,800) | .955 (290) | none | .945 (2,510) | .104 |
| the same | contrast, t=2 | .945 (2,800) | .955 (290) | none | .943 (2,510) | .104 |
| `point-treatment-survival-crossfit`, `three_arm` | arm 1 against arm 0, t=3 | .964 (1,600) | .956 (206) | none | .966 (1,394) | .129 |
| the same | arm 2 against arm 0, t=3 | .952 (1,600) | .954 (173) | none | .952 (1,427) | .108 |
| the same | arm 0, t=3 | .957 (1,600) | .976 (42) | none | .956 (1,558) | .026 |
| the same | arm 2, t=3 | .951 (1,600) | .962 (133) | none | .950 (1,467) | .083 |
| `longitudinal-repeated-crossfit`, `law_s` | contrast, t=3 | .954 (1,600) | .964 (28) | 1.000 (28) | .953 (1,544) | .035 |
| the same | `always`, t=3 | .951 (1,600) | .964 (28) | 1.000 (28) | .950 (1,544) | .035 |

The 5% line withholds none of these draws. The withheld draws cover as well as the rest, so in these cells the rule costs intervals and gains nothing. The shown ones cover what all draws cover. The gates read coverage over all draws, which does not move. Section 2 says why the cost is accepted, and section 2a what it means for the plan.

**Thin cells, measured on purpose.** Each entry is the coverage of the clipped fit, then of the unclipped reference, on the same draws, and the number of draws. The reference is the in-sample fit at $10^{-6}$ with the same learners, except on the *tree* laws and law Z, where it uses a tree with two leaves: the tree of the clipped fit overfits in sample and covers only .32 on law Z. The estimate is `always`. Laws D:p:g are law D of section 5 with P(S=1)=p and treatment probability g in S=1 (`adv.py`); *many* is the law of review 4, *even* has ten thin strata only, and *tree* has a smooth covariate and a treatment tree with leaves of 8 rows. The rows of law Z are from [review 5](plan-review-5.md).

| law, engine, rows, bound, folds | all draws | with a raw 0, all withheld | shown |
| --- | --- | --- | --- |
| D:.01:.2, `LTMLE`, 8,000, .05, 5 | .957, .963 (300) | .959, .973 (147) | .952, .952 (126) |
| D:.02:.1, `LTMLE`, 8,000, .01, 5 | .940, .933 (300) | .924, .913 (172) | .960, .960 (124) |
| D:.02:.1, `LTMLE`, 8,000, .05, 5 | .937, .933 (300) | .919, .913 (172) | .950, .950 (101) |
| D:.05:.05, `LTMLE`, 4,000, .02, 5 | .883, .870 (300) | .838, .810 (105) | .907, .902 (194) |
| D:.05:.05, `LTMLE`, 4,000, .05, 5 | .880, .870 (300) | .829, .810 (105) | .911, .905 (190) |
| D:.05:.1, `LTMLE`, 2,000, .01, 5 | .913, .893 (300) | .904, .865 (156) | .924, .924 (144) |
| D:.05:.1, `LTMLE`, 2,000, .05, 5 | .900, .893 (300) | .878, .865 (156) | .911, .911 (124) |
| D:.05:.1, `LTMLE`, 2,000, .1, 5 | .893, .893 (300) | .872, .865 (156) | .918, .918 (122) |
| D:.1:.05, `LTMLE`, 4,000, .01, 5 | .793, .783 (300) | .767, .747 (150) | .810, .810 (142) |
| D:.2:.1, `LTMLE`, 2,000, .01, 5 | .730, .693 (300) | .692, .639 (169) | .685, .663 (92) |
| D:.2:.1, `LTMLE`, 2,000, .05, 5 | .630, .693 (300) | .609, .639 (169) | .517, .500 (58) |
| *many*, `LTMLE`, 4,000, .02, 5 | .703, .767 (300) | .703, .767 (300) | none |
| *many*, `SDR`, 4,000, .02, 5 | .656, .744 (160) | .656, .744 (160) | none |
| *even*, `LTMLE`, 4,000, .02, 5 | .562, .656 (160) | .562, .656 (160) | none |
| *tree*, `LTMLE`, 4,000, .02, 5 | .744, .912 (160) | .744, .912 (160) | none |
| *tree*, `LTMLE`, 4,000, .05, 3 | .256, .912 (160) | .256, .912 (160) | none |
| Z, `LTMLE`, 4,000, .05, 5 | .813, .973 (300) | the same | none |
| Z, `LTMLE`, 12,000, .05, 5 | .390, .930 (100) | the same | none |

On law D the withheld draws cover about as the reference does, and some of these laws have too few followers for either fit to cover. On *many*, *even*, *tree* and Z the clipping itself costs coverage, up to .66, and every draw is withheld. A fit cannot tell the two groups apart when all it has is a 0.

**All registered cells that lose an interval by the ratio alone, which the 5% line showed.** The rule withholds a part of these. The replay after the code gives the shares that the "Recorded before" notes print, and a cell that loses nothing loses its note (20 draws a cell unless stated; the census table has the rest):

| study | cell | withheld | what its gate reads |
| --- | --- | --- | --- |
| `eliminated-competing-events` | `ltmle_time_varying_crossfit` | .104 of 2,800 | plug-in coverage, bias, SE ratio |
| `point-treatment-survival-crossfit` | `three_arm` | .026 to .129 of 1,600 | the same |
| the same | `three_arm_t3` | .15 | plug-in coverage of the contrast of arm 2 |
| `longitudinal-repeated-crossfit` | `law_s` | .035 of 1,600 | plug-in coverage, bias, SE ratio |
| the same | `calibration_s` | .15, at t=3 only | plug-in coverage of the contrast at t=2, where nothing is withheld |
| the same | `band_s` | 1 of 16 | the joint band, see section 5 |
| `weighted-ltmle-crossfit` | `weighted_learners` and its control | .05 | bias |
| `parametric-gformula` | `shared_g1`, `shared_g2` | .50, 1.00 | nothing: the `LTMLE` arm is not gated |
| `full-refit-bootstrap-and-derived-contrasts` | `boot_crossfit` | .50 of 8, for `never` and one contrast | the bootstrap interval |
| `cumulative-bound-rate` | C1, `auto`, in sample | .040 of 1,000 for `never` at t=5, .026 for the contrast (`c1auto.py`) | plug-in coverage, bias, SE ratio; its `trigger` and `floor` gates read the status (section 5) |
| the same | C1, the arm with the bound .01 | .236 of 246 | a declared control, which must fail |
| `survival-ctmle` | five scenarios, the hazard `LTMLE` arms beside the subject | .12 to .38 of 8 | the bias of `SurvivalCTMLE` and an RMSE ratio: no interval |
| `learner-assessment-longitudinal` | `LC` | .25 | nothing: a primary row that no verdict reads. Its module now reads the plug-in numbers |
| `long-horizon-ltmle` | `support_loss:static__k5__n4000` | 1 of 1, ratio .926 | nothing: reported |

The table is final when the second pass of the census ends. A cell that it adds is read by the rule of section 2a.

**Finding 12: a registered study that the ratio alone breaks** (implementation review, B1). `few-cluster-longitudinal-designs` counts a withheld interval as a miss, and its readings set the interval floors of clustered fits. The census had not replayed its property phase, which stopped on an error. At 30 clusters the ratio alone newly withholds .12 to .24 of the contrasts, which cover .94 to .96. Coverage is high at every value of $R$ there, below .5 too, with a right outcome model and with a constant in its place. The bound clips about 2 rows of 1,200, each a little under .01, and its median mass $m$ is .02. With the reach (`fccap.py`, 100 to 300 draws):

| design, 30 clusters | estimate | the ratio alone newly withholds | with the reach |
| --- | --- | --- | --- |
| `k2_l3_censored_end`, five folds | `always` against `never` | .237 | 0 |
| the same | rule contrasts | .187 | .020 |
| the same | stochastic contrast | .233 | .023 |
| `k2_l3_censored_end`, in sample | `always` against `never` | .153 | 0 |
| `k2_l3_none_end`, five folds | `always` against `never` | .150 | 0 |
| `k2_l3_none_end`, five folds | rule contrasts | .108 | .008 |

The table is from rev 11, whose reach is smaller for two visits and whose cut is lower. With the reach and the cut of rev 12, 200 draws of `k2_l3_censored_end` at 30 clusters newly withhold 0 of every kind.

`k3_l3_none_end` has three visits with three arms, and the clipped part is not small there. The interval of `stochastic_mean` is a claim from 14 clusters on with folds, and it covers .935 to .95. At 39 clusters the cut of rev 11 newly withholds .28 to .37 of its draws. At .65 the share is .094 with folds (941 draws) and .054 in sample (1,062), and these cover .91. The contrasts of this design are withheld in about half of the draws by either cut. They cover .78 to .90 there with no rule at all, and their floor is 40, so the study makes no claim for them.

**The replay of every design** (`replay.py`, `replayread.py`): 100 draws of the property stream for each of the 30 designs, both fits, at 12, 20 and 39 clusters of equal size and at 39 of unequal size. At or above its floor, a key loses more than .05 of its draws by the ratio alone in 93 of 1,313 readings, and by the rule in three, all of them `stochastic_mean` of the two `k3_l3` designs with an outcome at the end of the study. Review 10 read that estimate with 900 to 4,100 draws, and section 2a accepts it by name. After the code, its three keys are read by the study's own reading of a cell.

**What the reach does to the harmful laws** (share shown, coverage of the shown, coverage of the unclipped fit on the same draws):

| law | all draws, clipped and unclipped | ratio alone | the rule |
| --- | --- | --- | --- |
| law D, cell means in sample, 4,000 rows, `always` | .483, .757 | .26: .234, .234 | the same |
| C5's law, 4,000 rows, `never` | .720, .925 | 0 | 0 |
| C5's law, 1,500 rows, `never` | .837, .920 | .09: .778, .815 | .10: .800, .833 |
| C5's law, 1,500 rows, `always` | .943, .957 | .69: .951, .951 | .99: .943, .956 |
| *Stay*, 32,000 rows, in sample, five folds and `SDR` | .030 to .050, .980 to 1.00 | 0 | 0 |
| *Stay*, right model, 32,000 rows | .873, .940 | .01 | .01 |
| *Mix*, two settings of review 9 | .41 and .44, 1.00 | 0 | 0 |
| *Mix* at the cut, 5,000 rows (B1) | .907, .963 | .01 | .35: .923, .962 |
| a normal covariate with a curved tail, 2,000 and 8,000 rows | .835 and .885, .895 and .935 | .24 and .19: .604 and .763 | .63 and .31: .786 and .820; those that the reach adds cover .897 and .913 |
| law Z at 1,500 rows | .930, .920 | 0 | 0 |
| E1 | .950, .960 | .42: .953, .953 | the same |
| E2 | .950, .960 | .51: .922, .922 | .77: .935, .948 |
| D:.05:.1, 2,000 rows, bound .01, raw zeros | .913, .893 | .48: .924, .924 | .89: .914, .895 |

Scripts, jobs and the whole table: [evidence/reopen](evidence/reopen/). `cap3.py` is the prototype of rev 12, and `v3` holds its runs.

**Finding 11: the structural model check.** `StructuralNestedMean.check_model` refuses when its `LTMLE` contrast is withheld, which rev 4 did not list. In `sp_f10__model_check` the ratio is under .95 for some contrast in .68 of 1,200 draws, and the 5% line refuses none. The check rejects a true model in .069 of the draws: .061 of the 819 draws with $R<.95$, and .087 of the other 381. So the cut at .95 does not separate the draws on which the check errs. A much lower cut would, on this law: below $R=.6$ it rejects 25 of 211, elsewhere 58 of 989. No study measured the check on a contrast that the bound biases. In `sp_f10` there is almost no such bias, and on the second law that was tried it is .007 standard errors, so that run is no evidence (review 5). A biased contrast enters the statistic in full, and the check can then reject a true model. The check keeps its present condition because this row then changes nothing in it. Its docs page states the limit.

**Results per study:** [results.md](evidence/census/results.md).

## 6. Plots and assessment

No estimator, engine, target, option or status is added, so no kind joins `KINDS` or the plot matrix. Every operation reads the status as it does today, and only which estimates carry it changes. So each line is *unchanged*, with one test on a fit that the ratio withholds at 2% clipped, to show that the operation takes the status without a 5% share behind it.

| operation | answer |
| --- | --- |
| forest, effect and curve plots | unchanged: the point with no interval |
| overlap, weight, nuisance, influence and diagnostic plots | unchanged: they read the mechanism or the plug-in SE |
| `result.contrast()`, `ratio()`, restricted means | supported: each reads its own ratio. Test 11 |
| `summary()`, `to_frame()`, `assess()` | `summary()` repeats the status warning, which prints the ratio of each withheld estimate (test 10). `to_frame()` is unchanged. `assess()` still grades the mechanism at 5% of rows, and its line names the mechanism and no interval |
| `refute()`, simulation-based validation, simulated confounding | unchanged: a withheld estimate gets the point readings only |
| truncation curve | supported: the status moves with the bound by the new rule. Test 6 |
| E-values, omitted-variable bounds | unchanged: refused for these estimators |

## 7. Docs

- `docs/technical-reference/longitudinal-tmle.md:158-172`: the rule, the ratio and the reach, their derivation, the two cuts, and the limits of section 2 ("what the ratio cannot see", and the parametric model). It names four limits: an interval shown with a ratio under .95 can cover about .90, and .80 to .87 where a dozen or fewer followers or clusters carry the clipped weight; a right parametric model can lose an interval that covers; with hardly any follower neither number sees the problem; and the routes where the ratio decides alone.
- `docs/technical-reference/inference.md:1511`: the row of the status.
- `docs/user-guide/longitudinal-estimators.md`: a withheld estimate can have few clipped rows; lower the bound.
- `docs/technical-reference/method-evidence/cumulative-bound-rate.md`: the note. A new evidence page, the validation grid and the index.
- `docs/technical-reference/riesz-tmle.md:422`.
- `docs/roadmap.md`, F33: its last row names the condition of the status.
- Release notes. `python -m tests.docs_impact` lists the rest. `blip-projections.md` and the `msm=` sentence change in X338.

## 8. Order of work, and X338

1. Wait for cleverly-tmle PR 1318 (X54), which edits `estimator.py`, `msm.py` and `hazard.py`. PRs 1320 (X140, `hazard.py`) and 1321 (X326, `estimator.py`) touch other functions of the same files. They need no wait, only a merge of main.
2. The census, before any library code.
3. Rev 15: a narrow repeat on its changes, before its code. Then code and tests 1 to 14, the fast suite green in CI, the census of section 2a, the implementation review, then one independent review of the finished change.
4. Pilot, design review, declaration, run, registration, docs review, PR.

**X338 comes after this row.** The interface that it reads is that of rev 4: `sequential.omitted_curve(steps, unbounded, bounded, factor)`, and `omitted_ratio`, which returns 0 for a curve that is not finite. The ratio prints in the status warning, so X338 writes no warning of its own. For a blip the raw retention and cell probabilities can be 0 as well. The same rule serves them: a cell with an infinite curve gives $R=0$ to each coefficient that loads on it, by the exact-zero test of the loading. The first trigger of its rule becomes: a coefficient is withheld when its own $R$ is under .95. It has no reach. Its curve weighs each row of a cell by a loading that differs by row, and a reach per cell cannot say whether the clipped rows are those with a large loading. If X338 wants the exemption, its own plan derives the mass with the absolute row loadings and the outcome's scale. By linearity its omitted curve is $M^{-1}\sum_c h_c\varphi_c O_c$ over the cells' `omitted_curve_scaled`. That replaces the clipped shares and the larger of the two. The second trigger still asks whether a row *that the coefficient reads* admits a probability under .01, so X338 keeps its exact-zero test of the loading for that flag. For a blip, $O$ is the curve at the raw retention and the raw cell probabilities minus the shown one, which covers its sources 2 and 3 and leaves no question about $\kappa$. A coefficient that equals a contrast has the contrast's own ratio. The two statuses can differ in one case: a contrast also takes the status of a withheld level. X338's plan needs a revision and a repeat review for this. Its laws and its study cells still serve.

## 9. Open questions

One is with the owner: whether the intervals that the reach adds may cover about .90, where the scope asked for .925. Recommended: yes, with the limits of section 7, because the ratio alone takes good intervals from 42 of 98 registered few-cluster readings. If the answer is no, the reach goes, the ratio decides alone everywhere, and the floors of that study are read again. The second choice is settled: replacing the 5% line shows some intervals that are withheld today. It is accepted, because they cover as the unclipped fit does (finding 4) and K1 gates it.
