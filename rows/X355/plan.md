# X355 plan: no interval when a policy uses treatment histories that no unit has

Rev 11, 2026-12-28 (section 18). Rev 1 refused the fit. The [first review](plan-review.md) showed that its count let harmful cases through and stopped sound ones. Rev 2 withholds the interval by a share of the policy's population. The [second review](plan-review-2.md) confirmed that rule for means and reported contrasts, and found that quantities computed from them escaped it. The [third review](plan-review-3.md) read only the changes. The [independent challenge](independent-plan-review.md) of rev 4 was [checked](independent-plan-review-check.md) finding by finding: the share was averaged over the wrong population, and a working-model coefficient could escape. Rev 5 takes the share from the fit's own weights, unit by unit. The [fourth review](plan-review-4.md) read those changes and found two narrow gaps, weights cut by a bound and tilts with declared probabilities, which rev 6 closes. The [repeat](independent-plan-review-repeat.md) of the challenge and its [check](independent-plan-review-repeat-check.md) found that the part for tilts failed with three or more levels, and where every unit that takes a level is censored. Rev 7 takes the check's formula and its other edits. The [fifth review](plan-review-5.md) read that formula and corrected it where a bound cuts the weight before a tilt (rev 8), and the [sixth](plan-review-6.md) confirmed that correction. Sections 10 to 17 say what became of each finding. Rev 10 changes one part, the shift of a contrast whose policies use the same empty history (2.2, "Policies that share an empty history"). It was written after the replay of the registered studies had turned a verdict (section 17), and read by the [seventh review](plan-review-7.md).

Code is cited at cleverly-tmle main `e5b8b2c1`. `sequential`, `hazard`, `estimator`, `frequency` and `regimen` are modules of `src/cleverly/longitudinal/`. Scripts are in [probes/](probes/), with commands and numbers in [probes/results.md](probes/results.md).

**In short.** A stochastic policy can use a treatment that no unit received after a given treatment history. The outcome model then makes up the answer there, and the fit shows a narrow interval. In the first case below that interval covers the truth in 0 of 100 samples and reads `supported`. The shipped check does not see it, because the level itself was observed, only after other histories.

This row computes the share $U$ of the policy's own population that ends up in treatment histories that no unit following the policy has. If the outcome model were wrong there by one standard deviation of the outcome, the estimate would move by about $U$ standard deviations, provided the treatment and censoring models are right. When that is half the reported standard error or more, the estimate stays and its interval is withheld, under a new status that names the history. The row also extends the shipped warning about nearly impossible treatments, which skips policies today, to policies.

## 0. Sources read

| source | what it gives |
| --- | --- |
| [scope.md](scope.md), and X347's [second repeat](../X347/independent-plan-review-repeat-2.md) and [check](../X347/independent-plan-review-repeat-2-check.md) | the finding, on one law |
| [X347 plan](../X347/plan.md) rev 6 | the neighbouring refusals (section 8) |
| `docs/technical-reference/longitudinal-tmle.md`, "Known stochastic policies", "A treatment at several nodes on the hazard path", `:161` (the truncation status) and `:176` (`share_at_risk_below_bound`) | the positivity condition ("positivity of the regimen along every path it puts mass on"), the status this one copies, the shipped warning |
| the code named in section 3 | the behavior today |

No paper was read. Section 2 is arithmetic on the sample and the linear remainder, and the cutoff comes from simulation.

## 1. Scope

**These routes accept such a policy today.** The scope named the first model only.

| route | case | today |
| --- | --- | --- |
| hazard model, several treatment visits, no later covariates | "late start": nobody who skipped treatment at visit 1 starts later, and the policy starts 30% of them. 3 visits, 2,000 rows, main-effect logistic learners | mean estimate .221 for a truth of .274, mean standard error .0084, covers in 0 of 100, reads `supported` (row `G62.three_node`) |
| the same, iterated mean | the same | .220, covers in 0 of 100, `experimental` |
| one baseline treatment, both models | every unit that took level 1 is censored at visit 2, and the policy draws level 1 with probability .5. Horizon 2, 600 rows | two learners that differ only at that level: .268 and .289 (hazard), .302 and .492 (iterated mean), each with an ordinary interval |
| both models, first treatment rare | .5% of 2,000 units take level 1 at visit 1 and none of them again at visit 2. The policy sends 45% there | covers in .20 (hazard) and .08 (iterated mean) of 50 |
| both models, five levels | 300 units, the late start is spread over four doses that nobody took late | covers in .68 and .55 of 60 |
| `IPSI`, a tilt and then "treat all" | nobody starts late, n = 1,000 | covers in .17 of 30 |
| `IPSI`, a tilt and then a policy | nobody starts late | two learners that differ only there: .308 (.281 to .336) and .426 (.397 to .456) |

When 15% of the eligible units do start late, both models cover in 95 of 100. Fits with covariates after baseline, SDR, IPW and g-computation read the same histories. That was read in the code, and T3 runs each of them.

**Ships**

1. **The share $U$ and the status `unseen_history_plugin`** (section 2.2). It withholds the interval, standard error and p-value of each estimate that the rule flags. Other regimens and earlier horizons of the fit keep theirs. The estimate and `plugin_std_error` stay, as for `truncated_cumulative_plugin`.
2. **The warning.** The shipped warning on units at risk whose treatment is nearly impossible (`at_risk_positivity`, `sequential:952`) gains policy nodes (section 2.4). It covers a level that is rare but present, and a level that is missing only for some covariate values.

**Unchanged**

- The shipped refusal of a level that no follower received at the node (`_check_policy_arm_support`).
- A regimen that draws at no visit. A regimen draws when `regimen.has_policy`, `plan.has_policy` or `has_tilt` is true. A tilt counts, because it gives units both levels, and a fixed level or a policy at a later visit is then asked for after both. Static arms and pure rules have the refusal of a regimen without followers and the shipped warning, and X347 owns what a rule without events reports.
- `ParametricGFormula`: extrapolating by the model is its method, and it already skips the preflight (`estimator:14679`).
- Every point estimate, curve and plug-in standard error, bit for bit.

**The status text** (`reason`; the fit's warning adds the names and the largest history):

> An estimate reports no confidence interval, no p-value and no standard error when its policy uses treatment histories that no unit following the policy has, and an error of the outcome model there could move the estimate by half its standard error or more. The error counted is one standard deviation of the outcome. The influence curve cannot see it, because it sums over units and these histories have none. The point estimate stands and depends on the outcome model in those histories.

For `SequentialIPW`, which has no outcome model, the last sentence of the reason is "The estimate leaves out the part of the policy's population that is in those histories." Only `GLM` learners show an interval there today.

> Regimen 'late' at horizon 3: 23.7% of its population is in treatment histories that no unit following the regimen has. The largest is A2 = 1 at time 2 after (A1 = 0).

**Alternative in the text:** report an earlier horizon, choose a policy that gives these histories no probability, or use a sample that holds them.

## 2. Theory

The estimand, the influence curve and the estimators do not change. The row withdraws intervals and adds none.

### 2.1 Why the interval cannot see it

The linear remainder is a sum over histories of (error of the outcome regression) times (error of the weight). It is small when the treatment model is right, provided each history that the policy uses has a positive chance in the data. For a history that nobody can have, no weight corrects the regression. The estimated influence curve sums residuals over units that hold a history. A history without units adds no residual, so its error moves the estimate and leaves the standard error alone.

If $U$ is the policy's share in such histories and $\delta$ the mean error of the outcome model there, the estimate moves by about $U\delta$ when the treatment and censoring models are right. $U$ is estimated from those models. $\delta$ is not in the data at all.

### 2.2 The rule

Rows of observation weight 0 are left out throughout, and $w_i$ is the observation weight scaled to mean 1. Only categorical visits enter a history. Whether a history has holders is read from the whole sample.

**The missing mass of a unit.** Let $h_i$ be the treatments of unit $i$ before visit $k$, and $q_k(a\mid H_i)$ what the plan gives level $a$ at the unit's own history. Let $W_{i,k-1}$ be the fit's cumulative weight for the unit through the visit before, tilts included and before any bound or trim, and 1 at the first visit. A follower is a unit in `masks.following(k)`: it follows the regimen through $k$ and is uncensored there. A history can have units and no follower, when the policy gives those units no such treatment at their own covariates. Then no residual enters for it either, and it counts as empty. Then

$$u_i(t)=\sum_{k\le t}W_{i,k-1}\sum_a q_k(a\mid H_i)\,1\{\text{no follower holds }(h_i,a)\},\qquad U(t)=\frac1n\sum_i w_i\,u_i(t),$$

where visit $k$ counts only units at risk there (`masks.at_risk(k)`). There is no survival factor, because units with an event are no longer at risk. Nothing is counted twice, because a history that was counted has no holders at the next visit. At a tilt with a fitted treatment model the terms have signs, and a form of the same sum that covers every plan is given below ("What a tilt visit adds"). It sums over visits, histories and empty levels.

**A policy fitted per fold, with the fold-average target.** Its estimate is $\frac1V\sum_v\hat\psi_v$, with $\hat\psi_v$ the weighted mean in fold $v$ under the fold's own policy. So the mean over the units weighs the folds equally here too: $w_i=n\,\omega_i/(V\sum_{j\in v(i)}\omega_j)$, with $\omega_i$ the observation weight and $v(i)$ the unit's fold. Every fold needs a positive total weight, as its mean $\hat\psi_v$ does; then these $w_i$ have mean 1. They replace the ones above in $U$, in the shifts of the means, contrasts and other quantities built from them, and in what the last visit adds for a contrast. A working model is refused with this target, so its sums keep the ordinary weights. Every other target keeps $w_i$ as above.

**Why the weights.** Among the units that hold a history, the covariates are distributed as in the data and not as under the policy. Take two visits where units with $W=1$ are nearly always treated at visit 1, and the policy starts the untreated late only when $W=1$. Rev 4 averaged over the holders and gave $U=.011$. The policy's own share is .19. The weights turn one into the other, and they are what multiplies a wrong prediction in the fit: if the prediction in a missing history moves by $\Delta$, the targeted regression at visit $k-1$ passes it on with weight $W_{k-1}$. The table compares $U$ with the move of the refitted estimate per unit of $\Delta$.

| law | estimator | rev 4's $U$ | $U$ | real move | truth |
| --- | --- | --- | --- | --- | --- |
| the law above | iterated mean | .0095 | .1917 | .1933 | .19 |
| | five folds | .0095 | .2042 | .2023 | .19 |
| | `SDR` | .0095 | .1917 | .1918 | .19 |
| the law above with a covariate after baseline | hazard model, `one_step` | | .1901 | .1893 | .19 |
| | iterated mean | | .1901 | .1893 | .19 |
| late start, 3 visits | iterated mean, `SDR` | .2375 | .2368 | .2366, .2364 | |

**The weight before its bound.** A bound makes the weight smaller and not the move, because the regression of the earlier visit passes the error on by itself when it is flexible enough. In the law above with an interaction in that regression and `g_bounds=.1`, the bounded weight gives $U=.032$, the raw one .195, and the estimate moves by .196 (`LTMLE` and `SDR`, 3 samples). With a main-effects regression the move is .06, so the raw weight errs on the safe side. The fit stores both (`cumulative_unbounded`). On a fit with `ratio_trim=` the weight is formed again from the plan's densities and the untrimmed probabilities. At a fitted tilt the term for the treatment model keeps the bounded weight (below).

**It needs the treatment and censoring models.** With a constant treatment learner in the law above $U$ is .0088 while the estimate moves by .014, because the outcome regressions then pass on a part that the weights do not see. This is stated in the docs, and $U$ is an estimate, not a bound.

**The hazard model with several treatment visits and no later covariates evaluates the policy at every history, also for units that do not have it.** There the mass is read from the fit's own paths (`PathSlots`, `hazard:2511`). For unit $i$ and visit $k$, it is the probability that the policy gives the unit a path whose history to $k-1$ has holders and to $k$ has none, times the unit's own chance of no event before $k$ along that path. That chance comes from the fit's initial hazards with its held cells: where every unit of a history has the event, the library holds the hazard at one, and where none has it, at zero. "Every unit" means everyone at risk with the observed history, followers or not. Followers decide only whether a history has holders. Without that step a strongly smoothed learner gives $U=.47$ in a law where nobody of the history survives and the move is 0. Rev 4 multiplied by the survival of the holders, which is wrong when the holders differ from the policy's population (.103 for a truth of .19 in one variant of the law, .188 for .10 in another; per unit it gives .190 and .102).

**The cutoff.** Let $\sigma$ be the standard deviation of the outcome: $\sqrt{\hat\psi(1-\hat\psi)}$ for a risk or a binary outcome, and otherwise the weighted standard deviation of the observed outcome at that horizon. The interval of a regimen's estimate is withheld when

$$B=\frac{U\,\sigma}{\mathrm{SE}}\ \ge\ .5,$$

with SE the analytic standard error of the estimate, by cluster if there are clusters. With $U=0$ nothing is withheld, whatever the standard error is. With $U>0$ and $\sigma=0$ or SE = 0 the interval is withheld. $\hat\psi(1-\hat\psi)$ is taken as 0 when it is negative, which can happen for `SDR`.

**Every quantity made from means is judged by its own possible shift.** Let $b_c=U_c\sigma_c$ for each mean $c$ (a regimen, horizon and cause). A quantity with gradient $\lambda$ over the means can move by $\sum_c|\lambda_c|\,b_c$, to first order. Its interval is withheld when that sum is at least half its own standard error. The gradient is the one its variance uses: 1 and -1 for a contrast, $1/\hat\psi$ on the log scale for a ratio of risks, $1/(1-\hat\psi)$ for a ratio of survival, $1/[\hat\psi(1-\hat\psi)]$ for an odds ratio, and the time weights for a restricted mean. The intervals of ratios are first order as well. The exact shift of a log ratio is a little different (.56 against .49 standard errors in the challenge's example), and the cutoff is a tolerance, so no finite-shift rule is added.

**A coefficient of a working model** multiplies each unit's loading $\ell_i=(J^{-1}h_{ic}\varphi_{ic})_j$ with that unit's missing mass before the mean. For a plan without a fitted tilt, with $u_{ic}$ from above:

$$\text{shift}_j=\sum_c\sigma_c\,\frac1n\sum_i w_i\,|\ell_i|\,u_{ic}.$$

The general form, which is the same number there, uses the terms $s_{ika}$ of the next part. The units with a positive loading and those with a negative one each have one error:

$$\text{shift}_j=\sum_c\sigma_c\sum_k\sum_h\sum_a\Bigl(\Bigl|\frac1n\sum_{\ell_i>0}w_i\ell_is_{ika}\Bigr|+\Bigl|\frac1n\sum_{\ell_i<0}w_i\ell_is_{ika}\Bigr|\Bigr).$$

One error common to both groups would cancel in a coefficient that compares them. The absolute value of each unit's term is no answer at a tilt, because there the signs come from the treatment that a unit happens to have. It overstates the shift by a factor of up to seven in the check's cases, where this form equals the move of a refit under opposite errors (.00351 for $z:W$ with one tilt and the natural course, .150 with two empty levels).

$h\varphi$ is the shipped `weighted_design` and $J$ the shipped `projection.jacobian`, which already holds the derivative of the link. The missing mass can sit in one baseline group, and then the product of two means is too small. In a law where the policy starts late only in a tenth of the units, rev 4's shift of "late times $W$" was .0149, this one is .0764, and the coefficient of a refit moves by .0765 (identity link). On the logit link they are .0861, .4672 and .4638. A function of several coefficients adds their shifts in absolute value.

This is needed because two policies that agree on most of their course have highly correlated means. Take the late-start law and two policies that differ only in the late start, with 1,000 units and 20 samples per model:

| late share | $B$ of the mean | $B$ of the difference | $B$ of the ratio | `contrast()` covers | `ratio()` covers |
| --- | --- | --- | --- | --- | --- |
| .01 | .28 (shown) | 25 | 30 | .7 and .5 | 0 and 0 |
| .0005 | .01 (shown) | 25 | 30 | 1 | 0 and 0 |

A reported contrast is judged by its own $B$ only, so it can be shown when the mean of one regimen is not. A quantity that the user computes from estimates also keeps the shipped rule that a withheld input withholds it.

**Policies that share an empty history (rev 10).** The sum over $c$ gives each mean an error of its own. At the last visit of a horizon that is not so. Every policy's regression there predicts the same quantity, the mean outcome given the unit's history and level. Take a unit $i$ and an unseen level $a$ at that visit. Let $m_c=\lambda_c\frac1n w_i s_{ia}^{(c)}$ be what the quantity moves by per unit of error of mean $c$ (0 where the policy does not use the level), $p_c$ the prediction of $c$'s own targeted regression, and $Q$ the true value. The error is $e_c=p_c-Q$, so

$$e_c-e_{o}=p_c-p_{o}$$

for any two means. The right side has no unknown. With $o$ the mean of the largest $|m_c|$ and $|e_o|\le\sigma_o$,

$$\Bigl|\sum_c m_ce_c\Bigr|\ \le\ \sigma_o\Bigl|\sum_c m_c\Bigr|+\sum_{c\ne o}|m_c|\,|p_c-p_o| .$$

The shift of the unit and level is the smaller of this and $\sum_c\sigma_c|m_c|$, and both are added in absolute value over units and levels, so the errors of two baseline groups never cancel each other.

- **It does not assume equal predictions.** The regressions of two policies are fitted on their own followers, and those can differ. The second term pays for the difference. It is 0 when the predictions agree.
- **Only at the last visit.** At an earlier visit the regression predicts the estimate of the later visits under the policy's own future, so two policies have two targets, and the sum stays. Two horizons have two outcomes, and the sum stays between them.
- **Not in sequential IPW.** It has no outcome regression. A weighted mean predicts its own value in an empty history, so the errors of two policies differ. With a late start of no effect and two policies that differ in who stays treated, netting showed an interval that covered .41 of 200 samples, and the sum withholds it.
- **Not where the last visit is a fitted tilt, not in a working-model coefficient, not at a level that an isotonic projection pooled, and not on the paths of the hazard model.** Those keep the sum, which is on the safe side.
- **Rounding.** Two equal policies leave a shift near $10^{-16}$. What is left of a sum after a saving counts as 0 when it is at most $10^{-12}$ of the sum.
- **A single mean does not change**, so no reported mean, and no contrast with a policy that has no empty history, is judged differently.

| visit | what enters $q_k$ |
| --- | --- |
| policy node | `fit.policy[k - 1]` of the draw's own plan. For a fitted policy that is the stitched plan, where each unit has the policy of its fold |
| label or rule node, also one that `_resolve_plan` collapsed from a policy | 1 at `plan.arm(k)`, 0 elsewhere |
| tilt node, declared treatment probabilities | the tilted density, as for a policy |
| tilt node, fitted treatment model | $s_{ika}$ below, which reads the unit's own level. Later visits carry the tilt in $W$ |
| held visit (repeats an earlier decision) | no new level: $h$ stays |
| continuous or mixed node | left out of the history, as a held visit. The density-ratio diagnostics cover it. A mixed node is recognised by its kind, because its two learner routes store different matrices |

**What a tilt visit adds.** Take visit $k$, a unit $i$ at risk there with positive weight, its history $h_i$, its observed level $A_i$ at the visit, and a level $a$ that no follower holds after $h_i$. For a fitted tilt with factors $\delta$ and fitted probabilities $\hat\pi$, let $D_i=\sum_b\delta_b\hat\pi_{ib}$, $q_{ia}=\delta_a\hat\pi_{ia}/D_i$ and $r_i=\delta_{A_i}/D_i$. Let $W$ be the raw weight of above and $W^b$ the bounded one that the fit uses (`step.clever`). A policy, a rule, a label and a tilt with declared probabilities have one term, $s_{ika}=W_{i,k-1}\,q_{ia}$. A tilt with a fitted treatment model has two:

$$s^{\text{raw}}_{ika}=W_{i,k-1}\,q_{ia}+W^b_{i,k-1}\,r_i\,(1\{A_i=a\}-q_{ia}),\qquad s^{\text{bd}}_{ika}=W^b_{i,k-1}\bigl[q_{ia}(1-r_i)+1\{A_i=a\}\,r_i\bigr].$$

$$U=\sum_{k}\ \sum_{h}\ \sum_{a\ \text{empty after}\ h}\ \max\Bigl(\Bigl|\,\frac1n\sum_{i} w_i\,s^{\text{raw}}_{ika}\Bigr|,\ \Bigl|\,\frac1n\sum_{i} w_i\,s^{\text{bd}}_{ika}\Bigr|\Bigr),$$

where $i$ runs over the units with history $h$ at risk at $k$. Where every term is positive, this is the $U$ from above. Where no bound binds, the two terms are equal, $s_{ika}=W_{i,k-1}[q_{ia}(1-r_i)+1\{A_i=a\}r_i]$. The same maximum is taken for each sign of the loading in the shift of a coefficient.

- **Where it comes from.** `IPSI` averages $\sum_b q_bQ_b+r\,(Q_A-\sum_b q_bQ_b)$ with weight $W_{k-1}$, plus residuals of followers (`ipsi.py:230` and `:405`). Move $Q_a$ by one unit. The first part moves by $q_a$, the second by $r(1\{A=a\}-q_a)$. No residual moves, because no follower holds $a$. With declared probabilities the second part does not exist (`ipsi.py:417`), and $q_a$ counts in full.
- **Why two terms.** The prediction's part $q_a$ reaches the estimate through the residual of the visit before with $W^b$, and through the refitted earlier regression for the rest. A flexible regression makes that $W$ in all, and one that passes nothing on leaves $W^b$. The term for the treatment model always has $W^b$. The move lies between the two ends when the earlier regression passes on between none and all of the error in each covariate group, so the larger one is then safe (2.6 has the limit). With $W$ in both places a natural course has $U=0$ under any bound, while the estimate moves by up to 5.7 standard errors, and `IPSI` has no status for truncated weights.
- **Units censored at the visit** are at risk, so they are in the sum. They do not make a level non-empty. One of them can hold the empty level, and the second term is for it. Without that term a natural course whose late starters are all censored has $U=0$ while the estimate moves by .161, and the interval covers in 48 of 100 samples.
- **What may cancel.** The error of the outcome model is taken as one number of at most $\sigma$ for each visit, history and level. Units of the same history and level are added with their signs. Visits, histories and levels have their own errors, so their absolute values are added.
- **Rounding.** A mean of at most $10^{-12}$ counts as 0. The natural course otherwise leaves values near $10^{-17}$, and the rule for SE = 0 would read them as positive.

| plan, nobody has the level at visit 2 after A1 = 0 | treatment model | $U$ | real move per unit of error |
| --- | --- | --- | --- |
| tilt 2, then treat all | constant learner | .2180 | .2180 |
| | logistic | .2722 | .2723 |
| tilt 2, then a policy | constant | .1308 | .1308 |
| | logistic | .1633 | .1634 |
| a policy, then tilt 2 | constant | .0624 | .0624 |
| | logistic | 0 | 0 |
| tilt .5, 1, 2 and 100 at both visits | constant | .0210, 0, .0272, .0053 | -.0210, 0, .0272, .0053 |
| | logistic | 0 | 0 |
| natural course, then factors 1, 4, 2 on three levels, one empty | constant | .0250 | .0250 |
| natural course, then factors 1, 4, 1.375 | constant | 0 | 0 |
| natural course, then factors 1, 4, 2, two of three levels empty | constant | .1332 | .1332 |
| natural course, everybody who takes the level is censored | logistic | .1610 | .1610 |
| a policy, then the natural course, level possible (.1) and empty by chance, bound of .05 and .1 | returns the truth | .0420, .0460 | .0420, .0460 |
| a policy, then tilt 2, the same, default bound, n = 5,000 | returns the truth | .0490 | .0491 |
| a policy, then two tilts on two and three levels, one empty, bound of .1 | logistic | .0243 | .0242 |
| tilt .2, then 20, level possible (.05) and empty by chance, n = 300, 12 samples | declared | .171 | .183 |
| | learner that returns the truth | .083 | .087 |
| tilt .2, then 5, the same | declared | .069 | .074 |
| | learner that returns the truth | .012 | .013 |

In the declared case with odds of 20 the possible bias is 3 standard errors, and the interval is shown today.

| case | $U$, hazard model | $U$, iterated mean | $B$ |
| --- | --- | --- | --- |
| late start, n = 2,000 | .236 | .236 | 11.6 |
| the same with 15% late starters | 0 | 0 | 0 |
| the challenge's law | .187 (truth .19) | .200 | 7.9 and 8.6 |
| the scope's law | .18 | 0 | 2.2 on the hazard model |
| the scope's law, A1 = 0 in place of the first draw (a policy collapsed to a rule) | .36 | 0 | 4.5 on the hazard model |
| level lost to censoring | .46 at horizon 2, 0 at horizon 1 | the same | 11.7 and 12.4 at horizon 2 |
| first treatment rare, 20 samples each | all flagged | all flagged | means 7.1 and 5.9 at n = 500, 20.6 and 8.4 at 2,000 (hazard, iterated mean) |
| five levels, 20 samples each | all flagged | all flagged | means 2.4 and 2.3 at n = 300, 1.2 and 1.2 at 1,000 |

**What the cutoff means.** .5 is a chosen tolerance. Suppose the estimate is normal, its standard error is right, and the empty histories add a fixed bias of $B$ standard errors with an error of one standard deviation there. Then a 95% interval covers .92 at $B=.5$ and .83 at $B=1$. This is a reason for the number and no statement about the intervals that remain after the choice. The size of the error is assumed and not estimated.

**The harm it stops**, scored by the limits that the fits report. The late-start law with the policy's share of late starts varied, 160 samples (iterated mean) and 120 (hazard model) per size, grouped by the $B$ of each sample. Here the error in the empty histories is a little over .5 standard deviations.

| $B$ | n = 300: iterated mean, hazard | n = 1,000 | n = 4,000 |
| --- | --- | --- | --- |
| .25 to .5 (shown) | .92 of 39, .97 of 29 | .92 of 40, .90 of 30 | .92 of 40, .90 of 30 |
| .5 to 1 | .93 of 41, .97 of 31 | .90 of 40, .90 of 30 | .95 of 40, .93 of 30 |
| 1 to 2 | .85 of 40, .90 of 30 | .82 of 40, .80 of 30 | .90 of 40, .90 of 30 |
| above 2 | .60 of 40, .67 of 30 | .70 of 40, .70 of 30 | .65 of 40, .63 of 30 |

The challenge's law with the risk in the missing history set higher than elsewhere, 40 samples (iterated mean) and 30 (hazard). Rev 4 showed 49 of 60 such intervals. Now every sample is withheld, with a smallest $B$ of 1.1.

| risk there | iterated mean, n = 500 and 2,000: today's coverage | hazard model |
| --- | --- | --- |
| the same | .83, .95 | .43, .50 |
| .1 higher | .63, .58 | .33, .37 |
| .2 higher | .43, .15 | .20, .17 |

**Why the standard error and not the sample size.** A cutoff of $.5/\sqrt n$ on $U$ alone would do the same in the law above, where the standard error is close to $\sigma/\sqrt n$. It fails where the policy's weights are large. In a registered long-horizon cell (`long-horizon-categorical-ltmle`, five visits, three levels, n = 32,000, coverage at its nominal level) it would withhold .15 of the intervals, although the standard error is four times $\sigma/\sqrt n$ for the policy's mean and eleven times for the contrast, and the possible bias is at most .24 of a standard error.

**What it costs where every history is possible** and is empty by chance only. Real fits, 25 samples (iterated mean) and 12 (hazard model) for each of three policies, one of which treats .9 where the data seldom do. The outcome model leaves out one interaction. "Newly withheld" is the share of all fits that show an interval today and would lose it, with the worst policy in brackets.

| treatment | visits | n = 300: iterated mean, hazard | n = 1,000 | n = 4,000 |
| --- | --- | --- | --- | --- |
| each level near one half | 3 to 5 | 0, 0 | 0, 0 | 0, 0 |
| seldom starts | 3 | .05 [.12], .08 [.17] | 0, 0 | 0, 0 |
| | 4 | .32 [.72], .33 [.83] | .08 [.20], .14 [.25] | 0, 0 |
| | 5 | .24 [.40], .19 [.33] | .03 [.04], .06 [.08] | 0, 0 |
| almost never starts | 3 | .23 [.48], .25 [.67] | .07 [.12], .08 [.17] | 0, 0 |
| | 4 | .60 [1], .64 [1] | .45 [.84], .50 [.92] | 0, 0 |
| | 5 | .65 [.80], .78 [.83] | .75 [.96], .78 [.92] | .04 [.12], 0 |

At 5 visits the shipped status for small cumulative weights already withholds part of these. The flagged intervals are also the worse ones: those shown today cover .75 of 263 (iterated mean) and .82 of 138 (hazard) when flagged, against .88 of 1,179 and .90 of 542 when not. So the loss is in small panels with three to five visits where treatment seldom starts, and there it falls on intervals that are too short on average. The data cannot tell a history that is empty by chance from one that is impossible.

### 2.3 Which sample decides, and when

The shipped check of the level at a node runs in every training complement, and stays so. Whether a history has holders is read once from the whole sample, in sample and cross-fitted alike. A history held by one or two units is often missing from a training fold. Those units still enter the pooled targeting step and the influence curve, so the interval is not blind to them. In 1,000 five-fold fits of sound laws with 4 visits, a count per fold would have caught 66 more fits, and the intervals of 62 of those cover.

$U$ needs the weights, so it is computed after the treatment and censoring models of a draw. It differs between repeats, multiple imputations and tuned plans, because their weights or plans differ. Each draw is judged by its own $U$, plan and standard error. The combined estimate takes the status when any draw has it, by the shipped `with_precedent_status`, as for the truncation status.

### 2.4 The warning

Today, at a label or rule node, the fit warns when more than 5% of the units at risk have a probability of the plan's treatment, or of staying uncensored, below the shipped threshold (`at_risk_lower`, `at_risk_threshold`; on `"auto"` it is $\max(.01, 5/(\sqrt n \log n))$, and an explicit bound of .05 gives .05). At a policy node the same share is

$$\text{mean over the units at risk of } \sum_a q(a \mid H)\,1\{g(a \mid H) < \text{threshold}\},$$

which is the shipped share when $q$ puts all its mass on one level. The probabilities at every level are already kept (`Mechanism.treatment_observed`). The censoring share is the shipped one, read at the unit's own treatment, and it is read at held visits too. In the late-start case the share is .14 at visit 2 and .17 at visit 3, and it is the same when .2% or 1% of the eligible units start late. It is 0 when 15% do, and 0 in the registered laws `base` and `four`. Today all of these are silent.

A modified treatment policy at a categorical node takes the same formula, with $q$ the levels it sends the unit to. Continuous nodes, mixed nodes and tilts stay skipped.

### 2.5 Alternatives rejected

| alternative | why not |
| --- | --- |
| check only that the level was received at the visit, on every path (the scope's least) | it passes the late-start case, the one that reads `supported`: the level was received, after another history |
| average the policy over the units that hold each history (rev 4) | gives .011 for a share of .19 when the holders differ from the policy's population |
| regress an indicator of the missing mass on the history | a main-effects regression gives .015 for .19 |
| read the paths for every estimator | they exist only without covariates after baseline, and ask for answers the iterated mean does not use |
| refuse the fit | the scope allows either. A refusal takes down the other regimens and earlier horizons, makes bootstrap and jackknife refits fail when they lose the only unit of a history, and stops fits where the history is empty by chance. The point estimate is the model's in either case, and the status says so |
| rev 1's rule: a count of 10 units among those that hold the history before | it is blind when few hold it (coverage .24 in the rare-first-treatment law), to many small empty histories, and to the sample size |
| any positive $U$ | with many visits nearly every sample has some empty history |
| compare $U$ with $.5/\sqrt n$, without the standard error | needs no fit, but withholds sound intervals where the weights are large, in registered cells too (2.2) |
| estimate $\delta$ from the fitted outcome model | nothing in the data informs it |
| read the fitted treatment probabilities only | a smooth learner gives a level that nobody took a comfortable probability. As a warning they are useful (2.4) |
| require support within covariate values too | cells of covariates are as fine as the data. That is the ordinary positivity question, and the warning carries it |

### 2.6 What stays open, and goes in the docs

- **A few units instead of none.** With 1% late starters the interval covers about .72, and $U$ is 0 as soon as one unit holds the history. The fit warns (2.4). The same holds for static arms today.
- **The scope's law under the iterated mean.** $U$ is 0 there, and moving the outcome model in the missing history does not move that estimate. It extrapolates one step earlier, at $W=1$ and A1 = 0, which no unit holds. That model asks each unit only for what the policy gives it at its own covariates. This is a positivity failure in the covariates, and the warning names it when the treatment model sees $W$.
- **A learner can change the answer**, through the weights in $U$ and through the standard error. Which histories are empty does not depend on a learner, and the support table shows $U$ and the largest one whether or not the interval is withheld.
- **An outcome model that is off by more than one standard deviation of the outcome** in the empty histories. $\sigma$ is one number per mean, so a baseline group whose outcome varies more can have a larger error. Since rev 10 a contrast is as exposed to this as a mean. In the seventh review's law (risk .03 to .05, true risk .60 in the empty history, more than two standard deviations from the model) both have a shift of .48 standard errors. The interval of the first policy's mean covers .733, which rev 9 shows as well, and that of the contrast .767, which rev 9 withholds.
- **A wrong treatment or censoring model** makes $U$ wrong too (2.2).
- **Groups inside a history at a fitted tilt.** An error that differs between covariate groups of one history and level is not covered there (.0010 against .0006 per unit in the check's law). For policies it is, because all terms are positive. $U$ of a tilt also reads the treatments that the units happened to get, as the estimate does.
- **Earlier visits at a tilt.** An error at a later visit also passes through the terms of the earlier visits. That part averages to 0 when the treatment and censoring models fit, for any number of visits. When they do not, $U$ can be 0 at a tilt while the estimate moves (.8 standard errors for one history in the fifth review's survival law), and a coefficient that compares baseline groups is hit harder.
- **A bound that cuts, and an earlier regression without the needed interactions.** It can carry the error into units whose weight is cut and who have little of it themselves. The move can then be above $U$ (2.5 against .2 standard errors in the sixth review's case). With the default bound this was rare and stayed below one standard error.
- **The hazard paths use the initial hazards.** When a few followers carry very large weights, the targeting moves the survival of a path, and $U$ can differ from the move (.24 against .13 with one follower). In ten such settings no interval was shown that the move would have withheld.
- **A few holders of the history before an empty one** make $U$ itself uncertain, since it is a mean of their weights. With a true share of .059 and 1,000 units, where 1% of those with $W=1$ are untreated first, 13 of 100 intervals are shown. They cover .69 without any error in the empty history, which is the ordinary problem of a rare treatment that the warning names.

## 2a. Four questions

1. **Can it work at all?** Yes. The [prototype](probes/proto3.py) computes $U$ from the weights of the fit, and with it the rule flags every harmful case of section 1, the challenge's law and the bounded weights of the fourth review, and passes the late-start law with 15% late starters. A check that knew which histories are impossible would flag the same cases and spare the ones of the cost table.
2. **Which routes reach the code?**

   | route | with the rule |
   | --- | --- |
   | hazard model, several visits, both algorithms | from the paths and each unit's own survival: T1, T2 |
   | hazard model with covariates after baseline, or one treatment visit | from the weights (`hazard_clever`, before the bound): T2, T3 |
   | iterated mean, SDR, IPW, g-computation, `IPSI` | from the weights (`step.clever`, before the bound): T2, T3. A tilt visit by the two terms of 2.2, which read the weight before and after the bound: T5. IPW has its own reason text |
   | outcome that is not survival, repeated outcomes, competing risks, more than two levels | the same function: T3 |
   | one baseline treatment, censoring | flagged at the visit where the level is lost: T4 |
   | rule node after a draw, a policy collapsed to a rule | in the history like a drawn node: T5 |
   | modified policy at a categorical node | T5 |
   | folds, repeats, imputations | each draw has its own $U$; one draw with the status is enough: T6 |
   | fitted policies, tuned plans | the draw's own plan, stitched over the folds: T6 |
   | mixed nodes, both learner routes | leave the history, by node kind: T5 |
   | weights | T7 |
   | clusters, few clusters | the clustered standard error enters $B$. The new status wins over every status that shows its interval, such as `few_cluster_plugin` and `unmeasured_estimand_plugin`. On the late-start law with 8 to 20 clusters the interval shown today covers .08 |
   | contrasts, ratios, `contrast()`, `rmst`, `restricted_horizons=` | their own shift and standard error: T8a |
   | bands | leave a withheld estimate out, as for every withheld status: T8b |
   | `msm=` with a policy regimen | each coefficient by its own shift: T8a. The truncation flags do not withhold a coefficient today, and that stays |
   | bootstrap | reads no status, and does not reopen the interval: T8c |
   | jackknife and replicate refits | a refit that takes the status does not count as failed (code 5). Its point estimate enters the variance, so the jump when a history empties widens the interval: T8c |
   | truncation replay | $U$ again, from the replay's own weights: T8b |
   | `isotonic=True` | a block of horizons that is averaged gets the same average of its shifts: T8b |
   | `sensitivity` that recomputes estimates | the stored $U$ with the new standard error: T8b |
   | `g_bounds=`, `ratio_trim=` | the weight before the bound or trim: T2 |
   | saved results | the shifts are stored: T8b |
   | `SurvivalCTMLE`, `SurvivalDRTMLE`, separable effects, learned rules | refuse a known policy. T9 holds one refusal test for each |
   | `RieszLTMLE` | stops with `KeyError: 1.0` (`riesz/longitudinal.py:679`) on every known policy, also with full support. An older fault with its own row, not touched here |
   | unconverged fits | the unconverged status comes first |

3. **Which input would break the rule?** Three to five visits with a treatment that seldom starts, in a small sample (2.2). One to three units in a history (2.6). A level missing for one covariate value only, where followers elsewhere hold it (2.6).
4. **What ends the row?** The one stopping rule of section 5: a registered verdict or floor that could turn. None has been found.

## 3. Code

1. **`_unseen_history(data, plan, fit, mechanism, paths=None)`** in `sequential`, beside `_check_policy_arm_support` (`:3735`). For each visit it returns the history key of each unit and one column $s$ per empty level, without observation weights, or one summed column where all terms are positive. At a fitted tilt there are two signed columns per empty level, $s^{\text{raw}}$ and $s^{\text{bd}}$. It also returns a small frozen record for each visit: $U$, and the visit, history, level and share of the largest empty history. It returns `None` for a regimen without a drawn visit. One function forms the sum of 2.2 from the columns with an optional loading, takes the larger end for each history, level and sign, applies the observation weights once, and drops means of at most $10^{-12}$. `fit.policy[k - 1]` is $q$. The weight is `fit.steps[k - 2].clever`, or `fit.hazard_clever[:, k - 2]` where the hazard fit has no steps, times `cumulative / cumulative_unbounded` at $k-1$ where the weight is not zero. On a fit with `ratio_trim=` the stored weight is not used, because a cross-fitted `SDR` fit trims the stored weight and the stored products differently ($U=1.62$ in one case). There the weight is the followers through $k-1$, times the product of the plan's densities at the observed levels, over the untrimmed cumulative probability of the draw's mechanism. At a tilt node outside `mechanism.known_treatment_nodes` the signed columns come from `plan.tilt_factors(k)`, the unit's own level, the weight before the bound and the stored one. Keys of the observed history are built visit by visit and made dense again after each, and sums use `np.bincount`, so memory is linear in the rows. `cells_steps`, `raw`, `tilt_signed` and `shift` in [proto3.py](probes/proto3.py) are the model.
2. **From the paths**, for a hazard fit with several treatment visits and no covariates after baseline. `PathSlots` gives `q`, `cells`, `observed_cells` and `owner`, the policy's probability of each path per row. A path counts once, at the first visit where its history has no holders, times the row's own chance of no event before that visit on that path, from the draw's initial hazards with the held cells of `HazardInputs` (`empty`, `full`, read through `cells`) applied. They count everyone at risk with the observed prefix. Followers decide only whether a history has holders. So `paths` carries the slots, the initial hazards and the held cells, which exist where a draw is built, and in a replay as `draw.initial_hazards`. It applies when any of the regimen's slots draws (`slots.draws`), which also catches a policy that `_resolve_plan` (`regimen:1236`) collapsed. `by_paths` in the prototype is the model, with a separate survival model in place of the fit's hazards.
3. **The constant** `UNSEEN_HISTORY_BIAS: Final = 0.5`, with section 2.2 in its comment.
4. **When it runs and what is stored.** After a draw's fits return and before anything is composed, one function computes the mass with the draw's own plan and sets the new field `RegimenFit.unseen_history` with `dataclasses.replace`, by regimen and horizon, for every cause. It must reach four sets of fits: `fits`; the tuple `MSMRegimenFit.fits`, itself replaced; the unprojected fits that `isotonic=True` keeps (above `estimator:10630`, composed at `:10667`), so it runs before the projection, and the projection averages the shifts $U\sigma$ of a block of horizons as it averages their levels (`_project_fits`, `:4974`); and the fits that a truncation replay builds (`:14941` on), which have other weights and are computed again. The columns by history and level are needed only by a working model. The working model's shifts are formed while they exist, and they are dropped before the result is stored. The record keeps one number per mean and one per coefficient. Without a fitted tilt they have the size of the clever weights that the fit already keeps, for each policy regimen and draw. At a fitted tilt there are two columns for each empty level. `ParametricGFormula` does not set the field.
5. **The shift travels as the boundary-node supplement does.** `ParameterEstimate` gets a record with one vector of shifts $b$ for the means of the fit, shared, and the gradient $\lambda$ of the estimate over them. `_estimates` and `_policy_estimates` give a mean the unit vector and a contrast 1 and -1. One function takes the record, the curve and the covariance rule, forms $\sum_i|\lambda_i|b_i$, and compares it with the analytic standard error of that rule, before a jackknife or refit variance replaces it. It returns `precedent_status((inference, UNSEEN_HISTORY_STATUS))` where the interval must go, and the record keeps the status from before. The callers run it before they build the support record (`estimator:6176`, `:6251` and the others, and the derived functions), because that record depends on the final status and a withheld estimate must not read `supported`. `make_estimate` (`influence:4798`) carries the record and refuses one that disagrees with the status it is given. In `inference/results.py` the gradient goes through `_reported_stack` and `_split_stack` like `node_gradient`, and through `transform_estimate`, `linear_functional`, `ratio_contrast` and `smooth_contrast`, so every derived quantity is tested in the same place. For `msm=` the loading of a unit and cell is the shipped `projection.jacobian` solved against the shipped `RegimenMSM.weighted_design` (`msm.py:312`, used at `:1448`), with no further link derivative. The shift is the sum of 2.2 over the two signs of the loading, with the observation weights once. For a function of several coefficients the shifts of the coefficients themselves take the place of $b$, added in absolute value, which is on the safe side. `restamp_cluster_reference` and the other later stamps must go through `precedent_status`.
   - **The registry.** `UNSEEN_HISTORY_STATUS = "unseen_history_plugin"` in `_inference_status`: the `InferenceStatus` literal, `PARAMETER_STATUSES`, and a `StatusRecord` with a withheld interval, placed before `trimmed_ratio_plugin` and `truncated_cumulative_plugin` so that this reason wins when both apply. All three withhold the interval.
   - **The truncation status keeps its way to a contrast.** `estimator:6227` and `:6440` read the level's final status, and the new one could now stand there in place of the truncation status. Both functions hand on the status from before the new test.
   - **Refits.** `refit_withheld` (`inference/cluster_jackknife.py:627`) lists the parameter statuses that do not make a refit fail. The new status says nothing against the point value, so `refit_withheld` reads the status from before the new test. A refit that is also truncated or has a constant node still counts as failed.
6. **The fit's warning.** `_warn_parameter_statuses` (`:6774`) adds the sentence on the largest history, as a `PositivityWarning`. For `SequentialIPW` the reason ends as in section 1.
7. **`diagnostics.support()`** gains one column, `unseen_history_share`, per regimen and visit (the running $U$), so that a share below the cutoff can be seen.
8. **The at-risk warning.** `_skips_positivity` (`sequential:879`) keeps skipping continuous nodes, mixed nodes and tilts. `_node_records` (inside `at_risk_positivity`, near `:1109`) computes the share of 2.4 from `mechanism.treatment_observed[time - 1]` and `fit.policy[time - 1]` at a policy node, and only the censoring share at a held visit. The rows at risk are those of `_hazard_rows` or `step.at_risk`, and the threshold is what `at_risk_lower` and `at_risk_threshold` return. The message names "a treatment the plan draws there". `LongitudinalStageRow.share_at_risk_below_bound` fills for these nodes, and `assess()` reads it as it does for a rule.

`frequency` does not change: no check can newly fail there.

## 4. Tests

Each has a mutation that must make it fail.

| test | content | mutation |
| --- | --- | --- |
| T1 | the late-start sample: the record equals hand-computed numbers (share, visit, history, level), and $B$ equals $U\sigma/$SE from the reported numbers. At horizon 3 the interval is withheld, at horizon 1 it stays, in one fit. Estimate and plug-in standard error equal main's. The withheld estimate, on the settings of row `G62.three_node`, does not read `supported` | drop the call; check the level only; take horizon 3's $U$ for all |
| T2 | the challenge's law: $U$ near .19 on the iterated mean, `SDR`, five folds and the hazard model, against the move of the estimate when the outcome model moves in the missing history. The same law with event rates at visit 1 of .5 and .05, and exchanged: .19 and .10 on the hazard model. The scope's law on the hazard model: .18 by hand. The iterated mean of it: 0. The rare-first-treatment law: flagged. The challenge's law with `g_bounds=(.1, 1)` and an interaction in the earlier regression, and with `ratio_trim=`: near .19, against the move. The same law where units with $W=0$ do start late and the policy starts only $W=1$: .19, although units hold the history. `ratio_trim=.95` that binds, in sample and on five folds, `LTMLE` and `SDR`: $U$ near .10, against the move, and the status is the new one by the order of code 5. One follower of the history who has the event, among 701 units at risk: the cell flags equal `HazardInputs.empty` and `full`, and the interval is withheld | the mean over the holders (rev 4); the holders' survival; the marginal survival; use the weights in place of the paths; the bounded weight; any unit in place of a follower; the stored cumulative product; the stored clever weight on five folds under a trim; the followers for the held cells |
| T3 | the late start on: hazard with a later covariate (`one_step`), iterated mean, SDR, IPW with its own text, g-computation, a mean outcome, a repeated outcome. One fixture with three levels and two causes. The five-level law, with a sample where no single history reaches the cutoff. Each compares $U$ with a number computed by hand from the weights, not only the status | drop the shared call; weights of the wrong visit; build the key with two levels; take the largest in place of the sum; read one cause's events; IPW with the common text |
| T4 | one baseline treatment, a level lost to censoring at visit 2: withheld at horizon 2 on both models, shown at horizon 1 | read treatment visits only; ignore censoring |
| T5 | a draw at visit 1, then the rule "treat if untreated before": flagged. A policy that is one-hot at the observed histories and draws elsewhere, on the hazard paths: flagged. A modified policy that moves a level where nobody is: flagged. A mixed node on both learner routes leaves the history. Every row of the tilt table in 2.2, against the move of the estimate, among them the two with three levels and one empty: $U=.0250$ (withheld) and $U=0$ (shown). Another empty level in each history, unequal observation weights, and declared probabilities. A known policy and then the natural course, with a bound that binds and a level that is empty although its fitted probability is positive, and an earlier regression that has the interactions: $U$ equals the move and is not 0. The same with a tilt of odds .2 and an earlier regression that passes nothing on: $U$ is the second end (.0294, against .0138 for the raw one). Three visits with a tilt at each, three levels at the last. The natural course where every holder is uncensored and no bound binds: 0 | skip rule nodes; test `plan.has_policy` only; leave regimens with a tilt out; leave tilt visits out; count a fitted tilt in full; the fitted probabilities in place of the observed level; leave out $1\{A_i=a\}r_i$; the absolute value of each unit; one absolute value over all histories or levels; the signed terms for declared probabilities; the raw weight in both parts at a bound; the bounded end only; the raw end only; weights without the tilt; read a mixed node's stored matrix |
| T6 | a history held by one unit: not flagged in sample or on five folds. Without the unit: flagged in both. Three repeats: each draw's $U$ equals the one from its own weights, and one flagged draw flags the median. A fitted policy with another plan in each fold: $q$ is the unit's own fold's | holders from the training rows; the first draw's $U$ for all; the first fold's plan |
| T7 | the late starters present with weight 0 only: flagged. Unequal weights: $U$ equals the hand-computed value. Rows repeated twice and weights of 2 give the same $U$. All of it on the hazard paths and on the weights | drop the mask; drop the observation weights; use them twice |
| T12 (rev 10) | two policies that share an empty history at the last visit: the shift of the reported contrast and of `contrast()` equals the formula by hand, on a fit whose two regressions predict differently there (one policy leaves out a part of the followers). On fixed masses and predictions, no true value within one $\sigma$ of every prediction gives an error above it, and the bound is met where the predictions agree and the net masses have one sign. Also: a label at the last visit, a continuous outcome in two units, three means and a `ratio()` with unequal slopes, two causes, `SDR`, five folds, observation weights, and two equal policies. Policies that share an empty history only at an earlier visit, two horizons, a tilt, and a pooled (isotonic) level keep the sum | a mutant that drops the second term, one that nets over units, one that nets at an earlier visit |
| T8a | two policies whose means are shown and whose reported contrast, `contrast()`, `ratio()`, restricted-mean difference and working-model slope are withheld, on both models, with the shifts by hand. The four routes of `ratio()` (risk or odds, risk or survival) and one nonlinear `contrast()`, against derivatives by hand. The policy that starts late only in a tenth of the units: the shift of "late times $W$" is .076 (identity) and .467 (logit), against the coefficient of a refit. A level that is withheld and a reported contrast that is shown. A contrast of contrasts that cancels a regimen has none of its shift. `IPSI(msm=)` with one tilt and the natural course and two groups of $W$: the shift of $z:W$ is .00351, and .150 with two empty levels, against refits with an error in one group at a time. The same after a policy whose weight a bound of .2 cuts: no shift is below the move | inherit only; drop the gradient in each derived route; `sum` without the absolute value; the mean over units before the absolute value; the marginal $U$ in place of the unit's mass; an extra link derivative; at a tilt the absolute value of each unit (.025), or one sum over both signs of the loading (.048); the raw weight in both parts at a bound |
| T8b | the band leaves the estimate out. A curve that `isotonic=True` averages over a horizon with $U=0$ and one with $U>0$ gives both the average shift. The policy covariance, the truncation replay, and a saved and loaded result give the same status. A few-cluster fit takes the new status in place of `few_cluster_plugin`. A contrast that has the truncation status today keeps a withheld interval when its level takes the new status too | skip each of the four sets of fits; read the level's final status |
| T8c | one cluster holds the only units of a history. The full fit has $U=0$. The jackknife and `replicate_variance="refit"` fits keep their interval, wider than the analytic one. A bootstrap with draws that lose the history does not fail. A refit with the new status and a constant node counts as failed | read the final status in `refit_withheld`; let the new status hide the other |
| T9 | $B$ just below .5 is shown and at .5 withheld, on hand-made densities. A continuous outcome times 100 gives the same answer. A clustered fit uses the clustered standard error. Survival: a history whose holders all had the event before adds nothing, on the iterated mean and on the hazard paths with a strongly smoothed learner. Fits without a policy, and fits whose histories all have units, are bit-identical to main. `SurvivalCTMLE`, `SurvivalDRTMLE`, separable effects and learned rules each refuse a known policy. The status is in the registry's own tests | `>` for `>=`; another constant; count units after their event; the raw initial hazards without the held cells; $\sigma=1$; the unclustered error |
| T10 | the at-risk warning: a policy that gives .3 to a level of probability .001 for half the units warns with a share of .15, by hand, on both models. A policy that is one-hot in all but one far-off row gives the rule's share. A policy that gives the rare level 0 is silent. Overlap is silent. A held visit reads censoring. Unequal observation weights, and an explicit bound of .05 | ignore the explicit bound; drop the observation weights; keep the skip; read the observed arm's probability; drop $q$ from the sum |

**Shipped tests that change.** A withheld interval breaks no fit, so few tests can move. A plugin that logs $U$ without changing anything ran over the 124 modules of `tests/unit` that hold a policy and a longitudinal estimator. This was done with rev 4's $U$ and the cutoff $.5/\sqrt n$, and the implementer repeats it. Five tests hold a fit above it:

| test | expected effect |
| --- | --- |
| `test_measured_targets.py::...::test_a_row_whose_one_cell_is_a_control_supports_nothing` (both engines, 1,000 of the row's rows) | none: it asserts that nothing is `supported`, and says so itself about a withheld interval |
| `test_longitudinal_policy_plumbing.py::test_r11_is_checked_in_each_outer_training_fold` | none: it asserts which fit is refused |
| `test_hazard_multinode.py::test_mutation_slots_from_plan_values_miss` | reads the estimate of a plan broken on purpose. To check |
| `test_hazard_multinode.py::test_h17_max_memory_bytes_...` and `test_baseline_memory_guard.py::test_the_preflight_reads_the_counts_...` | none: memory limits |

The support cases of the five-visit, three-level long-horizon rows run on 4,000 rows where the study has 116,000. There $U\sqrt n$ is about 4 and $B$ about 1, so a test that fits them and expects `supported` needs a larger sample or a plan without the policy. The implementer runs all support-row tests (`grep support_cases tests/unit`).

The implementer runs the same modules, `test_longitudinal_at_risk_positivity.py` and `test_longitudinal_mixed_node_sites.py` with the at-risk warning on, and checks that the examples in `docs/user-guide/longitudinal-plans.md` and `treatment-rules.ipynb` still show what their text says.

## 5. Studies

**No new study.** The row shows no new interval. It withholds some and adds a warning.

**The stopping rule and the manifest**, the only rule and the first step of the implementation. Each registered study is replayed by its own gates. The manifest lists the estimates that the study declares, including those it composes after the fit, and judges each by its own standard error. It takes every registered draw with an empty history, up to the draws at which the cell was decided. The newly withheld intervals are then marked as withheld in the study's rows, and the study's own decision function is run again, so that each gate has its own denominator: coverage over all draws counts them as misses, and gates that read shown intervals only lose them. An interval that is withheld today is not counted again. The row stops, and the coordinator is told, if a verdict, a floor or a licensed cell turns, or if a draw that could turn one cannot be replayed. Otherwise the result stands, with a row in `tests/canonical/recorded-before.md` where any draw changes. New warnings are counted in the same run, on every draw where the study counts unexpected warnings.

`studies.md` gets the table: registered seeds and sizes, the number of samples with an empty history, and the newly withheld intervals. A study without an empty history in any registered sample needs no fit.

The table comes from a search of `tests/studies` for the policy classes and for the modules of `tests/` that build plans with them, such as `longitudinal_policies`, `longitudinal_horizon_plans`, `longitudinal_mtp` and `longitudinal_ipsi`. A search can miss a plan that comes through two imports. So the manifest does not rely on it: a hook in `preflight_policy_support` records the plans of one fit of every registered study that calls a longitudinal estimator, and the manifest covers each study where a plan draws.

| studies | treatment in the manifest |
| --- | --- |
| `hazard_multinode_law`, `canonical_hazard_time_varying_multinode`, `canonical_hazard_time_varying`, the long-horizon studies (`categorical_ltmle`, `ltmle`, `sdr`, and the parity studies `ltmle_parity` and `lmtp_parity`), `few_cluster_longitudinal_designs`, `few_cluster_longitudinal_msm`, `_inverse_weight_longitudinal_laws`, `_option_trim_hazard_law`, `_design_width_longitudinal_law`, `canonical_sequential_baselines`, `canonical_parametric_gformula` (its LTMLE comparisons), `canonical_stochastic_categorical_ltmle`, `band_t_reference` and `band_t_reference_stochastic`, `support_cases` | counted: a stochastic policy or a modified policy at a categorical visit |
| `canonical_hazard_mtp`, `canonical_longitudinal_mtp`, `longitudinal_mtp_common` and `_properties`, `canonical_mtp_tuning` and `_extensions`, `mtp_tuning_properties`, `mtp_boundaries_common`, `mtp_density_tails_fits`, `mtp_pricing_common`, `mtp_tail_size_common`, `canonical_mtp_policy_variance`, `canonical_mtp_pricing_censored`, `vector_mtp_common`, `_learner_assessment_longitudinal_laws` with `learner_assessment_longitudinal` and its witnesses, `refuter_calibration_band` | counted where a visit is categorical. $U=0$ by construction where every drawn visit is continuous or mixed, and the manifest says which |
| `canonical_ipsi_repeated`, `canonical_longitudinal_incremental` and its dropout study, `canonical_categorical_incremental` with `categorical_incremental_common`, `canonical_stratified_incremental_msm`, `inverse_weight_calibration_longitudinal`, `refuter_calibration_longitudinal`, `_mediation_incremental_law` | counted. No history that is possible at its last visit had fewer than 69 rows in 40 samples (10 at n = 80,000 and more) of the repeated, categorical, longitudinal and dropout studies and of `refuter_calibration_longitudinal`, so $U=0$ there |
| studies whose estimator is for one treatment (`TMLE`, AIPTW, point survival, learned rules): `canonical_adaptive_iptw`, `canonical_stochastic_regimes`, `canonical_policy_point_mtp`, `canonical_shift_policies`, `canonical_point_mtp_tuning`, `canonical_point_survival_policies`, `canonical_known_mechanism`, `canonical_incremental_interventions`, `few_cluster_point_estimands`, `learner_assessment_dose`, `ovb_limit_coverage`, `riesz_study_tools`, the two-phase and learned-rule laws, and the like | exempt: they do not reach the longitudinal routes. The manifest lists each by name |

**The count so far.** The samples with an empty history are the same under rev 4 and rev 5, so the zeros of the first count stand.

| study | samples per law | result |
| --- | --- | --- |
| `hazard_multinode` (`base`, `four`, `onestep`), `hazard_time_varying_multinode`, `hazard_time_varying` (three levels, n = 500, 2,000, 4,000), `stochastic_categorical_ltmle` and its survival cells, `band_t_reference_stochastic`, `longitudinal_mtp` survival cells | 40 | $U=0$ in every sample |
| the three long-horizon studies: every primary scenario and property cell with a stochastic policy | 6 | $U=0$ in every sample, but for the cells below. Six samples miss a loss of 1% of the draws with probability .94, so the manifest runs them all |
| `long-horizon-categorical-ltmle` (iterated mean) and `long-horizon-sdr`, `policy_vs_ref__k5`, in sample and cross-fitted, n = 32,000 (interval calibration) | the first 40, each fitted by the study's own call | $U>0$ in 4 to 10 of 40. $B$ of the registered contrast is at most .13: none withheld |
| the same studies, `crossfit_overfitting`, n = 16,000, both arms | the first 40, fitted the same way | $U>0$ in 31 and 33 of 40. $B$ of the registered contrast is at most .31: none withheld. The policy's mean, which is not registered there, would be withheld in 18 and 15 of 40 of the in-sample control |
| `support_loss` cells, n = 4,000, in two studies | 6 | the policy's mean would be withheld. These are diagnostics without a verdict |

`few_cluster_longitudinal_designs`, the six designs with three visits and three levels, 100 samples per design, size pattern (equal, unequal) and number of clusters. Each sample with an empty history was fitted by the study's four fits, with the clustered standard error:

| clusters | samples with an empty history, of 1,200 | with a withheld mean | contrast against `never` | composed contrast against `always` |
| --- | --- | --- | --- | --- |
| 10 | 59 | 11 | 3 | 8 |
| 14 | 11 | 0 | 0 | 2, both at horizon 3 with unequal clusters |
| 16, 20 | 9, 1 | 0 | 0 | 0. The largest $B$ of any composed contrast is .47 |
| 30, 39 | 0 | none | | |

The package shows few-cluster intervals from a floor upward (`point-floors.csv`). The floor of the stochastic contrast is 40 in all six designs, so no withheld contrast is at or above a floor. The lowest floor of a stochastic mean is 10 for `none_end`, where no sample had an empty history, and 16 for `none_survival` and `none_competing`. The tightest cell that passes at 16 clusters has room for only 22 of 8,000 draws. So all 8,000 registered draws were run there, for both designs and both size patterns: 55 of 16,000 samples of each design have an empty history, a passing cell newly loses 1 to 3 intervals of 8,000, and every one keeps its verdict on coverage. The other gates and cells, among them `none_end` below 16 clusters, wait for the manifest. The designs with fewer visits or levels, and 4 to 8 clusters, were counted by empty histories only (0 to 2 of 40 for the former at 4 clusters, up to 23 of 40 for the latter).

## 6. Plots and assessment

One new status and one new column. No new estimator, engine, target, option or support key.

| operation | answer | shown by |
| --- | --- | --- |
| `summary()`, forest and curve plots, `contrast()`, bands | as for `truncated_cumulative_plugin`: the estimate without an interval, and the reason | T8a, T8b, and the registry tests, which run over every status |
| `diagnostics.support()` | the new column; the at-risk share fills at policy nodes | T1, T10 |
| `assess()` | reads the status through its record | registry tests |
| `sensitivity`, `refute()`, `validate()` | the answer each gives for a withheld parameter status | T8b |
| `planned_fits` | unchanged | parity test |

`KINDS` and the plot matrix gain what the status registry's own tests ask for.

## 7. Docs

- `technical-reference/longitudinal-tmle.md`: "Known stochastic policies" (the rule, the cutoff and its reason, section 2.6), the hazard path's table (positivity row), and `:176` on `share_at_risk_below_bound` at policy nodes.
- `technical-reference/inference.md`: the table of statuses (`:1581`).
- `technical-reference/scope-and-refusals.md:51`, `user-guide/longitudinal-plans.md`, `user-guide/longitudinal-estimators.md:613`, `user-guide/assessment.md:779` and `user-guide/survival.md:120`.
- The roadmap: one condition that reopens the status (a bound on the outcome model's error in an unseen history). The record's `reopened_by` needs it.
- The release note: some policies that showed an interval no longer do, and others warn.
- `python -m tests.docs_impact` for the rest.

## 8. Order of work and dependencies

1. **Land X355 first, before X347.** X355 needs neither X337 nor X347, and X347 waits for X337. X355 is also the row that fixes a wrong interval reading `supported`.
2. **What X355 assumes of X347: nothing in code.** X347 puts weight masks inside `_require_regimen_followers` and `_check_policy_arm_support`. X355 edits neither and has its own mask. The two change neighbouring lines, so the later one takes main. X347's T5 (a stochastic regimen at its limit) must use samples without an empty history, which its one-visit laws are. If X347 lands first, nothing here changes but line numbers.
3. **No overlap with X347's rule cases.** A rule that assigns a treatment nobody took stays with X347 and the shipped warning, because X355 acts on regimens with a policy only.
4. Steps: the count of section 5; code 1 to 7 with T1 to T9; the at-risk warning with T10; docs; implementation review; the independent review of the finished change; merge.

## 9. Open questions

| question | recommended answer |
| --- | --- |
| 1. Should static arms and pure rules without any drawn visit take the status? | No. A static arm without followers is refused already. For a rule, the history is a function of the covariates, so an empty one is a positivity failure in the covariates, which the shipped warning names |
| 2. Should a rare history (one to three units) lose its interval too? | No. No clean line separates it from ordinary weights, and the warning names it |

## 10. Remediation of the first review

| finding | answer |
| --- | --- |
| 1 (blocker) demand resets at each history | adopted: the share is carried forward from visit 1 (2.2). The review's law is flagged in 200 of 200 samples, and is in T2 |
| 2 the number 10 | adopted, one step further: the cutoff follows the fit's standard error, because $\sqrt n$ alone misjudges fits with large weights (2.2). The false sentence is gone |
| 3 many small empty histories | adopted: $U$ is a sum. The review's law is flagged in 240 of 240 samples, and is in T3 |
| 4 a tilt first; a policy collapsed to a rule | adopted (table in 2.2, code 2, T3, T5) |
| 5 `few_cluster_longitudinal_designs`; search pattern; "no unit" in a message | adopted: counted (section 5), search widened. With no refusal, the study's reader of refusal texts is not touched |
| 6 `msm=` | adopted (2a, T8) |
| 7 routes missing in T3 | adopted |
| 8 the text for the second demand | gone with the refusal. The text gives the share of the policy's population on both routes |
| 9 definitions | adopted (2.2) |
| 10 failed refits | closed in rev 3 (section 11, finding 4) |
| 11 averages hide the worst policy | adopted |
| 12 tests and docs | adopted (sections 4 and 7) |
| 13 "95% confidence" | the sentence is gone |

## 11. Remediation of the second review

| finding | answer |
| --- | --- |
| 1 (blocker) derived quantities only inherit | adopted: each carries its own shift through its gradient (2.2, code 5, T8a). In the review's law the difference has $B=25$ and the ratio 30 |
| 2 a tilt and then a fixed level | adopted: a tilt counts as a draw, and its visit uses the tilted share, because the observed share is far too small after a strong tilt of a rare level (sections 1 and 2.2, code 1, T5). $U=0$ on the study case of every support row with a tilt |
| 3 `few_cluster_plugin` shows its interval | adopted: the new status wins (2a, T8b), and section 5 is corrected |
| 4 refits counted as failed | adopted: an exception in `refit_withheld` (code 5, T8c) |
| 5 the truncation status of a level can get lost | adopted (code 5, T8b) |
| 6 four sets of fits; $U$ at every visit | adopted (code 1 and 4, T8b) |
| 7 T3 and T7 | adopted |
| 8 which standard error; negative variance of a risk | adopted (2.2, code 5) |
| 9 a shared empty history | stated (2.2), and goes in the docs |
| 10 `SurvivalDRTMLE` | adopted (2a) |

## 12. Remediation of the third review

| finding | answer |
| --- | --- |
| 1 a working-model coefficient that compares baseline groups | adopted: the absolute value is taken for each unit (2.2, code 5, T8a) |
| 2 the tilt of the overall share | adopted: the fit's own tilted density (2.2, code 4, T5) |
| 3 the exception for refits can hide another status | adopted: the status from before the new test is read (code 5, T8c) |
| 4 the support record | adopted (code 5, T1) |

## 13. Remediation of the independent challenge

The check's verdicts are in brackets. A check by hand or by a refit is named in the section cited.

| finding | answer |
| --- | --- |
| 1 (blocker) the share is averaged over the holders | adopted: the missing mass of each unit comes from the fit's own weights, and on the hazard paths from the unit's own survival (2.2, code 1, 2 and 4, T2). Every sample of the challenge's law is now withheld |
| 2 (blocker) the shift of a working-model coefficient | adopted: loading times missing mass per unit, no extra link derivative (2.2, code 5, T8a) |
| 3 (major) the tilt | adopted: a tilt visit adds only what the term for the treatment model does not cancel, later visits count with the tilt's weights (replaced in rev 7, see section 15) |
| 4 (minor) the cutoff | adopted: called a chosen tolerance, with its assumptions (2.2) |
| 5 (minor) gradients | adopted: first order, stated; four ratio routes and a nonlinear contrast in T8a |
| 6 (minor) the cost table | adopted: real fits, reported limits, a policy that treats .9 (2.2) |
| 7 (major) the study count | adopted: one stopping rule, a list of every study with a policy, every draw fitted on the study's own call (5) |
| 8 (minor) routes | adopted: a text for IPW, per-draw plans, mixed nodes, refusal tests (1, 2a, T5, T6, T9). The `RieszLTMLE` fault is older and gets its own row |
| 9 (nit) the threshold | adopted: the shipped functions (2.4, T10) |

## 14. Remediation of the fourth review

| finding | answer |
| --- | --- |
| 1 (blocker) bounded weights | adopted: the weight before its bound (2.2, code 1, T2). In the review's law with a bound of .1, 0 of 100 intervals are now shown, where 34 were |
| 2 (blocker) tilts with declared probabilities, or a level that is empty by chance | adopted: in full when declared, and otherwise the part that does not cancel. Replaced in rev 7, see section 15 |
| 3 (major) held cells on the hazard paths | adopted (2.2, code 2, T9). $U=0$ in the review's law |
| 4 (major) tests | adopted: T2, T5, T9 |
| 5 (minor) "no unit has" | adopted: "that no unit following the policy has" (1, 2.2, T2) |
| 6 (minor) `isotonic=True` | adopted: the shifts are averaged as the levels are (code 4, T8b) |
| 7 (minor) $U$ is noisy with few holders | stated (2.6) |
| 8 (minor) the signature | adopted (code 1 and 2) |
| 9 (nit) leftovers | adopted (4, 5, 2.6) |

## 15. Remediation of the repeat of the challenge

The verdicts are those of the [check](independent-plan-review-repeat-check.md), which wrote and ran the fixes. They are taken unchanged.

| finding | answer |
| --- | --- |
| 3 (blocker) the average at a tilt, confirmed and wider than reported | adopted: the formula of 2.2 with the unit's own level, which also covers units that hold a level and are censored (code 1, T5). It equals the move of the estimate in every constructed case |
| T5 (major, text) | adopted: the old row is gone |
| a working model over tilts (found by the check) | adopted: one error for each sign of the loading (2.2, code 5, T8a) |
| 1a (minor for the plan) held cells | the words were right and are now explicit (2.2, code 2, T2). The prototype is corrected |
| 1b (minor) ratio trim | adopted: the weight is formed again (2.2, code 1, T2). The prototype is corrected |
| 7 (major for the evidence) composed contrasts | adopted: counted (5). No verdict turned in what was run |
| 7 (minor) gates that read shown intervals only | adopted: each study's own decision function is run again (5) |

## 16. Remediation of the fifth review

| finding | answer |
| --- | --- |
| 1 (blocker, narrow reach) a bound before a fitted tilt | adopted unchanged: two terms, and the larger end (2.2, code 1, 2a, T5, T8a). The plan's prototype was rerun and gives the review's corrected numbers. Tilt numbers without a binding bound do not change |
| 2 (minor) what earlier visits pass on | stated (2.6) |
| 3 (minor) tests | adopted (T5, T8a) |
| 4 (nit) T8a and the registry sentence | adopted |

The [sixth review](plan-review-6.md) read this correction and found no blocker. Its limit is in 2.6 and its two nits are in T5 (rev 9).

## 17. Rev 10: a verdict turned in the replay

The stopping rule of section 5 applied. In `long-horizon-sdr`, scenario `sdr_policy_k5` (five visits, three levels, n = 44,000, 1,200 samples), the policies `mix` and `taper` differ only at visit 1, where `taper` always takes the top level and `mix` takes it half of the time. `mix` gives every path of `taper` half of the probability that `taper` gives it. In 84 samples a history of visit 5 is empty. Rev 9 withholds the registered difference in 30 of them, because it adds $\sigma U$ of both policies and divides by the small standard error of the difference. Counted as misses, its Wald coverage goes from .948 to .928 (99% lower limit .906, floor .90) and still passes. Its bootstrap coverage goes from .930 to .909, lower limit .886, and fails.

The change was therefore made after a result was seen. It is adopted for its derivation, which the second review had already given in part ("at most $\sum_h|s_1(h)-s_2(h)|\,|\delta(h)|$ ... or store the shares by history"), and not because the study passes. No constant was chosen and the cutoff stays. The condition set beforehand was: a harmful case that rev 9 withholds and the new form shows ends the change. **The condition was restated after its result.** The [seventh review](plan-review-7.md) found such a case, with an error of more than two standard deviations of the outcome. The rule claims nothing beyond one, and there it already shows the mean of the same policy with a lower coverage. The condition now reads: a case with an error of at most $\sigma$ that rev 9 withholds, and that the new form shows with a bias above $B$. The case stands in 2.6 and in the docs as a limit. The independent review is asked to judge this step.

`studies/shared.py` measures it. Three visits, nobody untreated at visit 1 is ever treated later, and both policies start such units at visit 3 with the shares in the table. "Effect 1.5" gives a late start an effect that no sample shows, and "-.6" the one the model predicts. One prediction per law, 1,000 units, 30 samples (1,200 in the two rows near the cutoff), iterated mean. `SDR` and five folds agree to the second digit.

| first visit | late shares | $B$ rev 9 | $B$ rev 10 | bias in standard errors, effect 1.5 | coverage, effect 1.5 |
| --- | --- | --- | --- | --- | --- |
| .5 and .5 | .3 and 0 | 23 | 23 | -19 | 0 |
| | .3 and .15 | 70 | 23 | -19 | 0 |
| | .3 and .25 | 256 | 23 | -19 | 0 |
| | .05 and .04 | 213 | 24 | -19 | 0 |
| .5 and .9 | .3 and .3 | 12 | 6.8 | -6.0 | 0 |
| .9 and .5 | .1 and .2 | 6.5 | 4.1 | 4.1 | .03 |
| .5 and .9 | .02 and .02 | .70 | .38 (shown) | -.30 | .940 |
| | .026 and .026 | .91 | .50 (withheld) | -.40 | .928 |

In these laws every harmful case stays withheld, and the bias never passes $B$ of rev 10. At the cutoff the coverage is what 2.2 accepts there (.92). Rev 9 counts up to eleven times too much, because the standard error of a difference shrinks with the difference of the policies, and the possible error does too. The plan's own harmful contrasts (two policies of which one never starts late) have no shared empty history and keep their $B$ of 25 and 30.

After the build, the 84 samples of `sdr_policy_k5` with an empty history were fitted again by the study's own call: none loses an interval.

### The seventh review

| finding | what became of it |
| --- | --- |
| 1 (major, text) the condition and the claims | adopted: the condition is restated openly above, the claims are limited to the laws run, and the case is in 2.6 and the docs |
| 2 (minor) rounding of equal policies | adopted (2.2, T12) |
| 3 (minor) T12 | adopted, with a mutant for each branch |
| 4, 5 (nits) | adopted |

### The implementation review of rev 10

It found that the code netted a sequential IPW contrast too (the bullet in 2.2). It also found that a share was read as 0 when the treatment model gives no finite prediction, as the default model of `SequentialGComputation` does at an empty level. Such a share is now unknown, and it withholds. [implementation-review.md](implementation-review.md) has the table.

## 18. Rev 11: the folds of a fitted policy

The test T6 on a fitted policy could be written only after [X362](../X362/scope.md) merged. The example that showed the fault has equal observation weights, folds of 600, 300 and 300 units, of which 307, 150 and 143 are untreated at visit 1, and fold policies that start 0, .3 and .6 of the untreated late. The estimate moves by $\frac13(0+.3\cdot\frac{150}{300}+.6\cdot\frac{143}{300})=.145$ per unit of error in the missing history: that is the move of a refitted `SDR`. `LTMLE` moves by .130, because its fluctuation passes on a little less. Rev 10's $U$ was $(.3\cdot150+.6\cdot143)/1200=.109$, because it averaged over the units while the estimate averages the folds equally. The committed test is another example: fold policies of .1, .3 and .6 and unequal observation weights, whose total also differs by fold. It checks the share, each unit's mass and the shift of a contrast. With equal observation weights and folds of equal size rev 10 and rev 11 give the same $U$, and the folds of a study are near equal, so the fault shows only with unequal folds or unequal weight per fold. Rev 11 takes the weights of the estimate (2.2, "A policy fitted per fold"). Nothing else in the rule changes, and a fit without that target keeps its numbers.
