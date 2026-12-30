# X366 independent plan review

Copied from X366's folder, which closed on 2026-12-30. The scripts this row needs are in [probes](probes/), the rest are in this repo's history (`tools/tracker.py --closed`). The report calls that folder `scratch`.

**Amend**

**2 blockers, 5 major, 3 minor.** Stop rev 1 at its own section 2a gate. Narrow R1 for stacked retargets and preserve the parent when every bootstrap draw fails for empty folds. R2 is feasible, but the claim that finite results cannot change fails.

The following shared helper is `base.py`. Scripts use the cited library first and then the trial copy. Library paths below are relative to `src/cleverly`.

```python
import numpy as np, pandas as pd, warnings
from sklearn.linear_model import LinearRegression
from sklearn.dummy import DummyClassifier
from cleverly.estimators import TMLE, CTMLE
from cleverly.learners.crossfit import random_partition
warnings.simplefilter("ignore")
n=300
r=np.random.default_rng(42)
x=r.normal(size=n)
a=r.integers(2,size=n)
d=pd.DataFrame(dict(x=x,a=a,y=5+x+a+r.normal(size=n),w=1.))
def fold(seed):
    return next(iter(random_partition(n,5,seed=seed)))[1]
def fit(z,cls=TMLE,t="ate",**kw):
    opts=dict(n_folds=5,random_state=0,estimands=(t,),simultaneous=False,
              outcome_learner=LinearRegression(),treatment_learner=DummyClassifier(),
              q_bounds=(0.,20.))
    return cls(**(opts|kw)).fit(z,outcome="y",treatment="a",covariates=["x"],weights="w")
def run(*args,**kw):
    try:
        b=fit(*args,**kw)
        b=b.single() if hasattr(b,"single") else b
        for k,v in b.estimates.items():
            print(k,round(v.psi,6),round(v.std_error,6),v.inference)
    except Exception as e:
        print(type(e).__name__,str(e)[:90])
```

### Blocker 1 — R1 takes away a finite stacked learned-rule retarget

High confidence. Sections 1, 2a, 3, 9, `plan.md:37,42,86,90,95,104,173`, `estimators/tmle.py:5441-5479,9770-9782,9933-9939`, `interventions/learned.py:2397-2402`. This meets the stated stop condition for the included retarget route. Fit once, then give a cached rule zero validation weight in one fold. A public retarget returns estimates and fluctuations. It builds neither the descriptive per-rule record nor the optional omitted-variable bound. For fixed learned rules the stacked value is Σ Mᵥψᵥ / Σ Mᵥ. Write the numerator as row sums and the empty block contributes zero, including to its weighted curve. The positive-weight limit below agrees. This tests reuse of fixed rules.

`rule.py`

```python
from base import *
from cleverly.interventions.learned import LearnedRule
t="ey_learned_rule"
b=fit(d,t=t,learned_rule=LearnedRule())
b=b.single() if hasattr(b,"single") else b
for k in (0,1e-10):
    w=np.ones(n)
    w[fold(0)]=k
    data=b.data.with_weights(w,estimated=False)
    try:
        out=b.estimator.retarget(data,b.nuisance,estimands=(t,))[0]
        for v in out.values():
            print(k,v.psi,v.variance,v.std_error,v.inference)
    except Exception as e: print(type(e).__name__,str(e)[:75])
for k in (20,50,240):
    print(k,sum(any(not np.any(j<k) for _,j in random_partition(n,5,seed=i))
                for i in range(1000)))
```

```text
main and narrowed trial
0 5.812116174071611 0.011490867387093305 0.10719546346321426 influence_curve
1e-10 5.812116174071954 0.011490867386518982 0.1071954634605354 influence_curve
trial
DataError a cross-fitted learned rule reports the value of the rule of every fold, an
1e-10 5.812116174071954 0.011490867386518982 0.1071954634605354 influence_curve
all runs
20 49
50 0
240 0
```

The last three lines count affected splits per 1,000 for subsets of 300. This is a specialized API but a real loss for sparse subgroup reweighting. Keep R1 for CV headlines and full fits requiring the record. On cached stacked retarget omit only the learned-record condition. The isolated trial ablation in `narrow.py` restores the values above.

```python
from base import *
# Only for the stacked public retarget exercised in rule.py
if hasattr(TMLE,"_refuse_folds_without_a_value"):
    TMLE._refuse_folds_without_a_value=lambda *args: None
import rule
```

### Blocker 2 — Losing all bootstrap draws removes the parent fit

High confidence. Sections 1, 2a and T3, `plan.md:42,85,95,133`, `estimators/tmle.py:5535-5548`, `inference/bootstrap.py:1004-1044`. This is a full fit meeting the stop rule. All ten original folds are occupied. No resample supplies ten finite fold means. Main retains its finite observed mean and analytic interval beside an unusable bootstrap. The trial raises and returns nothing.

`allfail.py`

```python
from base import *
folds=np.array([j for _,j in random_partition(n,10,seed=0)])
draws=np.array([np.random.default_rng(q).integers(n,size=n)
    for q in np.random.SeedSequence(0).spawn(30)])
for k in (12,20,50):
    eligible=lost=0
    for i in range(2000):
        w=r.permutation(np.arange(n)<k)
        if not w[folds].any(1).all(): continue
        eligible+=1
        if w[draws[:,folds]].any(2).all(1).any(): continue
        lost+=1
        if lost==1 and k==12: z=d.assign(w=w*1.)
    print(k,eligible,lost)
for B in (0,30):
    try:
        b=fit(z,t="ey_obs",cv_evaluation=True,n_folds=10,g_bounds=(.05,.95),
              n_bootstrap=B,n_jobs=1).single()
        v=b.estimates["ey_obs"]
        print(B,v.psi,v.std_error,v.ci,v.inference)
        if B: print(b.bootstrap.n_failed,np.isfinite(b.bootstrap.draws["ey_obs"]).sum())
    except Exception as e: print(type(e).__name__,str(e)[:80])
```

```text
both, positive rows, eligible splits, all draws lost
12 14 9
20 506 0
50 1937 0
both, bootstrap off
0 5.379306373879919 0.036303260713840366 (5.280640767890652, 5.458404384081988) influence_curve
main, bootstrap on
30 5.379306373879919 0.036303260713840366 (5.280640767890652, 5.458404384081988) influence_curve
0 0
trial, bootstrap on
RuntimeError all 30 bootstrap replicates failed; the fit is too unstable to bootstrap. Check
```

Counts use 2,000 random subsets per size and a common resampling seed. This is rare overall and concentrated in sparse designs with few requested draws. The observed mean is directly defined. I would not infer calibrated coverage from twelve active rows. The zero-bootstrap control preserves the parent exactly. Distinguish this specific replicate failure, retain the parent, warn and attach zero usable draws with 30 failures and no bootstrap interval. Test this separately from mixed failures and preserve existing errors for unrelated failed refits.

### Major 1 — R4 can run an entire search before refusing

High confidence. Sections 1, 2a, 3 and T6, `plan.md:40`, `estimators/ctmle.py:3132-3141,3255-3267,3456-3464`, `estimators/tmle.py:5331-5336`. The selector checks inside each draw. A failure in the first learner masks a weightless second selection split. With a working learner the trial eventually refuses. The trigger occurred in 56/1,000 five-fold pairs with 20 positive rows of 300, zero with 50 or 240. These count splits, before other support checks.

`later.py`

```python
from base import *
def seeds(i):
    return [int(j)%(2**31-1) for j in np.random.SeedSequence(i).generate_state(2)]
z=d.copy()
z.loc[fold(seeds(0)[1]),"w"]=0
class Bomb(LinearRegression):
    def fit(self,*args,**kw):
        raise RuntimeError("learner ran")
for learner in (Bomb(),LinearRegression()):
    run(z,CTMLE,repeats=2,selection_folds=5,outcome_learner=learner)
def empty(w,s,V):
    return [j for j,(_,ix) in enumerate(random_partition(n,V,seed=s))
            if not np.any(w[ix]>0)]
print([empty(z.w.to_numpy(),s,5) for s in seeds(0)])
for k in (20,50,240):
    w=np.arange(n)<k
    print(k,sum(not empty(w,s,5) and bool(empty(w,t,5))
                for s,t in map(seeds,range(1000))))
```

```text
main
RuntimeError learner ran
ZeroDivisionError Weights sum to zero, can't be normalized
trial
RuntimeError learner ran
DataError C-TMLE scores its candidates in every selection fold: validation fold 0 holds no row of po
split check
[[], [0]]
20 56
50 0
240 0
```

Move the selector mass check to the loop over all seeds in C-TMLE's `_repeat_draws`, using `_selection_partition`. The split check above finds repeat 1, fold 0 with zero learner calls. Keep training and nested support checks. Test a later bad repeat and a declared selection split. The trial also checks after training support and calls this a validation fold.

### Major 2 — Reweighting can still return an unusable interval or bypass a stratum refusal

High confidence. Sections 2a, 3, T2 and 6, `plan.md:85-86,104,109,132,149`, `estimators/tmle.py:8698-8722,9924-9939`, `estimators/_strata.py:798-824,875-878`. The checks beside the proposed insertion govern eligible targets and unequal cluster masses. They do not check the realized folds again. One surviving cluster gives a finite point with a NaN SE labeled `influence_curve`. A zero-mass stratum hits the supposedly unreachable ValueError. Removing one arm in both strata of a fold even returns a finite CV result that the fit contract excludes. These are existing holes in the promised retarget coverage.

`reuse.py`

```python
from base import *
from cleverly.estimators._strata import refuse_empty_stratum_folds
s=np.arange(n)%2
for col in ("strata","id"):
    z=d.assign(s=s if col=="strata" else np.arange(n))
    b=TMLE(n_folds=5,random_state=0,estimands=("ate",),simultaneous=False,
        outcome_learner=LinearRegression(),treatment_learner=DummyClassifier(),
        cv_evaluation=True,q_bounds=(0.,20.)).fit(z,outcome="y",treatment="a",
            covariates=["x","s"] if col=="strata" else ["x"],weights="w",**{col:"s"})
    b=b.single() if hasattr(b,"single") else b
    f=b.nuisance.folds
    ix=next(iter(f))[1]
    for how in (("cell","arm") if col=="strata" else ("one",)):
        w=np.ones(n)
        w[ix]=s[ix] if how=="cell" else a[ix] if how=="arm" else 0.
        if col=="id": w[ix[0]]=1
        data=b.data.with_weights(w,estimated=False)
        try:
            refuse_empty_stratum_folds(data,(f,))
            b.estimator._preflight_cluster_validation_folds(data,(f,))
        except Exception as e: print("fix",type(e).__name__)
        try:
            v=b.estimator.retarget(data,b.nuisance,estimands=("ate",))[0]["ate"]
            print(how,round(v.psi,6),round(v.std_error,6),v.inference)
        except Exception as e: print(how,type(e).__name__,str(e)[:62])
    for k in (20,50,240):
        hits=0
        for i in range(1000):
            w=r.permutation(np.arange(n)<k)
            sets=[j[w[j]] for _,j in f]
            if min(map(len,sets))>0:
                hits+=any(len(set(s[j]))<2 if col=="strata" else len(j)==1 for j in sets)
        print(col,k,hits)
```

Both versions printed

```text
fix DataError
cell ValueError each validation fold must have positive observation-weight mas
fix DataError
arm 0.762029 0.130926 influence_curve
strata 20 742
strata 50 59
strata 240 0
fix CapabilityError
one 0.420832 nan influence_curve
id 20 229
id 50 0
id 240 0
```

Counts are per 1,000 random fixed-size subsets with the indicated number retained, counting only events with all fold totals positive. They measure exposure to empty strata or singleton clusters, not the rate of wrong coverage. Rerun the two existing realized checks on changed weights for CV headlines, in fit order. The script confirms three typed refusals. Treat the finite missing-arm case explicitly in the stopping rule. Do not extend these refusals to pooled headlines without checking their needs.

### Major 3 — A finite ATT bootstrap interval changes

High confidence. Sections 1, 2a, T3 and 5, `plan.md:42,85,133,145`, `estimators/tmle.py:10935-10952,12424-12445`, `inference/bootstrap.py:393-401,438-451,1004-1028`. A stacked headline with all arms in every original fold can acquire an extra finite bootstrap draw under R2. Suppressing the side report in a bootstrap refit does not suppress construction of the conditional submodel. The existing interval is finite, so the result-neutrality premise fails. This example concerns an unstable sparse bootstrap, not a claim of valid coverage.

`change.py`

```python
from base import *
parts=[j for _,j in random_partition(n,5,seed=0)]
def state(i):
    cells=[set(a[j[w[j]]]) for j in i[parts]]
    return -1 if any(len(c)==1 for c in cells) else int(not all(cells))
for k in range(n):
    w=np.roll(np.arange(n)<24,k)
    if state(np.arange(n))==0 and any(state(np.random.default_rng(q).integers(n,size=n))==1
        for q in np.random.SeedSequence(0).spawn(60)): break
print(k)
v=[state(np.random.default_rng(q).integers(n,size=n))
   for q in np.random.SeedSequence(0).spawn(1000)]
print(v.count(1),v.count(0),v.index(1))
if state(np.arange(n))==0:
    b=fit(d.assign(w=w*1.),t="att",targeting_scheme="fold",
          n_bootstrap=60,n_jobs=1,g_bounds=(.05,.95))
    b=b.single() if hasattr(b,"single") else b
    q=b.bootstrap
    print(q.n_failed,np.round(q.interval('att').ci,6))
    if len(q.draws['att'])==sum(j>=0 for j in v[:60]):
        old=q.draws['att'][np.array([j for j in v[:60] if j>=0])==0]
        print(np.round(np.quantile(old,[.025,.975]),6))
```

```text
main
13
14 341 33
43 [0.310744 2.012465]
trial
13
14 341 33
42 [0.312417 2.004278]
[0.310744 2.012465]
```

Of 1,000 resamples with 24 positive source rows, 14 had an empty fold and both arms in all occupied folds, 341 had all cells. The first additional draw is index 33. Removing the newly admissible draw recovers main's endpoints exactly. Keep the valid refit, qualify the no-change claim, and add this paired gate for ATT and its ATC counterpart alongside CV ATE. Audit registered bootstrap settings before declaring neutrality. With all source weights positive this empty-fold mechanism cannot occur in an iid row bootstrap.

### Major 4 — Dropping zero-weight rows is not a lossless oracle

High confidence. Sections 2.1, 2a and T5, `plan.md:56-59,75,135`, `data/causal_data.py:2050-2077`, `estimators/tmle.py:6975-6982,8685-8697`. Even with the same surviving labels, fixed bounds and a learner honoring sample weights, mean-one normalization changes the effective penalty. Here deletion multiplies all retained weights by 240/300. Ridge minimizes weighted squared error plus α times the squared coefficient norm. Holding α fixed increases its relative strength by 25%. Multiplying α by 0.8 restores the original objective up to a constant.

`limits.py` also checks incidence and R3.

```python
from base import *
from sklearn.linear_model import Ridge
from cleverly.learners.crossfit import Folds
lab=random_partition(n,5,seed=0).assignment
z=d.assign(w=r.uniform(.5,2,n)*(lab>0))
for j,p in ((0,100),(1,100),(1,80)):
    keep=lab>=j
    e=TMLE(estimands=("ate",),n_folds=5-j,random_state=0,simultaneous=False,
           q_bounds=(0.,20.),g_bounds=(.05,.95),targeting_scheme="fold",
           outcome_learner=Ridge(alpha=p),treatment_learner=DummyClassifier())
    e._frozen_folds=(Folds(lab[keep]-j,5-j),)
    v=e.fit(z[keep].reset_index(drop=True),outcome="y",treatment="a",
            covariates=["x"],weights="w").single().estimates["ate"]
    print(j,p,round(v.psi,9),round(v.std_error,8))
for k in (20,30,50,80):
    print(k,sum(any(not np.any(j<k) for _,j in random_partition(n,10,seed=i))
                for i in range(2000)))
z=d.assign(w=np.where((lab==0)&(a==1),1e-300,1.))
for t in ("att","atc"): run(z,t=t,targeting_scheme="fold")
for t in ("att","atc"):
    zz=d.assign(a=np.arange(n)%3,w=np.where((lab==0)&(np.arange(n)%3==2),0.,1.))
    run(zz,t=t,targeting_scheme="fold")
    run(zz,t=t,cv_evaluation=True)
```

```text
both versions, deletion flag, alpha, ATE, SE
0 100 0.7875104 0.14978342
1 100 0.785211525 0.15172864
1 80 0.7875104 0.14984608
positive rows, empty splits of 2000
20 1535
30 668
50 58
80 0
both versions, tiny treated weights
2 x ValueError arm_fractions must lie in (0, 1), shares 1.0 and 1.0689655172413793e-300
missing third arm
main 4 x ValueError arm_fractions must lie in (0, 1)
trial 4 x DataError naming setting and target
```

The scale change occurs on every such deletion. Numerical impact depends on the learner. Restrict the equivalence claim to fixed labels and bounds, unchanged preprocessing and weight-scale-invariant learning. Compare the same cached predictions or adjust the objective as above. A fresh split can also change the rules, outcome scale, or available fold count. With fewer than V positive units, V occupied folds are impossible. A supplied plan must be rebuilt and a replicate design can need its zero rows.

### Major 5 — The suggested remedy can leave a zero-width interval

High confidence. Sections 1, 2.1, 2a and 3, `plan.md:44,57,94,117`, `estimators/tmle.py:10015-10038`, `targets/base.py:612`, `inference/cluster.py:513-520`. This is an existing limit, relevant because removing zero rows with exactly V positive rows creates singleton folds under a fresh ordinary V-way split. For the observed mean each active observation then equals its own fold mean. Every curve entry vanishes even with variable outcomes.

`single.py`

```python
from base import *
for count in (1,):
    z=d.assign(w=0.)
    for i,(_,j) in enumerate(random_partition(n,5,seed=0)):
        z.loc[j[:count],"w"]=1.
        z.loc[j[:count],"y"]=i+1.
    for cv in (True,False):
        v=fit(z,t="ey_obs",cv_evaluation=cv,g_bounds=(.05,.95)).single().estimates["ey_obs"]
        print(count,cv,v.psi,v.std_error,v.inference,v.ci)
for k in (5,):
    print(k,sum(all(sum(j<k)==1 for _,j in random_partition(n,5,seed=i))
                for i in range(1000)))
```

Both versions printed

```text
1 True 3.0 0.0 influence_curve (3.0, 3.0)
1 False 3.0 0.6335122671599505 influence_curve (1.6869372993514526, 4.313062700648548)
5 54
```

Before deletion, 54/1,000 random five-fold splits with five positive rows had one in every fold. After deletion the allocation is forced. The example uses explicit bounds because automatic truncation already refuses at effective n=5. For iid continuous outcomes this point interval has zero coverage. Qualify the advice, flag degenerate CV inference and offer the existing stacked observed mean when appropriate. It gives the same point and nonzero SE here. Its normal interval is still approximate at five observations. Do not make a blanket refusal of every singleton for every target.

### Minor 1 — A positive share can still fail R3's downstream check

High confidence. Sections 2.3 and 2a, `plan.md:67,94`, `estimators/tmle.py:10935-10951`, `fluctuation/submodel.py:1278-1279`. The tiny-weight lines above show why testing only ≤0 misses an exact floating-point 1. Check the same open interval as the builder and distinguish numerical saturation from absent support. I did not establish ordinary incidence. For three arms ATC divides by the reference share only (`fluctuation/submodel.py:1182-1189`). All-arm validation is the current builder contract, not a mathematical denominator requirement for every column.

### Minor 2 — T7 conflates triggers and misses the stop cases

High confidence. Sections 2a and 4, `plan.md:81-82,95,137,141`, `probes/null_control.py:19-39`. The control checks point and variance only. It never disables cross-fitting, retargets, or requests bootstrap draws. A gate that rejects any missing arm or empty fold literally would also reject valid ATE and stacked fits.

`gate.py`

```python
import numpy as np
for m in (15,60):
    empty=single=both=0
    for seed in range(m):
        a=np.random.default_rng(seed).integers(0,2,300)[:60]
        r=np.random.default_rng(seed)
        r.integers(0,2,60)
        w=r.random(60)>=(.2 if seed%2 else .7)
        cells=[len(set(a[j[w[j]]])) for j in
               np.array_split(np.random.RandomState(seed).permutation(60),8)]
        empty+=0 in cells
        single+=1 in cells
        both+=0 in cells and 1 in cells
    print(m,empty,single,both,8*empty+3*single-2*both)
```

```text
seeds empty one-arm both expected refusals
15 3 9 3 45
60 12 36 12 180
```

Each empty split removes eight CV cells. A positive one-arm fold removes three ATT cells, two already counted on overlap. All empty splits here also have a one-arm fold. Express the gate by setting and target, assert the 45 count, add a true in-sample control and run the two stop examples before implementation. T5 should check the skipped update directly and compare SE, status and interval against a fixed-prediction calculation. Point equality alone cannot catch a variance-only error.

### Minor 3 — The refusal text and missing-outcome example overpromise

High confidence. Sections 2a and 3, `plan.md:81,94,113-120`, `probes/trial.patch` at `tmle.py:8729`, `estimators/tmle.py:7332-7360,7531-7548`. R3 raises on the first offending fold without a repeat index and always says positive weight. Collect the affected folds per repeat and test unweighted wording. With 67 missing outcomes including all 60 rows of fold 0, an explicit response indicator and ATE, both settings of CV evaluation under fold targeting hit the existing missing-outcome CapabilityError on main. Qualify the claim about a plug-in and no update by the routes that actually admit that request.

## Theory and feasibility

**No finding on R2's basic feasibility.** With fixed nuisance predictions an empty block has no score or weighted plug-in contribution. `estimators/tmle.py:11463-11470,11497-11515` already skips its solve. With unequal positive weights and frozen labels, linear regression and fixed bounds, trial estimates with and without that block agreed to nine decimals for ATE 0.800752730, ATT 0.799643844, ATC 0.804219040 and PAR 0.437961654. The ATE SE was 0.14421061 versus 0.14427094, consistent with the centered finite-sample factor. Main failed for the two conditional targets. No accuracy-gain threshold was proposed. Even knowing the true outcome regression cannot supply an empirical covariate distribution for a block of mass zero. The achievable gain under the same safeguards is preserving the stacked result and removing invalid reports.

**Refuse or average.** Let K be the occupied fold count, Mᵥ its masses and Dᵥᵢ the fold influence values including mean-one weights. The occupied-fold estimate is Σψᵥ/K. A row's plug-in weight is wᵢ/(K Mᵥ), versus wᵢ/ΣMᵥ stacked. For ATT and ATC substitute conditioning mass in the plug-in, or declared-score mass for the known-score version. Check each required denominator and update separately. ATE, fixed regimes, observed means and PAR use the same linear combination of their components. Ratios require their own scale. The side report averages log ratios. Stratum mixtures also need the share derivative.

Under independent sampling, exogenous splits, fixed valid weights, positivity, adequate growing support per fold and usual asymptotic linearity with negligible nuisance remainder, fixed-target estimates can approach the same population functional. Equal averaging changes the finite-sample statistic. For example, occupied unit-weight outcomes (0,2) and (4,4,6,6) give 3 versus stacked 22/6. The iid CV variance is ΣᵥΣᵢDᵥᵢ²/nᵥ² divided by K², here (2/4 + 4/16)/4 = 0.1875. Keeping V=3 gives 0.08333. A common fluctuation must also use the new normalized risks. Random K, sparse support and overlapping learned rules need justification beyond this conditional calculation. An equal average over fewer learned rules generally changes the target. Keep the requested V-fold refusal and side omission unless a separate estimator is specified.

**No finding on unchanged reference rules.** See `estimators/tmle.py:10413-10422,13152-13207`, `inference/cluster.py:513-550,2654-2663`. The usual iid two-sided 95% normal critical value is 1.960 on the inference scale. Independent clusters require within-fold cluster variance and at least two positive clusters per fold. Equal masses with J=12 and V=3 give CV t₉=2.262 versus stacked t₁₀=2.228 before support floors. CV uses J−V with the effective-count cap where applicable. Exact t calibration requires the balanced normal model. Changing K would also change the reference and partition. No new interval or linear remainder is justified or needed for an omitted side report.


## Route checks and limits

The following paths need explicit entries or qualifications in section 2a. Outside the findings above I found no further demonstrated regression.

- Generated, supplied and frozen draws, planning, shared intermediate levels and refits enter `estimators/tmle.py:3356,4334,4353,6443,8676-8729`. Supplied labels must verify. Training support at `learners/crossfit.py:1069` and `tmle.py:7982-8019` checks complements. With two folds an absent unweighted arm also empties a training arm. With more folds validation support can fail independently. In my five-fold example the pooled stacked ATT stayed 0.494889, SE 0.132558. With two folds and only one occupied, the learner still failed. With three the repaired stacked ATT was 0.722496, SE 0.148026.
- Repeated reports intersect available names and retain first-draw detail (`tmle.py:6913-6939`). For supplied seeds 1,2,0 the trial identified repeat 2 in CV mode. Stacked mode retained first-draw fold values and omitted the aggregate side report. A byte round trip, frame, summary, six truncation rows and the stored arm-mean contrast worked. ATE and contrast both gave 0.7852184173. See `estimators/base.py:493-498,665-684,1110-1124,1256`, `estimators/serialize.py:347-373`. Older saved results load without migration. A new fit check cannot certify them.
- Jackknife and replicate refits exclude fold targeting, CV, repeats and learned rules (`tmle.py:2523-2532,6352-6378,8699-8718`). Linearized replicate columns act on fixed curves, so a zero replicate cell is not an empty validation fold of the fit (`tmle.py:2662-2665,5381-5391,9782-9787`). Test base weights separately. Bootstrap uses a different refit path with side reporting off.
- Truncation and derived sweeps retarget (`sensitivity/positivity.py:1754-1769`, `sensitivity/_derived.py:54-73`). Missingness tilts also rebuild fold means and arm shares directly (`sensitivity/_tilt_targeting.py:660-667,826-832,885-900`). Omitted-variable calculations reuse the partition and rule scales (`sensitivity/omitted_variable.py:1221-1227,2510-2515,3885-3893`). Validate old inputs at those divisions or document refitting. Learned transfers use total mass and explicitly protect zero shares (`inference/fold_covariance.py:222-225`, `tmle.py:13085-13094`).
- Diagnostics, projection and convergence records survive omission (`tmle.py:11295-11344,11520-11563`, `sensitivity/positivity.py:1137-1145`). A one-iteration ATE stayed 0.785218 with SE 0.134083. Check the per-fold warnings separately. Existing tuned-policy and longitudinal mass checks remain independent (`estimators/_tuned_policies.py:894-898`, `longitudinal/estimator.py:8855,9826`).
- C-TMLE's eager and lazy selectors both form influence values even without the penalty (`estimators/ctmle.py:5566-5575,5660-5667`). A declared empty selection fold changed from ZeroDivisionError to DataError. Derivative and outcome-adaptive paths do not use this selector check.

**Studies.** No finding of an affected registered draw in available rows. This is limited evidence. `study.py` scanned 1,667 canonical CSV headers for fold labels. The sole matching table, `ctmle_sequence_witness/inputs.csv`, is explicitly unregistered (`README.md:1-4`). Its five 200-row folds had masses 251.184, 252.701, 248.898, 250.946 and 251.375, each with both binary and all three categorical arms. `headers.py` found no matching field in 136 CSV, 44 gzip, eight parquet and three JSONL files under `tests/studies`. I found no registered weighted fold-targeted ATT bootstrap configuration in the source search.

**Could not check.** Canonical files marked S included 550 parquet, 14,543 gzip, 103 JSONL and 56 CSV files including settle tables. Missing replicate tables for fold-evaluated and fold-targeted CV-TMLE, learned rules and selectors prevent a complete count. Summary rows cannot certify fold occupancy. I did not run a suite or registered study, measure coverage, or execute every engine, variance design, working model and historical saved-result path. The shell allowed the probes. Git warned it could not read the global ignore file during status checks.

## Commands and tools used

- PowerShell, Git `rev-parse`, `grep`, `ls-files -t`, `status`, `apply` on a scratch copy only, `rg`, `Get-Content`, `Get-ChildItem`, `Get-Item`, `Get-Date`, `Select-String`, `Select-Object`, `Where-Object`, `ForEach-Object`, `Group-Object`, `Sort-Object`, `Measure-Object`, `New-Item`, `Copy-Item`, `Set-Location`, `Out-Null` and .NET file I/O.
- Python 3.13 with bytecode disabled and single-thread math, `python -c` and `python <script>` using `base.py`, `cases.py`, `later.py`, `direct.py`, `missing.py`, `reuse.py`, `rule.py`, `narrow.py`, `bootatt.py`, `change.py`, `oracle2.py`, `limits.py`, `paths.py`, `single.py`, `allfail.py`, `gate.py`, `study.py` and `headers.py`.
