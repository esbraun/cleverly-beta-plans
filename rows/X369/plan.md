# X369 Keep each fold's fitted policy in the jackknife refits

Rev 1, 2026-12-30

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

**How often it matters** (section 2a). It needs a refit whose policy differs from the full fit's in value. When one policy is clearly better (an effect of about three standard errors), no sample of 40 moved by a quarter. When two policies are equally good, 53% of 80 samples have a standard error more than 1.25 times the repaired one, and 10% more than twice. A fitted rule with a moving cut-off is touched slightly: 1% to 7% on average. The rank S2 stands: a shown standard error can be many times off without a word, on a rare combination of options and always too wide.

**Not in scope.**
- The bootstrap and repeated splits on a fitted policy stay refused.
- A learned regimen stays refused under the jackknife (`estimator.py:8117`). It gives no wrong number today, and its rule comes from the outcome regression that the refits replace.
- The influence-curve variance, and its coverage when the best policy is tied: there the second condition of Theorem 1 fails, which `longitudinal-tmle.md`, "Fitted policies", already says.
- The size of the jackknife on a fold-average target with few clusters per fold. It is a little too wide, by a known factor (section 2.3), as for a fitted step that always returns one policy.

## 2. The rule and its theory

### 2.1 The rule

Let the full fit's split be $v(\cdot)$ with $V$ folds, and $d_{n,v}$ the policy that the fitting step returned on fold $v$'s training rows, one per fitted visit. For each left-out cluster $g$, the refit $\hat\theta^{-g}$ is the whole estimator on the rows without $g$, on the same split, **with $d_{n,v}$ at each fitted visit of fold $v$**. The covariance is the shipped one, over all reported estimates of the fit:
$\hat\Sigma_J=\frac{J-1}{J}\sum_g(\hat\theta^{-g}-\bar\theta)(\hat\theta^{-g}-\bar\theta)^\top$.

A policy is held as the object that the step returned. The refit evaluates it on its own rows. The step is not called.

### 2.2 Why the target must be held

Write $\hat\theta(P_n;d)$ for the estimator at given policies and $\psi(d)=V^{-1}\sum_v\Phi(P_0,d_v)$. The error that the interval must cover is $\hat\theta(P_n;d_n)-\psi(d_n)$. Today's refit moves $d$ too, so

$\hat\theta^{-g}(d_n^{-g})-\hat\theta(d_n)=\{\hat\theta^{-g}(d_n)-\hat\theta(d_n)\}+\{\hat\theta^{-g}(d_n^{-g})-\hat\theta^{-g}(d_n)\}$.

The second brace is about $\psi(d_n^{-g})-\psi(d_n)$. It is no part of the error. If a share $p$ of the refits gives one fold another policy, whose value differs by $\Delta$, it adds about $(J-1)\,p(1-p)\,\Delta^2/V^2$ to the variance. For fixed $p$ and $\Delta$ this **grows** with $J$ while the true variance falls as $1/J$. In the scope's example ($J=60$, $V=4$, $p=21/60$, $\Delta\approx.56$) the term is .26 and its root .51. The reported standard error is .518.

### 2.3 Why the held jackknife has the right limit

$V$ is fixed and $J\to\infty$. A sum below is over clusters, and $J_v$ is the number of clusters in fold $v$. Conditions: those of the shipped jackknife (nuisances are smooth finite-dimensional models, `inference.md`, "Cluster jackknife") and the two of Theorem 1.

1. **Expansion at the held policies.** At a fixed $d$ the estimator is a smooth function of the per-fold cluster averages of bounded scores. Leaving out $g$, in fold $u$, moves these averages by $O(J^{-1})$, so with $D_{v}$ the fold-centred cluster total of fold $v$'s curve and $s_g$ the influence of $g$ on the nuisance coefficients,

   $\hat\theta^{-g}(d)-\hat\theta(d)=-\frac{D_u(g;d_u)}{V(J_u-1)}-\frac1V\sum_{v\ne u}\frac{B_v(d_v)\,s_g(d_v)}{J-J_v-1}+O(J^{-2})$.

   The remainder is uniform in $d$: the policies map a finite set of levels to itself, so every average is of functions with a common bound, and the information matrices are bounded away from singular by the shipped conditions. The expansion can therefore be read at $d=d_n$, although $d_n$ depends on the data.
2. **The nuisance term.** $B_v$ is the derivative of fold $v$'s mean in the nuisances. With a correct treatment model $B_v=0$ in the direction of the outcome regressions, whatever they converge to. The outcome regressions are the only nuisances whose fit reads $d_v$, because the pseudo-outcome does. So $B_v s_g$ holds only the scores of the treatment and censoring models, which do not depend on $d$. With $B_v(d_{n,v})\to B_v(d_v^\ast)$, which the second condition gives, the term has the usual limit. If the outcome regressions are correct too, it is 0.
3. **The own-fold term.** Given fold $v$'s training rows, $d_{n,v}$ is fixed and the held-out clusters are independent of it. So $\sum_{g\in v}D_v(g;d_{n,v})^2/J_v\to\sigma_v^2$ by the law of large numbers for a conditional array, with no condition on the size of the class of policies.
4. **Together**, $\hat\Sigma_J$ is to first order the variance of $\hat\theta(P_n;d_n)-\psi(d_n)$: Theorem 1's variance when both nuisance models are right, and the variance with the nuisance term when only the treatment model is.

**Limit of the claim.** When the treatment model is wrong and the outcome regressions are right, $s_g(d_{n,v})$ is an average over training rows of a function that was chosen on the same rows. That needs a small class of policies (a finite set whose best member is unique, or finitely many smooth parameters). The docs say this. The influence-curve interval has no claim there either.

**Finite samples.** With balanced folds the own-fold part of step 1 has divisor $J-V$ where the factor $(J-1)/J$ expects $J-1$. The variance is too large by $(J-1)/(J-V)$: 1.16 at $J=30$, $V=5$, so the standard error by 1.08. A fitted step that always returns one policy has the same factor on main. It is on the safe side and vanishes as $J$ grows. A correction would need another factor for the fitted regimens than for the static ones beside them in one covariance matrix, so this row leaves it and the docs give the factor.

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

Where the target settles, `held` is 1.07 to 1.10 times the SD at 30 clusters, as the factor 1.08 of 2.3 says, and the control `fixed`, which the row does not change, is 1.10. At 100 clusters the ratio is .97, from 10 samples. The means and SDs carry about 2% to 3% of simulation error each at 30 clusters and more at 100. No refit failed in any run.

**2. Which routes reach the code?**

| route | |
| --- | --- |
| `LTMLE`, cross-fitted, one or more fitted visits, end-of-study or survival outcome with the iterated mean | covered: T1, T3 |
| a contrast with a fixed regimen, the order of the regimens, `reference=` | covered: T2. A contrast on main is off as well: .297 against .122 |
| weights, a cluster of weight 0 | covered: T3. A cluster of weight 0 gets no refit, as now |
| `n_jobs` above 1 | covered: T3, equal in every bit |
| `CausalStudy.estimate(..., cluster_variance="jackknife")` | covered: it builds the same `LTMLE`. T3 |
| a refit that fails or withholds | unchanged: `jackknife_refit_plugin`. T5 |
| the preview (`_planned_fits`) | unchanged code. Its count of calls of the fitting step (`estimator.py:10347`) leaves out the jackknife today, and becomes right. T6 |
| `result.estimator.refit(...)`: refutations, learner checks | untouched: they run the analysis again on other data and call the step again. The held policies never reach the stored estimator. T5 |
| `n_folds=1`, `repeats` above 1, `n_bootstrap`, `msm=`, `survival_model="hazard"`, `variance="policy_weighted"` | refused today, before any learner |
| `replicate_variance="refit"` | refused: it needs one fold, and a fitted policy needs two (`estimator.py:8028`). Linearized replicates refit nothing |
| `SDR`, `IPSI`, the baselines, `SurvivalCTMLE`, `SurvivalDRTMLE` | refuse the jackknife |
| `RieszLTMLE` | not reachable: its analytic form takes the jackknife, but it refuses a policy at a categorical visit (last lines of routes.py) |
| point `TMLE` | not reachable: a policy needs a continuous or vector treatment, and the jackknife refuses both first (`src/cleverly/estimators/tmle.py:2591`) |
| a tuned cap, at any target | not reachable: it needs a dose, and the jackknife refuses a continuous or mixed visit (`estimator.py:8121`) |
| the simulated-confounding surface of a point fit | already holds each fold's policy (`src/cleverly/sensitivity/_simulated_confounding_request.py:920`): the same rule |
| saved results | the record holds the refit values. No new field |

**3. Which input would break the rule?** ([routes.py](probes/routes.py), on [main](probes/output-routes-main.txt) and [held](probes/output-routes-held.txt))

- *A tie between two policies.* The second condition of Theorem 1 fails. No claim is made there. The influence curve is too short: coverage .894 at 30 clusters and .906 at 100. `held` follows it: .98 of the SD at 30 clusters and .90 at 100. Main's jackknife is wide there for the wrong reason, with single standard errors up to three times the SD. That is today's behaviour, and the page names the condition.
- *A returned policy that holds one value per row of the data.* It cannot be evaluated on fewer rows. Each refit raises and the interval is withheld with a warning, as on main. It is never silently wrong.
- *A step whose answer depends on when it is called* (random, or a counter). Today each refit draws another policy. With the rule the first answer stands.

**4. What ends the row?** Stop with no change if T1's oracle does not agree in every bit, or if T4 moves a fit whose step always returns one policy. If the challenge shows that the limit of 2.3 is wrong under a correct treatment model, the row refuses the combination instead, with the bootstrap's reason, and Eric is asked first because an interval goes.

## 3. Code

1. `estimator.py:7734`, on `_SequentialEstimator`, beside `replicate_variance`: a private class attribute `_held_policies: tuple[tuple[tuple[Any, ...], ...], ...] | None = None`, with a comment: per regimen and outer fold, the nodes of the plan that the full fit resolved. Set only on the jackknife's private copy. It is not a constructor argument, so `get_params`, the support key and the fingerprints do not see it.
2. `_jackknife` (`estimator.py:8274`) takes a new required argument `plans: Sequence[Plan]`, and the call at `estimator.py:9407` passes the `plans` of the fit. After `refitter.cluster_variance = "influence_curve"`:
   `refitter._held_policies = tuple(tuple(part.regimen.plan for part in plan.fold_plans) for plan in plans)`. A regimen with no fitted visit has no `fold_plans` and gives `()`. `refit` copies the refitter, so the attribute reaches the refit with no change to its signature. Only the nodes are kept, not the plans, whose arrays have the full fit's rows.
3. `resolve_tuned_plans` (`regimen.py:1527`) takes `held=None` and passes `held[index]` to `_resolve_tuned_plan` (`regimen.py:1653`). At a fitted visit (`regimen.py:1748`), when `held` is not `None`: `by_fold[k][time] = held[k][time - 1]` for each fold, and `fit_policy` is not called. The held policy already has its name `"<name> [fold k]"` and passed R75-6. Tuned caps ignore `held`: none can reach it.
4. The call at `estimator.py:9846` passes `self._held_policies`. The calls at `:8863` (the preflight of a study) and `:9211` (further splits) do not: neither can run in a jackknife refit.
5. Docstrings: `_jackknife`, `resolve_tuned_plans`, the module docstring of `cluster_jackknife.py` ("every nuisance is refitted and the targeting is redone, and a fitted policy stays as each fold of the full fit got it"), `fitted.py` ("The fit calls it once per outer fold"), and `cluster_variance` of `LTMLE` (`estimator.py:13280`).

Folds keep their number in a refit (`refit_folds`, `cluster_jackknife.py`), so fold $k$'s policy meets fold $k$. The regimens keep their order, so a position identifies one.

## 4. Tests

In `tests/unit/test_cluster_jackknife.py`, class `TestAFittedPolicy`. All use a step that sits at its cut, so that some refits of main change the policy.

| test | what it checks | what makes it fail |
| --- | --- | --- |
| T1 oracle | the fit equals, in every bit of each refit value and the matrix, the fit whose step returns the recorded policies in the order of the folds, again and again. That oracle needs no new code: on main it already gives the held number (.1310, where main's own is .2636) | `_held_policies` left `None`; fold 1's policy in every fold; the folds in reverse order. Each is a mutation in the test |
| T2 contrast | the contrast with a fixed regimen has the variance of the held covariance matrix, in both orders of the regimens and with the fitted one as reference; the fixed regimen's own entry equals its fit alone | regimens matched by position in the wrong order |
| T3 routes | fitted at both visits, with different policies at each; weights with one cluster at 0; a survival outcome at two horizons; `n_jobs=2`; a study. Each against the oracle of T1 | a visit's policy taken from the other visit |
| T4 nothing else moves | a step that always returns one policy: each refit value equals, in every bit, an independent `refit` on the kept rows with the same split and seed, made by hand (that one calls the step). The test of the static refits that is there today stays. Once, for the PR, the build also compares a static and a constant-step fit with main bit by bit | a change to the shipped refits |
| T5 edges | a returned policy with one value per row: `jackknife_refit_plugin` and the warning. `result.estimator._held_policies` is `None`, and `result.estimator.refit` calls the step once per fold | the attribute left on the user's estimator |
| T6 calls | the step runs $V$ times in all, and the preview's `fitted policy` row says $V$ | the step called in a refit |

T1 is exact, so a rounding change of a library cannot break it: both sides run the same arithmetic. No exact-law test is added. At the truth all policies of a constant effect agree and the defect vanishes, which is why every test sits at a cut.

## 5. Studies

**No new study.** The jackknife has no support row and stays `experimental`, and the row makes no claim that needs one. The page cites the tests and no coverage.

**Registered studies on the changed path: none.** No study under `tests/studies` uses a `FittedPolicy` or a fold-average target with `cluster_variance="jackknife"` (a search for both words in one file finds only the shared `descriptions.py`). `few-cluster-floor-ltmle` and its cross-fitted form fit static regimens: unaffected, T4 pins it. `mtp-tuning-extensions` fits a `FittedPolicy` at a dose, with the influence curve: unaffected. CPU-hours: 0.

## 6. Plots and assessment

No result class, method, engine, target, estimand or support-key value is added. Every plot and every operation reads the estimate, its variance and its label as before: unchanged. Operations that refuse a jackknife fit (bands, the truncation curve, marginal and omitted-variable limits) still do. The kinds of `_capability_sweep_support.py` need no entry: the jackknife kinds there cover the record.

## 7. Docs

- `inference.md`, "Cluster jackknife": after "with that cluster removed", one sentence that a `FittedPolicy` stays as each fold of the full fit got it, because the target is the average at those policies. A short paragraph with the conditions and the limit of 2.3 and the factor $(J-1)/(J-V)$. In the table of conditions, "moves its target with the refit" stays true for the rows it names. `tests/unit/test_cluster_jackknife.py` is already cited there.
- `longitudinal-tmle.md`, "Fitted policies": one sentence with a link to that section.
- `docs/user-guide/longitudinal-plans.md`, "Choose a policy from the data": one sentence: with `cluster_variance="jackknife"` the refits keep each fold's policy and do not call `fit` again.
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
2. *Give the fold-average target its own small-sample factor?* No: 2.3. Clusters per fold are at least 2, so the standard error is at most $\sqrt{(2V-1)/V}<1.42$ times too large, on the safe side.
3. *Let the bootstrap hold the policies too?* A new feature, not this row.
