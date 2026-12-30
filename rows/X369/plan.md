# X369 Keep each fold's fitted policy in the jackknife refits

Rev 5, 2026-12-30

Code at cleverly-tmle `3e2fe8ff`. `estimator.py`, `regimen.py` and `data.py` are in `src/cleverly/longitudinal/`, and `inference.md` is in `docs/technical-reference/`.

## 0. Sources

| source | locator | what it gives |
| --- | --- | --- |
| Hubbard, Kherad-Pajouh and van der Laan (2016), doi:10.1515/ijb-2015-0013 | Section 2 and Theorem 1, as `src/cleverly/interventions/fitted.py:3` and `docs/references.md:1424` record from a first-hand reading. Not read again for this plan | the target $V^{-1}\sum_v\Phi(P_0,d_{n,v})$, the average over folds at the policies this split gave. The step that makes a policy may read its training rows in any way. The variance is $V^{-2}\sum_v\sigma_v^2/n_v$ under two conditions: each fold's estimator is linear for its fixed policy, and each fold's curve settles to a limit |
| Fang, Wang, Hu and Li, arXiv:2510.08438 | Section 3.3, as `src/cleverly/inference/cluster_jackknife.py:19` records | the formula of the cluster jackknife, with no theorem |

No source gives a jackknife for a fold-average target. Section 2 derives it from the expansion that the shipped jackknife already rests on.

## 1. Scope

**The defect.** `LTMLE(cluster_variance="jackknife")` with a `FittedPolicy` at a categorical visit calls the user's fitting step again in every refit. The target is the mean under the policies that the full fit's folds got. A refit with another policy estimates another target, and the jackknife counts the gap between the targets as sampling error.

**What ships.**
1. Each refit keeps the policy that each fold of the full fit got. The nuisances and the targeting are refitted as before.
2. A refit of `LTMLE` whose targeting did not converge counts as a failed refit. The interval is withheld with the shipped status `jackknife_refit_plugin`, and the shipped warning says why. This holds for static regimens too. Today such a refit enters the variance without a word, unless another status (a separated score) already withholds it.
3. The support reason of each interval that reads a `FittedPolicy` at a categorical visit states the limit near a tie of two policies.
4. `refit` with several supplied splits is refused beside the jackknife, and for a fold-average target. Today the check reads only `repeats=`. The jackknife then gives the median over the splits the variance of the first split, also for a static regimen.

**What a user sees.** The estimate, the influence-curve standard error and the reference stay. The jackknife standard error, its interval and its p-value change for a fitted regimen and for each contrast that reads one. The fitting step runs once per fold and not once per fold and left-out cluster. An interval that rested on a refit that did not converge is now withheld. No `fit` is refused that ran before, and there is no new option. One `refit` call is (item 4).

**The label is `experimental`, today and after the fix**, for the mean, for each contrast and for both variances. No registered row lists a fitted policy at a categorical visit, and none lists `cluster_variance="jackknife"` (`_support.py:3238`, `:3342`). The library cannot see how a step chooses, so the stated limit is that of the worse case. This plan is no ground for a `supported` label.

**How often it matters** (section 2a). It needs a refit whose policy differs from the full fit's in value. When one policy is clearly better (an effect of about three standard errors), no sample of 40 moved by a quarter. When two policies are equally good, 53% of 80 samples have a standard error more than 1.25 times the repaired one, and 10% more than twice. A fitted rule with a moving cut-off is touched slightly: 1% to 7% on average. The rank S2 stands: a shown standard error can be many times off without a word, on a rare combination of options.

**The price, near a tie.** The fix can lower coverage. When the step switches everybody between two policies that are about equally good, the folds' choices do not settle (condition 2 of Theorem 1), and the errors of the folds are tied to each other through the choice. No variance here estimates that part. Today's jackknife covers more there, because its standard error is on average 1.4 to 2.3 times the true spread. In two examples with 100 clusters and an exact tie, coverage goes from .942 to .903 and from .957 to .926, and in the second the default interval has .951. In `LTMLE` fits it goes from .960 to .893, and on the same 100 samples from .96 to .87 (2a.3). This does not need a step that reads the outcome: a switch on the mean of a covariate that changes the effect does it too, from .928 to .873 in the worst example. In the designs tried the loss is gone at an effect of about three standard errors. So it is not rare when policies differ little. When the choice is independent of the errors of the estimate, the held jackknife is right at the cut and today's standard error is many times too large, more so with more clusters. A cut that moves through a covariate with a smooth distribution settles: there the held one is right, and today's can be too narrow. A cut on tied values switches the whole tied group and can lose as much as any other switch. The row accepts the price: today's extra width is not an estimate of the missing part, it does not go away where the held interval is right, and it is no protection where the cut moves smoothly. The default interval of the same fit has the same shortfall at a switch and is shown today. The label, the support reason and the user guide state it.

**Not in scope.**
- The bootstrap and repeated splits on a fitted policy stay refused.
- A learned regimen stays refused under the jackknife (`estimator.py:8117`). It gives no wrong number today, and its rule comes from the outcome regression that the refits replace.
- The influence-curve variance, and the coverage of any interval when the best policy is tied: there the second condition of Theorem 1 fails, which `longitudinal-tmle.md`, "Fitted policies", already says.
- The size of the jackknife on a fold-average target with few clusters per fold, or with clusters of very unequal weight. It is too wide in the examples of 2.3, on main too, for a step that always returns one policy.
- Refits that did not converge on other routes: the jackknife of the point TMLE and the replicate refits. That is [X393](../X393/scope.md).
- A fitted policy that returns doses. Its interval has the influence-curve variance and registered rows. Whether its support reason needs the sentence on ties is a question for the owner of those rows (9.5).

## 2. The rule and its theory

### 2.1 The rule

Let the full fit's split be $v(\cdot)$ with $V$ folds, and $d_{n,v}$ the policy that the fitting step returned on fold $v$'s training rows, one per fitted visit. For each left-out cluster $g$, the refit $\hat\theta^{-g}$ is the whole estimator on the rows without $g$, on the same split, **with $d_{n,v}$ at each fitted visit of fold $v$**. The covariance is the shipped one, over all reported estimates of the fit:
$\hat\Sigma_J=\frac{J-1}{J}\sum_g(\hat\theta^{-g}-\bar\theta)(\hat\theta^{-g}-\bar\theta)^\top$.

A policy is held as the object that the step returned. The refit evaluates it on its own rows. The step is not called.

### 2.2 Why the target must be held

Write $\hat\theta(P_n;d)$ for the estimator at given policies and $\psi(d)=V^{-1}\sum_v\Phi(P_0,d_v)$. The error that the interval must cover is $\hat\theta(P_n;d_n)-\psi(d_n)$. Today's refit moves $d$ too, so

$\hat\theta^{-g}(d_n^{-g})-\hat\theta(d_n)=\{\hat\theta^{-g}(d_n)-\hat\theta(d_n)\}+\{\hat\theta^{-g}(d_n^{-g})-\hat\theta^{-g}(d_n)\}$.

The second brace is $\psi(d_n^{-g})-\psi(d_n)$ plus a difference of two estimation errors. Neither is part of the error. The first part is 0 when the policies have equal values, the second is not, and its covariance with the first brace can have either sign. So today's standard error can also be the smaller one, as it is on average in the row "top 30%, 100 clusters" of 2a (.056 against .057). If a share $p$ of the refits gives one fold another policy, whose value differs by $\Delta$, the first part adds about $(J-1)\,p(1-p)\,\Delta^2/V^2$ to the variance. For fixed $p$ and $\Delta$ this **grows** with $J$ while the true variance falls as $1/J$. In the scope's example ($J=60$, $V=4$, $p=21/60$, $\Delta\approx.56$) the term is .26 and its root .51. The reported standard error is .518.

### 2.3 Why the held jackknife has the right limit

$V$ is fixed and the number of clusters $J\to\infty$. Fold $v$ holds $m_v$ clusters. Cluster $i$ has mass $w_i$ with mean $E w$, and lies in fold $u$.

**The error.** Differentiate each fold's ratio and its training equations at the limits. With $A_i$ the weighted sum over cluster $i$ of the targeted regression and the weighted residuals, at the limit nuisances and the limit policy of fold $u$, and $\psi_u$ that fold's true value,

$\hat\theta(P_n;d_n)-\psi(d_n)=\sum_i L_i+o_P(J^{-1/2})$, $\quad L_i=\frac1V\Big[\frac{A_i-\psi_u w_i}{m_u\,E w}+\sum_{v\ne u}\frac{B_v\,S_{v,i}}{J-m_v}\Big]$.

$S_{v,i}$ is minus the inverse derivative of fold $v$'s training equations times the **population** score of cluster $i$. $B_v$ is the derivative of fold $v$'s targeted mean in its nuisance coefficients. $L_i$ has mean 0 over the population, and all limits in it are fixed numbers. The variance is $\sum_i E L_i^2$, with the products of the two parts and of the training parts of two folds. A cluster is held out in one fold and trains the others, so these products are not 0.

**A deletion.** $\hat\theta^{-i}(d_n)-\hat\theta(d_n)=-\hat L_i+\rho_i$. $\hat L_i$ has the same two parts, with **fitted** quantities: $\hat A_i$ and the fitted fold value $\hat\psi_u$ over $T_u-w_i$, where $T_u$ is the fold's mass, and the training scores at the fitted equations. These sum to about 0 in each fold, as residuals do. They serve for the second moment only. They are not the error, whose sum would then vanish.

**Conditions.**
- (a) Clusters are independent and represent their population. The split is drawn independently of **every** measurement, covariates included, as the shipped grouped draw does (`src/cleverly/learners/crossfit.py:1359`), and each fold keeps a positive share of the clusters. A split chosen from the data, which only `refit(frozen_folds=...)` can pass, ties the clusters to each other. Then the sum of squares need not be the variance: the ratio is 1.35 in an example, and 1.00 with an independent split of the same sizes ([split.py](evidence-review/rev3/split.py)).
- (b) *A scale, and no few clusters decide.* With $s_J^2=\sum_i E L_i^2$, $J s_J^2$ stays between two positive bounds. $\sum_i L_i^2/\sum_i E L_i^2\to1$ in probability and the largest $L_i^2$ is a vanishing part of the sum, training parts included. Given that scale, for **fixed** masses scaled to mean 1, contributions centred given them, bounded cluster means and coefficients, and training scores with bounded fourth moments, it is enough that $\sum w_i^2=O(J)$ and $\max w_i^2/\sum w_i^2\to0$. For random masses their distribution needs a bound on its tail too, since a rare huge mass may not be in the sample. A vanishing share of the mass is **not** enough: with one cluster of mass $\sqrt J$ the variance ratio goes to .625 or 2.5, by the value of that cluster ([mass.py](evidence-review/repeat/mass.py)).
- (c) Each nuisance is a smooth finite-dimensional model. Its equations are solved, their derivatives have bounded inverses near the limit, and the bounds on the treatment chances are inactive.
- (d) For each fold the policy settles: the cluster contributions at $d_{n,v}$ converge in mean square to those at a limit, and $B_v$ and $S_v$ converge (condition 2 of Theorem 1, with the nuisance part).
- (e) The treatment and censoring models are correct. The outcome regressions may be wrong.
- (f) The remainder of the full fit is $o_P(J^{-1/2})$, and $\sum_i\rho_i^2=o_P(J^{-1})$. Smoothness (c) gives this at a fixed policy. At chosen policies it must hold uniformly over those that the step returns, which is an assumption.

**The steps.**
1. *The outcome regressions leave $B_v S_v$.* Under (e) the mean of the doubly robust curve does not move with them to first order. They are the only nuisances whose fit reads the policy. The scores that stay belong to the treatment and censoring models and are the same for every policy. So no score is left that was chosen on its own rows. For a fixed policy (e) is stronger than needed.
2. *The policy can be replaced by its limit.* Given fold $u$'s training rows, the held-out difference between the contributions at $d_{n,u}$ and at the limit, centred at its mean given those rows, has mean 0 and by (d) a vanishing second moment. With a positive share of the clusters in the fold, its average is $o_P(J^{-1/2})$.
3. *The squares converge.* Given a split as in (a) the $L_i$ are independent, so the variance of their sum is the sum of their second moments. Centring at the mean of the refits takes $(\sum_i\hat L_i)^2/J$ away, which is of smaller order. By (d), (f) and Cauchy-Schwarz, products included, $\sum_i\hat L_i^2$ and $\sum_i L_i^2$ agree to first order, and (b) gives $\sum_i E L_i^2$.

So $\hat\Sigma_J/s_J^2\to1$ in probability: the jackknife is consistent for the variance of $\sum_i L_i$, the linear part that sets the limit distribution of the error. That is what an interval needs. It is no statement on the variance of the estimator itself, which would need the remainder of (f) to be small in mean square. The derivative of the policy's value is in neither, because the target moves with the policies. If the outcome regressions are correct too, $B_v=0$ and it is Theorem 1's variance. If they are wrong, the **default** variance differs from it to first order, since it leaves out the training part. In [q.py](evidence-review/q.py) at 100 clusters the true spread is .01399, the held standard error .01392, and the spread with known treatment chances .01588.

**What these conditions are.** All but (d) and the uniformity in (f) are what the shipped jackknife of a static regimen needs too, (b) included. The library checks none of them. Its learner rule (`cluster_jackknife.py:346`) admits model classes and cannot show that a model is right, that bounds are inactive or that a policy settles. The docs say so for both.

**Not claimed.** (d) fails at a tie (2a.3). With a wrong treatment or censoring model, the training scores of the outcome regressions are chosen on the same rows, and that needs more.

**Finite samples.** For an average of independent, equally weighted clusters in equal folds, with no nuisance term, the expected jackknife variance is $(J-1)/(J-V)$ times the true one: 1.16 at $J=30$, $V=5$, or 1.08 for the standard error. This is an illustration for that case and no bound: with one cluster of 90 rows and one of 10 per fold ($J=20$, $V=10$) the ratio of the standard errors is 2.88. Main has the same arithmetic for a step that always returns one policy, so this row changes no factor.

**The linear-remainder check** ([guide](../../guide/science.md#the-linear-remainder-check)). No reduced regression and no estimated index enters. The held policy is fixed given the training rows. The remainder of each fold is the product form of the sequential TMLE. The check passes.

### 2.4 Alternatives

| option | why not |
| --- | --- |
| refuse, as the bootstrap does | it takes a right interval from every user of the combination. Holding is as simple, and right away from a tie, at a cut that moves smoothly, and at a switch independent of the errors (2a). The default interval, to which a refusal would send the user, has the same shortfall at a tie |
| report the influence-curve variance and say so | the user asked for the jackknife, and the matrix is shared with the other estimates of the fit |
| hold the policy only where a refit would change it | the smooth part of the drift stays in |

## 2a. Early challenge

Scripts are in [probes](probes). `held` is a copy of the library with [held.patch](probes/held.patch), the rule of 2.1 in about 20 lines.

**1. Can it work at all?** Yes. Two checks:

*On the scope's example* the standard error goes from .5177 to .0664, against .0557 from the influence curve. Away from the cut it stays .0622, equal to main.

*Against the truth* ([compare.py](probes/compare.py), read by [read.py](probes/read.py), numbers in [results.md](probes/results.md)). Two visits, a covariate between them, clusters of 20, five folds, and a target known in closed form for each sample's own policies. "SD" is the standard deviation of (estimate − own target), the figure that a method which knows the truth would report. It comes from 1,200 to 1,500 separate fits.

| fitted step | clusters | SD | influence curve, SE (coverage) | jackknife of main, SE, largest | `held`, SE | main over held: over 1.25, over 2 | samples of the jackknives |
| --- | ---: | ---: | --- | --- | ---: | --- | ---: |
| fixed: always the same policy, control | 30 | 0.108 | 0.099 (0.937) | 0.119, 0.163 | 0.119 | 0.00, 0.00 | 40 |
| best of two, clear effect (.3) | 30 | 0.107 | 0.099 (0.931) | 0.114, 0.140 | 0.114 | 0.00, 0.00 | 40 |
| treat the top 30% of W | 30 | 0.107 | 0.098 (0.937) | 0.116, 0.170 | 0.115 | 0.00, 0.00 | 60 |
| treat where a fitted effect is positive | 30 | 0.107 | 0.098 (0.914) | 0.125, 0.165 | 0.117 | 0.03, 0.00 | 40 |
| best of two, equally good | 30 | 0.116 | 0.097 (0.894) | 0.158, 0.381 | 0.114 | 0.53, 0.10 | 80 |
| treat the top 30% of W | 100 | 0.059 | 0.057 (0.931) | 0.056, 0.065 | 0.057 | 0.00, 0.00 | 10 |
| best of two, equally good | 100 | 0.063 | 0.056 (0.906) | 0.081, 0.178 | 0.057 | 0.42, 0.17 | 12 |

Where the target settles, `held` is 1.07 to 1.10 times the SD at 30 clusters, near the 1.08 of 2.3, and the control `fixed`, which the row does not change, is 1.10. At 100 clusters the ratio is .97, from 10 samples. The means and SDs carry about 2% to 3% of simulation error each at 30 clusters and more at 100. No refit failed in any run.

**2. Which routes reach the code?**

| route | |
| --- | --- |
| `LTMLE`, cross-fitted, one or more fitted visits, one or more fitted regimens, end-of-study outcome | covered: T1 |
| survival outcome, competing causes and an outcome measured at several visits, with the iterated mean; one baseline decision held over all visits; a visit with a vector of categories, where the step returns a joint policy | covered: T3 |
| a contrast with a fixed regimen, the order of the regimens, `reference=` | covered: T2. A contrast on main is off as well: .297 against .122. A smooth contrast after the fit reads the same matrix |
| weights, a cluster of weight 0 | covered: T3. A cluster of weight 0 gets no refit, as now |
| `n_jobs` above 1 | covered: T3, equal in every bit |
| `CausalStudy.estimate(..., cluster_variance="jackknife")` | covered: it builds the same `LTMLE`. T3 |
| a refit that fails, or takes a status that says its point value is not the estimator's (`refit_withheld`, `cluster_jackknife.py:629`) | unchanged: `jackknife_refit_plugin`. T5 |
| a refit whose targeting did not converge | new: a failed refit, for every regimen of the fit. T7. A full fit that did not converge keeps its own warning, and mostly loses the jackknife interval too, since its refits stop at the same limit |
| `replicate_variance=` or `replicates=` beside the jackknife | refused as on main, before the check of the folds (`estimator.py:8015`) |
| a split with one cluster of positive weight in a fold | refused as on main, but after the policies are resolved (`estimator.py:9917`), so the step has run once per fold. Unchanged |
| the preflight of the band-rank placebo (`estimator.py:8822`, from `src/cleverly/validation/refute.py:6021`) | resolves the policies on other data, outside any jackknife: untouched |
| the preview (`_planned_fits`) | unchanged code. Its count of calls of the fitting step (`estimator.py:10347`) leaves out the jackknife today, and becomes right. T6 |
| `result.estimator.refit(...)`: refutations, learner checks | untouched: they run the analysis again on other data and call the step again. The held policies never reach the stored estimator, also after `dumps` and `loads`. T5 |
| several `frozen_folds` or `frozen_seeds` given to `refit` | a fitted plan: today a `KeyError`, by luck. A static plan with the jackknife: today the median of the splits with the first split's standard error. Both refused (3.7). T9 |
| `n_folds=1`, `repeats` above 1, `n_bootstrap`, `msm=`, `survival_model="hazard"`, `variance="policy_weighted"` | refused today, before any learner |
| `replicate_variance="refit"` | refused: it needs one fold, and a fitted policy needs two (`estimator.py:8028`). Linearized replicates refit nothing |
| `SDR`, `IPSI`, the baselines, `SurvivalCTMLE`, `SurvivalDRTMLE` | refuse the jackknife |
| `RieszLTMLE` | not reachable: its analytic form takes the jackknife, but it refuses a policy at a categorical visit (last lines of routes.py) |
| point `TMLE` | not reachable: a policy needs a continuous or vector treatment, and the jackknife refuses both first (`src/cleverly/estimators/tmle.py:2591`) |
| a tuned cap, at any target | not reachable: it needs a dose, and the jackknife refuses a continuous or mixed visit (`estimator.py:8121`) |
| the simulated-confounding surface of a point fit | already holds each fold's policy (`src/cleverly/sensitivity/_simulated_confounding_request.py:920`): the same rule |
| saved results | the record holds the refit values. No new field |

**3. Which input would break the rule?** ([routes.py](probes/routes.py), on [main](probes/output-routes-main.txt) and [held](probes/output-routes-held.txt))

- *A switch between policies that are about equally good.* Condition (d) fails. Two designs, by formulas for the fold means. Each cell is the coverage of the 95% interval, and for the jackknives also the mean standard error over the true spread.

  | design | clusters | effect | default | jackknife of main | `held` |
  | --- | ---: | --- | --- | --- | --- |
  | normal: one mean per arm and cluster ([cv3.py](evidence-review/repeat/cv3.py), 100,000 samples) | 30 | 0 | .871 | .964, 1.64 | .926, 0.88 |
  | | 30 | 2/√J | .904 | .972, 1.47 | .944, 0.98 |
  | | 30 | 4/√J | .928 | .970, 1.14 | .961, 1.06 |
  | | 100 | 0 | .886 | .942, 1.74 | .903, 0.84 |
  | | 100 | 2/√J | .917 | .957, 1.50 | .929, 0.93 |
  | | 100 | 4/√J | .941 | .958, 1.10 | .950, 1.01 |
  | | 300 | 0 ([ties.py](probes/ties.py), 2,000 samples) | .897 | .931, 1.93 | .903, 0.82 |
  | strong covariate only in the treatment model ([projection.py](evidence-review/repeat/projection.py), 20,000 samples) | 30 | 0 | .942 | .978, 1.95 | .950, 0.95 |
  | | 100 | 0 | .951 | .957, 2.25 | .926, 0.88 |
  | | 100 | .03 | .988 | .968, 1.26 | .959, 1.02 |

  Main covers more than `held` at a tie, by about four points at 100 clusters in the first design and three in the second. The default covers less than `held` in the first design and more in the second, where its variance leaves out the estimated treatment model and is too large. No order of the three holds in general. The two designs are examples, not a bound on the loss. In the normal design the loss is gone from an effect of about 4/√J to 6/√J.
- *The same switch on an effect modifier, with no outcome read.* [choice.py](evidence-review/rev3/choice.py), 20,000 samples: the arms are ±W plus noise and the step reads the training mean of W. Main and `held` cover .928 and .873 at 100 clusters, .911 and .868 at 300. In a milder design ([modifier.py](probes/modifier.py), [output](probes/output-modifier.txt), 1,500 to 4,000 samples), with 8 rows a cluster and other noise in the outcome, by the distance from the tie in standard errors:

  | rule | clusters | default | jackknife of main | `held` |
  | --- | ---: | --- | --- | --- |
  | switch, 0 | 100 | .922 | .958, 1.51 | .936, 0.91 |
  | switch, 1 | 100 | .913 | .949, 1.37 | .923, 0.94 |
  | switch, 2 | 100 | .930 | .962, 1.18 | .942, 1.02 |
  | switch, 3 | 100 | .942 | .961, 1.05 | .953, 1.02 |
  | switch, 0 | 300 | .921 | .945, 1.57 | .926, 0.87 |
  | a row above the training mean of W | 100 | .942 | .950, 1.00 | .950, 1.00 |
  | a row above the training mean of W plus .524 known SDs, the 70% point of the law | 100 | .945 | .934, 0.94 | .956, 1.02 |
  | the same | 300 | .947 | .928, 0.93 | .949, 1.01 |

  In this design the loss belongs to a switch of the whole group and is gone at about three standard errors. A row-wise cut on the same modifier has none, because W has a smooth distribution and the contributions settle, as (d) asks. At the upper cut main is the one that is too narrow, and at the mean the two agree. **A row-wise cut on tied values is a switch.** If a covariate has many rows at one value and the training mean falls there, that group switches together: in the last read's example ([atom.py](probes/atom.py), 50,000 samples) `held` covers .872, .866 and .869 at 100, 300 and 1,000 clusters.
- *Can the interval be repaired at a tie?* Not by the two simple ways the last read tried: withholding when the folds disagree leaves .909, and a quarter more width gives .923.
- *A step that sits at its cut and reads a covariate independent of the errors.* [own_choice.py](probes/own_choice.py), by formulas, 4,000 samples a row: the choice reads a cluster covariate.

  | clusters | difference in value | default | jackknife of main, largest SE over spread | `held` |
  | ---: | ---: | --- | --- | --- |
  | 30 | 0 | .936 | .986, 1.68, largest 6 | .964, 1.08 |
  | 30 | .5 | .935 | .987, 2.10, largest 11 | .966, 1.07 |
  | 100 | 0 | .946 | .976, 1.88, largest 14 | .954, 1.03 |
  | 100 | .5 | .946 | .980, 3.29, largest 22 | .955, 1.03 |
  | 300 | 0 | .951 | .971, 2.05, largest 16 | .954, 1.02 |
  | 300 | .5 | .948 | .974, 5.42, largest 42 | .953, 1.01 |

- *The same with `LTMLE` itself.* Laws, sample sizes, seeds, limits and a stop rule were [declared](probes/library-ties-declared.md) and pushed before the draws. Every limit is met: at a cut on a covariate the held jackknife covers .959 at 30 clusters (1,000 samples) and .958 at 100 (600), with a standard error of 1.05 and 1.06 times the spread and no failed refit ([output](probes/output-library-ties.txt), [samples](probes/library-ties)).

  | law | clusters | default | jackknife of main, largest SE over spread | `held` |
  | --- | ---: | --- | --- | --- |
  | choice on a covariate, equal values | 30 | .922 | .985, 1.53, largest 5 | .959, 1.05 |
  | | 100 | .947 | .970, 1.69, largest 5 | .958, 1.06 |
  | choice on a covariate, values .5 apart | 30 | .922 | .990, 2.60, largest 10 | .959, 1.05 |
  | | 100 | .947 | .970, 4.08, largest 18 | .958, 1.06 |
  | the same, and the covariate changes the effect | 30 | .908 | .970, 2.46, largest 10 | .954, 1.04 |
  | | 100 | .940 | .970, 3.70, largest 16 | .943, 1.02 |
  | choice on the outcome, equal values | 30 | .868 | .965, 1.42 | .924, 0.92 |
  | | 100 | .877 | .960, 1.40 | .893, 0.86 |

  The first two laws use the same samples, and an additive effect moves the estimate and its target alike. So their equal numbers are one check and not two. The third law had 500 and 300 samples and no limit, the fourth the same. In the third law the policies are .5 apart, so it is no tie of values. Main has 200 and 100 samples a row, so its coverages carry an error of .01 to .02. The last law confirms the price with real fits: .893 at 100 clusters, where main has .960 (error .018 and .020). On the 100 samples that both have, the loss is .09 (error .03).
- *A returned policy that holds one value per row of the data.* It cannot be evaluated on fewer rows. Each refit raises and the interval is withheld with a warning, as on main. It is never silently wrong.
- *A step whose answer depends on when it is called* (random, or a counter). Today each refit draws another policy. With the rule the first answer stands.

**4. What ends the row?** T1 has two sides that share no holding code. If they differ, or if T4 moves a fit whose step always returns one policy, first look for an error of index in the build. If a correct build still differs, stop with no change. If the read of rev 3 finds that the limit of 2.3 is wrong under its conditions, the row is parked and Eric decides between a refusal, with the bootstrap's reason, and today's behaviour.

## 3. Code

1. `estimator.py:7734`, on `_SequentialEstimator`, beside `replicate_variance`: a private class attribute `_held_policies: tuple[tuple[tuple[Any, ...], ...], ...] | None = None`, with a comment: per regimen and outer fold, the nodes of the plan that the full fit resolved. Set only on the jackknife's private copy. It is not a constructor argument, so `get_params`, the support key and the fingerprints do not see it.
2. `_jackknife` (`estimator.py:8274`) takes a new required argument `plans: Sequence[Plan]`, and the call at `estimator.py:9407` passes the `plans` of the fit. After `refitter.cluster_variance = "influence_curve"`:
   `refitter._held_policies = tuple(tuple(part.regimen.plan for part in plan.fold_plans) for plan in plans)`. A regimen with no fitted visit has no `fold_plans` and gives `()`. `refit` copies the refitter, so the attribute reaches the refit with no change to its signature. Only the nodes are kept, not the plans, whose arrays have the full fit's rows.
3. `resolve_tuned_plans` (`regimen.py:1527`) takes `held=None` and passes `held[index]` to `_resolve_tuned_plan` (`regimen.py:1653`). At a fitted visit (`regimen.py:1748`), when `held` is not `None`: `by_fold[k][time] = held[k][time - 1]` for each fold, and `fit_policy` is not called. The held policy already has its name `"<name> [fold k]"` and passed R75-6. Tuned caps ignore `held`: none can reach it.
4. The call at `estimator.py:9846` passes `self._held_policies`. The calls at `:8863` (the preflight of the band-rank placebo) and `:9211` (further splits) do not: neither can run in a jackknife refit.
5. In `_jackknife`, after the refit (`estimator.py:8336`): `if not result.converged: return code, None, "the targeting did not converge"`. The warning says "raised, did not converge, or withheld an estimate". The two texts of `jackknife_refit_plugin` (`_inference_status.py:2058`, `inference.md:1803`) name the case. The full fit's public `result.converged` has the same definition, one flag for the whole fit. So with several regimens one that did not converge withholds the others too. That is the careful side, and `failures` names the cluster. The cost, in one design made hard on purpose (10 clusters, 8% events): of the 35 samples whose full fit converged, 26 had a fixed-arm interval on main, and 16 of these went because of the fitted regimen beside them ([mixed.py](evidence-review/rev3/mixed.py)). Fitted alone, the fixed arm had its interval in all 16. The warning adds: "A plan fitted alone does not depend on the refits of the others. That gives no contrast between them, and its own refits must converge too." Trial: [converge.patch](probes/converge.patch).
6. The sentence on ties, by estimate and not by fit. Trial: [note.patch](probes/note.patch).
   - `_support.py`: `POLICY_TIE` in `_APART_CONDITIONS`, so it never sets a label, and `with_policy_tie` beside `with_cluster_condition`.
   - `estimator.py`, after the last step that stamps a label (`:9416`): the plans with a `FittedPolicy` at a visit that is not continuous, by `is_continuous_node`. An interval gets the sentence when one of the fits it reads (`reported.contributors`) is such a plan. So a fixed plan, and a contrast of two fixed plans, stay without it. The step does not read the classification, so a public `refit` has it too, beside its own label.
   - Display: an entry in `_CONDITION_MARKS` (`inference/_summaries.py:231`), without which `repr(estimate)` raises `KeyError`. The note code `policy_tie`, a warning, in `_summary/vocabulary.py`. The note in the fit's summary (`_summary/_estimates.py:789`) and in that of one estimate (`inference/_summaries.py:608`). The bands' summary (`:743`) needs nothing, since bands refuse a fold-average target; the build confirms it.
   - Text: "The policy was chosen on the training rows of each fold. If the choice is between policies that are about equally good, the folds can choose different ones, and the interval can cover less than it says. In simulated examples a 95% interval covered as little as 87%."
7. The number of splits that a fit has, and not `repeats=`, decides two shipped refusals: that of a fold-average target over several splits (`estimator.py:9813`), checked right after the draw at `:9827` and so before a policy is resolved, and that of the jackknife beside a repeated split (`:8057`), checked with the folds at `:9921`. The texts are the shipped ones, with "pass one split" as the way out. Trial in the same patch.
8. Docstrings: `_jackknife`, `resolve_tuned_plans`, the module docstring of `cluster_jackknife.py` ("every nuisance is refitted and the targeting is redone, and a fitted policy stays as each fold of the full fit got it"), `fitted.py` ("The fit calls it once per outer fold"), and `cluster_variance` of `LTMLE` (`estimator.py:13280`).

Folds keep their number in a refit (`refit_folds`, `cluster_jackknife.py`), so fold $k$'s policy meets fold $k$. The regimens keep their order, so a position identifies one.

## 4. Tests

In `tests/unit/test_cluster_jackknife.py`, class `TestAFittedPolicy`. The steps return a **scripted** policy per fold and raise when they are called more than $V$ times. So no test depends on where an estimate falls, and a step that runs in a refit fails at once. The pattern differs by fold, visit and regimen, and is no palindrome: for example arms (1, 0, 0, 0) and (2, 0, 1, 1) at the two visits of one regimen, (0, 0, 1, 0) and (1, 1, 0, 2) of the other.

| test | what it checks | what makes it fail |
| --- | --- | --- |
| T1 independent refits | two fitted regimens, both visits fitted. Each refit value equals, in every bit, a refit **made by hand on the path that holds nothing**: for each cluster a new `LTMLE` with the influence-curve variance and steps that return the script from its start, `refit` on the kept rows with `refit_folds`. The matrix is the formula on these values. The split of each hand refit is `folds.assignment[keep]`, asserted, so an error in `refit_folds` cannot hide on both sides | four mutations of the holding code alone, each run in the test: fold 1's policy everywhere, folds reversed, visits swapped, the other regimen's policies. [oracle.py](probes/oracle.py) is the test as a script: equal with `held.patch`, and each mutation breaks it ([output](probes/output-oracle.txt)) |
| T2 contrast | a fitted and a fixed regimen, and two fitted ones: the contrast has the variance of the matrix, in both orders of the regimens and with each as reference; the fixed regimen's refit values equal those of its fit alone; a smooth contrast after the fit agrees | regimens matched in the wrong order |
| T3 routes | weights with one cluster at 0; a survival outcome at two horizons; two competing causes; an outcome measured at two visits; one held baseline decision; a vector of categories with a joint policy; `n_jobs=2`; a study. Each against refits by hand as in T1, except `n_jobs=2` and the study, which are compared with the serial fit | as T1 |
| T4 nothing else moves | a step that always returns one policy: refit values equal, in every bit, refits by hand that call the step. The test of the static refits that is there today stays. Once, for the PR, the build compares a static and a constant-step fit with main, each with itself, bit by bit | a change to the shipped refits |
| T5 edges | a returned policy with one value per row: `jackknife_refit_plugin` and the warning. `result.estimator._held_policies` is `None`, also after `loads(dumps(result))`, and its `refit` calls the step once per fold (the script's budget of calls starts anew before it) | the attribute left on the user's estimator |
| T6 calls | a step runs $V$ times per fitted visit and regimen, and the preview's `fitted policy` row says so | the step called in a refit |
| T7 refits that did not converge | a fit with `step_bound=.1, max_iter=5` whose full fit converges and some refits do not, both asserted (seed 375 of [convergence.py](evidence-review/repeat/convergence.py) has 10 of 20): the interval is withheld, the clusters in `failures` are those whose hand refit, with the full fit's recorded choices, has `converged == False`, and the warning names them. A static regimen in a fit made to do the same. A fixed plan beside a fitted one that does not converge is withheld, with the advice in the warning, and has its interval when fitted alone. A fit whose refits all converge keeps its numbers | the flag ignored, or a cluster named wrongly |
| T8 label | under both variances: the fitted plan and its contrast with a fixed plan read `experimental` with the sentence. The fixed plans and their contrast do not have it, nor a fit whose policy returns doses, nor a dose policy beside a categorical visit. The public `refit` has it on the same estimates. A contrast after the fit has it once. `repr(estimate)`, the summary of the fit and that of one estimate run and show it. [note_scope.py](probes/note_scope.py) does most of this ([output](probes/output-note-scope.txt)) | the sentence dropped, put on every estimate of the fit, or missing in the dictionary of marks |
| T9 several splits | `refit` with two `frozen_folds`, and with two `frozen_seeds`: refused for a fitted plan under both variances, before the step is called, and for a static plan under the jackknife. A static plan under the default variance still gives the median ([draws.py](probes/draws.py)) | the check reading `repeats=` |

T1 is exact, so a rounding change of a library cannot break it: both sides run the same arithmetic. No exact-law test is added. The covariance is a sum over refits, and T1 pins each refit.

## 5. Studies

**No new study.** The jackknife has no support row and stays `experimental`, and the row makes no claim that needs one. The page cites the tests, and states the coverages of 2a.3 as examples of the limit.

**Registered studies on the changed path: none.** No study under `tests/studies` uses a `FittedPolicy` or a fold-average target with `cluster_variance="jackknife"` (a search for both words in one file finds only the shared `descriptions.py`). `few_cluster_floor_ltmle` has the jackknife of a static regimen as its arm C. Holding does not touch it, T4 pins it. The rule on convergence could: in the first 6 draws of each of its 26 cells all 2,808 refits converged ([floor_flags.py](probes/floor_flags.py)). So its result stands with a line in `tests/canonical/recorded-before.md`, as does that of `few_cluster_floor_tmle` if its in-sample `LTMLE` cells have the arm. The build repeats the count there. `mtp-tuning-extensions` fits a `FittedPolicy` at a dose, with the influence curve: unaffected. CPU-hours: 0.

## 6. Plots and assessment

No result class, method, engine, target, estimand or support-key value is added. Every plot and every operation reads the estimate, its variance and its label as before: unchanged. Operations that refuse a jackknife fit (bands, the truncation curve, marginal and omitted-variable limits) still do. The kinds of `_capability_sweep_support.py` need no entry: the jackknife kinds there cover the record.

## 7. Docs

- `inference.md`, "Cluster jackknife": after "with that cluster removed", one sentence that a `FittedPolicy` stays as each fold of the full fit got it, because the target is the average at those policies. A short paragraph with conditions (a) to (f) of 2.3, that the library checks none of them, that (b) holds for static regimens too, and what is not claimed. Then the limit near a tie with both designs of 2a.3, and that the default's variance can differ to first order when the outcome model is wrong. No factor and no promise of width. One sentence that a refit whose targeting did not converge withholds the interval of every plan of the fit. The release note says that the jackknife of a fitted policy can get narrower and, near a tie, cover less: 89% where it covered 96%. Three wordings the review found loose: "no vector" in the table of conditions is about point fits, a learned regimen is not a fitted policy, and the check of the split comes after the policies are resolved, not "before any learner". In the table of conditions, "moves its target with the refit" stays true for the rows it names. `tests/unit/test_cluster_jackknife.py` is already cited there.
- `longitudinal-tmle.md`, "Fitted policies": one sentence with a link to that section.
- `docs/user-guide/longitudinal-plans.md`, "Choose a policy from the data": one sentence: with `cluster_variance="jackknife"` the refits keep each fold's policy and do not call `fit` again. And a short warning beside it: when the step switches everybody between choices that are about equally good, by the outcome or by a covariate that changes the effect, the folds may pick different ones. A 95% interval can then cover less than 90%. In fits of `LTMLE` with 100 clusters the jackknife covered 89% and the default 88%. Advice: treat such an interval as too narrow. To learn which fixed policy is better, compare the fixed policies in one fit. That is another question, not a repair of this interval.
- `scope-and-refusals.md`: the two rows on repeated splits say that several splits given to `refit` count as repeats.
- `docs/roadmap.md`: no entry exists for the row.

## 8. Order and dependencies

Code, tests, docs, then the independent review of the finished change. No study, so no hold beyond that review. One PR.

Shared files with rows being built:

| row | shared | conflict |
| --- | --- | --- |
| X353 | `estimator.py`, `inference.md`; it adds a part to the node variance that `jackknife_estimates` adds to each variance | none in meaning. It does not touch `_jackknife` or `regimen.py` |
| X345 | `estimator.py`, `tests/unit/test_cluster_jackknife.py`; a constant arm in a refit counts as a failed refit | none in meaning: the held policy does not change which refits run |
| X334 | `estimator.py`, `inference.md`; a record for fold-average contrasts under the influence curve | none: a contrast of a jackknife fit reads the matrix |

The change is about 20 lines in functions that none of them edits, so it can merge before or after them.

## 9. Open questions

1. *Hold or refuse?* Hold (2.4).
2. *Give the fold-average target its own small-sample factor?* No (2.3, end). Main has the same width for a constant step.
3. *Keep today's extra width near a tie, or refuse there?* No. Eric chose to hold and warn on 2026-12-30, with the coverages of 2a.3 in view. A refusal would need a test of the tie that no source gives, and the library cannot see what a step reads. A user in the worse case has the label, the note and the guide.
4. *Let the bootstrap hold the policies too?* A new feature, not this row.
5. *Does the sentence on ties belong on fitted policies that return doses?* Not in this row. Their rows are registered, and the study of those rows did not look for a tie. To be asked where those rows are kept.
