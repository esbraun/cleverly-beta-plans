**Verdict — amend**

**3 blockers · 6 major · 2 minor**

## Blocker 1 — A natural visit inside an intervention can hide the entire error

§§2.2, 3, T7 · `plan.md:67-75,128,154` · High confidence

A and B are independent fair coins. Fix A at 1 and leave B alone. Costs average 10 under B=1 and 5 otherwise, so the target is 7.5. This is a single recorded treatment level, with no history interaction. In 47 of 300 draws **all** B=1 costs were zero. In either visit order, today and rev 1 show 47 intervals and cover zero. The whole scored node varies. The columns give shown today, flagged by changed visits, flagged by all visits, and covered. The two orders reuse the draws.

Exempt the wholly natural plan separately. For a nonnatural plan check every categorical visit through the horizon, including identity nodes. This withholds all 47 in each order. Reverse T7's mixed-plan expectation. The identity at one node removes one density ratio, leaving the other weights in place.

`natural.py`

```python
import warnings, numpy as np, pandas as pd, proto
from cleverly.longitudinal import LTMLE, DynamicRegimen
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
warnings.filterwarnings("ignore")
from cleverly.interventions import Shift
n=400
for order in (0,1):
    z=[]
    for s in range(300):
        g=np.random.default_rng(32100+s)
        a,b=g.integers(2,size=(2,n))
        y=np.where(b,1000*g.binomial(1,.01,n),g.gamma(2,2.5,n))
        if np.ptp(y[b==1]): continue
        f=pd.DataFrame(dict(W=g.normal(size=n),A=a,B=b,Y=y))
        plan=(1,Shift(0.,cap=None))[::1-2*order]
        r=LTMLE({"r":DynamicRegimen("r",plan)},outcome_learner=Lin(),
            treatment_learner=Log(),n_folds=1,q_bounds=(-1,3000),random_state=0).fit(
            f,outcome="Y",treatment=list("AB")[::1-2*order],baseline=["W"],time_varying=[[],[]])
        flat=proto.constant_levels(r.data,next(iter(r.fits.values())))
        e=r.estimate
        z.append([e.supplies_inference,any(t==1+order for t,v in flat),
                  bool(flat),e.plugin_interval[0]<=7.5<=e.plugin_interval[1]])
    print(order,len(z),np.sum(z,axis=0))
```

```text
0 47 [47  0 47  0]
1 47 [47  0 47  0]
```

## Blocker 2 — The proposed replay can both raise and retain the wrong floor

§5 · `plan.md:188-194` · High confidence

`tests/studies/few_cluster_sequential.py:47-49,417-444` locks the first decision at 1, 2, 3, 5 or 8 thousand. Only failure must wait for 3 thousand. A pass at 2 followed by a failure at 3 stays passed. An open cell at 3 that fails at 5 stays failed even if it would pass at 8. Rev 1 reverses both examples. No final open is possible. The committed positive rows include 76,471 early passes and 602 failures at 5 thousand in designs alone.

`tests/studies/few_cluster_floor.py:2120-2134` takes the first eligible count **above the highest failure**. Pass at 10, fail at 15, pass at 20 on that ladder gives 20. Rev 1 can stop at 10. No flags in the first 3,000 cannot clear later draws or higher counts. Withholding also changes which SEs enter paired moments (`few_cluster_moments.py:115-151`). The procedure cannot lower a floor by construction. A no-decrease overlay is a separate conservative decision.

Replay both designs and `few_cluster_longitudinal_msm` with their own gates, pilots, streams, all required counts and first locks. Rebuild moments including control rows, preserve lost draws separately, generate missing continuations, and route above the last red or to 40. Use `MODEL_ENTRY_RAISES` for coefficients (`src/cleverly/_longitudinal_floors.py:235-247`). Freeze this before replay. This is retrospective reuse of inspected draws, suitable for impact assessment, without independent confirmation of post-selection error rates.

`locks.py`

```python
import pandas as pd
for k in ('designs','msm'):
    d=pd.read_csv('tmle/tests/canonical/few_cluster_longitudinal_'+k+'/properties.csv')
    d=d[d.role=='positive']
    print(k,d.groupby(['decision_look','gated_decision']).size().to_dict())
    print(d.cell.iloc[0])
```

```text
designs {(1000, 'pass'): 60922, (2000, 'pass'): 15549, (3000, 'fail'): 7090, (3000, 'open'): 613, (3000, 'pass'): 3269, (5000, 'fail'): 602, (5000, 'open'): 84, (5000, 'pass'): 2043, (8000, 'fail'): 5007, (8000, 'pass'): 16309}
ltmle_cross_fitted_estimated-k1_l2_censored_end-ate_regimen[adverse vs always]__equal40__j10__t_reference
msm {(1000, 'pass'): 15463, (2000, 'pass'): 3764, (3000, 'fail'): 4098, (3000, 'pass'): 1314, (5000, 'fail'): 185, (5000, 'pass'): 571, (8000, 'fail'): 950, (8000, 'pass'): 6040}
ltmle_cross_fitted_estimated_identity-k1_l2_censored_end-msm_regimen[1]__equal40__j10__t_reference
```

## Blocker 3 — The stacked regression reads a constant level that the proposed mask calls varying

§§2.1, 2a point 6, 3 line 5 · `plan.md:61,117,131` · High confidence

In a balanced covariate design, treatment probabilities are .25 and .75, and the stochastic plan assigns .25 everywhere. All four conditional cost means are 10. The Gaussian main-effects mean model is correct. Only the treated group at W=1 has rare costs. In 124/600 draws its costs are all zero. Today and rev 1 show all 124 intervals and **none cover**.

This is a failure of the claimed equality of zero coefficients. For the unclipped linear regression on 1, A and W the standardized prediction is the sample mean plus (.25−.5) times the fitted A slope. Residualizing A on W gives variance .1875. Thus the row multiplier is 1−4(A−E[A|W])/3. For treated rows it is zero at W=0 and 2/3 at W=1. The *entire* treated level with nonzero outcome coefficient is constant. No covariate subgroup search is needed. Perturbing the two treated groups by .1 moves the estimate by 0 and .025 respectively.

Use the actual last regression score multiplier from `src/cleverly/longitudinal/baselines.py:291-311` for stacked fits, including the carried slope and fit weights. Test numerical zeros against this exact design. The last line gives count and averages for shown, proposed flag, corrected flag, covered, estimate and SE. The corrected mask withholds all 124.

`stack.py`

```python
import warnings, numpy as np, pandas as pd, proto
from cleverly.longitudinal import LTMLE, DynamicRegimen
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
warnings.filterwarnings("ignore")
from cleverly.learners import GLM
from cleverly.longitudinal import SequentialGComputation
from cleverly.interventions import Stochastic
a,w=np.repeat([[0,0],[0,1],[1,0],[1,1]],[150,50,50,150],axis=0).T
p=Stochastic(lambda h:np.tile([.75,.25],(len(h["W"]),1)),"s",density_kind="known")
z=[]
for s in range(3200,3800):
    g=np.random.default_rng(s)
    y=np.where(a*w,1000*g.binomial(1,.01,400),g.uniform(9,11,400))
    if np.ptp(y[a*w==1]): continue
    def fit(y):
        return SequentialGComputation({"s":DynamicRegimen("s",(p,))},outcome_learner=GLM(family="gaussian"),q_bounds=(-100,2000),random_state=0).fit(
            pd.DataFrame(dict(A=a,W=w,Y=y)),outcome="Y",treatment=["A"],baseline=["W"],time_varying=[[]])
    r=fit(y)
    f=next(iter(r.fits.values()))
    if not z:
        print([round(fit(y+.1*(a==1)*(w==j)).estimate.psi-r.estimate.psi,7) for j in (0,1)])
    e=r.estimate
    z.append([e.supplies_inference,bool(proto.constant_levels(r.data,f)),np.ptp(y[(a==1)&(1-4*(a-(.25+.5*w))/3!=0)])==0,
              e.plugin_interval[0]<=10<=e.plugin_interval[1],e.psi,e.plugin_std_error])
print(len(z),np.mean(z,axis=0).round(4))
```

```text
[0.0, 0.025]
124 [1.     0.     1.     0.     7.5032 0.1478]
```

## Major 1 — A separable risk reads the wrong event in one arm

§§2.2, 3, T3 · `plan.md:65,129,163` · High confidence

`src/cleverly/longitudinal/separable.py:1591-1611,1639-1652` stores the union of two arms. With death first at 0 and relapse at 1 the last relapse factor is (1 − death hazard at 0) times conditional relapse hazard at 1. Relapse at 0 has coefficient zero. Erasing just those relapses leaves today's risk and SE unchanged to eight places. Rev 1 alone would suppress the second result.

Use the builder's event and arm roles. Check death at 0 and conditional relapse among survivors at 1, preserving existing boundary checks. The last column shows the corrected relapse flag. Death varies in both runs. Add this negative control to T3.

`roles.py`

```python
import proto
from tests.unit.test_separable_effects_law import _law, _fit, _name, LongitudinalData
l=_law()
f=l.frame().sample(frac=1,random_state=91)
for v in (False,True):
    if v: f.loc[(f.A==0)&f.R3.notna(),"R3"]=0.
    r=_fit(LongitudinalData.from_frame(f,**l.fit_columns()))
    e=r.estimates[_name("sep","relapse",3)]
    fit=next(x for x in r.fits.values() if x.regimen.label=="sep" and x.horizon==3 and x.cause=="relapse")
    flat=proto.constant_levels(r.data,fit)
    print(v,e.supplies_inference,round(e.psi,8),round(e.plugin_std_error,8),
          flat,any(a==1 for t,a in flat))
```

```text
False True 0.51041667 0.00875667 () False
True True 0.51041667 0.00875667 ((1, 0.0),) False
```

## Major 2 — One visit gives different answers for the same identity policy

§§2.2, 3 line 7, T7, T10 · `plan.md:72,133,154,157,234` · High confidence

Both estimates equal the sample mean. Point code tests observed movement on kept rows (`src/cleverly/estimators/tmle.py:12821-12832`). The longitudinal declaration test returns true for a categorical callable even for identity (`src/cleverly/interventions/policy.py:2930-2940`). Hence rev 1 keeps point inference and drops longitudinal inference. The prototype alone cannot test the exemption.

Use one shared identity test on the supported categorical maps for every relevant branch and row, before outcome filtering. In this example checking the map changes true to false and keeps both. A move confined to missing outcomes or an unobserved input label need not imply an identity map. Keep a declared stochastic law distinct even when it happens to equal the fitted propensity.

`identity.py`

```python
import warnings, numpy as np, pandas as pd, proto
from cleverly.longitudinal import LTMLE, DynamicRegimen
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
warnings.filterwarnings("ignore")
from cleverly.estimators.tmle import TMLE
from cleverly.interventions import ModifiedPolicy
from cleverly.interventions.policy import policy_moves_dose
g=np.random.default_rng(87)
a=g.integers(2,size=500)
f=pd.DataFrame(dict(W=g.random(500),A=a,Y=np.where(a,0.,g.normal(size=500))))
p=ModifiedPolicy("stay",apply=lambda a,h:a,policy_kind="known")
kw=dict(outcome_learner=Lin(),treatment_learner=Log(),q_bounds=(-6,6),random_state=0)
r=TMLE(policies=[p],cross_fit=False,**kw).fit(f,outcome="Y",treatment="A",covariates=["W"])
l=LTMLE({"stay":p},n_folds=1,**kw).fit(f,outcome="Y",treatment=["A"],baseline=["W"],time_varying=[[]])
print([(k,e.supplies_inference,round(e.psi,6)) for k,e in r.single().estimates.items()])
flat=proto.constant_levels(l.data,next(iter(l.fits.values())))
print(l.estimate.supplies_inference,round(l.estimate.psi,6),round(f.Y.mean(),6),flat)
print(policy_moves_dose(p),np.any(p.apply(a,f)!=a))
```

```text
[('ey_policy[stay]', True, -0.075687)]
True -0.075687 -0.075687 ((1, 1.0),)
True False
```

## Major 3 — The price table measures a different interval

§1 and §2.3 · `plan.md:32-39,93`, `probes/rev1/price.py:52-58` · High confidence

The probe compares with 1.96 SE. The library can use logit limits and correlated MOVER (`src/cleverly/inference/influence.py:3286-3306`). Use the shown `e.ci` and count availability separately. For 800 fresh draws per row the first two flag rates were .434 and .511. Among those draws the actual mean/contrast coverages were .942/.983 and .936/.988. The second contrast gains 15 hits on exactly the same draws.

In a targeted low-risk subgroup (last pair), 773/800 intervals disappear. Today's mean covers 735 times. The rejected .05 ceiling would retain 751 means with 714 hits, and zero contrasts. That is material for means, consistent with the evidence on contrasts. A variance bound alone does not certify coverage. Keep the no-share requirement and correct the price. Output gives share treated, risk, contrast indicator, flagged count, counts for normal hits, actual hits and ceiling retention, then actual hits among retained.

`actual.py`

```python
import warnings, numpy as np, pandas as pd, proto
from cleverly.longitudinal import LTMLE, DynamicRegimen
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
warnings.filterwarnings("ignore")
from ceiling import report
for q,p,o,n in [(.1,.05,.2,400),(.02,.1,.2,1000),(.02,.005,.4,1000)]:
    z=[]
    for s in range(51800,52600):
        g=np.random.default_rng(s)
        w=g.random(n)
        a=g.binomial(1,.4,n)
        on=(a==1)&(w>1-q)
        y=g.binomial(1,np.where(on,p,o))
        if not on.any() or np.ptp(y[on]): continue
        rule=DynamicRegimen("rule",(lambda h:1.*(h["W"]>1-q),),rule_kind="known")
        r=LTMLE({"never":0,"rule":rule},reference="never",outcome_learner=Lin(),
            treatment_learner=Log(),n_folds=1,random_state=0).fit(
            pd.DataFrame(dict(W=w,A=a,Y=y)),outcome="Y",treatment=["A"],baseline=["W"],time_varying=[[]])
        for k,(sh,flat) in report(r).items():
            if "rule" not in k: continue
            e=r.estimates[k]
            t=q*(p-o)+(0 if "vs" in k else o)
            lo,hi=e.ci
            z.append(["vs" in k,abs(e.psi-t)<=1.96*e.plugin_std_error,lo<=t<=hi,sh<=.05])
    d=np.array(z)
    for v in (False,True):
        x=d[d[:,0]==v]
        print(q,p,v,len(x),x[:,1:].sum(0),x[x[:,3],2].sum())
```

```text
0.1 0.05 False 347 [324 327   0] 0
0.1 0.05 True 347 [331 341   0] 0
0.02 0.1 False 409 [382 383 286] 269
0.02 0.1 True 409 [389 404   0] 0
0.02 0.005 False 773 [734 735 751] 714
0.02 0.005 True 773 [727 733   0] 0
```

## Major 4 — The full-sample switch misses point refits

§§2.2, 3 lines 6–7, T6 · `plan.md:86,132-133,153` · High confidence

Line 6 names the longitudinal refitters. Point TMLE makes separate copies in `src/cleverly/estimators/tmle.py:6265-6279,6354`. One deletion leaves 149 constant rule followers in a varying arm. Applying line 7 on every copy loses the jackknife. Modes 0, 1 and 2 are shipped, unconditional rule check and full sample only. The last restores the shipped SE and no failed deletions.

Disable only the new subset check on both point refitter copies too. Keep whole-arm and genuine failure handling, and test the refit record.

`refit.py`

```python
import numpy as np, pandas as pd, warnings
from dataclasses import replace
from cleverly.estimators import TMLE
from cleverly.interventions import Rule, Static
from cleverly.learners import GLM
warnings.filterwarnings("ignore")
g=np.random.default_rng(387)
n=800
w=g.random(n)
a=g.integers(2,size=n)
on=(a==1)&(w>.6)
y=np.where(on,0.,g.normal(size=n))
y[np.flatnonzero(on)[0]]=2
f=pd.DataFrame(dict(A=a,W=w,Y=y,id=np.arange(n)%16))
old=TMLE._estimates_for
def check(self,data,*args,**kw):
    out=old(self,data,*args,**kw)
    if mode and (mode==1 or data.n==n):
        hot=(data.treatment==1)&(np.asarray(data.covariates)[:,0]>.6)
        if np.ptp(data.outcome[hot])==0:
            k="ey_regime[r]"
            print("flat",data.n,hot.sum())
            out[k]=replace(out[k],inference="constant_arm_cell_plugin")
    return out
TMLE._estimates_for=check
for mode in range(3):
    r=TMLE(interventions=[Rule(lambda h:1.*(h["W"]>.6),name="r",rule_kind="known"),Static(0)],
        cluster_variance="jackknife",cross_fit=True,n_folds=4,outcome_learner=GLM(),
        treatment_learner=GLM(),q_bounds=(-6,6),random_state=0).fit(
        f,outcome="Y",treatment="A",covariates=["W"],id="id").single()
    e=r.estimates["ey_regime[r]"]
    print(mode,e.inference,e.supplies_inference,round(e.psi,5),round(e.plugin_std_error,5),e.jackknife.failed_refits)
```

```text
0 few_cluster_estimand_plugin True 0.03243 0.03505 ()
flat 750 149
1 jackknife_refit_plugin False 0.03243 0.03384 (6,)
2 few_cluster_estimand_plugin True 0.03243 0.03505 ()
```

## Major 5 — A mask count cannot certify the three study outcomes

§§5, 8 · `plan.md:175-186,221-224` · High confidence in the gap, no demonstrated gate reversal

The suggested precedent explicitly lacks the full freeze (`X345/study-count.md:18-20,101-111,138`). A count can stop work on a demonstrated failure. It cannot establish an unchanged gate.

1. Direct readers can be inventoried now. Include `tests/studies/canonical_hazard_mtp.py:519,531`, `canonical_hazard_msm.py:319,331`, `hazard_msm_properties.py:685,735,829` and `hazard_multinode_properties.py:846,1140` as candidates. A reader is affected only if a reported target reaches it newly withheld. Exercise the reader on the simulated status. For longitudinal diagnostics the retained limits can reproduce a row.
2. Floors require the separate sequential replay above. Flag counts cannot distinguish an already missed draw from a lost hit.
3. Earlier decisions, hazard fits, fitted policies and learned rules require fitted support and projection information. For a newly empty point interval, `tests/studies/evidence/schema.py:153-183` accepts two missing limits and recomputes a miss. If H of N rows covered and k of those hits disappear, coverage becomes (H−k)/N. Neither k nor the new gate follows from the number of flags.

Before implementation, run a status-only replay on the frozen post-X345 baseline, including derived estimates, actual readers and gate summaries. Regenerate missing rows by registered seed where possible. Stop for a lost pass, an uncomputable required gate or an unresolved gated input. Separate unresolved reporting rows and the resource escalation. Verify against finished code afterward.

## Major 6 — T9 and T10 require impossible positive cases

§§1, 4 · `plan.md:27,156-157` · High confidence

A cost cannot run both survival recursions. `src/cleverly/longitudinal/hazard.py:6619-6625` refuses it. Use the cost for iterated means and a varying event node with one constant level for hazard MSM. Assert that the selected coefficient was shown before the check. `probes/rev1/proto.py:62-66` stamps every coefficient when any fit flags, so it cannot establish the zero-loading control.

Incremental factors are strictly positive (`src/cleverly/interventions/incremental.py:168-183,253`). With interior propensities the tilt reads the entire observed arm. It cannot have constant treated support inside a varying treated arm. Test a whole constant arm versus factor 1, and a varying arm with both tilts shown. Use structural zeros for the subset test, and compare with a separate arm fit or a static regime on the same axis.

`src/cleverly/estimators/iptw.py:24-46,381-386` permits known rules and stochastic regimes, refuses learned rules, policies and tilts, and already withholds for estimated mechanisms. Narrow scope item 3 accordingly. Add AdaptiveIPTW with declared probabilities, both forms, strata and a missingness negative control. Compare the two engines' level flags on matched scored sets, separately from whole-node supplements and existing status precedence.

## Minor 1 — The prototype can let a different supplement excuse the level

§§2.2, 2a, T11 · `plan.md:79,105,158`, `probes/rev1/proto.py:45-51` · High confidence

In `supp.py` (seed 141), visit 1 has no events. At visit 2 only the rule's treated followers have no events. Both today and the prototype show visit 2 because `constant_nodes` contains visit 1. The corrected visit-specific check flags visit 2. T11 should require a whole constant scored target at the relevant horizon before granting precedence. Preserve the existing visit 1 decision. Also compute tolerance on the prescribed scored set. `proto.py:31` uses positive weights alone for scale.

`supp.py`

```python
import warnings, numpy as np, pandas as pd, proto
from cleverly.longitudinal import LTMLE, DynamicRegimen
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
warnings.filterwarnings("ignore")
n=700
g=np.random.default_rng(141)
w=g.random(n)
a=g.integers(2,size=n)
on=(a==1)&(w>.7)
f=pd.DataFrame(dict(W=w,A=a,Y1=np.zeros(n),Y2=np.where(on,0.,g.binomial(1,.25,n))))
rule=DynamicRegimen("r",(lambda h:1.*(h["W"]>.7),),rule_kind="known")
for i in range(2):
    if i: proto.install()
    r=LTMLE({"r":rule},n_folds=1,random_state=0,survival_model="hazard",
        outcome_learner=Log(),treatment_learner=Log()).fit(
        f,outcome=["Y1","Y2"],treatment="A",baseline=["W"],time_varying=[[],[]])
    for k,x in r.fits.items():
        flat=proto.constant_levels(r.data,x)
        whole=not np.ptp(f["Y"+str(x.horizon)])
        print(i,k,proto.E.constant_nodes(x),flat,list(r.estimates.values())[x.horizon-1].supplies_inference,bool(flat and not whole))
```

```text
0 r @ t=1 (1,) ((1, 0.0), (1, 1.0)) False False
0 r @ t=2 (1,) ((1, 1.0),) True True
1 r @ t=1 (1,) ((1, 0.0), (1, 1.0)) False False
1 r @ t=2 (1,) ((1, 1.0),) True True
```

## Minor 2 — The explanation overstates what constancy proves

§§2.1–2.4, 7, 9 · `plan.md:61,75,101,213-216,233` · High confidence

Equal outcomes c need not imply small residuals. A pooled prediction of .4 on observed zeros leaves residuals −.4. AdaptiveIPTW can regress varying g*Y even when Y is fixed. The complete-data natural mean argument also needs qualification. With observation probability π(W), the missing-outcome curve can contain Δ(Y−Q)/π + Q−ψ. The product of no-event probabilities in §9 needs independence, and the variance maximum uses min(.5, upper risk) as in `widen.py:36-39`.

Describe a precaution against unobserved variation. Put the exclusions for histories, covariate groups, near-constant levels, earlier empty event times and continuous or mixed doses beside the user-facing rule. §1 lists them openly for reviewers. §7 does not commit to showing all of them to users. State that a shared term can cancel and that a longer horizon can still lack events.

## Checks with no finding

- **Visit indexing.** No finding on reading earlier changed visits. In 100 draws of `visits.py early 2 400`, the covariate rule followed by treating everyone gave 60 flat draws, none detected at the last visit alone, all detected across visits and zero covered today. Group by received level on final scored rows. A fixed assignment with only one supported level adds only the whole-node check. A held exposure has one decision. A partial move reads every level with nonzero support, including unchanged destinations. Equal tilt factors cancel exactly. A tiny unequal tilt still counts.
- **Risk and restricted means.** No finding on the ordinary final hazard mask. Among event-free, observed rows the cumulative cause flag equals that visit's cause indicator (`longitudinal/data.py:3491-3504`). Earlier events contribute to cumulative risk without providing a final residual. In `grid.py`, 900 people, six visits, common .04 hazard and a rule treating 5%, 61/130 final risks flagged, all with earlier treated events. Today 124/130 covered. RMST through 6 uses risks 1–5 only (`longitudinal/estimator.py:3351-3361`). It loses 121/130 intervals, at least 114 of which covered since 123/130 covered overall. This is a substantial cost even without effect heterogeneity.
- **Cancellation.** No finding against the explicit inheritance rule. In `shared.py` the rules both give 1 above .8 and otherwise give 0 or 2. The largest absolute difference of clever covariates on arm 1 is zero. Both means and their difference lose inference, including the difference with unchanged SE .073. A zero loading for a whole MSM input remains distinct from this within-contrast cancellation.
- **Point checks.** In `point.py` the differing zero-weight row cannot rescue the rule in stratum 0. The marginal rule still varies. With declared treatment probabilities the marginal TMLE and AdaptiveIPTW rule SEs were .0561 and .0598. With missing outcomes they were .0591 and .0625, the latter diagnostic only. The natural and 1.000000001 tilt SEs agreed to four decimals (.0424 complete, .0445 incomplete). Near-identity and low-probability stochastic contributions can genuinely be small because the residual variance scales with squared loadings. `learn.py` confirmed weighted stratified learned TMLE on complete outcomes and refusal with missing outcomes.
- **Refit arithmetic.** No finding that constancy alone invalidates a refit point. In `delete.py` at eight clusters, jackknife versus influence-curve hits were 20/29 versus 21/29 with no positive treated cost, 49/49 versus 49/49 with positives in one cluster and 60/62 versus 59/62 otherwise. The rule drops the first group. Checking every deletion would also lose the second. In `brr.py` all 16 balanced half-samples had a constant treated level, the full sample varied, and the refitted and linearized SEs were .2195 and .2177. This establishes possibility only. Empty support and failed fits still need their own checks.

## Test and route audit

T1 and T2 have useful mutations with an initially shown, varying node. Restrict bitwise SE equality to unchanged variance routes. Use a nonzero scored counterexample for each mask and an off-mask extreme for tolerance. T3 needs the stacked and separable controls above. T4 should keep the risk set fixed while swapping causes and include an earlier event. T5 needs both sides of the RMST endpoint, actual serialization of a flagged result and a band with surviving members. T6 needs separate compatible fits, not one combined configuration. T7 needs the identity and mixed-plan corrections. T8 should check both underlying records independently of the one winning status (`longitudinal/estimator.py:7345-7352`). T9–T11 are addressed above.

Beyond the named core builders, exercise the following routes. Shared calls do not by themselves imply another defect.

- Longitudinal held, multinode path and backward hazards with later covariates, pooled hazards where admitted, competing-event elimination, joint learners, joint categorical labels, and isotonic projection including the unprojected band call (`longitudinal/estimator.py:11353-11406`). A pooled isotonic value can read two horizons. Specify inheritance for that block.
- Stored and on-demand RMST and cause-specific RMTL, restricted contrasts, repeat aggregation and bound replay (`longitudinal/estimator.py:1437,3644,9387,11813,15827`).
- Point marginal, stratum, fold-evaluated and fold-by-stratum calls, raw and calibrated comparisons, retargeting, repeats, learned-rule benchmarks and downstream contrasts, point refits and bootstrap (`estimators/tmle.py:6223,6312,6941,9717,10219,10590,10881,12170,12295,12392`). Check the whole-sample status source on fold evaluation. Include both AdaptiveIPTW forms and stratum reconstruction. Require the warning to identify the actual code and level on point fits too.

## Limits

I tested shipped code and local masks or status substitutions. X345 and X385 implementations were unavailable. I did not replay every registered draw, adjudicate new floors, establish unconditional coverage, or verify every learner, band, warning, plot, save/load and replay combination. I found no new level-only isotonic witness in the runs tried. Missing large tables limit historical comparisons. I did not treat explicitly deferred defects as findings.

## Commands and tools

PowerShell with `git rev-parse HEAD` and `git status --short --untracked-files=no` in each repository, `Get-ChildItem`, `Get-Content`, numbered line ranges, `rg`, `Select-String`, `Select-Object`, `Measure-Object`, `Rename-Item`, `Tee-Object` and .NET file I/O. Python 3.13 with bytecode disabled, one BLAS/OpenMP thread, library source and repository first on PYTHONPATH followed by `X385/probes/rev1`. Used NumPy, pandas, scikit-learn and shipped test fixtures. Ran `python` on `reprice.py`, `natural.py`, `locks.py`, `grid.py`, `roles.py`, `identity.py`, `delete.py`, `actual.py`, `point.py`, `shared.py`, `refit.py`, `brr.py`, `learn.py`, `supp.py`, `stack.py`, `iso.py`, `pool.py`, `see.py` and `visits.py early 2 400 100`. Both tracked worktrees remained clean.
