# Short repeat of the X355 plan review, rev 3

**Verdict: amend then implement.** All ten findings of the [second review](plan-review-2.md) are answered. The fixes bring one new major: the gradient given for a working model is 0 for a coefficient that compares baseline groups, so its interval is always shown.

Read: the change of the plan and its probes since `ddb80185`, at `3854bee9` (2026-12-28). Library at `e5b8b2c1`. Reviewed 2026-12-28.

| blocker | major | minor | nit |
| --- | --- | --- | --- |
| 0 | 1 | 3 | 0 |

## The second review's findings

| finding | closed? | evidence |
| --- | --- | --- |
| 1 derived quantities only inherit | yes for `contrast()`, ratios and restricted means. No for working models with baseline terms (new finding 1) | `derived.py` in full: $B$ of the difference 25 and of the ratio 30, as the plan says. All four functions named in code 5 pass gradients to `make_estimate` already, by `_reported_stack` or by the slope |
| 2 tilt, then a fixed level | yes. The tilted share is an approximation (new finding 2) | `tilt2.py` in full: $U$ .301, by hand .301, coverage .13 of 30. `tilt.py`: .197 |
| 3 `few_cluster_plugin` | yes | 2a, section 5 and T8b agree with the table of statuses |
| 4 refits | yes, with one case open (new finding 3) | with the exception put in, the fit of the second review's script E keeps its interval, and the standard error of the mean goes from .0116 to .0134 |
| 5 truncation status of a level | yes | code 5 names both lines and T8b tests it |
| 6 four sets of fits, $U$ at every visit | yes | code 1 and 4 name each set, and the order against the projection is right |
| 7 T3 and T7 | yes | numbers by hand, and both routes |
| 8 standard error and $\sigma$ | yes | one error is named, and both zero cases are covered |
| 9 shared empty history | yes | stated in 2.2 |
| 10 `SurvivalDRTMLE` | yes | moved to the untouched routes |

The new `proto2.py` leaves the other laws as they were: the late start .237 and 0, the scope's law .18 and .36 on the hazard model and 0 on the iterated mean.

## New findings

### 1. Major. The working-model gradient cancels for a coefficient that compares baseline groups

Code 5 gives a coefficient the gradient $J^{-1}$ times each cell's weighted *mean* of $\phi\,g'$. That is the move of the coefficient when the cell's mean moves by the same amount for every unit. The error of the outcome model in an empty history can differ between baseline groups, and a coefficient on "late times $W$" measures just that difference. For it the mean over units is exactly 0, whatever $U$ is.

Law: two visits, nobody starts late, and the late start has hazard .25 when $W=0$ and .7 when $W=1$, against .2 in every history seen. The working model has the terms 1, late, $W$ and late times $W$. n = 2,000, 30 samples per model (script A).

| model | $U$ | gradient in the plan | $B$ in the plan | $B$ with absolute values per unit | mean estimate, truth | coverage |
| --- | --- | --- | --- | --- | --- | --- |
| hazard | .22 | 0 | 0 (shown) | 33 | -.019, .101 | .03 |
| iterated mean | .22 | 0 | 0 (shown) | 34 | .000, .101 | 0 |

**Remediation.** Take the absolute value for each unit before the mean: a coefficient can move by $\sum_c U_c\sigma_c\,\overline{|\ell_{c}|}$, with $\ell_{c,i}$ the unit's entry of $J^{-1}\phi_{c,i}\,g'$ and its weight. A function of several coefficients needs the same care, because a signed sum over cell means cancels again. Either carry the loadings per unit, as `NodeLoadings.bound` does for the boundary-node supplement, or let the vector $b$ of a working-model fit hold the shifts of the coefficients themselves and add them in absolute value, which is on the safe side. Add this law to T8a with the mutation "mean before absolute value". The slope without baseline terms is right as written.

### 2. Minor. The tilt of the overall share is not the overall tilted share

Rev 3 applies the tilt to the share $p_a(h)$ of all units that hold $h$. The regimen tilts each unit's own probability. The two differ when covariates nearly fix the treatment and the tilt is strong. With two equal groups that take level 1 with probability $p$ and $1-p$, a tilt and then "treat all", where nobody with A1 = 1 takes level 1 later, 25 samples of 1,000 (script B):

| tilt | $p$ | $U$ in the plan | $U$ from the units | $B$ in the plan | $B$ from the units | shown by the rule | coverage where shown |
| --- | --- | --- | --- | --- | --- | --- | --- |
| .02 | .98 | .020 | .248 | .25 | 3.1 | .96 | .54 |
| .02 | .9 | .020 | .077 | .22 | .86 | 1 | .80 |
| .05 | .95 | .048 | .245 | .63 | 3.2 | .08 | |
| .1 | .9 | .091 | .242 | 1.5 | 3.9 | 0 | |

It takes a very strong tilt to hide a harmful interval, so the finding is minor. **Remediation.** The mechanism is fitted before $U$ is attached to the fits. For a regimen with a tilt, compute $U$ at that point from the tilted probabilities of the units (`plan.with_tilts`, as `ipsi.py:181` does), or keep the shortcut and name this limit in 2.6. "It needs no learner" is then no longer an advantage worth the error, because a tilted estimate depends on the learner anyway.

### 3. Minor. The refit exception can hide a status that does make a refit fail

The new status stands before `truncated_cumulative_plugin` and `constant_node_plugin` in the table, so a refit to which two apply reports the new one only. Today such a refit counts as failed. With the exception it counts as good, and an interval that is withheld today would be shown. **Remediation.** Let `refit_withheld` read the status that the estimate had before the new test (store it in `design_status`, as `few_deciding_units_plugin` does), and add one refit with both statuses to T8c.

### 4. Minor. A status stamped inside `make_estimate` leaves the support record of a shown interval

The callers compute `support=_support_of(classification, status, ...)` from the status *before* they call `make_estimate` (`estimator.py:6176`, `:6251` and the three others), and the derived functions compute it by `_shown_interval(status, ...)`. `support_for` asks for the final status: a withheld estimate needs the row's `point` kind and a shown one its `wald` kind. After code 5 a withheld estimate would carry the record of a Wald interval, and could read `supported` by a kind that it does not show. `restamp_cluster_reference` does not repair it, because it returns a withheld estimate as built. **Remediation.** Put the test in one function that returns the status, and call it before the support record is built, in the five callers and the derived functions. `make_estimate` can then check that the two agree. Pin the support record of a flagged estimate in T8a.

## Scripts

They import `proto2.py`, `late2.py` and `tilt.py` of `probes/`. Run them from a folder that holds copies.

**A, finding 1**

```python
"""working model with a baseline effect modifier: the gradient of rev 3 is 0 for the interaction, because a uniform shift of one cell's mean moves the main effect only"""
import proto2 as proto; from late2 import *
from cleverly.longitudinal import LTMLE
from cleverly.msm import MSM
H={0.:.25,1.:.7}   # hazard at visit 2 after (0, 1), by W; nobody has it. .2 elsewhere
S=lambda f:Stochastic(f,"a",density_kind="known")
def pol(l): return (S(lambda h:np.tile([.5,.5],(len(h),1))),S(lambda h:(lambda z:np.c_[1-z,z])(np.where(np.asarray(h["A1"])==1,.5,l))))
M=MSM(design=lambda lab,t,w:np.column_stack([np.ones(len(w)),np.full(len(w),float(lab=="late")),np.asarray(w["W"],float),float(lab=="late")*np.asarray(w["W"],float)]),terms=("one","late","W","late:W"),design_kind="known",weights=lambda l,h,w:np.ones(len(w)),weights_kind="known")
def one(a):
    s,m,n=a; g=np.random.default_rng(s); w=g.integers(0,2,n)*1.; A1=g.integers(0,2,n); y1=(g.random(n)<.1)*1.; A2=np.where(A1==1,g.integers(0,2,n),0); y2=np.maximum(y1,(g.random(n)<.2)*1.)
    d=pd.DataFrame(dict(W=w,A1=A1,A2=np.where(y1==1,np.nan,A2),Y1=y1,Y2=y2)); proto.MODE=m; proto.LOG.clear()
    k=dict(survival_model="hazard",targeting="one_step") if m=="hazard" else dict(pseudo_learner=LinearRegression())
    r=LTMLE({"late":DynamicRegimen("late",pol(.5)),"no":DynamicRegimen("no",pol(0.))},horizons=[2],outcome_learner=lr(),treatment_learner=lr(),random_state=0,n_folds=1,simultaneous=False,msm=M,**k).fit(d,outcome=["Y1","Y2"],treatment=["A1","A2"],baseline=["W"])
    f=r.repeats[0].msm_fits[0]; U=proto.LOG[0][1]; wd=np.asarray(f.model.weighted_design); j=[x.regimen.label for x in f.fits].index("late"); ax=1 if wd.shape[1]==len(f.fits) else 2
    phi=wd[:,j,:] if wd.ndim==3 and wd.shape[2]==4 else wd[:,:,j]
    J=np.asarray(f.projection.jacobian); lam=np.linalg.solve(J,phi.sum(0)); lam=lam/abs(lam[1]); absl=np.abs(np.linalg.solve(J,phi.T)).sum(1); absl=absl/abs(np.linalg.solve(J,phi.sum(0))[1])
    p=f.fits[j].psi_scaled; sg=(p*(1-p))**.5; e=r.estimates["msm_regimen[late:W]"]; t=.9*.5*.5*((H[1.]-.2)-(H[0.]-.2))
    return m,U,lam[3],lam[3]*U*sg/e.plugin_std_error,absl[3]*U*sg/e.plugin_std_error,e.psi,t,e.ci[0]<=t<=e.ci[1],e.inference
if __name__=="__main__":
    with ProcessPoolExecutor(3) as x: R=pd.DataFrame(list(x.map(one,[(s,m,2000) for m in ("hazard","iter") for s in range(30)])),columns="m U lam B_plan B_abs b truth cov inf".split())
    print(R.groupby(["m","inf"]).mean().round(4).to_string())
```

**B, finding 2**

```python
"""tilt after a covariate that nearly fixes the treatment: the tilted overall share against the mean of the units' own tilted shares, then "treat all" """
exec(open("tilt.py").read().split("for ln in")[0])
from cleverly.interventions import Incremental
lr=lambda:LogisticRegression(C=np.inf,max_iter=1000)
def one(s,D,p,n=1000):
    g=np.random.default_rng(s); W=g.integers(0,2,n); pi=np.where(W==1,p,1-p); A1=(g.random(n)<pi)*1; A2=np.where(A1==1,0,g.integers(0,2,n)); Y=(g.random(n)<.3)*1.
    proto.LOG.clear(); r=IPSI({"q":DynamicRegimen("q",(Incremental(D),1))},outcome_learner=lr(),pseudo_learner=LinearRegression(),treatment_learner=lr(),n_folds=1,random_state=0,simultaneous=False).fit(pd.DataFrame(dict(W=W,A1=A1,A2=A2,Y=Y)),outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],[]]); e=next(iter(r.estimates.values()))
    q=np.mean([D*x/(D*x+1-x) for x in (p,1-p)]); t=.3+q*.3; b=(e.psi*(1-e.psi))**.5/e.plugin_std_error
    ok=e.ci[0]<=t<=e.ci[1] if e.supplies_inference else np.nan
    return proto.LOG[0][1],q,proto.LOG[0][1]*b,q*b,ok
for D,p in ((.02,.98),(.05,.95),(.1,.9),(.02,.9)):
    R=pd.DataFrame([one(s,D,p) for s in range(25)],columns="U_plan U_units B_plan B_units cov".split()); print(D,p,R.mean().round(3).to_dict(),"shown by the rule",(R.B_plan<.5).mean(), "cover when shown",R["cov"][R.B_plan<.5].mean())
```
