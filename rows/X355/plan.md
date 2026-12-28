# X355 plan: no interval when a policy uses treatment histories that no unit has

Rev 4, 2026-12-28. Rev 1 refused the fit. The [first review](plan-review.md) showed that its count let harmful cases through and stopped sound ones. Rev 2 withholds the interval by a share of the policy's population. The [second review](plan-review-2.md) confirmed that rule for means and reported contrasts, and found that quantities computed from them escaped it. The [third review](plan-review-3.md) read only the changes. Sections 10 to 12 say what became of each finding.

Code is cited at cleverly-tmle main `e5b8b2c1`. `sequential`, `hazard`, `estimator`, `frequency` and `regimen` are modules of `src/cleverly/longitudinal/`. Scripts are in [probes/](probes/), with commands and numbers in [probes/results.md](probes/results.md).

**In short.** A stochastic policy can use a treatment that no unit received after a given treatment history. The outcome model then makes up the answer there, and the fit shows a narrow interval. In the first case below that interval covers the truth in 0 of 100 samples and reads `supported`. The shipped check does not see it, because the level itself was observed, only after other histories.

This row computes the share $U$ of the policy's own population that ends up in treatment histories that no unit has. If the outcome model were wrong there by one standard deviation of the outcome, the estimate would move by $U$ standard deviations. When that is half the reported standard error or more, the estimate stays and its interval is withheld, under a new status that names the history. The row also extends the shipped warning about nearly impossible treatments, which skips policies today, to policies.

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

> An estimate reports no confidence interval, no p-value and no standard error when its policy uses treatment histories that no unit in the sample has, and an error of the outcome model there could move the estimate by half its standard error or more. The error counted is one standard deviation of the outcome. The influence curve cannot see it, because it sums over units and these histories have none. The point estimate stands and depends on the outcome model in those histories.

> Regimen 'late' at horizon 3: 23.7% of its population is in treatment histories that no unit has. The largest is A2 = 1 at time 2 after (A1 = 0).

**Alternative in the text:** report an earlier horizon, choose a policy that gives these histories no probability, or use a sample that holds them.

## 2. Theory

The estimand, the influence curve and the estimators do not change. The row withdraws intervals and adds none.

### 2.1 Why the interval cannot see it

The linear remainder is a sum over histories of (error of the outcome regression) times (error of the weight). It is small when the treatment model is right, provided each history that the policy uses has a positive chance in the data. For a history that nobody can have, no weight corrects the regression. The estimated influence curve sums residuals over units that hold a history. A history without units adds no residual, so its error moves the estimate and leaves the standard error alone.

If $U$ is the policy's share in such histories and $\delta$ the mean error of the outcome model there, the bias from them is $U\delta$. $U$ is known before the fit. $\delta$ is not in the data at all.

### 2.2 The rule

Rows of observation weight 0 are left out throughout, and all means below are weighted by the observation weights. Only categorical visits enter a history. Everything reads the whole sample.

For a regimen, let $s(h)$ be the share of the policy's population that is assigned the history $h$ (treatments only, before any event), with $s=1$ for the empty history. Let $\hat S(h)$ be the chance of being free of the event at the start of the visit, along $h$. At each treatment visit $k$, for each history $h$ before it and level $a$:

1. **The policy's step.** $\bar q(a\mid h)$ is the mean of the policy's probability of $a$ over the units at risk at $k$ (`masks.at_risk(k)`, which follow the regimen so far) that hold $h$. Then $s(h,a)=s(h)\,\bar q(a\mid h)$.
2. **Is it empty?** $F(h,a)$ is the number of units in `masks.following(k)` (they follow through $k$ and are uncensored there) that hold $h$ and $a$. When $F(h,a)=0$, add $s(h,a)\,\hat S(h)$ to $U$, and drop the history from later visits.
3. **Survival.** Otherwise $\hat S(h,a)=\hat S(h)\,(1-e)$, with $e$ the share of those $F$ units that have an event of any cause at $k$. For an outcome that is not survival, $\hat S=1$.

$U$ at horizon $t$ sums the visits up to $t$.

**The cutoff.** Let $\sigma$ be the standard deviation of the outcome: $\sqrt{\hat\psi(1-\hat\psi)}$ for a risk or a binary outcome, and otherwise the weighted standard deviation of the observed outcome at that horizon. The interval of a regimen's estimate is withheld when

$$B=\frac{U\,\sigma}{\mathrm{SE}}\ \ge\ .5,$$

with SE the analytic standard error of the estimate, by cluster if there are clusters. With $U=0$ nothing is withheld, whatever the standard error is. With $U>0$ and $\sigma=0$ or SE = 0 the interval is withheld. $\hat\psi(1-\hat\psi)$ is taken as 0 when it is negative, which can happen for `SDR`.

**Every quantity made from means is judged by its own possible shift.** Let $b_i=U_i\sigma_i$ for each mean $i$ (a regimen, horizon and cause). A quantity with gradient $\lambda$ over the means can move by $\sum_i|\lambda_i|\,b_i$. Its interval is withheld when that sum is at least half its own standard error. The gradient is the one its variance uses: 1 and -1 for a contrast, $1/\hat\psi$ on the log scale for a ratio, the time weights for a restricted mean, and the projection's derivative for a working-model coefficient. A working model with baseline terms gives a mean a different weight for each unit. There $|\lambda_i|$ is the mean over the units of the absolute weight. Taking the mean first would cancel in a coefficient that compares baseline groups, such as "late times $W$", and always show its interval (coverage .03 and 0 of 30 in the third review's law).

This is needed because two policies that agree on most of their course have highly correlated means. Take the late-start law and two policies that differ only in the late start, with 1,000 units and 20 samples per model:

| late share | $B$ of the mean | $B$ of the difference | $B$ of the ratio | `contrast()` covers | `ratio()` covers |
| --- | --- | --- | --- | --- | --- |
| .01 | .28 (shown) | 25 | 30 | .7 and .5 | 0 and 0 |
| .0005 | .01 (shown) | 25 | 30 | 1 | 0 and 0 |

A reported contrast is judged by its own $B$ only, so it can be shown when the mean of one regimen is not. A quantity that the user computes from estimates also keeps the shipped rule that a withheld input withholds it.

When both policies use the same empty history, an error there cancels in part and the sum overstates it. That is on the safe side.

| visit | what enters step 1 |
| --- | --- |
| policy node | `plan.policy_at(k)` |
| label or rule node, also one that `_resolve_plan` collapsed from a policy | 1 at `plan.arm(k)`, 0 elsewhere |
| tilt node | the tilted density that the fit itself uses, `fit.policy[k - 1]`, so $U$ of a regimen with a tilt is computed after the treatment model. The prototype tilts the observed share of the holders of $h$, which is close unless the tilt is very strong and a covariate nearly fixes the treatment (.02 against .25 in the third review's law). A tilt never asks for a level that nobody has, but the visits after it can |
| held visit (repeats an earlier decision) | no new level: $h$ stays, and only steps 2 and 3 run |
| continuous or mixed node | left out of the history, as a held visit. The density-ratio diagnostics cover it |

**The hazard model with several treatment visits and no later covariates evaluates the policy at every history, also for units that do not have it.** There $s(h)$ is not a product of steps. It is read from the fit's own paths (`PathSlots`, `hazard:2511`): the mean over all rows of the probability that the policy gives the path $h$. In the case of the scope the policy gives the level only when $W=1$ and every unit that holds the history has $W=0$. Step 1 gives 0 there, and the paths give .18.

| case | $U$, hazard model | $U$, iterated mean | $B$ |
| --- | --- | --- | --- |
| late start, n = 2,000 | .237 | .237 | 11.7 |
| the same with 15% late starters | 0 | 0 | 0 |
| the scope's law | .18 | 0 | 2.3 on the hazard model |
| the scope's law, A1 = 0 in place of the first draw (a policy collapsed to a rule) | .36 | 0 | 4.5 on the hazard model |
| level lost to censoring | .46 at horizon 2, 0 at horizon 1 | the same | flagged at horizon 2 |
| first treatment rare, 50 samples each | all flagged | all flagged | means 3.8 and 6.7 at n = 500, 7.1 and 18.5 at 2,000 (hazard, iterated mean) |
| five levels, 60 samples each | all flagged | all flagged | means 2.0 and 2.3 at n = 300, 1.2 and 1.2 at 1,000 |
| `IPSI`, tilt and then policy, n = 1,000 | | .197 | 6.4 |
| `IPSI`, odds times 100 on a level that .5% of 2,000 hold, then a policy that treats .9 of them, 30 samples | | .301, as by hand | 11.5, and today's interval covers .13 |

**What the cutoff promises.** An interval that is shown can be off by at most $.5\,\delta/\sigma$ standard errors because of empty histories. If the model is wrong there by a whole standard deviation of the outcome, a 95% interval with a normal estimate covers .92. At a cutoff of 1 it would cover .83. An error above one standard deviation is not covered by the promise.

**The harm it stops.** The late-start law with the policy's share of late starts varied, hazard model, 60 samples per setting, 720 in all, grouped by the $B$ of each sample. Here $\delta/\sigma$ is a little over .5.

| $B$ | n = 300 | n = 1,000 | n = 4,000 | contrast with "never", all n |
| --- | --- | --- | --- | --- |
| .25 to .5 (shown) | .96 of 54 | .93 of 56 | .93 of 60 | .94 of 179 |
| .5 to 1 | .88 of 66 | .88 of 64 | .93 of 60 | .94 of 181 |
| 1 to 2 | .86 of 60 | .87 of 60 | .92 of 60 | .91 of 180 |
| 2 to 3 | .70 of 37 | .67 of 52 | .62 of 60 | .81 of 180 |
| above 3 | .57 of 23 | .38 of 8 | | |

**Why the standard error and not the sample size.** A cutoff of $.5/\sqrt n$ on $U$ alone would do the same in the law above, where the standard error is close to $\sigma/\sqrt n$. It fails where the policy's weights are large. In a registered long-horizon cell (`long-horizon-categorical-ltmle`, five visits, three levels, n = 32,000, coverage at its nominal level) it would withhold .15 of the intervals, although the standard error is four times $\sigma/\sqrt n$ for the policy's mean and eleven times for the contrast, and the possible bias is at most .24 of a standard error.

**What it costs where every history is possible** and is empty by chance only. Share of samples flagged, mean of three policies, with the worst in brackets (150 samples each, no fits, the standard error computed from the true weights):

| treatment | visits | n = 200 | 1,000 | 4,000 | 16,000 |
| --- | --- | --- | --- | --- | --- |
| each level near one half | up to 4 | 0 | 0 | 0 | 0 |
| | 5 | .03 [.07] | 0 | 0 | 0 |
| | 6 | .45 [.95] | 0 | 0 | 0 |
| | 10 | .96 [1] | .90 [1] | .62 [1] | 0 |
| seldom starts (.12 at a visit) | 2 | 0 | 0 | 0 | 0 |
| | 3 | .11 [.29] | 0 | 0 | 0 |
| | 4 | .32 [.73] | .05 [.15] | 0 | 0 |
| | 5 | .60 [.97] | .23 [.63] | .05 [.14] | 0 [.01] |
| | 6 | .83 [.99] | .47 [.97] | .20 [.59] | .01 [.03] |
| almost never starts (.05) | 2 | .01 [.02] | 0 | 0 | 0 |
| | 3 | .27 [.57] | .12 [.29] | 0 [.01] | 0 |
| | 4 | .51 [.85] | .27 [.59] | .05 [.14] | 0 |
| | 5 | .76 [.96] | .48 [.88] | .21 [.57] | .05 [.15] |
| | 6 | .89 [.95] | .70 [.89] | .35 [.81] | .22 [.66] |

The worst policy is one that treats often where the data seldom do. Most of the rows with five or more visits are no new loss, because the shipped status for small cumulative probabilities withholds the interval already:

| fits of such laws, with a wrong outcome model | withheld today | newly flagged | coverage of those |
| --- | --- | --- | --- |
| even treatment, iterated mean, 6 visits (n = 200, 1,000) and 10 visits (n = 1,000, 4,000), 40 each | 160 of 160 | none | |
| seldom starts, hazard, 5 visits, n = 1,000 and 4,000, 160 each | .88 to 1 | few | |
| seldom starts, hazard, 4 visits, n = 400 and 1,000 | none | 37 and 7 of 160 | 1 |
| seldom starts, hazard, 3 visits, n = 300 | none | 12 of 160 | 1 |

So the new loss is small panels with three to five visits where treatment seldom starts. Those intervals would have covered, because the outcome model is only mildly wrong there. The data cannot show that: a sample with a history that is empty by chance and one where it is impossible look the same.

### 2.3 The whole sample, not each training fold

The shipped check of the level at a node runs in every training complement, and stays so. $U$ reads the whole sample once, in sample and cross-fitted alike. A history held by one or two units is often missing from a training fold. Those units still enter the pooled targeting step and the influence curve, so the interval is not blind to them. In 1,000 five-fold fits of sound laws with 4 visits, rev 1's count per fold would have caught 66 more fits, and the intervals of 62 of those cover. It follows that every repeat of a repeated fit has the same $U$, and only its standard error differs. With a tilt the treatment model of the repeat enters $U$ too.

### 2.4 The warning

Today, at a label or rule node, the fit warns when more than 5% of the units at risk have a probability of the plan's treatment, or of staying uncensored, below a threshold ($\max(.01, 5/(\sqrt n \log n))$). At a policy node the same share is

$$\text{mean over the units at risk of } \sum_a q(a \mid H)\,1\{g(a \mid H) < \text{threshold}\},$$

which is the shipped share when $q$ puts all its mass on one level. The probabilities at every level are already kept (`Mechanism.treatment_observed`). The censoring share is the shipped one, read at the unit's own treatment, and it is read at held visits too. In the late-start case the share is .14 at visit 2 and .17 at visit 3, and it is the same when .2% or 1% of the eligible units start late. It is 0 when 15% do, and 0 in the registered laws `base` and `four`. Today all of these are silent.

A modified treatment policy at a categorical node takes the same formula, with $q$ the levels it sends the unit to. Continuous nodes and tilts stay skipped.

### 2.5 Alternatives rejected

| alternative | why not |
| --- | --- |
| check only that the level was received at the visit, on every path (the scope's least) | it passes the late-start case, the one that reads `supported`: the level was received, after another history |
| refuse the fit | the scope allows either. A refusal takes down the other regimens and earlier horizons, makes bootstrap and jackknife refits fail when they lose the only unit of a history, and stops fits where the history is empty by chance. The point estimate is the model's in either case, and the status says so |
| rev 1's rule: a count of 10 units among those that hold the history before | it is blind when few hold it (coverage .24 in the rare-first-treatment law), to many small empty histories, and to the sample size |
| any positive $U$ | with many visits nearly every sample has some empty history |
| compare $U$ with $.5/\sqrt n$, without the standard error | needs no fit, but withholds sound intervals where the weights are large, in registered cells too (2.2) |
| estimate $\delta$ from the fitted outcome model | nothing in the data informs it |
| read the fitted treatment probabilities only | a smooth learner gives a level that nobody took a comfortable probability. As a warning they are useful (2.4) |
| require support within covariate values too | cells of covariates are as fine as the data. That is the ordinary positivity question, and the warning carries it |

### 2.6 What stays open, and goes in the docs

- **A few units instead of none.** With 1% late starters the interval covers about .72, and $U$ is 0 as soon as one unit holds the history. The fit warns (2.4). The same holds for static arms today.
- **The scope's law under the iterated mean.** $U$ is 0 there. That model asks each unit only for what the policy gives it at its own covariates, and the level is missing for $W=1$ only. This is a positivity failure in the covariates, and the warning names it when the treatment model sees $W$.
- **A learner that changes the standard error can change the answer.** $U$ and the named history do not depend on a learner, and the support table shows them whether or not the interval is withheld.
- **An outcome model that is off by more than one standard deviation of the outcome** in the empty histories.

## 2a. Four questions

1. **Can it work at all?** Yes. The [prototype](probes/proto2.py) computes $U$, and with it the rule flags every harmful case of section 1 and passes the late-start law with 15% late starters. A check that knew which histories are impossible would flag the same cases and spare the ones of the cost table.
2. **Which routes reach the code?**

   | route | with the rule |
   | --- | --- |
   | hazard model, several visits, both algorithms | $U$ from the paths: T1, T2 |
   | hazard model with covariates after baseline | $U$ from the steps: T3 |
   | iterated mean, SDR, IPW, g-computation, `IPSI` | from the steps: T3 |
   | outcome that is not survival, repeated outcomes, competing risks, more than two levels | the same function: T3 |
   | one baseline treatment, censoring | flagged at the visit where the level is lost: T4 |
   | rule node after a draw, a policy collapsed to a rule | T5 |
   | modified policy at a categorical node | T5 |
   | folds and repeats | the same $U$ in each: T6 |
   | weights | T7 |
   | clusters, few clusters | the clustered standard error enters $B$. The new status wins over every status that shows its interval, such as `few_cluster_plugin` and `unmeasured_estimand_plugin`. On the late-start law with 8 to 20 clusters the interval shown today covers .08 |
   | contrasts, ratios, `contrast()`, `rmst`, `restricted_horizons=` | their own shift and standard error: T8a |
   | bands | leave a withheld estimate out, as for every withheld status: T8b |
   | `msm=` with a policy regimen | each coefficient by its own shift: T8a. The truncation flags do not withhold a coefficient today, and that stays |
   | bootstrap | reads no status, and does not reopen the interval: T8c |
   | jackknife and replicate refits | a refit that takes the status does not count as failed (code 5). Its point estimate enters the variance, so the jump when a history empties widens the interval: T8c |
   | truncation replay, `isotonic=True`, `sensitivity` that recomputes estimates | the stored $U$ with the new standard error: T8b |
   | saved results | $U$ is a stored field: T8b |
   | `SurvivalCTMLE`, `SurvivalDRTMLE`, separable effects, learned rules, `RieszLTMLE` | take no known policy: untouched, T9. The implementer confirms each refusal |
   | unconverged fits | $U$ is computed before any fit, and the unconverged status comes first |

3. **Which input would break the rule?** Three to five visits with a treatment that seldom starts, in a small sample (2.2). One to three units in a history (2.6). A level missing for one covariate value only (2.6).
4. **What ends the row?** A registered interval that is lost at a size and floor where the study licenses it (section 5). None was in the count.

## 3. Code

1. **`_unseen_history(data, plan, horizons, paths=None)`** in `sequential`, beside `_check_policy_arm_support` (`:3735`). It returns, for every visit up to the last horizon, a small frozen record: the running share $U$, and the visit, history, level and share of the largest empty history. It returns `None` for a regimen that draws nowhere (section 1). Keys of the observed history are built visit by visit and made dense again after each, and sums use `np.bincount`, so memory is linear in the rows. The prototype's `reach` is the model.
2. **From the paths.** `paths` is the `PathSlots` of the fit: `q`, `cells`, `observed_cells` and `owner` give the policy's probability of each path per row. The path masses are summed over the visits so that a history that was dropped is not counted twice. It applies when any of the regimen's slots draws (`slots.draws`), which also catches a policy that `_resolve_plan` (`regimen:1236`) collapsed. Path masses are weighted by the observation weights, which the prototype does not do.
3. **The constant** `UNSEEN_HISTORY_BIAS: Final = 0.5`, with section 2.2 in its comment.
4. **Where $U$ runs and where it is stored.** Once per fit in `_preflight`, where the slots exist (`estimator:9200`). A regimen with a tilt is computed after each draw's fit, from the stored tilted density. After a draw's fits return and before anything is composed, one function sets the new field `RegimenFit.unseen_history` with `dataclasses.replace`, by regimen and horizon, for every cause. It must reach four sets of fits: `fits`; the tuple `MSMRegimenFit.fits`, itself replaced; the unprojected fits that `isotonic=True` keeps (above `estimator:10630`, composed at `:10667`), so it runs before the projection; and the fits that a truncation replay builds (`:14941` on), which copy the field from the draw's. `ParametricGFormula` does not set it.
5. **The shift travels as the boundary-node supplement does.** `ParameterEstimate` gets a record with one vector of shifts $b$ for the means of the fit, shared, and the gradient $\lambda$ of the estimate over them. `_estimates` and `_policy_estimates` give a mean the unit vector and a contrast 1 and -1. One function takes the record, the curve and the covariance rule, forms $\sum_i|\lambda_i|b_i$, and compares it with the analytic standard error of that rule, before a jackknife or refit variance replaces it. It returns `precedent_status((inference, UNSEEN_HISTORY_STATUS))` where the interval must go, and the record keeps the status from before. The callers run it before they build the support record (`estimator:6176`, `:6251` and the others, and the derived functions), because that record depends on the final status and a withheld estimate must not read `supported`. `make_estimate` (`influence:4798`) carries the record and refuses one that disagrees with the status it is given. In `inference/results.py` the gradient goes through `_reported_stack` and `_split_stack` like `node_gradient`, and through `transform_estimate`, `linear_functional`, `ratio_contrast` and `smooth_contrast`, so every derived quantity is tested in the same place. For `msm=` the gradient of the coefficients over the cells is the projection's Jacobian solved against $\phi\,g'$ times the weight, per unit and cell (`msm.py:1448`). The shift of a coefficient uses the weighted mean over units of its absolute value. For a function of several coefficients the shifts of the coefficients themselves take the place of $b$, added in absolute value, which is on the safe side. `restamp_cluster_reference` and the other later stamps must go through `precedent_status`.
   - **The registry.** `UNSEEN_HISTORY_STATUS = "unseen_history_plugin"` in `_inference_status`: the `InferenceStatus` literal, a `StatusRecord` with a withheld interval placed just before `truncated_cumulative_plugin` so that this reason wins when both apply, and `PARAMETER_STATUSES`.
   - **The truncation status keeps its way to a contrast.** `estimator:6227` and `:6440` read the level's final status, and the new one could now stand there in place of the truncation status. Both functions hand on the status from before the new test.
   - **Refits.** `refit_withheld` (`inference/cluster_jackknife.py:627`) lists the parameter statuses that do not make a refit fail. The new one says nothing against the point value, so `refit_withheld` reads the status from before the new test. A refit that is also truncated or has a constant node still counts as failed.
6. **The fit's warning.** `_warn_parameter_statuses` (`:6774`) adds the sentence on the largest history, as a `PositivityWarning`.
7. **`diagnostics.support()`** gains one column, `unseen_history_share`, per regimen and visit (the running $U$), so that a share below the cutoff can be seen.
8. **The at-risk warning.** `_skips_positivity` (`sequential:879`) keeps skipping continuous nodes and tilts. `_node_records` (inside `at_risk_positivity`, near `:1109`) computes the share of 2.4 from `mechanism.treatment_observed[time - 1]` and `fit.policy[time - 1]` at a policy node, and only the censoring share at a held visit. The rows at risk are those of `_hazard_rows` or `step.at_risk`. The message names "a treatment the plan draws there". `LongitudinalStageRow.share_at_risk_below_bound` fills for these nodes, and `assess()` reads it as it does for a rule.

`frequency` does not change: no check can newly fail there.

## 4. Tests

Each has a mutation that must make it fail.

| test | content | mutation |
| --- | --- | --- |
| T1 | the late-start sample: the record equals hand-computed numbers (share, visit, history, level), and $B$ equals $U\sigma/$SE from the reported numbers. At horizon 3 the interval is withheld, at horizon 1 it stays, in one fit. Estimate and plug-in standard error equal main's. The withheld estimate, on the settings of row `G62.three_node`, does not read `supported` | drop the call; check the level only; take horizon 3's $U$ for all |
| T2 | the scope's law on the hazard model: .18 by hand. The iterated mean of it: 0. The rare-first-treatment law: flagged | use the steps in place of the paths; count over the holders only (rev 1) |
| T3 | the late start on: hazard with a later covariate, iterated mean, SDR, IPW, g-computation, a mean outcome, a repeated outcome, and `IPSI` with a tilt first. One fixture with three levels and two causes. The five-level law, with a sample where no single history reaches the cutoff. Each compares $U$ with a number computed by hand, not only the status | drop the shared call; stop at a tilt; build the key with two levels; take the largest in place of the sum; read one cause's events |
| T4 | one baseline treatment, a level lost to censoring at visit 2: withheld at horizon 2 on both models, shown at horizon 1 | read treatment visits only; ignore censoring |
| T5 | a draw at visit 1, then the rule "treat if untreated before": flagged. A policy that is one-hot at the observed histories and draws elsewhere, on the hazard paths: flagged. A modified policy that moves a level where nobody is: flagged. A tilt and then "treat all": flagged. A strong tilt of a rare level and then a policy: .301 by hand, with a declared treatment model. A tilt of .02 where a covariate nearly fixes the treatment: $U$ by hand from the units. Tilts at every visit: $U=0$ | skip rule nodes; test `plan.has_policy` only; leave tilts out; use the observed shares untilted; tilt the share in place of each unit's density |
| T6 | a history held by one unit: not flagged in sample or on five folds. Without the unit: the same $U$ in both and in every repeat | supply from the training rows |
| T7 | the late starters present with weight 0 only: flagged. Unequal weights: $U$ equals the hand-computed weighted share. Rows repeated twice and weights of 2 give the same $U$. All of it on the hazard paths and on the steps | drop the mask; drop the weights |
| T8a | two policies whose means are shown and whose reported contrast, `contrast()`, `ratio()`, restricted-mean difference and working-model slope are withheld, on both models, with the shifts by hand. The coefficient of "late times $W$" is withheld. A level that is withheld and a reported contrast that is shown. A contrast of contrasts that cancels a regimen has none of its shift | inherit only; drop the gradient in each derived route; `sum` without the absolute value; the mean over units before the absolute value |
| T8b | the band leaves the estimate out. The policy covariance, the truncation replay, `isotonic=True`, and a saved and loaded result give the same status. A few-cluster fit takes the new status in place of `few_cluster_plugin`. A contrast that has the truncation status today keeps a withheld interval when its level takes the new status too | skip each of the four sets of fits; read the level's final status |
| T8c | one cluster holds the only units of a history. The full fit has $U=0$. The jackknife and `replicate_variance="refit"` fits keep their interval, wider than the analytic one. A bootstrap with draws that lose the history does not fail. A refit with the new status and a constant node counts as failed | read the final status in `refit_withheld`; let the new status hide the other |
| T9 | $B$ just below .5 is shown and at .5 withheld, on hand-made densities. A continuous outcome times 100 gives the same answer. A clustered fit uses the clustered standard error. Survival: a history whose holders all had the event before adds nothing. Fits without a policy, and fits whose histories all have units, are bit-identical to main. The status is in the registry's own tests | `>` for `>=`; another constant; leave out $\hat S$; $\sigma=1$; the unclustered error |
| T10 | the at-risk warning: a policy that gives .3 to a level of probability .001 for half the units warns with a share of .15, by hand, on both models. A policy that is one-hot in all but one far-off row gives the rule's share. A policy that gives the rare level 0 is silent. Overlap is silent. A held visit reads censoring | keep the skip; read the observed arm's probability; drop $q$ from the sum |

**Shipped tests that change.** A withheld interval breaks no fit, so few tests can move. A plugin that logs $U$ without changing anything ran over the 124 modules of `tests/unit` that hold a policy and a longitudinal estimator. Five tests hold a fit with $U\ge .5/\sqrt n$:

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

**The count so far.** $U$ was computed, tilts included, from the laws without fitting, for the study case of each longitudinal support row (nine working-model rows were not reached) and for every law below at its registered sizes.

| study | samples per law | result |
| --- | --- | --- |
| `hazard_multinode` (`base`, `four`, `onestep`), `hazard_time_varying_multinode`, `stochastic_categorical_ltmle` and its survival cells, `band_t_reference_stochastic`, `longitudinal_mtp` survival cells | 40 | $U=0$ in every sample |
| the three long-horizon studies: every primary scenario and property cell with a stochastic policy | 6 | $U=0$ in every sample, but for the cells below |
| `long-horizon-categorical-ltmle`, `policy_vs_ref__k5`, in sample and cross-fitted, n = 32,000 (interval calibration) | 40 | $B$ at most .24: none withheld |
| the same study, `crossfit_overfitting`, n = 16,000 | 40 | the registered contrast has $B$ at most .3: none withheld. The policy's mean, which is not registered there, would be in .05 |
| `support_loss` cells, n = 4,000, in two studies | 6 | the policy's mean would be withheld. These are diagnostics without a verdict |
| `few_cluster_longitudinal_designs`, 4 to 39 clusters, unequal, largest horizon | 40 up to 10 clusters, 100 from 10 on | below |

`few_cluster_longitudinal_designs` was counted with $U\ge .5/\sqrt n$, which flags at least about as many samples, because clusters widen the standard error:

| design | flagged |
| --- | --- |
| one or two visits, or two levels | 0 to 2 of 40 at 4 clusters, 0 from 6 on |
| `k3_l3_none_end`, `k3_l3_censored_end` | 2 and 3 of 40 at 4 clusters, 0 and 1 at 6, 0 of 100 from 10 on |
| `k3_l3_none_survival`, `k3_l3_censored_survival` | 13 and 19 of 40 at 4 clusters. 1 and 14 of 100 at 10, 2 and 1 at 14, 0 and 1 at 16, 0 from 20 on |
| `k3_l3_none_competing`, `k3_l3_censored_competing` | 8 and 23 of 40 at 4 clusters. 3 and 4 of 100 at 10, 0 and 2 at 14, 1 and 3 at 16, 0 from 20 on |

The package shows few-cluster intervals from a floor upward (`point-floors.csv`). For the stochastic estimates of the `k3_l3` survival and competing designs the floors are 16 to 40, so the flagged draws lie below them, or are about 1 in 100 at 16. Below a floor the package shows the interval today with a label that says so, and the flagged draws lose it. The study counts a withheld interval as a miss in coverage, so its numbers below the floors would move and its floors would not. By the rule on reruns its result stands, with a row in `tests/canonical/recorded-before.md`.

**First step of the implementation: finish the count.** Repeat it over every registered seed wherever $U>0$ was seen, with fits for $B$. Add `few_cluster_longitudinal_msm`, and every other study whose fits hold a policy: search `tests/studies` for `Stochastic(`, for plans that hold one (`tests/longitudinal_horizon_plans.py`), and for each member of `POLICY_TYPES`, `Shift(`, `JointPolicy(` and `RiskRatioTilt(` included. At this commit that adds `_design_width_longitudinal_law`, `_inverse_weight_longitudinal_laws`, `_option_trim_hazard_law`, `canonical_sequential_baselines`, `canonical_parametric_gformula`, `canonical_hazard_mtp` and `canonical_longitudinal_mtp`. The table goes to `studies.md`.

| count in a study | reading |
| --- | --- |
| 0 | nothing changes: T9 |
| above 0 | the withheld draws count as misses against every registered margin. If no verdict or floor can turn, a row in `tests/canonical/recorded-before.md`. If one could, stop and tell the coordinator |

New warnings can enter a study's count of unexpected warnings. The count runs the share of 2.4 on 20 fits of each study too.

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
