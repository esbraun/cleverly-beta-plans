# X355 check of the independent plan review

The report is [independent-plan-review.md](independent-plan-review.md). It challenges [plan.md](plan.md) rev 4. The library was read at `e5b8b2c1`. Every number below was rerun for this check, unless the text says that it was only read in the code. The scripts are at the end.

**Result.** Two blockers, two majors, four minors and one nit. The facts in the report are almost all right. The ratings of findings 3, 4, 5, 6 and 9 are too high. The plan must change before code, and the changes to findings 1 to 3 alter the theory, so the challenge must be repeated on them.

**The main repair.** Take the missing mass from the fit's own cumulative weights and keep it per unit. This one quantity closes findings 1 and 2, and finding 3 closes when it skips tilt visits.

| finding | their rating | verdict | severity here | evidence | before code |
| --- | --- | --- | --- | --- | --- |
| 1. The steps do not give the policy's population | blocker | confirmed | **blocker** | Two-visit law: the steps give .0106, the truth is .19. The plan shows the interval in 49 of 60 samples, and those cover .69 when the risk in the missing history is .1 higher and .31 when it is .2 higher | yes |
| 2. The shift of a working-model coefficient is too small | blocker | confirmed | **blocker** | Real fit with a 10% subgroup: the plan's shift is .0149, the coefficient moves by .0765. The extra link derivative in code item 5 is also wrong | yes |
| 3. The fitted tilt contradicts T5 and the natural course | blocker | confirmed | major | Natural course with a constant treatment learner: $U=.119$, $B=5.33$, while the estimate does not move at all when the outcome model moves there. The error withholds a sound interval and shows no wrong one | yes |
| 4. The cutoff is a convention | major | confirmed | minor | .9209 and .8299 are right for a fixed bias only. The text needs its assumptions | text |
| 5. The gradient is local, and ratios need tests | major | partly | minor | .490 against .562 is right. A first-order rule is normal for a delta-method interval. The tests are worth adding | test list |
| 6. The cost tables do not measure the cost | major | confirmed | minor | The proxy standard error gives too few flags: .32 against .40 of samples (4 visits, n = 200). The table supports a choice and is no gate | text, later a count |
| 7. The study count cannot support the stopping decision | major | confirmed | major | Three draws are fitted, not 40. No listed study of the seven is in the plan. Sections 2a and 5 give two different stopping rules | rule and list yes, count as first step |
| 8. Routes with wrong or missing meaning | major | partly | minor | `RieszLTMLE` raises `KeyError: 1.0` for every known policy, also with full support. IPW has no outcome model, but it shows an interval with `GLM` learners only | list the routes |
| 9. The threshold of the warning | minor | confirmed | nit | `at_risk_lower` and `at_risk_threshold` give .0147 at n = 2,000 on `"auto"` and .05 with an explicit bound of .05 | text |

All faults are in the plan. None is on main, except the `KeyError` of finding 8, which is older.

## Findings

### 1. The steps do not give the policy's population: confirmed, blocker

The report's sample gives the same numbers here: $U=.0106$ and $B=.46$ on the iterated mean with the interval .185 to .222, and $U=.1899$ and $B=8.01$ on the hazard model. Among the 680 units that are untreated and event-free, 19 have $W=1$.

The size of the harm was measured on 60 new samples. The risk in the missing history was set higher than the fitted one by a chosen amount.

| risk in the missing history | coverage of the intervals that the plan shows, iterated mean | shown |
| --- | --- | --- |
| the same | .94 | 49 of 60 |
| .1 higher | .69 | 49 of 60 |
| .2 higher | .31 | 49 of 60 |

The mean of $B$ is .36 by the plan and 6.98 by the weights of design answer (a). The error in the outcome model is about .24 or .48 of the plan's $\sigma$, inside the plan's promise.

The hazard route has the same fault in its survival factor. It multiplies the path mass by the survival of the units that hold the history. When 5% of the units with $W=1$ and half of the others have the event at visit 1, it gives .103 and the truth is .19. With the two rates exchanged it gives .188 and the truth is .10.

**Remediation.** Use design answer (a). On the hazard paths, multiply each unit's path probability by that unit's own fitted survival before the mean.

### 2. The working-model shift: confirmed, blocker

The report's arithmetic is right: the plan gives .008, and the shift is .040.

A real fit shows the same. The policy starts treatment late only in the 10% with $W=1$, and nobody starts late. The working model has the terms 1, late, $W$ and late times $W$. The outcome model is moved in the missing history only, and the table shows the move of the last coefficient per unit of error (means of 8 samples of 2,000).

| link | plan's shift | per-unit shift | the same with the extra link derivative | real move |
| --- | --- | --- | --- | --- |
| identity | .0149 | .0764 | .0764 | .0765 |
| logit | .0861 | .4672 | .0764 | .4638 |

The plan's $B$ is 2.15 and the per-unit $B$ is 11.0 for a late share of .1. Both scale with that share, so a share of .02 would give about .43 and 2.2, and the plan would show the interval.

One detail of the report is less general than it sounds. $U$ counts a history that no unit holds. A history that is missing in one baseline group only is held by the other group and gives $U=0$. The missing mass is concentrated when the policy itself depends on the group, as here. That is a common policy.

The claim about the code is right. `RegimenMSM.weighted_design` (`msm.py:312`) is $h\varphi$ under every link, and the influence curve solves `projection.jacobian` against it (`msm.py:1448` on). The link derivative is inside the Jacobian. A finite difference of `solve_projection` under the logit link gives 1.85603, $J^{-1}h\varphi$ gives 1.85603, and an extra $g'$ gives .4327.

**Remediation.** Use design answer (b), and strike $g'$ from code item 5. Add this law to T8a for both links, with the mutations "marginal $U$" and "extra $g'$". The report's other option, the largest derivative times a right $U$, is safe too. It is as large as the per-unit value here, because the mass sits where the derivative is largest, and needlessly wide in general.

### 3. The fitted tilt: confirmed, major

The report's numbers are right: $U=.1089$ for odds 2 and .1192 for odds 1. The natural course returns the sample mean .1745 with standard error .008489, and $B$ is 5.33.

The outcome model does enter an IPSI estimate, but at a tilt the mechanism term cancels most of it. This was tested by moving the outcome model in the history (0, 1) only.

| odds, constant treatment learner | plan's $U$ | real move per unit of error |
| --- | --- | --- |
| .5 | .1053 | -.0210 |
| 1 | .1192 | .0000 |
| 2 | .1089 | .0272 |
| 100 | .0054 | .0053 |

With a logistic treatment learner both columns are 0 for every tilt.

The severity is major and not blocker. The error is in the safe direction, and it needs a treatment learner that gives a clear probability to a level that nobody took after a history. The plan still cannot be built as written, because T5 asks for $U=0$ with tilts at every visit and code item 4 gives .11.

**Remediation.** Use design answer (c).

### 4. The cutoff: confirmed, minor

The two coverages .9209 and .8299 are right for a fixed bias and a known standard error. The plan already says "with a normal estimate". It should add that this is no statement about the intervals that remain after the choice, that .5 is a chosen tolerance, and that the error is assumed and not estimated. "$U$ is known before the fit" and "$U$ and the named history do not depend on a learner" must go, because the repaired $U$ reads the treatment model.

The remark that a change of the outcome model can move the standard error is right and small: .0129 before and .0129 after a move of .1 in finding 1's law, .0131 and .0133 for `SDR`.

### 5. Gradients: partly, minor

The arithmetic is right: the first-order shift is .245 and $B=.49$. The exact downward shift is .281, which is .562 standard errors. The upward one is .438. The interval of a ratio is itself first order, and the cutoff is a tolerance, so this is no fault in the rule. It must be stated.

**Remediation.** Say that $B$ is first order. Let T8a run the four combinations of `kind` and `view` of `ratio()` against derivatives by hand, plus one nonlinear `contrast()`. A finite-shift rule for ratios is not needed.

### 6. Cost tables: confirmed, minor

The three single draws were rerun: 1.523 and 1.493, .835 and .219, 2.642 and .123. The population value is a poor judge of a sample of 200, because the fit reports a sample standard error. The better comparison uses the sample influence curve at the true hazards, 150 samples per policy.

| treatment, visits, n | flagged with the plan's proxy, mean [worst] | flagged with the influence curve |
| --- | --- | --- |
| seldom starts, 4, 200 | .32 [.73] | .40 [.86] |
| seldom starts, 5, 1,000 | .23 [.63] | .30 [.72] |
| even, 6, 200 | .45 [.95] | .51 [.97] |
| almost never starts, 4, 200 | .51 [.85] | .60 [.95] |

So the table understates the cost by up to .12. The remarks on `sound.py`, `soundeven.py` and `harm3.py` (a fixed $\sigma$, symmetric intervals, and the status name in place of `supplies_inference`) were read in the scripts and are right.

**Remediation.** Replace the proxy in the first table by the influence curve. Score the reported limits in the fitted table and read `supplies_inference`.

### 7. The study count: confirmed, major

- **Long horizons.** `horizon32.py` fits only the draws with `r < M`. The recorded command has $N=40$ and $M=3$, and the script multiplies 40 values of $U\sqrt n$ by the median factor of three fits. It calls the shared `fit` with its defaults (one fold, default learners, known probabilities), while `_call` in `long_horizon_properties.py` passes the cell's learners, folds and mechanism route. The maximum of .24 and .3 is therefore an extrapolation.
- **Few clusters.** The sentence that $U\ge.5/\sqrt n$ flags at least about as many samples is not a bound. It fails for a contrast whose standard error is far below $\sigma/\sqrt n$, and that study reports policy contrasts. The supplied script has 10 to 39 clusters only, so the figures for 4 and 6 clusters cannot be rerun from it.
- **The list.** None of the seven modules in the report's table is named in the plan. `canonical_hazard_time_varying` holds modified policies at three levels, and it is not the `multinode` study that the plan names. `Incremental` is missing from the plan's search. A search over all policy classes finds more that the plan does not name, such as `canonical_stratified_incremental_msm`, `canonical_mtp_tuning`, `refuter_calibration_band` and `few_cluster_point_estimands`. Some of them hold point treatments or continuous doses and need one line each.
- **The stopping rule.** Section 2a ends the row for one lost interval that a study licenses. Section 5 lets it go on when no verdict or floor can turn. These differ.
- **Six draws.** A loss of 1% of draws is missed by six draws with probability .941.

The zeros of the count stay valid under the repair. The weighted $U$ is positive in the same samples as the steps' $U$, because both need a holder who is asked for an empty history. Only the counts above zero must be redone.

**Remediation.** Fix one stopping rule now. The one of section 5 is the right one, because it is about what a study says. Put the full list of studies in the plan with a reason for each exemption. Make the count itself the first step of the work, on the registered call of each study.

### 8. Routes: partly

- **IPW.** The code holds no outcome regression, so the reason text is wrong for it. The mass is still missing. In finding 1's law, with no difference in the risk of the missing history, the Horvitz-Thompson interval covers .33, because the estimate loses that mass (.186 for a truth of .221). The Hajek interval covers .92, and .25 when the risk is .2 higher. These are plug-in intervals built for this check, because `SequentialIPW` withholds its interval for every learner that is not a `GLM`. With `GLM` this sample stops the fit with a singular information matrix. The harm for a user is small. A text for IPW is enough: "the estimate leaves out the histories that no unit has".
- **`RieszLTMLE`.** Both representers raise `KeyError: 1.0` at `riesz/longitudinal.py:679`. They also raise it on a sample that holds every history, so the class supports no known policy and has no refusal that says so. This is an older fault and does not come from this row. The plan must not call it a refusal. A clear refusal is a small separate item.
- **Fitted policies and folds.** `resolve_tuned_plans` gives each further draw its own plan (`estimator.py`, near `:8540`), and a `FittedPolicy` has one plan per fold (`regimen.py`, near `:1667`). "The same $U$ in every repeat" is then wrong. This is a real gap in question 2 of section 2a, and it would be a major alone if (a) did not close most of it. Design answer (a) does so, because $U$ is computed for each draw from that draw's plan and weights. The per-fold plan must be read through the stitched plan. This was read in the code and not run.
- **Mixed nodes.** The plan says that they leave the history, and code item 8 names only continuous nodes and tilts as skipped. The two mixed routes store different matrices (`sequential.py:1920` on), so the skip must name mixed nodes. This was read and not run.

### 9. The threshold: confirmed, nit

The plan's formula holds for `"auto"`. An explicit bound is read as given: .05 gives .05 at every n, and .001 gives .0147, .0095 and .0036 at n = 2,000, 4,000 and 20,000. Code item 8 works inside `at_risk_positivity`, which already uses the shipped threshold and rows. One sentence in 2.4 and an explicit-bound case in T10 are enough.

## Design answers

### (a) The policy's population on the step routes

**Use the weights that the fit already has.** For unit $i$ and visit $k$ let $W_{i,k-1}$ be its cumulative clever weight through the visit before (`steps[k - 2].clever`, and 1 at the first visit). Let $q_k(a\mid H_i)$ be what the plan gives it. Then

$$u_i=\sum_{k\le t} W_{i,k-1}\sum_a q_k(a\mid H_i)\,1\{\text{no follower holds }(h_i,a)\},\qquad U=\frac1n\sum_i w_i\,u_i ,$$

over the units at risk at $k$, with $w_i$ the observation weights of mean one. There is no survival factor, because units with an event are no longer at risk. A history that was counted has no holders, so nothing is counted twice.

**It is the response of the fit.** In a one-step or targeted recursion the residuals at visit $k-1$ enter with weight $W_{k-1}$, so a move $\Delta$ of the prediction in a missing history moves the estimate by about $U\Delta$. The table compares $U$ with the real move of the refitted estimate per unit of $\Delta$.

| law | estimator | plan's $U$ | weighted $U$ | real move | truth |
| --- | --- | --- | --- | --- | --- |
| finding 1, 6 samples | `LTMLE`, in sample | .0095 | .1917 | .1933 | .19 |
| | `LTMLE`, five folds | .0095 | .2042 | .2023 | .19 |
| | `SDR` | .0095 | .1917 | .1918 | .19 |
| finding 1 with event rates .5 and .05 at visit 1 for $W=0$ and 1, 5 samples | `LTMLE` | .0088 | .1901 | .1923 | .19 |
| the rates exchanged | `LTMLE` | .0044 | .0976 | .0985 | .10 |
| late start, 3 visits, 5 samples | `LTMLE` and `SDR` | .2375 | .2368 | .2366 and .2364 | |
| late start, 15% start late | `LTMLE`, `SDR`, IPW | 0 | 0 | | 0 |
| the scope's law | `LTMLE` and `SDR` | 0 | 0 | 0 | .18 on the paths |

In finding 1's law the weighted rule withholds in all 60 samples.

**It is not free of a learner, and it is not a bound without a condition.** It needs the treatment and censoring models.

- With a constant treatment learner in finding 1's law it gives .0088, and the estimate moves by .014, about 1.6 times as much. The outcome regressions then pass on a part that the weights do not see.
- The bounds on the weights lower it. The status for truncated weights covers part of that.
- The claim must read: "If the outcome model is off by $\delta$ on average in the histories that no unit has, the estimate moves by about $U\delta$, when the treatment and censoring models are right." It is an estimate of the sensitivity and carries the noise of the weights (standard deviation .014 here).

**Alternatives tested.**

| candidate | result |
| --- | --- |
| dividing by the mean weight | .1919 against .1917. No gain, and events make the divisor awkward |
| regressing the missing-mass indicator on the history, main effects only | .0151 in finding 1's law. It fails, because the indicator depends on $W$ times treatment and the regression has no such term |
| the paths, also for the iterated mean | free of the treatment model. They give .1904 for finding 1, and .18 for the scope's law. They exist only without covariates after baseline, and they ask the policy for answers at histories that a unit does not have, which the iterated mean does not do today |

**The scope's law stays open on the iterated mean, and this is correct for what $U$ claims.** A move of the outcome model at (A1 = 0, A2 = 1) leaves that estimate at .3125, and moves the hazard estimate from .3284 to .3408. The iterated mean extrapolates one step earlier, at $W=1$ and A1 = 0, which no unit holds: a move of .1 there moves the estimate to .3375. That is a gap in the covariates. Section 2.6 of the plan may keep it as a stated limit with the warning. If the author wants the interval to go there too, the paths are the only one of these candidates that does it.

**On the hazard paths** keep the path probability per unit and multiply it by that unit's own survival. In the three laws above this gives .1902, .1900 and .1019 for truths of .19, .19 and .10. The survival came from a separate logistic fit in this check, and the real code should read the fit's own hazards. The real move there is .158 to .161 with a logistic treatment learner in the first two laws, so $U$ is on the safe side.

**Cost where every history is possible.** The weighted rule flags a little less than the steps with the same standard error: .36 against .40 (4 visits, n = 200), .029 against .056 (4 visits, n = 1,000), .21 against .30 (5 visits, n = 1,000), all for a treatment that seldom starts.

**What changes in the plan.** $U$ is computed after the nuisance fits and not in `_preflight`. It differs by repeat and by draw, so T6 must drop "the same $U$ in every repeat" and ask for each draw's own value. T3 and T7 compare with weights by hand. For the hazard model with later covariates the stored clever weight should serve in the same way, which was not run here.

### (b) A missing mass per unit for each regimen and horizon

**Yes, it solves finding 2.** The shift of coefficient $j$ is

$$\sum_c \sigma_c\,\frac1n\sum_i w_i\,\bigl|(J^{-1}h_{ic}\varphi_{ic})_j\bigr|\,u_{ic}.$$

The loading depends on the baseline covariates only, and the mean of $u_i$ within a baseline group is that group's missing mass. So the product before the mean is right, although a single $u_i$ is a weight and no probability. In the table of finding 2 it gives .0764 and .4672 where the coefficient moves by .0765 and .4638. The observation weights enter once, in $w_i$ and not again in the loading.

**Cost.** One array of rows by visits for each policy regimen and each draw. That is the size of the clever weights that the fit already keeps, and the horizons share it as a running sum. Causes share it too. Only a working model needs it after the fit is composed. Means, contrasts, ratios and restricted means need one number per mean, so the saved result can hold the shifts of the means and of the coefficients and drop the array. A function of several coefficients adds their shifts in absolute value, as the plan has it. The hazard paths give the same array from the per-unit path mass.

A limit remains: $\sigma_c$ is one number for the whole cell. A group with a larger outcome spread can have a larger error. This belongs with the limits in section 2.6.

### (c) Incremental interventions

**A tilt visit should add nothing to $U$.** At a tilt, the outcome regression of a missing level enters twice, in the mean over levels and in the mechanism term. For two levels with fitted probability $\hat\pi$ of the missing level, odds $\delta$ and $D=\delta\hat\pi+1-\hat\pi$, the sum is $\Delta\,\delta\hat\pi(1-1/D)/D=\Delta\,\delta(\delta-1)\hat\pi^2/D^2$. It is 0 for the natural course and of second order in $\hat\pi$ otherwise. Its value here is .0272 for odds 2, which is the real move in the table of finding 3. The history has no units, so $\hat\pi$ is itself the error of the treatment model. This is the ordinary product of two errors and no lack of support. So regimens whose drawn visits are all tilts are exempt, and so is a tilt after a policy.

The exemption has a limit. With an extreme tilt and a learner that gives the empty level a clear probability, $D$ is large and the cancellation is lost: at odds 100 the move is .0053 of a mass of .0054. The mass is small there because the first visit is tilted away from the history. The warning on the treatment model is the right place for this.

**A tilt followed by a fixed level or a policy is not exempt.** The later visit has no mechanism term, so the outcome regression of the empty history enters in full, with the weight that the tilt has built up. The weights of (a) already hold the tilt factor.

| plan | treatment learner | weighted $U$, tilts exempt | real move |
| --- | --- | --- | --- |
| tilt 2, then treat all | constant | .2180 | .2180 |
| | logistic | .2722 | .2723 |
| tilt 2, then a policy | constant | .1308 | .1308 |
| | logistic | .1633 | .1634 |
| a policy, then tilt 2 | constant | 0 | .0624 (the plan's $U$ is .2498) |
| | logistic | 0 | 0 |

The rule is then: at a tilt visit add nothing, and at every other visit add the mass of (a) with the weights of the IPSI fit. T5 keeps "tilts at every visit: $U=0$", now true for every learner. Add the natural course with a constant learner, and the rows "tilt, then" of the table.

## What the report missed

- The survival factor on the hazard paths is wrong in both directions, up to a factor of 1.9 (finding 1). The report names it without a number.
- The first cost table understates the cost, which is the opposite of what the report's population benchmark suggests (finding 6).
- The empty-history counts of section 5 that are zero stay valid under the repair (finding 7).

## Recommendation

Set a hold for findings 1 and 2. Revise sections 2.2, 2.3, 2.6, 3 (items 1, 2, 4 and 5), 4 and 5 with the three design answers, name one stopping rule, and complete the study list. A repeat of the challenge is due on these changes, because they alter the theory and which intervals are withheld. Findings 4, 5, 6, 8 and 9 close with text and tests.

## Scripts

They import `late.py`, `late2.py`, `proto2.py` and `cost3.py` of [probes/](probes/), and `policy_arm.py`, `dropped.py`, `support.py` and `helpers.py` of [X347's evidence review](../X347/evidence-review/). `PYTHONPATH` needs these folders, the checkout and its `src`.

**`f1.py`** Finding 1, the report's sample.

```python
from late import *
import proto2 as z
from cleverly.longitudinal import SDR, SequentialIPW
g=np.random.default_rng(91); n=2000; w=np.arange(n)%2
a=(g.random(n)<np.where(w,.98,.3)).astype(int); b=a*g.integers(0,2,n); y=g.binomial(1,.05,n); v=g.binomial(1,.18,n)
d=pd.DataFrame(dict(W=w,A1=a,A2=np.where(y,np.nan,b),Y1=y,Y2=np.maximum(y,v)))
def q(h):
    p=np.where(np.asarray(h["A1"])==0,.8*np.asarray(h["W"]),.5); return np.c_[1-p,p]
reg=DynamicRegimen("x",(mk(.5,.3,.8).plan[0],Stochastic(q,"b",density_kind="known")))
if __name__=="__main__":
  s=(a+y)==0; print(pd.crosstab(w[s],b[s]),.5*.8*.5*.95)
  for mode in ("iter","hazard"):
    z.MODE=mode; z.LOG.clear()
    o=dict(outcome_learner=lr(),treatment_learner=lr(),n_folds=1,random_state=0,simultaneous=False)
    o.update(dict(survival_model="hazard",targeting="iterative") if mode=="hazard" else dict(pseudo_learner=LinearRegression()))
    r=LTMLE({"x":reg},horizons=[2],**o).fit(d,outcome=["Y1","Y2"],treatment=["A1","A2"],baseline=["W"])
    e=next(iter(r.estimates.values())); u=z.LOG[-1][1]
    print(mode,u,e.psi,e.plugin_std_error,e.ci,"B",u*(e.psi*(1-e.psi))**.5/e.plugin_std_error,"B true",.19*(e.psi*(1-e.psi))**.5/e.plugin_std_error)
    f=next(iter(r.fits.values())); print(type(r),[x for x in dir(r) if not x.startswith("_")])
    print([ (s.time,s.clever.shape,s.clever.sum()/n) for s in f.steps], f.policy and [p if p is None else p[:2] for p in f.policy])
```

**`uw.py`** The missing mass per unit, and the learner that moves one history.

```python
"""Per-unit missing mass from the fit's own weights: u_i(t)=sum_{k<=t} W_{i,k-1} sum_a q_k(a|H_i) 1{no follower holds (h_i,a)}."""
import numpy as np
from cleverly.longitudinal import sequential as S
from late import *
from sklearn.base import BaseEstimator,ClassifierMixin,RegressorMixin
def unit_mass(data,plan,fit,h=None,tilt=False):
    n=data.n; ow=np.asarray(data.weights,float); pos=ow>0; m=plan.masks(data); code=np.zeros(n,int); out=[]
    h=h or fit.horizon
    for k in range(1,h+1):
        L=len(data.treatment_levels[k-1]); obs=np.nan_to_num(data.node_codes(k)).astype(int)
        q=np.zeros((n,L)); p=fit.policy[k-1] if fit.policy else None
        if plan.is_tilt_node(k): q=np.asarray(p) if tilt else q
        elif p is not None: q=np.asarray(p,float)
        else: q[np.arange(n),np.nan_to_num(plan.arm(k)).astype(int)]=1
        if k==1: W=np.ones(n)
        else: W=np.asarray(fit.steps[k-2].clever)  if fit.steps else np.asarray(fit.hazard_clever)[:,k-2]
        r=m.at_risk(k)&pos; f=m.following(k)&pos
        F=np.bincount((code*L+obs)[f],minlength=(code.max()+1)*L).reshape(-1,L)
        out.append(np.where(r,ow*W*(q*(F[code]==0)).sum(1),0.)); code=code*L+obs
        u,code=np.unique(code,return_inverse=True)
    return np.array(out).T
CAP={}
_o=S.preflight_policy_support
def cap(data,plans,hz,folds): CAP.update(data=data,plans={p.label:p for p in plans}); return _o(data,plans,hz,folds)
def install():
    import cleverly.longitudinal.estimator as E
    S.preflight_policy_support=cap
    if hasattr(E,"preflight_policy_support"): E.preflight_policy_support=cap
class Bump(ClassifierMixin,BaseEstimator):
    """Logistic regression, moved by d in a history (prefix pattern over the last columns) and nowhere else."""
    def __init__(self,d=0.,pats=((0,1),),nb=1): self.d=d; self.pats=pats; self.nb=nb
    def fit(self,x,y,sample_weight=None): self.m=LogisticRegression(C=np.inf,max_iter=1000).fit(x,y,sample_weight); self.classes_=self.m.classes_; return self
    def predict_proba(self,x):
        p=self.m.predict_proba(x)[:,1]; x=np.asarray(x)
        for a in self.pats:
            if x.shape[1]==self.nb+len(a): p=p+self.d*(x[:,self.nb:]==np.array(a)).all(1)
        return np.c_[1-p,p]
```

**`f1b.py`** `f1b.py 6`: design answer (a), the candidates.

```python
import sys; from uw import *; install()
import proto2 as z
from f1 import reg
from cleverly.longitudinal import SDR
Y=["Y1","Y2"]
def law(seed,n=2000,strong=.98):
    g=np.random.default_rng(seed); w=np.arange(n)%2
    a=(g.random(n)<np.where(w,strong,.3)).astype(int); b=a*g.integers(0,2,n); y=g.binomial(1,.05,n); v=g.binomial(1,.18,n)
    return pd.DataFrame(dict(W=w,A1=a,A2=np.where(y,np.nan,b),Y1=y,Y2=np.maximum(y,v)))
def go(cls,d,D,nf=1,**kw):
    o=dict(outcome_learner=Bump(D),treatment_learner=lr(),pseudo_learner=LinearRegression(),n_folds=nf,random_state=0,simultaneous=False); o.update(kw)
    r=cls({"x":reg},horizons=[2],**o).fit(d,outcome=Y,treatment=["A1","A2"],baseline=["W"]); e=next(iter(r.estimates.values())); f=next(iter(r.fits.values()))
    return e,f
z.MODE="iter"; R=[]
N=int(sys.argv[1])
for s in range(N):
    d=law(s)
    for nm,cls,nf in (("LTMLE",LTMLE,1),("LTMLE5",LTMLE,5),("SDR",SDR,1)):
        z.LOG.clear(); e,f=go(cls,d,0.,nf); e2,_=go(cls,d,.1,nf)
        u=unit_mass(CAP["data"],CAP["plans"]["x"],f); w1=f.steps[0].clever; dt=CAP["data"]
        # sequential regression of the indicator with (W,A1), logistic-free linear and saturated
        ok=np.ones(len(d),bool); mi=np.where((d.Y1==0)&(d.A1==0),.8*d.W,0.)
        X=lambda a:np.c_[d.W,a]; L=LinearRegression().fit(X(d.A1),mi); seq=.5*(L.predict(X(0*d.A1))+L.predict(X(0*d.A1+1))).mean()
        R.append((nm,z.LOG[-1][1] if z.LOG else np.nan,u.mean(0).sum(),u.mean(0).sum()/w1.mean(),seq,(e2.psi-e.psi)/.1,e.psi,e.plugin_std_error,e2.plugin_std_error,e.inference))
R=pd.DataFrame(R,columns="m steps wHT wHajek seqlin dpsi psi se se_bumped inf".split())
print(R.groupby("m").agg(["mean","std"] ).drop(columns="inf",errors="ignore").round(4).T.to_string() if False else R.drop(columns="inf").groupby("m").mean().round(4).to_string()); print(R.drop(columns="inf").groupby("m").std().round(4).to_string()); print(R.groupby("m").inf.first())
sg=(R.psi*(1-R.psi))**.5
for c in ("steps","wHT","dpsi"): print(c,"share B>=.5",(R[c]*sg/R.se>=.5).groupby(R.m).mean().round(3).to_dict())
print("corr wHT dpsi",R.groupby("m").apply(lambda x:x.wHT.corr(x.dpsi)).round(3).to_dict())
```

**`f1c.py`** `f1c.py 5`: the late-start law and the scope's law.

```python
import sys; from uw import *; install()
import proto2 as z, late2
from late2 import draw_c,mk,P
from cleverly.longitudinal import SDR,SequentialIPW
PATS=((0,1),(0,0,1),(1,0,1),(0,1,0),(0,1,1))
PATS=((0,1),(0,0,1))
def sig(e): return (e.psi*(1-e.psi))**.5
print("LATE START")
def fitl(d,cls,D,haz=False,**kw):
    o=dict(horizons=[1,2,3],treatment_learner=lr(),censoring_learner=lr(),random_state=0,n_folds=1,simultaneous=False)
    if cls is not SequentialIPW: o.update(outcome_learner=Bump(D,PATS)); 
    if haz: o.update(survival_model="hazard",targeting="iterative")
    elif cls is not SequentialIPW: o.update(pseudo_learner=LinearRegression())
    o.update(kw)
    Yc=[f"Y{k}" for k in (1,2,3)]
    r=cls({"late":mk(*P)},**o).fit(d,outcome=Yc,treatment=["A1","A2","A3"],censoring=["C1","C2","C3"],baseline=["W"])
    return r,r.estimates["risk_regimen[late @ t=3]"],[f for f in r.fits.values() if f.horizon==3][0]
for st in (0.,.15):
  for nm,cls,hz in (("LTMLE it",LTMLE,False),("SDR",SDR,False),("IPW",SequentialIPW,False),("hazard",LTMLE,True)):
    out=[]
    for s in range(int(sys.argv[1])):
        d=draw_c(2000,s,st); z.MODE="hazard" if hz else "iter"; z.LOG.clear(); r,e,f=fitl(d,cls,0.,hz)
        u=np.nan if hz else unit_mass(CAP["data"],CAP["plans"]["late"],f).mean(0).sum()
        out.append((z.LOG[-1][1] if z.LOG else np.nan,u,e.psi,e.plugin_std_error,(u if u==u else z.LOG[-1][1])*sig(e)/e.plugin_std_error))
        # derivative in the final node only is checked below by an indicator law
    print(st,nm,"steps/paths U, weighted U, psi, se, B",np.mean(out,0).round(4),"sd",np.std(out,0).round(4))
print("SCOPE LAW")
from policy_arm import *
from dropped import law,q
for first in (pol(.5),0):
  rg=DynamicRegimen("q",(first,Stochastic(q,"second",density_kind="known")))
  d=law(0); d=d[d.wt==1].reset_index(drop=True)
  if first==0: d.loc[(d.A1==1)&(d.Y1==0)&(np.arange(len(d))%3==0),"A2"]=1
  for nm,cls,hz in (("LTMLE it",LTMLE,False),("SDR",SDR,False),("hazard",LTMLE,True)):
    for D in (0.,):
      z.MODE="hazard" if hz else "iter"; z.LOG.clear()
      o=dict(horizons=[2],treatment_learner=Const(),random_state=0,n_folds=1,simultaneous=False,outcome_learner=Const(.3))
      o.update(dict(survival_model="hazard",targeting="iterative") if hz else dict(pseudo_learner=LinearRegression()))
      try:
        r=cls({"q":rg},**o).fit(d,outcome=["Y1","Y2"],treatment=["A1","A2"],baseline=["W"]); e=next(iter(r.estimates.values())); f=next(iter(r.fits.values()))
        u=np.nan if hz else unit_mass(CAP["data"],CAP["plans"]["q"],f).mean(0)
        w1=None if hz else f.steps[0].clever
        print("rule first" if first==0 else "draw first",nm,"plan U",z.LOG[-1][1],"weighted",u,"psi",round(e.psi,4),"se",round(e.plugin_std_error,4),"mean W1 by W",None if hz else [round(w1[d.W==j].mean(),3) for j in (0,1)], "mean W1 (A1=0) by W",None if hz else [round((w1*(d.A1==0))[d.W==j].mean(),3) for j in (0,1)])
      except Exception as x: print(nm,type(x).__name__,str(x)[:200])
```

**`f1d.py`** `f1d.py 5`: survival by group, a wrong treatment model, all empty histories of the late start.

```python
import sys; from uw import *; install()
import proto2 as z
from f1 import reg
from late2 import draw_c,mk,P
from cleverly.longitudinal import SDR
from sklearn.dummy import DummyClassifier
class BumpR(RegressorMixin,BaseEstimator):
    def __init__(self,d=0.,pats=(),nb=1): self.d=d; self.pats=pats; self.nb=nb
    def fit(self,x,y,sample_weight=None): self.m=LinearRegression().fit(x,y,sample_weight); return self
    def predict(self,x):
        p=self.m.predict(x); x=np.asarray(x)
        for a in self.pats:
            if x.shape[1]==self.nb+len(a): p=p+self.d*(x[:,self.nb:]==np.array(a)).all(1)
        return p
def law(seed,p0,p1,n=2000):
    g=np.random.default_rng(seed); w=np.arange(n)%2
    a=(g.random(n)<np.where(w,.98,.3)).astype(int); b=a*g.integers(0,2,n); y=g.binomial(1,np.where(w,p1,p0)); v=g.binomial(1,.18,n)
    return pd.DataFrame(dict(W=w,A1=a,A2=np.where(y,np.nan,b),Y1=y,Y2=np.maximum(y,v)))
if __name__=="__main__":
  N=int(sys.argv[1])
  print("A. treatment model deliberately wrong (constant probability), and survival depending on W")
  for p0,p1 in ((.05,.05),(.5,.05),(.05,.5)):
    for nm,cls,hz,tr in (("LTMLE",LTMLE,0,lr()),("SDR",SDR,0,lr()),("LTMLE const g",LTMLE,0,DummyClassifier()),("SDR const g",SDR,0,DummyClassifier()),("hazard",LTMLE,1,lr()),("hazard const g",LTMLE,1,DummyClassifier())):
      o=[]
      for s in range(N):
        d=law(s,p0,p1); E=[]
        for D in (0,.1):
          z.MODE="hazard" if hz else "iter"; z.LOG.clear()
          k=dict(survival_model="hazard",targeting="iterative") if hz else dict(pseudo_learner=LinearRegression())
          r=cls({"x":reg},horizons=[2],outcome_learner=Bump(D),treatment_learner=tr,n_folds=1,random_state=0,simultaneous=False,**k).fit(d,outcome=["Y1","Y2"],treatment=["A1","A2"],baseline=["W"])
          E.append(next(iter(r.estimates.values())))
          if D==0: f=next(iter(r.fits.values())); U=z.LOG[-1][1]; u=np.nan if hz else unit_mass(CAP["data"],CAP["plans"]["x"],f).sum(1).mean()
        o.append((U,u,(E[1].psi-E[0].psi)/.1))
      print((p0,p1),"true mass",round(.2*(1-p1),3),nm,"plan U, weighted U, dpsi/delta",np.mean(o,0).round(4))
  print("B. late start: all empty histories moved by .02")
  for cls in (LTMLE,SDR):
    o=[]
    for s in range(N):
      d=draw_c(2000,s,0.); E=[]
      for D in (0,.02):
        pt=((0,1),(0,0,1),(1,0,1))
        r=cls({"late":mk(*P)},horizons=[3],outcome_learner=Bump(D,pt),pseudo_learner=BumpR(D,pt),treatment_learner=lr(),censoring_learner=lr(),random_state=0,n_folds=1,simultaneous=False).fit(d,outcome=["Y1","Y2","Y3"],treatment=["A1","A2","A3"],censoring=["C1","C2","C3"],baseline=["W"])
        E.append(next(iter(r.estimates.values())))
        if D==0: u=unit_mass(CAP["data"],CAP["plans"]["late"],next(iter(r.fits.values()))).sum(1).mean()
      o.append((u,(E[1].psi-E[0].psi)/.02))
    print(cls.__name__,"weighted U, dpsi/delta",np.mean(o,0).round(4))
```

**`f1e.py`** Survival per unit on the paths.

```python
"""Hazard model: path mass per unit with that unit's own fitted survival, against the plan's observed-holder survival. And the paths read on an iterated-mean fit."""
from f1d import *
from cleverly.longitudinal import hazard as H
for p0,p1 in ((.05,.05),(.5,.05),(.05,.5)):
  o=[]
  for s in range(10):
    d=law(s,p0,p1); m=LogisticRegression(C=np.inf).fit(d[["W","A1"]].values,d.Y1); S1=1-m.predict_proba(np.c_[d.W,0*d.W])[:,1]
    path=.5*.8*d.W.values; z.MODE="hazard"; z.LOG.clear()
    r=LTMLE({"x":reg},horizons=[2],outcome_learner=lr(),treatment_learner=lr(),pseudo_learner=LinearRegression(),n_folds=1,random_state=0,simultaneous=False).fit(d,outcome=["Y1","Y2"],treatment=["A1","A2"],baseline=["W"])
    o.append((z.LOG[-1][1],path.mean(),(path*S1).mean()))
  print((p0,p1),"true",.2*(1-p1),"plan paths, path mass without survival, per-unit survival",np.mean(o,0).round(4))
```

**`f1f.py`** `f1f.py 60`: coverage, and IPW.

```python
"""IPW: what a missing history does to each normalization; and coverage of LTMLE when the outcome differs there."""
import sys; from f1d import *
from cleverly.longitudinal import SequentialIPW
R=[]
for delta in (0.,.1,.2):
  for s in range(int(sys.argv[1])):
    g=np.random.default_rng(1000+s); d=law(s,.05,.05); t=.5*.05+.5*.05+.95*.18+.19*delta
    for nm,cls,k in (("LTMLE",LTMLE,dict(outcome_learner=lr(),pseudo_learner=LinearRegression())),("Hajek",SequentialIPW,dict(normalization="hajek")),("HT",SequentialIPW,dict(normalization="horvitz_thompson"))):
      z.MODE="iter"; z.LOG.clear(); r=cls({"x":reg},horizons=[2],treatment_learner=lr(),random_state=0,simultaneous=False,**k).fit(d,outcome=["Y1","Y2"],treatment=["A1","A2"],baseline=["W"]); e=next(iter(r.estimates.values())); u=unit_mass(CAP["data"],CAP["plans"]["x"],next(iter(r.fits.values()))).sum(1).mean(); q=(e.psi*(1-e.psi))**.5/e.plugin_std_error
      R.append((nm,delta,e.psi,t,z.LOG[-1][1]*q,u*q,(z.LOG[-1][1]*q<.5)*1.,(u*q<.5)*1.,abs(e.psi-t)<1.96*e.plugin_std_error,e.inference))
R=pd.DataFrame(R,columns="m delta psi truth B_plan B_w shown_plan shown_w cov inf".split()); print(R.inf.groupby(R.m).first()); R=R.drop(columns="inf")*1; R["cov"]=R["cov"].astype(float); print(R.groupby(["m","delta"]).mean().round(3).to_string()); q=R[R.shown_plan==1]; print("coverage among intervals the plan shows",q.groupby(["m","delta"])["cov"].agg(["mean","count"]).round(3).to_string())
```

**`scopebump.py`** What the scope's law reads.

```python
"""Scope law, iterated mean: does the estimate read the outcome model at (A1=0, A2=1)?"""
from uw import *; from policy_arm import *; from dropped import law,q
from f1d import BumpR
rg=DynamicRegimen("q",(pol(.5),Stochastic(q,"second",density_kind="known"))); d=law(0); d=d[d.wt==1].reset_index(drop=True)
class C2(Const):
    def __init__(self,d=0.): self.d=d
    def fit(self,x,y,sample_weight=None): self.classes_=np.array([0,1]); return self
    def predict_proba(self,x): x=np.asarray(x); p=.3+self.d*((x[:,1:]==np.array((0,1))).all(1) if x.shape[1]==3 else 0)*np.ones(len(x)); return np.c_[1-p,p]
for m in ("iter","hazard"):
  for D in (0,.1):
    k=dict(survival_model="hazard",targeting="iterative") if m=="hazard" else dict(pseudo_learner=LinearRegression())
    r=LTMLE({"q":rg},horizons=[2],outcome_learner=C2(D),treatment_learner=Const(),n_folds=1,random_state=0,simultaneous=False,**k).fit(d,outcome=["Y1","Y2"],treatment=["A1","A2"],baseline=["W"]); e=next(iter(r.estimates.values())); print(m,D,round(e.psi,5),e.inference)
for D in (0,.1):   # the regression one step earlier, at (W=1, A1=0), which nobody holds
    class P(LinearRegression):
        def predict(self,x): x=np.asarray(x); return super().predict(x)+D*((x[:,0]==1)&(x[:,1]==0))
    r=LTMLE({"q":rg},horizons=[2],outcome_learner=C2(0.),treatment_learner=Const(),pseudo_learner=P(),n_folds=1,random_state=0,simultaneous=False).fit(d,outcome=["Y1","Y2"],treatment=["A1","A2"],baseline=["W"]); print("earlier regression moved",D,round(next(iter(r.estimates.values())).psi,5))
```

**`f2.py`** `f2.py 8 .1`: finding 2 and design answer (b).

```python
"""Policy starts late only in a 10% group (W=1); nobody starts late. Working model 1, late, W, late:W. Plan's shift against the per-unit shift and the real move."""
import sys; from uw import *; install()
import proto2 as z
from cleverly.msm import MSM, solve_projection

S_=lambda f:Stochastic(f,"a",density_kind="known")
def pol(l): return DynamicRegimen("late" if l else "no",(S_(lambda h:np.tile([.8,.2],(len(h),1))),S_(lambda h:(lambda p:np.c_[1-p,p])(np.where(np.asarray(h["A1"])==1,.5,l*np.asarray(h["W"]))))))
def M(link): return MSM(design=lambda lab,t,w:np.column_stack([np.ones(len(w)),np.full(len(w),float(lab=="late")),np.asarray(w["W"],float),float(lab=="late")*np.asarray(w["W"],float)]),terms=("one","late","W","late:W"),design_kind="known",weights=lambda l,h,w:np.ones(len(w)),weights_kind="known",link=link)
def law(s,n=2000):
    g=np.random.default_rng(s); w=(g.random(n)<.1)*1.; a=g.integers(0,2,n); b=np.where(a==1,g.integers(0,2,n),0); y=(g.random(n)<.05)*1.; v=(g.random(n)<.2)*1.
    return pd.DataFrame(dict(W=w,A1=a,A2=np.where(y==1,np.nan,b),Y1=y,Y2=np.maximum(y,v)))
z.MODE="iter"
for lnk in ("identity","logit"):
  o=[]
  for s in range(int(sys.argv[1])):
    l=float(sys.argv[2]); d=law(s); E=[]
    for D in (0,.05):
        z.LOG.clear()
        r=LTMLE({"late":pol(l),"no":pol(0.)},horizons=[2],outcome_learner=Bump(D),pseudo_learner=LinearRegression(),treatment_learner=lr(),random_state=0,n_folds=1,simultaneous=False,msm=M(lnk)).fit(d,outcome=["Y1","Y2"],treatment=["A1","A2"],baseline=["W"]); E.append(r)
        if D==0: U={k:v for k,v,_ in z.LOG}["late"]
    r=E[0]; f=r.repeats[0].msm_fits[0]; j=[x.regimen.label for x in f.fits].index("late"); J=f.projection.jacobian
    lam=np.linalg.solve(J,f.model.weighted_design[:,j,:].T)[3]; u=unit_mass(CAP["data"],CAP["plans"]["late"],f.fits[j],2).sum(1)
    e=r.estimates["msm_regimen[late:W]"]; e2=E[1].estimates["msm_regimen[late:W]"]; p=f.fits[j].psi_scaled; sg=(p*(1-p))**.5
    # what the plan's extra link derivative would give
    m=f.model.fitted(f.beta)[:,j]; dg=m*(1-m) if lnk=="logit" else np.ones(len(m)); wrong=np.linalg.solve(J,(f.model.weighted_design[:,j,:]*dg[:,None]).T)[3]
    o.append((U,u.mean(),abs(lam).mean()*U,(abs(lam)*u).mean(),(abs(wrong)*u).mean(),abs(lam).max()*U,(e2.psi-e.psi)/.05,e.plugin_std_error,abs(lam).mean()*U*sg/e.plugin_std_error,(abs(lam)*u).mean()*sg/e.plugin_std_error,e.inference=="influence_curve"))
  print(lnk,dict(zip("U_plan U_weighted shift_plan shift_unit shift_with_g' shift_max move SE B_plan B_unit shown_today".split(),np.mean(o,0).round(4))))
# projection derivative by finite differences
g=np.random.default_rng(0); n=400; w=(g.random(n)<.1)*1.; ph=np.stack([np.c_[np.ones(n),0*w,w,0*w],np.c_[np.ones(n),1+0*w,w,w]],1); h=np.ones((n,2)); q=g.uniform(.1,.6,(n,2)); ow=np.ones(n)
P0=solve_projection(ph,h,q,ow,"logit"); u=g.random(n)*(w==1); q2=q.copy(); q2[:,1]+=1e-5*u; P1=solve_projection(ph,h,q2,ow,"logit")
lam=np.linalg.solve(P0.jacobian,(ph[:,1]*h[:,[1]]).T); mm=1/(1+np.exp(-(ph[:,1]@P0.beta)))
print("finite difference",((P1.beta-P0.beta)/1e-5).round(5),"J^-1 h phi",(lam*u).mean(1).round(5),"with extra g'",(lam*u*mm*(1-mm)).mean(1).round(5))
# arithmetic of the example
print("example: lambda",10,-1/.9,"mean|lambda|",.1*10+.9/.9,"plan",2*.01*.4,"unit",.1*10*.1*.4)
```

**`f3.py`** Finding 3 and design answer (c).

```python
"""IPSI: plan's U, and how far the estimate really moves when the outcome model moves in the empty history."""
import sys; from uw import *; install()
from cleverly.interventions import Incremental,Stochastic
from cleverly.longitudinal import IPSI
from sklearn.dummy import DummyClassifier
def law(seed,n=2000,strong=.98):
    g=np.random.default_rng(seed); w=np.arange(n)%2
    a=(g.random(n)<np.where(w,strong,.3)).astype(int); b=a*g.integers(0,2,n); y=g.binomial(1,.05,n); v=g.binomial(1,.18,n)
    return pd.DataFrame(dict(W=w,A1=a,A2=b,Y=v))
d=law(91); L=lambda f,n:Stochastic(f,n,density_kind="known")
late=L(lambda h:(lambda p:np.c_[1-p,p])(np.where(np.asarray(h["A1"])==0,.6,.5)),"late")
plans={"tilt .5":Incremental(.5),"tilt 1":Incremental(1.),"tilt 2":Incremental(2.),"tilt 100":Incremental(100.),
 "tilt 2, then 1":DynamicRegimen("a",(Incremental(2.),1)),"tilt 2, then policy":DynamicRegimen("b",(Incremental(2.),late)),"policy, then tilt 2":DynamicRegimen("c",(L(lambda h:np.tile([.5,.5],(len(h),1)),"f"),Incremental(2.)))}
for tn,tr in (("constant",DummyClassifier()),("logistic",lr())):
  for nm,p in plans.items():
    out=[]
    for D in (0,.1):
      r=IPSI({nm:p} if not isinstance(p,Incremental) else [p],outcome_learner=Bump(D),treatment_learner=tr,pseudo_learner=LinearRegression(),n_folds=1,random_state=0,simultaneous=False).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],[]])
      e=next(iter(r.estimates.values())); f=next(iter(r.fits.values())); out.append(e)
    dt=CAP["data"]; pl=next(iter(CAP["plans"].values())); e=out[0]
    all_=unit_mass(dt,pl,f,2,tilt=True).sum(1).mean(); non=unit_mass(dt,pl,f,2).sum(1).mean()
    pol=[None if q is None else np.asarray(q) for q in f.policy] if f.policy else [None,None]
    w=[(q if q is not None else np.tile([0.,1.],(len(d),1))) for q in pol]
    h0=(d.A1==0).values; planU=(w[0][:,0]).mean()*w[1][h0,1].mean()
    print(f"{tn:9s} {nm:20s} psi {e.psi:.4f} mean {d.Y.mean():.4f} se {e.plugin_std_error:.6f} planU {planU:.4f} B {planU*d.Y.std()/e.plugin_std_error:.2f} | weighted, tilts counted {all_:.4f}, tilts exempt {non:.4f} | dpsi/delta {(out[1].psi-e.psi)/.1:.4f} se bumped {out[1].plugin_std_error:.6f}")
```

**`f3b.py`** The rows "tilt, then", with the regression at the fixed visit moved too.

```python
src=open("f3.py").read().replace("Bump(D)","Bump(D,((0,1),(0,)))").split('for tn,tr in')
exec(src[0]); plans={k:v for k,v in plans.items() if "then 1" in k or "then policy" in k}; exec('for tn,tr in'+src[1])
```

**`f6.py`** Findings 4, 5 and 6.

```python
from cost3 import *; from scipy.stats import norm
x,wt=np.polynomial.hermite_e.hermegauss(60); wt/=wt.sum()
def pop(T,gl,ql):
    M=[np.ones_like(x),np.zeros_like(x)]; V=0.
    for k in range(T):
        G=[ex(gl[0]+gl[1]*x+gl[2]*(i-.5)) for i in range(2)]
        # policy may depend on the previous level: q(1|prev)=ql0+ql1*prev, prev=0 at the start
        Q=[ql[0]+ql[1]*i for i in range(2)]
        if k==0: M=[np.ones_like(x),0*x]
        M=[sum(M[i]*(Q[i] if j else 1-Q[i])**2/(G[i] if j else 1-G[i])/.97 for i in range(2)) for j in range(2)]
        V+=(wt@sum(M))*.95**k*.05*.95*.95**(2*(T-k-1))
    return V
def emp(T,n,gl,ql,s):  # sample IC variance with the true hazards and weights
    r=np.random.default_rng(s); w=r.normal(size=n); al=np.ones(n,bool); prev=np.zeros(n); W=np.ones(n); ic=np.zeros(n)
    for k in range(T):
        g=ex(gl[0]+gl[1]*w+gl[2]*(prev-.5)); a_=(r.random(n)<g).astype(int); q=ql[0]+ql[1]*prev if k else np.full(n,ql[0]); stay=al&(r.random(n)>.03); y=r.random(n)<.05
        W=np.where(al,W*np.where(a_==1,q/g,(1-q)/(1-g))*np.where(stay,1/.97,0),W); ic+=np.where(stay,W*(y-.05)*.95**(T-k-1),0); al=stay&~y; prev=a_*1.
    return np.sqrt(np.mean(ic**2)/n)
for T,n,gl,ql in ((6,200,(0,.5,0),(.5,0)),(6,200,(-1,.5,2),(.9,0)),(5,200,(-1.5,1,3),(.5,0))):
    D,R=sim((T,n,gl,ql,0))[-2:]; sg=np.sqrt(.95**T*(1-.95**T)); print(T,n,gl,ql,"probe",round(R,3),"population",round(D*sg/np.sqrt(pop(T,gl,ql)),3))
print("share B>=.5 over 150 draws: probe SE | sample influence-curve SE at the true hazards | population SE")
for T,n,gl in ((4,200,(-1,.5,2)),(5,200,(-1,.5,2)),(5,1000,(-1,.5,2)),(5,200,(0,.5,0)),(6,200,(0,.5,0)),(3,200,(-1.5,1,3)),(4,200,(-1.5,1,3)),(5,1000,(-1.5,1,3))):
  o=[]
  for ql in ((.5,0),(.2,.6),(.9,0)):
    sg=np.sqrt(.95**T*(1-.95**T)); V=pop(T,gl,ql); a=[]
    for s in range(150):
        D,R=sim((T,n,gl,ql,s))[-2:]; U=D/np.sqrt(n); se=emp(T,n,gl,ql,s); a.append((R>=.5,U*sg/se>=.5,D*sg/np.sqrt(V)>=.5))
    o.append(np.mean(a,0))
  print(T,n,gl,"mean of 3 policies",np.mean(o,0).round(2),"worst",np.max(o,0).round(2))
print("coverage",[(b,round(norm.cdf(1.96-b)-norm.cdf(-1.96-b),4)) for b in (.5,1)])
print("ratio",.0098/.04,.0098/.04/.5,-np.log(1-.0098/.04),-np.log(1-.0098/.04)/.5, "upward",np.log(1+.0098/.04)/.5,"mean's sigma/SE implied by p=.04: U",.0098/np.sqrt(.04*.96))
```

**`cost_w.py`** Cost of the weighted rule.

```python
"""Every history possible, no fits. Flag share with U from the steps and with U from the weights (true treatment chances). Same standard error (sample influence curve at the true hazards) for both."""
from cost3 import *
def both(T,n,gl,ql,s):
    r=np.random.default_rng(s); w=r.normal(size=n); al=np.ones(n,bool); prev=np.zeros(n); code=np.zeros(n,int); W=np.ones(n); ic=np.zeros(n); sh=np.ones(1); S=np.ones(1); U=Uw=0.
    for k in range(T):
        g=ex(gl[0]+gl[1]*w+gl[2]*(prev-.5)); a_=(r.random(n)<g).astype(int); K=2**k; q=ql[0]+ql[1]*prev if k else np.full(n,ql[0]); stay=al&(r.random(n)>.03); y=r.random(n)<.05
        new=code*2+a_; F=np.bincount(new[stay],minlength=2*K); E=np.bincount(new[stay&y],minlength=2*K)
        Uw+=np.where(al,W*((1-q)*(F[code*2]==0)+q*(F[code*2+1]==0)),0).mean()
        pr=np.arange(K)%2 if k else np.zeros(1); q1=ql[0]+ql[1]*pr; s2=np.column_stack([sh*(1-q1),sh*q1]).ravel(); S2=np.repeat(S,2); U+=(s2*S2)[F==0].sum(); S=np.where(F==0,0,S2*(1-E/np.maximum(F,1))); sh=s2
        W=np.where(al,W*np.where(a_==1,q/g,(1-q)/(1-g))*np.where(stay,1/.97,0),W); ic+=np.where(stay,W*(y-.05)*.95**(T-k-1),0); al=stay&~y; prev=a_*1.; code=new
    sg=np.sqrt(.95**T*(1-.95**T)); se=np.sqrt(np.mean(ic**2)/n); return U,Uw,U*sg/se>=.5,Uw*sg/se>=.5
for T,n,gl in ((3,200,(-1,.5,2)),(4,200,(-1,.5,2)),(4,1000,(-1,.5,2)),(5,1000,(-1,.5,2)),(4,1000,(-1.5,1,3)),(6,200,(0,.5,0)),(5,4000,(-1,.5,2))):
  o=[np.mean([both(T,n,gl,q,s) for s in range(150)],0) for q in ((.5,0),(.2,.6),(.9,0))]
  print(T,n,gl,"U steps, U weights, flagged steps, flagged weights: mean",np.mean(o,0).round(3),"worst",np.max(o,0).round(3))
```

**`f8.py`** Finding 8, `RieszLTMLE`.

```python
import traceback; from late import *; from f1 import reg,d
from cleverly.riesz.longitudinal import RieszLTMLE,AnalyticRepresenter
from cleverly.longitudinal import SequentialIPW
from cleverly.longitudinal import DynamicRegimen as DR
d=d.copy(); g=np.random.default_rng(5); d["A2"]=np.where(d.A2.isna(),0,d.A2); d["Y"]=g.binomial(1,.18,len(d))
late=DR("late",mk(.5,.3,.8).plan[:2]); full=d.copy(); full["A1"]=g.integers(0,2,len(d)); full["A2"]=g.integers(0,2,len(d))
for nm,p,dd in (("finding 1 policy",reg,d),("late",late,d),("late, all histories present",late,full)):
  for x in ({},{"representer":AnalyticRepresenter()}):
    try:
      r=RieszLTMLE({"x":p},n_folds=2,random_state=0,simultaneous=False,outcome_learner=lr(),pseudo_learner=LinearRegression(),treatment_learner=lr(),**x).fit(dd,outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],[]]); print(nm,"fit",r.estimates)
    except Exception as e:
      t=traceback.extract_tb(e.__traceback__)[-3:]; print(nm,list(x),type(e).__name__,str(e)[:200],[(q.filename[-28:],q.lineno) for q in t])
```

**`ipwst.py`** Finding 8, the status of `SequentialIPW`.

```python
from f1 import *
from cleverly.learners import GLM
for t in (lr(),):
  for nz in ("hajek","horvitz_thompson"):
    r=SequentialIPW({"x":reg},horizons=[2],treatment_learner=t,normalization=nz,random_state=0,simultaneous=False).fit(d,outcome=["Y1","Y2"],treatment=["A1","A2"],baseline=["W"]); e=next(iter(r.estimates.values())); print(type(t).__name__,nz,e.psi,e.inference,e.supplies_inference,e.ci if e.supplies_inference else None)
r=LTMLE({"x":reg},horizons=[2],outcome_learner=lr(),treatment_learner=lr(),pseudo_learner=LinearRegression(),n_folds=1).fit(d,outcome=["Y1","Y2"],treatment=["A1","A2"],baseline=["W"]);e=next(iter(r.estimates.values()));print(e.support.label)
```

