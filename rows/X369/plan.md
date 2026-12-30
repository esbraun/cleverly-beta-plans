# X369 Keep each fold's fitted policy in the jackknife refits

Rev 2, 2026-12-30

Code at cleverly-tmle `3e2fe8ff`. `estimator.py`, `regimen.py` and `data.py` are in `src/cleverly/longitudinal/`, and `inference.md` is in `docs/technical-reference/`.

## 0. Sources

| source | locator | what it gives |
| --- | --- | --- |
| Hubbard, Kherad-Pajouh and van der Laan (2016), doi:10.1515/ijb-2015-0013 | Section 2 and Theorem 1, as `src/cleverly/interventions/fitted.py:3` and `docs/references.md:1424` record from a first-hand reading. Not read again for this plan | the target $V^{-1}\sum_v\Phi(P_0,d_{n,v})$, the average over folds at the policies this split gave. The step that makes a policy may read its training rows in any way. The variance is $V^{-2}\sum_v\sigma_v^2/n_v$ under two conditions: each fold's estimator is linear for its fixed policy, and each fold's curve settles to a limit |
| Fang, Wang, Hu and Li, arXiv:2510.08438 | Section 3.3, as `src/cleverly/inference/cluster_jackknife.py:19` records | the formula of the cluster jackknife, with no theorem |

No source gives a jackknife for a fold-average target. Section 2 derives it from the expansion that the shipped jackknife already rests on.

## 1. Scope

**The defect.** `LTMLE(cluster_variance="jackknife")` with a `FittedPolicy` at a categorical visit calls the user's fitting step again in every refit. The target is the mean under the policies that the full fit's folds got. A refit with another policy estimates another target, and the jackknife counts the gap between the targets as sampling error.

**What ships.** Each refit keeps the policy that each fold of the full fit got. The nuisances and the targeting are refitted as before.

**What a user sees.** The estimate, the influence-curve standard error, the reference and the label `experimental` stay. The jackknife standard error, its interval and its p-value change for a fitted regimen and for each contrast that reads one. The fitting step runs once per fold and not once per fold and left-out cluster. Nothing is refused that ran before, and there is no new option.

**How often it matters** (section 2a). It needs a refit whose policy differs from the full fit's in value. When one policy is clearly better (an effect of about three standard errors), no sample of 40 moved by a quarter. When two policies are equally good, 53% of 80 samples have a standard error more than 1.25 times the repaired one, and 10% more than twice. A fitted rule with a moving cut-off is touched slightly: 1% to 7% on average. The rank S2 stands: a shown standard error can be many times off without a word, on a rare combination of options.

**The price, near a tie.** When the two best policies differ by less than about three standard errors of a cluster mean, neither the jackknife nor the influence curve gives a right interval, because the folds' choices do not settle (condition 2 of Theorem 1). Today's jackknife covers more there than the held one, because its standard error is 1.5 to 1.9 times the true spread and happens to outweigh the error it does not see: .941 against .903 at 100 clusters and an exact tie (table in 2a.3). The held one covers as the default interval does, or better. This row accepts that. The excess is no estimate of the missing part: it depends on the gap in value between the policies, and today's coverage at a tie falls too as clusters are added (.972, .941, .931 at 20, 100 and 300). The user guide says when to distrust both.

**Not in scope.**
- The bootstrap and repeated splits on a fitted policy stay refused.
- A learned regimen stays refused under the jackknife (`estimator.py:8117`). It gives no wrong number today, and its rule comes from the outcome regression that the refits replace.
- The influence-curve variance, and the coverage of any interval when the best policy is tied: there the second condition of Theorem 1 fails, which `longitudinal-tmle.md`, "Fitted policies", already says.
- The size of the jackknife on a fold-average target with few clusters per fold, or with clusters of very unequal weight. It is too wide in the examples of 2.3, on main too, for a step that always returns one policy.
- A refit whose targeting did not converge. It counts without a warning, on main and for every regimen. That is [X393](../X393/scope.md).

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

$V$ is fixed and the number of clusters $J\to\infty$. Fold $v$ holds $m_v$ clusters.

**Conditions.**
- (a) Clusters are independent. The mass of every fold and of its complement grows, and no cluster has a share that stays away from 0.
- (b) Each nuisance is a smooth finite-dimensional model, its estimating equations are solved, and their derivative matrices have bounded inverses near the limit. The treatment chances stay away from 0 and the bounds on them are inactive. These are the conditions of the shipped jackknife.
- (c) For each fold, the curve at $d_{n,v}$ converges in $L_2(P_0)$ to a limit (condition 2 of Theorem 1), and so does the derivative $B_v$ below.
- (d) **The treatment and censoring models are correct.** The outcome regressions may be wrong.
- (e) The remainder of the expansion of each deletion is small enough that the sum of its squares over the clusters is $o_P(J^{-1})$. For fixed policies this is the condition the shipped jackknife already uses. Holding adds that it is uniform over the policies the step returns, which (b) gives when its bounds hold for all of them.

**The expansion is joint.** Training rows and held-out rows both carry error, and a cluster that is held out in its own fold trains the others. For cluster $i$ in fold $u$ its contribution to $\hat\theta(P_n;d_n)-\psi(d_n)$ is

$L_i=\frac1V\Big[\frac{D_u(i)}{m_u}+\sum_{v\ne u}\frac{B_v\,S_v(i)}{J-m_v}\Big]$,

with $D_u$ the cluster total of fold $u$'s curve at $d_{n,u}$ over the mean cluster mass, centred in the fold, $S_v$ the influence of a cluster on the nuisance coefficients that fold $v$'s training rows give, and $B_v$ the derivative of fold $v$'s targeted mean in them. The variance is $\sum_i E L_i^2$, **with the products** of $D_u$ and $S_v$ and of $S_v$ and $S_w$. Conditioning on the training rows alone would lose them.

1. *The outcome regressions leave $B_v S_v$.* Under (d) the mean of the doubly robust curve does not move with them to first order, wherever they converge. They are the only nuisances whose fit reads the policy (the pseudo-outcome does). What is left in $S_v$ are the scores of the treatment and censoring models, which are the same for every policy. So no average over training rows of a function chosen on those rows remains.
2. *The policy can be replaced by its limit.* Given fold $u$'s training rows, $D_u(\cdot;d_{n,u})-D_u(\cdot;d_u^\ast)$, centred at its mean given those rows, has mean 0 on the held-out clusters and a second moment that goes to 0 by (c). Its average is $o_P(J^{-1/2})$. This needs no bound on the class of policies.
3. *A deletion at held policies moves the estimate by $-L_i$* with $m_u-1$ and $J-m_v-1$ in the denominators, plus the remainder of (e). By 2 and Cauchy-Schwarz the sum of squares, products included, converges to the variance of the limit. The derivative of the policy's value is absent, as it is from the error, since the target is random and moves with the policies.

So $\hat\Sigma_J$ is to first order the variance of the error. If the outcome regressions are correct too, $B_v=0$ and it is Theorem 1's. The review computed an example with a wrong outcome model and an estimated treatment model ([q.py](evidence-review/q.py)): at 100 clusters the true spread is .01399 and the held standard error .01392, while the spread with known treatment chances is .01588. The nuisance term is needed, and holding keeps it.

**Not claimed.** With a wrong treatment or censoring model, the training scores of the outcome regressions are chosen on the same rows. That needs more, such as a finite set of policies with a unique best one. The docs do not claim it. The influence-curve interval has no claim there either.

**Finite samples.** For an average of independent, equally weighted clusters in equal folds, with no nuisance term, the expected jackknife variance is $(J-1)/(J-V)$ times the true one: 1.16 at $J=30$, $V=5$, or 1.08 for the standard error. This is an illustration for that case. It is no bound: with one heavy and one light cluster per fold (90 and 10 rows, $J=20$, $V=10$) the ratio of the standard errors is 2.88. Nor is it a guarantee of width for one sample or with nuisance terms. Main has the same arithmetic for a step that always returns one policy. Another factor would need its own derivation for the matrix that fitted and static regimens share, so this row changes none.

**The linear-remainder check** ([guide](../../guide/science.md#the-linear-remainder-check)). No reduced regression and no estimated index enters. The held policy is fixed given the training rows. The remainder of each fold is the product form of the sequential TMLE. The check passes.

### 2.4 Alternatives

| option | why not |
| --- | --- |
| refuse, as the bootstrap does | it takes a right interval from every user of the combination. Holding is as simple, and section 2a shows that it is right |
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
| survival outcome and competing causes with the iterated mean; one baseline decision held over all visits; a visit with a vector of categories, where the step returns a joint policy | covered: T3 |
| a contrast with a fixed regimen, the order of the regimens, `reference=` | covered: T2. A contrast on main is off as well: .297 against .122. A smooth contrast after the fit reads the same matrix |
| weights, a cluster of weight 0 | covered: T3. A cluster of weight 0 gets no refit, as now |
| `n_jobs` above 1 | covered: T3, equal in every bit |
| `CausalStudy.estimate(..., cluster_variance="jackknife")` | covered: it builds the same `LTMLE`. T3 |
| a refit that fails or withholds | unchanged: `jackknife_refit_plugin`. T5. A refit that did not converge counts, as on main ([X393](../X393/scope.md)) |
| a split with one cluster of positive weight in a fold | refused as on main, but after the policies are resolved (`estimator.py:9917`), so the step has run once per fold. Unchanged |
| the preflight of the band-rank placebo (`estimator.py:8822`, from `src/cleverly/validation/refute.py:6021`) | resolves the policies on other data, outside any jackknife: untouched |
| the preview (`_planned_fits`) | unchanged code. Its count of calls of the fitting step (`estimator.py:10347`) leaves out the jackknife today, and becomes right. T6 |
| `result.estimator.refit(...)`: refutations, learner checks | untouched: they run the analysis again on other data and call the step again. The held policies never reach the stored estimator, also after `dumps` and `loads`. T5 |
| `n_folds=1`, `repeats` above 1, `n_bootstrap`, `msm=`, `survival_model="hazard"`, `variance="policy_weighted"` | refused today, before any learner |
| `replicate_variance="refit"` | refused: it needs one fold, and a fitted policy needs two (`estimator.py:8028`). Linearized replicates refit nothing |
| `SDR`, `IPSI`, the baselines, `SurvivalCTMLE`, `SurvivalDRTMLE` | refuse the jackknife |
| `RieszLTMLE` | not reachable: its analytic form takes the jackknife, but it refuses a policy at a categorical visit (last lines of routes.py) |
| point `TMLE` | not reachable: a policy needs a continuous or vector treatment, and the jackknife refuses both first (`src/cleverly/estimators/tmle.py:2591`) |
| a tuned cap, at any target | not reachable: it needs a dose, and the jackknife refuses a continuous or mixed visit (`estimator.py:8121`) |
| the simulated-confounding surface of a point fit | already holds each fold's policy (`src/cleverly/sensitivity/_simulated_confounding_request.py:920`): the same rule |
| saved results | the record holds the refit values. No new field |

**3. Which input would break the rule?** ([routes.py](probes/routes.py), on [main](probes/output-routes-main.txt) and [held](probes/output-routes-held.txt))

- *Two policies that are equally good, or nearly.* Condition (c) of 2.3 fails. [ties.py](probes/ties.py) takes the review's design: one normal mean per arm and cluster, five folds, the arm with the larger training mean, 4,000 samples a row (2,000 at 300 clusters). Each cell gives the mean standard error over the true spread, and the coverage of the 95% interval.

  | clusters | effect × √clusters | influence curve | jackknife of main | `held` |
  | ---: | ---: | --- | --- | --- |
  | 20 | 0 | 0.69 (0.839) | 1.61 (0.972) | 0.90 (0.935) |
  | 20 | 2 | 0.78 (0.884) | 1.46 (0.974) | 1.01 (0.953) |
  | 20 | 4 | 0.83 (0.905) | 1.16 (0.976) | 1.08 (0.967) |
  | 20 | 6 | 0.87 (0.913) | 1.13 (0.970) | 1.13 (0.969) |
  | 100 | 0 | 0.80 (0.882) | 1.74 (0.941) | 0.83 (0.903) |
  | 100 | 2 | 0.89 (0.913) | 1.54 (0.961) | 0.94 (0.928) |
  | 100 | 4 | 0.96 (0.936) | 1.08 (0.953) | 1.00 (0.946) |
  | 100 | 6 | 0.96 (0.933) | 1.01 (0.946) | 1.00 (0.945) |
  | 300 | 0 | 0.81 (0.896) | 1.93 (0.931) | 0.82 (0.903) |
  | 300 | 2 | 0.92 (0.924) | 1.53 (0.951) | 0.94 (0.928) |
  | 300 | 4 | 1.00 (0.949) | 1.12 (0.958) | 1.01 (0.952) |
  | 300 | 6 | 0.98 (0.940) | 0.99 (0.944) | 0.99 (0.944) |

  `held` never covers less than the influence curve by more than noise. It is right from an effect of about 3 to 4, and so is main's from about 6. Below that, main's standard error is up to 1.9 times the spread, for a coverage of .93 to .98.
- *A returned policy that holds one value per row of the data.* It cannot be evaluated on fewer rows. Each refit raises and the interval is withheld with a warning, as on main. It is never silently wrong.
- *A step whose answer depends on when it is called* (random, or a counter). Today each refit draws another policy. With the rule the first answer stands.

**4. What ends the row?** T1 has two sides that share no holding code. If they differ, or if T4 moves a fit whose step always returns one policy, first look for an error of index in the build. If a correct build still differs, stop with no change. If the second round shows that the limit of 2.3 is wrong under its conditions, the row refuses the combination instead, with the bootstrap's reason, and Eric is asked first because an interval goes.

## 3. Code

1. `estimator.py:7734`, on `_SequentialEstimator`, beside `replicate_variance`: a private class attribute `_held_policies: tuple[tuple[tuple[Any, ...], ...], ...] | None = None`, with a comment: per regimen and outer fold, the nodes of the plan that the full fit resolved. Set only on the jackknife's private copy. It is not a constructor argument, so `get_params`, the support key and the fingerprints do not see it.
2. `_jackknife` (`estimator.py:8274`) takes a new required argument `plans: Sequence[Plan]`, and the call at `estimator.py:9407` passes the `plans` of the fit. After `refitter.cluster_variance = "influence_curve"`:
   `refitter._held_policies = tuple(tuple(part.regimen.plan for part in plan.fold_plans) for plan in plans)`. A regimen with no fitted visit has no `fold_plans` and gives `()`. `refit` copies the refitter, so the attribute reaches the refit with no change to its signature. Only the nodes are kept, not the plans, whose arrays have the full fit's rows.
3. `resolve_tuned_plans` (`regimen.py:1527`) takes `held=None` and passes `held[index]` to `_resolve_tuned_plan` (`regimen.py:1653`). At a fitted visit (`regimen.py:1748`), when `held` is not `None`: `by_fold[k][time] = held[k][time - 1]` for each fold, and `fit_policy` is not called. The held policy already has its name `"<name> [fold k]"` and passed R75-6. Tuned caps ignore `held`: none can reach it.
4. The call at `estimator.py:9846` passes `self._held_policies`. The calls at `:8863` (the preflight of the band-rank placebo) and `:9211` (further splits) do not: neither can run in a jackknife refit.
5. Docstrings: `_jackknife`, `resolve_tuned_plans`, the module docstring of `cluster_jackknife.py` ("every nuisance is refitted and the targeting is redone, and a fitted policy stays as each fold of the full fit got it"), `fitted.py` ("The fit calls it once per outer fold"), and `cluster_variance` of `LTMLE` (`estimator.py:13280`).

Folds keep their number in a refit (`refit_folds`, `cluster_jackknife.py`), so fold $k$'s policy meets fold $k$. The regimens keep their order, so a position identifies one.

## 4. Tests

In `tests/unit/test_cluster_jackknife.py`, class `TestAFittedPolicy`. The steps return a **scripted** policy per fold and raise when they are called more than $V$ times. So no test depends on where an estimate falls, and a step that runs in a refit fails at once. The pattern differs by fold, visit and regimen, and is no palindrome: for example arms (1, 0, 0, 0) and (2, 0, 1, 1) at the two visits of one regimen, (0, 0, 1, 0) and (1, 1, 0, 2) of the other.

| test | what it checks | what makes it fail |
| --- | --- | --- |
| T1 independent refits | two fitted regimens, both visits fitted. Each refit value equals, in every bit, a refit **made by hand on the path that holds nothing**: for each cluster a new `LTMLE` with the influence-curve variance and steps that return the script from its start, `refit` on the kept rows with `refit_folds`. The matrix is the formula on these values | four mutations of the holding code alone, each run in the test: fold 1's policy everywhere, folds reversed, visits swapped, the other regimen's policies. [oracle.py](probes/oracle.py) is the test as a script: equal with `held.patch`, and each mutation breaks it ([output](probes/output-oracle.txt)) |
| T2 contrast | a fitted and a fixed regimen, and two fitted ones: the contrast has the variance of the matrix, in both orders of the regimens and with each as reference; the fixed regimen's refit values equal those of its fit alone; a smooth contrast after the fit agrees | regimens matched in the wrong order |
| T3 routes | weights with one cluster at 0; a survival outcome at two horizons; two competing causes; one held baseline decision; a vector of categories with a joint policy; `n_jobs=2`; a study. Each against refits by hand as in T1, except `n_jobs=2` and the study, which are compared with the serial fit | as T1 |
| T4 nothing else moves | a step that always returns one policy: refit values equal, in every bit, refits by hand that call the step. The test of the static refits that is there today stays. Once, for the PR, the build compares a static and a constant-step fit with main, each with itself, bit by bit | a change to the shipped refits |
| T5 edges | a returned policy with one value per row: `jackknife_refit_plugin` and the warning. `result.estimator._held_policies` is `None`, also after `loads(dumps(result))`, and its `refit` calls the step once per fold | the attribute left on the user's estimator |
| T6 calls | a step runs $V$ times per fitted visit and regimen, and the preview's `fitted policy` row says so | the step called in a refit |

T1 is exact, so a rounding change of a library cannot break it: both sides run the same arithmetic. No exact-law test is added. The covariance is a sum over refits, and T1 pins each refit.

## 5. Studies

**No new study.** The jackknife has no support row and stays `experimental`, and the row makes no claim that needs one. The page cites the tests and no coverage.

**Registered studies on the changed path: none.** No study under `tests/studies` uses a `FittedPolicy` or a fold-average target with `cluster_variance="jackknife"` (a search for both words in one file finds only the shared `descriptions.py`). `few-cluster-floor-ltmle` and its cross-fitted form fit static regimens: unaffected, T4 pins it. `mtp-tuning-extensions` fits a `FittedPolicy` at a dose, with the influence curve: unaffected. CPU-hours: 0.

## 6. Plots and assessment

No result class, method, engine, target, estimand or support-key value is added. Every plot and every operation reads the estimate, its variance and its label as before: unchanged. Operations that refuse a jackknife fit (bands, the truncation curve, marginal and omitted-variable limits) still do. The kinds of `_capability_sweep_support.py` need no entry: the jackknife kinds there cover the record.

## 7. Docs

- `inference.md`, "Cluster jackknife": after "with that cluster removed", one sentence that a `FittedPolicy` stays as each fold of the full fit got it, because the target is the average at those policies. A short paragraph with conditions (a) to (e) of 2.3 and what is not claimed, and that near a tie of the two best policies both variances leave out an error, with the coverage of 2a.3. No factor and no promise of width. In the table of conditions, "moves its target with the refit" stays true for the rows it names. `tests/unit/test_cluster_jackknife.py` is already cited there.
- `longitudinal-tmle.md`, "Fitted policies": one sentence with a link to that section.
- `docs/user-guide/longitudinal-plans.md`, "Choose a policy from the data": one sentence: with `cluster_variance="jackknife"` the refits keep each fold's policy and do not call `fit` again. And a short warning beside it, for every interval of a fitted policy: when two choices are about equally good, the folds may pick different ones, and the interval can miss the true value more often than it says. Advice: compare the fixed policies directly, in one fit with a contrast.
- `scope-and-refusals.md`: no change, since nothing is refused.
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
3. *Keep today's extra width near a tie, or refuse there?* No. The extra width is no estimate of the missing error, and a refusal would need a test of the tie that no source gives. The default interval of the same fit has the same limit and is shown.
4. *Let the bootstrap hold the policies too?* A new feature, not this row.
