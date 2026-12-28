# X340 check of the independent plan challenge of rev 13

Checked: the challenge at plans commit `9e46707c`, the plan rev 13 and its evidence, and the library at `26816f20`. "Main's rule" is the line of 5% clipped rows. "The coded ratio" is $R<.95$ alone. "The plan" is $R<.95$ with a reach of at least .65.

**Result.** The two counterexamples are real and were reproduced with random draws. Both come from the reach and not from the ratio, and both have a small fix. The reach is worth keeping on the routes where its mass is right. Rev 13 should not be coded as written.

| finding | their rating | verdict | severity here | new with the plan, or shared with main | close before code |
| --- | --- | --- | --- | --- | --- |
| B1, retention of the observed arm at a policy node | blocker | confirmed | **blocker** | the harm is shared with main. The coded ratio removes it and the reach brings it back | yes |
| B2, clipping by the upper bound | blocker | confirmed | **blocker**, with a one-line fix | **new**: main withholds every one of these draws | yes |
| B3, the end of the row and the scope | blocker | partly confirmed | major | the gap to the scope is the plan's own and is mostly disclosed | yes, text |
| M1, what the identity proves | major | confirmed, except that the identity itself holds | major | new claim | yes, text |
| M2, the census can miss its stop | major | confirmed as a method gap; no missed stop found in six settings | major | new | no, before the merge |
| M3, gates do not read the added intervals | major | confirmed | major | new | no, before the study is declared |
| M4, reach of a working-model coefficient | major | confirmed | minor here, major for X338 | new, in the text for X338 only | no, but section 8 must drop the formula |
| M5, routes and tests | major | partly confirmed: 1 of 5 parts is a major | major for separable effects, minor for the rest | new | yes for separable effects |
| m1, tables at other cuts | minor | confirmed | minor | new | no |
| E1, the constant .5 on hazard fits (extra) | not raised with a number | confirmed here | major | shared with main, new against the coded ratio | yes |
| E2, few clusters in the clipped group (extra) | not raised | confirmed here | minor, a limit to state | shared with main | text |

Scripts: `evidence-review/reach_variants.py` (the planned reach and the repairs), `evidence-review/challenge_laws.py` (B1, B2, B3, E1), `evidence-review/static_laws.py` (the laws of `sim3.py`, and E2), `evidence-review/few_cluster_cost.py` and `evidence-review/few_cluster_read.py` (the registered few-cluster study).

In each table below an entry is the share of draws shown, then the coverage of the shown clipped intervals and of the unclipped fit on the same draws. A coverage near .47 from 1,000 draws has a Monte Carlo error of .016. One near .95 has .007 from 1,000 draws, .011 from 400 and .009 from 600.

## B1. The policy mass: confirmed, blocker

The law of the challenge has one visit, 40,000 rows, treatment probability .02, retention .20 after treatment and 1 otherwise, a known random plan that treats with probability .20, correct cell means, and a bound of .018. The planned mass is .0031 in the median draw. The right one is .1556. The median reach is .59 and should be 29.

| law, random draws | draws | all draws | main's rule | coded ratio | the plan | retention at each arm |
| --- | --- | --- | --- | --- | --- | --- |
| the law of the challenge | 1,000 | .474 / .962 | 1.00: .474 / .962 | 0 | **.968: .480 / .964** | 0 |
| the same as a hazard fit | 250 | .464 / .948 | 1.00: .464 / .948 | 0 | .952: .475 / .954 | 0 |
| the same with five folds | 200 | .450 / .950 | 1.00: .450 / .950 | 0 | .895: .458 / .961 | 0 |
| outcome .7 after treatment, constant outcome model | 300 | 0 / .967 | 1.00: 0 / .967 | 0 | **.960: 0 / .965** | 0 |
| 3,000 rows, treatment .03, bound `"auto"` | 1,000 | .738 / .905 | 1.00: .738 / .905 | .006 | **1.00: .738 / .905** | .020 |
| 8,000 rows, treatment .05, retention .5 and .95, bound .05 | 600 | .842 / .963 | 1.00: .842 / .963 | 0 | .120: .889 / .972 | 0 |
| 8,000 rows, treatment .08, retention .5 and .95, plan .5, bound .05 | 600 | .885 / .948 | .995: .888 / .951 | .002 | 1.00: .885 / .948 | .002 |
| 40,000 rows, bound `"auto"` | 200 | .940 / .940 | the same | the same | the same | the same |

The hazard column "retention at each arm" was run on 60 further draws of the first law. None was shown.

- **How natural it is.** It needs a random plan, a rare arm and dropout that depends on that arm. This is ordinary in a study of a drug with side effects. The published numbers also need a raised bound. At 40,000 rows the default bound clips nothing there. At 3,000 rows the default bound is .01 and the failure appears with no user setting, although the unclipped fit is itself weak there, with about 18 followers.
- **Against main.** Main shows all of these draws, because only .4% of the rows are clipped. So the plan is no worse than main. But the coded ratio already withholds them, and the plan claims that the reach is an upper limit. At this route it is 50 times too small, and the row exists to stop this kind of interval. That makes it a blocker for this route.
- **The plan knew the substitution but not its effect.** Section 2 says that "no fit holds" the retention of the other arms. That is a cost and not an obstacle: the fitted retention model can predict at each arm, as it does for each plan.
- **Smallest change.** `_retention_factor` in `sequential` predicts at one more design per policy arm: the observed earlier history with the arm set at the visit. The sum over arms then uses $g_{t-1}\,P(a\mid H_t)\,P(C_t=1\mid H_t,a)$. The prototype does this without a new model fit. A hazard policy reads the same mass. Test 13 needs this law as a witness, with the observed arm's retention as the mutant.
- **Alternatives tried.** Taking the larger of the planned mass and the mass from the followers' weights also withholds these draws, and needs no new prediction. It is noisy: on the registered cell with the largest loss it withholds .337 of the draws where retention at each arm withholds .200. No exemption at all for random plans with dropout is safe too, but there the ratio alone withholds up to .20 of good random-plan contrasts. Retention at each arm is the best of the three.
- **Continuous doses** do not share this error. There the density ratio of the observed dose multiplies the retention at that same dose, and the average over the rows at risk is right in expectation. This was checked by derivation and not by simulation.

## B2. The upper bound: confirmed, blocker, one-line fix

| law, `always`, constant outcome model | draws | all draws | main's rule | coded ratio | the plan |
| --- | --- | --- | --- | --- | --- |
| the law of the challenge, bounds (.01, .5), 40,000 rows | 400 | 0 / .940 | 0 | 0 | **1.00: 0 / .940** |
| bounds (.05, .95), treatment .995 and .6, 40,000 rows | 400 | .675 / .950 | 0 | 0 | **1.00: .675 / .950** |
| the same, 4,000 rows | 1,000 | .929 / .949 | 0 | 0 | 1.00: .929 / .949 |
| bounds (.05, .9), treatment .97 and .3, 4,000 rows | 1,000 | .932 / .949 | 0 | 0 | 1.00: .932 / .949 |

- **How natural it is.** The upper bound .5 is not natural. The pair (.05, .95) is: many users know symmetric bounds from point treatment, and the library accepts the pair. No default sets an upper bound under 1.
- **Against main.** Main counts these rows as clipped (.62 to .76 of the followers) and withholds every draw. The coded ratio does the same. Only the reach shows them. This is the one finding where the plan is worse than main.
- **Smallest change.** The exemption does not apply when the upper bound clips a row at risk that followed the plan so far. The ratio then decides alone. The new sentence in section 2: "The identity needs $g_t/g_{b,t}\le1$, so the reach is read only where the upper bound clips nothing." A two-sided mass $|1-g_t/g_{b,t}|$ is not a simple repair, because $v_t$ then needs both visits' shortfalls. It is not worth a derivation.
- **Cost.** None at any default. With right cell means and the bounds (.01, .5) the ratio is 1.27 and the interval stays (.973, unclipped .935, 400 draws).

## B3. The end of the row: partly confirmed, major

The scope asks for three things. Shown intervals cover no less than the unclipped fit by a declared margin. They cover at least .925 where the unclipped fit does. A clipped fit that covers keeps its interval. Or the row ends as a documented limit "if no rule separates the two".

- **The second line is not met, by design.** The reach adds draws that cover less than .925 where the unclipped fit covers more:

| law of `sim3.py` | draws | all | coded ratio | the plan | added by the reach |
| --- | --- | --- | --- | --- | --- |
| *Mix* at the cut (B1 of the study), $D=2$ | 1,500 | .884 / .957 | .019 | .364: .912 / .973 | .345: **.911 / .975** |
| *Mix*, $D=1$ | 1,500 | .930 / .945 | .335: .948 / .962 | .869: .929 / .945 | .535: .916 / .934 |
| *Mix*, binary, 20,000 rows | 800 | .869 / .961 | .006 | .136: .899 / .954 | .130: **.894 / .952** |
| *Mix*, binary, 5,000 rows | 1,000 | .913 / .963 | .053: .849 / .925 | .301: .927 / .950 | .248: .944 / .956 |
| *Stay*, 4,000 rows | 600 | .917 / .963 | .040 | .068: .927 / .927 | .028: .882 / .882 |
| curved tail, 2,000 rows | 600 | .840 / .887 | .277: .620 / .657 | .657: .794 / .835 | .380: .921 / .965 |
| curved tail, 8,000 rows | 400 | .838 / .915 | .190: .763 / .776 | .290: .767 / .784 | .100: .775 / .800 |
| *Stay*, 32,000 rows | 100 | .040 / .980 | 0 | 0 | 0 |

- **The third line is not met by any rule here.** The reverse example is right. With 100,000 rows, a small group and a constant outcome model that is correct, the clipped fit covers .939 (1,000 draws, unclipped .964), and both the coded ratio and the plan withhold every draw. With separate cell means the same frames cover .846 (.955), so there the withholding is right. Main shows both. The rule cannot tell the two apart, because it cannot see how much the outcome model borrows. Section 2 already says that it errs toward withholding for a parametric model.
- **The scope's own exit is available.** No rule separates the two cases in general, so a documented limit is the end that the scope permits. It does not forbid shipping a rule that is better than main together with that limit.
- **The stop rule.** Its own condition is met by `stochastic_mean`, and the plan excepts that key by name. The exception is disclosed. It is a change of the acceptance criteria and must be recorded as one.
- **Smallest change.** Section 2a states which scope criteria are not met and what replaces them: the shown intervals cover at least .90 under a right standard error, .925 is given up for the added set, and a right parametric model can lose its interval. The `scope.md` criteria are amended in the same change, with the owner's agreement. Section 9 must not say that nothing is open.

## M1. What the identity proves: confirmed in the text, major

- **The identity and the use of later visits are right.** The mean of one residual is not $Q_0-Q^*$ at an early visit. The sum over later visits repairs this for the reach. The wording of section 2 under "Its mean is the omitted term" must say that only the sum over visits telescopes.
- **The variance sentence is wrong.** The plan says that the hidden variance is at most about $C^2/k$ of the reported one. By Cauchy-Schwarz the standard error at the raw weights is at most $(1+C/\sqrt k)$ times the reported one, so the share is up to $2C/\sqrt k+C^2/k$. The example of the challenge attains it: $.2222+.0123=.2346$, against .0123 in the plan.
- **What it means at the cut.** At $C=.65$ a pure variance shortfall gives a coverage of .861 with 4 followers in the clipped group, .896 with 10, .920 with 30 and .934 with 100. This also explains the .87 to .90 that review 10 found with few followers. The rule survives and the sentence does not.
- **Smallest change.** Replace the sentence by the bound above and these four numbers. Say that $k$ counts clusters in a clustered fit. Say "stands in for" and not "upper limit" for the residual size, because law Q breaks a pointwise reading.

## M2. The census: confirmed as a gap, major, before the merge

The replay used 100 draws, pooled estimates of one kind, and left out the contrasts that the study composes against `always`. With a true loss of 7%, 100 draws show five or fewer losses with probability .291. The rest of this finding (failed fits, the old line rebuilt from the clipped share) had no effect in the runs below: no fit failed in 12,000.

I replayed six settings with 1,000 draws each, by estimate name and with the composed contrasts: four end-of-study designs, 30 or 39 clusters, equal and unequal sizes, both fits. This gives 98 readings at or above a committed floor.

| rule | readings that lose more than 5% (lower 95% limit) | of these, covering at least .925 | mean loss | largest loss |
| --- | --- | --- | --- | --- |
| coded ratio | **42** | 35 | .082 | .581 |
| reach, cut .33 | 3 | 2 | .018 | .552 |
| reach, cut .46 | 3 | 1 | .011 | .421 |
| **the plan, cut .65** | **2** | 0 | .005 | .194 |
| retention at each arm, cut .65 | **2** | 0 | .005 | .200 |
| no exemption for random plans with dropout | 8 | 6 | .019 | .581 |

Both readings of the plan are `stochastic_mean` on the two designs that the plan already names. On `k3_l3_censored_end` in sample at 39 clusters the withheld draws cover .897 here (194 draws, error .021), against .933 in 4,125 draws of review 10. The exception stands by the larger count. No new key appears.

**Smallest change.** After the code, replay by the registered row builder, by estimate name, with 1,000 draws for each reading whose first 100 draws lose more than 1%. The list of exceptions is frozen before it.

## M3. The gates: confirmed, major, before the declaration

K4 and B1 read all shown intervals. In B1 the added draws are nearly all of the shown ones, so that gate reads the right set. In K4 they are about a fifth, and four fifths can hide them. In my replay the added draws of K4 are .182 of 1,000 and cover .95, so nothing is hidden there now, but the gate could not show it.

**Smallest change.** K4 gets one more gate: the added draws ($R<.95$ and reach under .65) cover at least .90 by the lower 99% limit. With 9,000 draws there are about 1,640 of them, and a coverage of .94 has a lower limit of .924. One new cell takes the law of B1 with dropout, with the gate that at least .99 are withheld. The red-cell paragraph names an action for *price* and *small reach*: the plan reopens. B1 gets a pilot count (6,000, as for E2).

## M4. Working models: confirmed, minor here

The coefficient's curve multiplies each cell's residual by a loading that differs by row (`msm._influence`, the row-wise sum over cells). A scalar reach per cell cannot say whether the clipped rows are those with a large loading. The outcome scale is also not stated. Nothing in X340 reads this.

**Smallest change.** Section 8 drops the formula for a coefficient's reach. It says that X338 uses the ratio alone until its own plan carries the mass with the absolute row loadings.

## M5. Routes and tests: partly confirmed

| part | verdict |
| --- | --- |
| Derived estimates | Minor. Section 2 already adds the numerators with the absolute slopes, which gives 1.60 and .40 in the two examples. Section 3 says "adds the inputs' reaches", which reads as the wrong rule. Say "numerators, then one standard error" |
| Repeated fits | Not a defect of the plan. Section 3 already replaces the smallest ratio by the ratio and the reach of one draw |
| Stored results | Not a defect. The library keeps no compatibility with old saved results |
| Separable effects | **Major, by derivation.** The event factor at its own level has the weight composed survival over factual survival. The planned mass counts only the factual survivors, so with .8 against .08 it is 10 times too small. Smallest change: the ratio decides alone on separable targets |
| Trimmed and mixed nodes | Minor. A trim that moves a ratio already withholds the interval. The mixed node needs a test, because the branch must be chosen for each visit. The prototype chooses it for the whole fit |

Test 14 also needs a draw with $R\ge.95$ and a reach over .65 that is shown.

## m1. Tables at other cuts: confirmed, minor

`cut.py` computes .6 and prints .66, while the rule uses .65. Regenerate at .65 and label the table.

## Extra findings

**E1. The constant .5 on hazard fits lets harmful intervals through (major).** The plan says that the error of a risk can exceed .5, and gives no number. One visit, 20,000 rows, a group of .35% treated with probability .1, event probability .9 there and .05 elsewhere, a constant model and a bound of .4 (1,000 draws for the hazard fit, 600 for the other):

| fit | all | main's rule | coded ratio | the plan | reach with 1 in place of .5 |
| --- | --- | --- | --- | --- | --- |
| hazard | .796 / .964 | 1.00: .796 / .964 | .003 | **.473: .825 / .962** | .005 |
| iterated means | .803 / .963 | 1.00: .803 / .963 | .002 | .003 | not needed |

So the same data get an interval on one engine and not on the other. A risk error is never over 1, so 1 in place of .5 makes the reach a true upper limit on this route. It is the smallest change. Its cost on good hazard fits is not measured, because no registered few-cluster design uses the hazard engine. As a guide, halving the cut on the iterated-mean readings above leaves the number of heavy losers at 3.

**E2. Few clusters in the clipped group, wrong outcome model (minor, state it).** *Mix* with a covariate shared by whole clusters, 6,000 rows, 1,200 draws:

| clusters of | clusters in the clipped group | all | the plan | added by the reach |
| --- | --- | --- | --- | --- |
| 30 rows | about 8 | .914 / .954 | .398: .904 / .944 | .312: .896 / .944 |
| 10 rows | about 12 | .838 / .959 | .160: .823 / .932 | .158: **.821 / .932** |

The Monte Carlo error of the last entry is .028. The plan's "down to .87" is too good for such a panel. A lower cut does not help (.796 at .46). Main shows all of these draws at .838, so the rule does not make them worse. The docs should say "about .80 to .90 with a dozen clusters or fewer in the clipped group".

**Trimmed fits:** no further problem found by reading.

## Is the reach worth it?

Yes, on a limited set of routes. The ratio alone is not a clean end: on the registered few-cluster study it takes more than 5% of the intervals from 42 of 98 readings, and in 35 of them the lost intervals cover at least .925. Main shows them all. The reach brings this to 2 readings, both already named. Its price is that the added intervals cover about .89 to .94 where the unclipped fit covers .93 to .98 on the binding laws. That is far from the .04 to .47 which main shows on the harmful ones.

It is not worth a further derivation for the other routes. Thirteen revisions were spent, and both blockers sit where the reach was stretched past the static plan for which it was derived.

**The rule to ship.** An estimate is withheld when $R<.95$, unless its reach is under .65. The reach may be read only on:

1. static and rule plans, and categorical random plans with the retention predicted at each arm;
2. iterated-mean and `SDR` fits, and hazard fits with 1 in place of .5;
3. fits where the upper bound clips no row at risk.

Everywhere else (separable effects, upper clipping, working models) the ratio decides alone. If the prediction at each arm is not wanted, random plans with dropout also go to the ratio alone. That costs six more registered readings a loss of over 5%.

**What this rule costs.** On static plans it is the planned rule, so every number of `sim3.txt` stands. On the registered readings its mean loss is .005, the same as the plan's. On the harmful laws of B1 and B2 it shows at most .020 of the draws.

**The limits that the docs must name.**

- An interval that is shown with $R<.95$ can cover about .90, not .95. With few followers or few clusters in the clipped group it can cover about .80 to .87.
- A right parametric outcome model can lose an interval that covers. A lower bound gives it back.
- With hardly any follower in the clipped group neither number sees the problem, and the unclipped fit misses there too.
- The mean under a random plan with three visits and three arms loses about .05 to .21 of its intervals at 39 clusters.

**If the owner does not accept .90 for the added set,** the honest end is the coded ratio alone, with the losses of the few-cluster study stated and its floors read again. A cut of .46 is not a middle way. It meets the .925 line in theory, but it withholds .421 of the largest registered cell, and one key meets the stop condition.

## Is a repeat challenge due?

Yes, one. The early-challenge guide asks for a repeat when a fix changes the theory, the scope or a label, and to clear a blocker. The fixes of B1, B2, E1 and separable effects change labels, and that of B3 changes the scope. The repeat reads only rev 14's changes: the list of routes, the mass at each arm, the constant 1, the variance bound, the amended criteria and the two new gates. M2 and M3 can close by the replay and by the design review of the study.

## Not checked

The separable finding and the statement on continuous doses are derivations without a simulation. The cost of the constant 1 on good hazard fits is unknown. Of the 30 registered few-cluster designs, four were replayed. Policies over several visits with dropout were run only through the registered designs, whose dropout does not depend on the arm.
