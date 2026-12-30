# X369 independent plan review

Scripts and outputs: [evidence-review](evidence-review/). The report calls that folder `scratch`.

**Amend** — retain the fold policies, revise the inference claims and tests.

**0 blockers · 5 major · 1 minor**

### 1. Major · The factor applies only to a special case

§§2.3, 7, 9, `plan.md:64,165,188`, `sequential.py:5674-5684`, `cluster_jackknife.py:397-438,484-510`. High confidence.

For independent equal-mass cluster contributions with common variance σ², fold sizes mᵥ and fixed policies, deleting x from fold v changes the average by (meanᵥ − x)/[V(mᵥ−1)]. These changes sum to zero. Expected jackknife variance divided by true variance is (J−1)/J times Σ1/(mᵥ−1) divided by Σ1/mᵥ. Equal counts give (J−1)/(J−V), hence 1.16 at 30/5. This is an expectation for the own-fold mean. It cannot bound a realized SE or a covariance including nuisance scores.

Even equal counts fail with unequal mass. Take J=20, V=10, one cluster of 90 and one of 10 independent unit-variance observations per fold. The fold mean has variance .01. Deletions change it by .9 and −.1 times the difference of the two means, whose variance is 1/90+1/10. After grand centring, the variance ratio is .95(.82−.64/20)(1/90+1/10)/.01 = 8.318, root 2.884, versus the claimed maximum 1.378. This is already true of the linear component on both versions. No frequency claim about such splits is needed for the bound.

Keep the covariance. Restrict the illustration to equal masses, balanced folds and the linear mean, and drop the bound and safety guarantee. A singleton positive-mass fold is refused, even with zero-weight neighbours, so J<2V cannot pass. Repeats with fitted policies are refused too.

### 2. Major · The proposed oracle shares the bug it must catch

§§2a.4, 4, `plan.md:125,144-148`, `regimen.py:1748-1763`, `probes/held.patch` at original line 1748. High confidence.

On the patch the cycling step runs only on the original V folds. Both fits then take the same held branch. Replace held[k] with held[0] or reverse k in that branch. Both sides still agree for every sample, including every covariance entry. The same applies to swapping fitted visits in T3. T6 can catch extra calls, and T4 can catch a changed constant, but neither detects a permutation. In my paired example below all five original decisions are identical, so even an independent oracle needs a better fixture for this mutation.

Run the cycling side with holding disabled only on that side, or hand-refit each deletion under the original split with the recorded steps. Reset by regimen, visit and fold for each deletion. Require a non-palindromic pattern and two distinct fitted regimens. Mutate only the implementation. Run these checks before the stated bitwise stop. The main-code replay below gives .258593 against .402635, so an independent comparator is feasible.

### 3. Major · Near a tie the repaired interval can lose coverage

§§1, 2.2–2.4, 2a, 7, `plan.md:24,47,59-60,72,121,165`, `interventions/fitted.py:16-26`. High confidence for this design.

At a tie even Δ=0 does not remove the second brace. It contains a difference of estimation errors too. The variance difference includes twice a covariance of either sign. In particular main can give a smaller SE. Conditioning separately on each training set justifies a within-fold second moment, but misses dependence between folds when their choices do not settle.

Take five balanced folds. Each cluster supplies one independent standard normal arm mean per arm, with δ added to arm 1. Choose the higher training mean. For the paired layout in `pair.py`, W balances within each arm and cluster, and the targeted arm mean solves the fold intercept score. The following uses that mean directly. The last row adds a stylized wrong-outcome score b(Z validation mean − Z training mean), with independent standard normal Z. This models a validation score component removed by estimating a correct propensity. It cancels on balanced full splits and is recomputed on deletion. It is a check of the expansion.

`spread.py`

```python
import numpy as np
from scipy.stats import t
rng=np.random.default_rng(369)
for J,delta,b in [(10,0,0),(20,0,0),(100,0,0),(100,.05,0),(100,.6,1)]:
    V=5
    f=np.arange(J)%V
    m=J//V
    rows=[]
    for _ in range(100):
        x=rng.normal(size=(100,J,2))
        x[:,:,1]+=delta
        z=rng.normal(size=(100,J))
        own=(f[:,None]==np.arange(V))
        s=own.T@x
        train=x.sum(1)[:,None]-s
        a=train.argmax(2)
        def est(g,again):
            keep=(np.arange(J)!=g)
            u=own&keep[:,None]
            w=(~own)&keep[:,None]
            k=(w.T@x).argmax(2) if again else a
            q=np.take_along_axis(u.T@x,k[:,:,None],axis=2)[:,:,0]/u.sum(0)
            return (q+b*(z@u/u.sum(0)-z@w/w.sum(0))).mean(1)
        err=est(-1,False)-delta*a.mean(1)
        def se(again):
            return np.std([est(g,again) for g in range(J)],axis=0)*np.sqrt(J-1)
        rows.extend(zip(err,se(True),se(False)))
    e,r,h=np.array(rows).T
    q=t.ppf(.975,J-2) if J<40 else t.ppf(.975,np.inf)
    print(J,delta,b,np.round([e.std(),r.mean(),h.mean(),(r<.99*h).mean(),
          (r>1.25*h).mean(),*(np.mean(abs(e)<q*y) for y in [r,h,e.std()])],4))
```

J, δ, b, then error SD, mean relearned and held SEs, fractions relearned below .99 and above 1.25 times held, and 95% coverage for relearned, held and true SD using the same critical value. Each row uses 10,000 draws.

```text
10 0 0 [0.3846 0.6229 0.4059 0.0084 0.6605 0.9811 0.9506 0.9886]
20 0 0 [0.2746 0.4396 0.2478 0.0088 0.6611 0.9686 0.9344 0.9743]
100 0 0 [0.1225 0.2139 0.1019 0.0062 0.5235 0.9416 0.9026 0.9615]
100 0.05 0 [0.1211 0.2069 0.1018 0.0055 0.4919 0.941 0.9019 0.9598]
100 0.6 1 [0.1001 0.104 0.1035 0. 0.001 0.9568 0.9561 0.9506]
```

At .05 there is a unique optimum. To reach nominal coverage from held needs 4.81 percentage points. Knowing the SD gains 5.79. Holding alone loses 3.91 against main, though it improves absolute mean SE error from .0858 to .0193. There is no numerical coverage gate in the plan. The exact tie is explicitly excluded and a fixed .05 eventually settles, so this does not disprove the pointwise limit. Remove “always too wide”, warn about weak separation in the user guide and report paired coverage alongside SE error. Keep the repair for stable choices. No general refusal follows from this experiment.

### 4. Major · A converged fit can silently use unconverged deletions

§§2a.2, 4 T5, `plan.md:107,148`, `estimator.py:8319-8330,13111-13115`, `cluster_jackknife.py:628-676`. High confidence. This is inherited.

`bound.py` on main and held

```python
import numpy as np, pandas as pd, warnings
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.interventions import FittedPolicy, ModifiedPolicy
from cleverly.longitudinal import LTMLE, DynamicRegimen
def one(a,h): return np.ones(len(a))
def step(f): return ModifiedPolicy("one",apply=one,policy_kind="known")
orig=LTMLE.refit
def check(self,*a,**kw):
    r=orig(self,*a,**kw)
    flags.append(r.converged)
    return r
LTMLE.refit=check
p=FittedPolicy("p",fit=step,target="fold_average")
for seed in [369,370]:
    rng=np.random.default_rng(seed)
    d=pd.DataFrame(dict(id=np.repeat(np.arange(10),10),W=rng.normal(size=100),
                        A=rng.integers(2,size=100),Y=rng.integers(2,size=100)))
    for n in [5,10,20]:
        flags=[]
        with warnings.catch_warnings(record=True) as w:
            r=LTMLE([DynamicRegimen("q",(p,))],outcome_learner=LogisticRegression(),
                treatment_learner=LogisticRegression(),n_folds=2,
                step_bound=.1,max_iter=n,random_state=0,simultaneous=False,cluster_variance="jackknife"
                ).fit(d,outcome="Y",baseline=["W"],treatment=["A"],id="id")
        e=next(iter(r.estimates.values()))
        print(seed,n,r.converged,flags.count(False),len(e.jackknife.failed_refits),
              round(e.std_error,7),sum("converg" in str(m.message) for m in w),flush=True)
```

Both printed the same rows. Columns are seed, iteration limit, full convergence, unconverged deletions, recorded failures, SE and captured warnings containing “converg”.

```text
369 5 True 1 0 0.0782474 0
369 10 True 0 0 0.0773941 0
369 20 True 0 0 0.0773941 0
370 5 False 10 0 0.0565932 0
370 10 True 2 0 0.0750928 0
370 20 True 0 0 0.0735453 0
```

At 10 iterations one of two ordinary binary panels with a deliberately bounded step was affected, versus neither at 20. These two stress cases cannot establish a population rate. For seed 370 the shown SE fell 2.1% on convergence. The wrapper suppresses warnings and returns only estimates, losing the solver flags. T5 should distinguish a return with an unsolved score from an exception. Record the affected deletions and warn or withhold affected intervals if still unsolved. Increasing the limit to 20 sufficed here. Track this separately if preserving constant-step behaviour is mandatory.

### 5. Major · The one-correct-model argument needs a joint expansion

§2.3, `plan.md:51-66`, `interventions/fitted.py:16-21`, `inference.md:2687-2695`, `estimator.py:13038-13049`. High confidence in the gap, medium in the generality of the repair.

For cluster i in fold u let mᵤ be the fold count, Dᵤ its validation contribution normalized by mean cluster mass, Sᵥ the training coefficient influence, and Bᵥ the derivative after targeting. With stable limits the contribution to the error is

    Lᵢ = [Dᵤ(i)/mᵤ + Σ(v≠u) Bᵥ Sᵥ(i)/(J−mᵥ)] / V.

Sum E[Lᵢ²], including validation/training and training/training cross terms. The corresponding deletion uses centred scores on each relevant subset and decremented denominators. Holding omits the derivative of the policy value, which cancels against the random target. Replacing the random centred validation curves by limits costs oₚ(J⁻¹ᐟ²) by conditional second moments for fixed V and stable L² limits. The analogous training step needs its own justification. A fixed-policy conditional expansion with only validation noise generally fails when Q is wrong.

For example take equally common W=0,1, treatment probabilities .35,.65, treated outcome means .25,.85 and a constant initial Q. The population targeted treated mean with fitted probabilities p is Σ gᵥ μᵥ/pᵥ divided by Σ gᵥ/pᵥ, summing over W. At p=g its derivatives are .15/.35 and −.15/.65. Thus even with correct logistic specification, conditioning on training leaves a first-order shift. With fixed stratum counts and balanced folds the training term cancels the propensity part of the validation noise. Ignoring that covariance would be wrong. Both jackknives refit p.

State a joint expansion separately from the conditional theorem. Require independent clusters and an admissible split, growing fold and complement masses without dominant leverage, positivity with inactive clipping, correct treatment **and censoring** for the wrong-Q claim, smooth solved equations with locally bounded inverses and a deletion remainder negligible in summed squares. Require convergence of B and the training influence terms or prove it. Finite treatment labels do not bound history complexity, cluster totals or inverse information. With correct mechanisms Q derivatives vanish, and with correct Q as well the mechanism term vanishes. With wrong mechanisms and correct Q control policy-selected training scores too. If these checks fail, narrow the theorem. I found no contradiction under these strengthened conditions.

`q.py` checks this example by solving the weighted intercept equation as a ratio. Each cluster has ten people per stratum. Choose the larger standardized training mean. The fitted propensities are the saturated binomial MLEs. These are direct calculations over 2,000 draws per J.

```python
import numpy as np
rng=np.random.default_rng(369)
for J in (30,100):
    rows=[]
    for _ in range(40):
        a=rng.binomial(10,[.35,.65],(50,J,2))
        n=np.stack((10-a,a),2)
        y=rng.binomial(n,[[.1,.7],[.25,.85]])
        def stats(x):
            s=x.reshape(50,5,J//5,2,2).sum(2)
            return s,s.sum(1,keepdims=True)-s
        v,u=stats(n)
        w,t=stats(y)
        k=(t/u).mean(3).argmax(2)
        def value(v,u,w,t,k):
            # inverse training propensity, common factor cancels
            p=(w/u).sum(3)/(v/u).sum(3)
            return np.take_along_axis(p,k[:,:,None],2).mean((1,2))
        p=u.sum(2,keepdims=True)*np.array([[.65,.35],[.35,.65]])
        target=.4+.15*k.mean(1)
        known=value(v,p,w,t,k)-target
        err=value(v,u,w,t,k)-target

        r,h=[],[]
        for i in range(J):
            m=(np.arange(5)==i//(J//5))[:,None,None]
            b,c=v-m*n[:,i,None],u-(~m)*n[:,i,None]
            d,e=w-m*y[:,i,None],t-(~m)*y[:,i,None]
            h.append(value(b,c,d,e,k))
            r.append(value(b,c,d,e,(e/c).mean(3).argmax(2)))
        rows.extend(zip(err,known,*[np.std(x,axis=0)*np.sqrt(J-1) for x in (r,h)]))
    e,known,r,h=np.array(rows).T
    print(J,np.round([e.mean(),e.std(),known.std(),r.mean(),h.mean(),(r>1.25*h).mean()],5))
```

J, bias, error SD with estimated then known propensity, mean relearned and held SEs, fraction over 1.25

```text
30 [0.00221 0.02469 0.02766 0.02721 0.02721 0.     ]
100 [9.000e-05 1.399e-02 1.588e-02 1.392e-02 1.392e-02 0.000e+00]
```

At 100 the held SE tracks .01399. Using known propensities gives .01588. This supports retaining the nuisance refits.

### 6. Minor · The route table misses live combinations and misidentifies a caller

§§2a.2, 3, 4, `plan.md:102-117,133,146`, `estimator.py:8822-8863,9846,9924`, `validation/refute.py:6021-6029`, `regimen.py:2045-2061`. High confidence.

The extra preflight is for band-rank placebo. Correct the study attribution. A fitted node can return a joint map on an all-categorical vector. A held baseline decision, competing causes, two fitted regimens together, post-fit smooth contrasts and a fresh refit after loading deserve explicit rows. V calls means V **per fitted node per regimen**. The two-cluster check runs after policy resolution, so a singleton split can execute user code before refusal.

I ran a 12-cluster, three-fold categorical A/B vector fit on the patch, seed 8. The left policy set A by the sign of training mean Y, yielding [0,1,1]. The right set B to zero. SEs were .087415 and .068820. Both the in-fit difference and the reloaded smooth difference gave .104530. The loaded estimator held no private policies. Its fresh refit called the fitter on folds [1,2,3,1,2,3] and reproduced the covariance exactly. Add this combination to T2/T5. I found no additional jackknife entry point.

### Checks with no finding

**Feasibility and target.** In `cut.py` I reconstructed the scope's two-visit example with seed 0, 60 clusters of 10, four folds and cut .43006314. Main made 244 calls, changing at least one decision on 21 deletions. Held made four. Both estimated .28017357 at [1,0,1,1]. SE fell from .51771345 to .06644026. The advertised reduction .4513 is attainable. The jump approximation gives 59(.35)(.65)(.56²)/16 = .2631. The check concerns the realized fold-average value in `sequential.py:5642-5696,6834-6841`. It gives no interval for the learning algorithm or a rule trained on all rows. In the plan's two-visit simulation E[L₂]=.2 and the baseline contribution is .06. Integrating the linear blip over a normal tail gives the stated target.

**Patch controls and independent replay.** I applied `held.patch` to an archive of the pinned source. I ran `pair.py` on both imports and compared hashes of the binary arrays from the two runs.

```python
import numpy as np, pandas as pd, warnings
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.interventions import FittedPolicy, ModifiedPolicy
from cleverly.longitudinal import LTMLE, DynamicRegimen
warnings.simplefilter("ignore")
def arm(k):
    return ModifiedPolicy(str(k),apply=lambda a,h: np.full(len(a),float(k)),policy_kind="known")
def best(f):
    k=int(f.Y[f.A==1].mean()>f.Y[f.A==0].mean())
    calls.append(k)
    return arm(k)
def policy(fn):
    return FittedPolicy("p",fit=fn,target="fold_average")
def run(*rules,V=5):
    calls.clear()
    r=LTMLE([DynamicRegimen(str(i),(p,)) for i,p in enumerate(rules)],
        outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),
        n_folds=V,q_bounds=(-10.,10.),random_state=0,simultaneous=False,
        cluster_variance="jackknife").fit(d,outcome="Y",baseline=["W"],treatment=["A"],id="id")
    e=next(iter(r.estimates.values()))
    c=e.jackknife.covariance
    print(len(calls),calls[:V],round(e.psi,6),round(e.std_error,6),e.reference_df,
          e.inference,len(c.failures))
    return np.r_[e.psi,e.std_error,e.influence_curve,c.leave_one_out.ravel(),c.matrix.ravel()]
calls=[]
rng=np.random.default_rng(369)
d=pd.DataFrame(dict(W=np.tile([-1,1],40),id=np.repeat(np.arange(20),4),A=np.tile([0,0,1,1],20),Y=rng.normal(size=40).repeat(2)))
for i,p in enumerate([arm(1),policy(lambda f:arm(1)),policy(best)]):
    x=run(p)
    open("scratch/"+str(i)+".bin","wb").write(x.tobytes())
saved=calls[:5]
from itertools import cycle
it=cycle(saved)
run(policy(lambda f:arm(next(it))))
```

Calls counted by best, first decisions, estimate, SE, df, status, raised failures

```text
main
0 [] -0.293869 0.279939 18 unmeasured_estimand_plugin 0
0 [] -0.293869 0.334898 18 unmeasured_estimand_plugin 0
105 [0, 0, 0, 0, 0] -0.095297 0.402635 18 unmeasured_estimand_plugin 0
0 [] -0.095297 0.258593 18 unmeasured_estimand_plugin 0
held
0 [] -0.293869 0.279939 18 unmeasured_estimand_plugin 0
0 [] -0.293869 0.334898 18 unmeasured_estimand_plugin 0
5 [0, 0, 0, 0, 0] -0.095297 0.258593 18 unmeasured_estimand_plugin 0
0 [] -0.095297 0.258593 18 unmeasured_estimand_plugin 0
```

SHA-256 matched across versions for the fixed map and constant fitting step respectively, prefixes `BA8D673012D47043` and `85CC03129583E1A6`. T4 should compare each construction with itself across versions. The two constructions use different targeting. The plan's early stop is clear once T1 is independent. A failed implementation comparison calls for checking the indexing. I found no basis for a blanket statistical refusal.

**Reference and routes.** The equal-mass checks use t₁₈ at 20 (critical value 2.101) and normal at 60 (1.960). The shipped effective-count and curve rules still apply (`inference.md:2251-2273`). J−V is the residual df of the ideal balanced Gaussian within-fold sum of squares. The library's reference is approximate for this use. Do not substitute J−2 unconditionally in future weighted checks.

I found two direct callers of `fit_policy`, `estimators/_tuned_policies.py:995` and `longitudinal/regimen.py:1756`. Point vector and continuous paths stop at `tmle.py:2591`. Longitudinal resolution occurs at `estimator.py:8863,9211,9846`. Only the last enters the proposed deletion. I found no separate delete-a-fold entry. The full bootstrap, repeated splits, replicate refit, learned regimen, continuous or mixed dose, tuned cap and hazard exclusions agree with the plan. Linearized replicates and retargeting do not fit another policy here. Nested fitted returns fail `fitted.py:177-241`. Clustered longitudinal simulated confounding is refused. Subset and noise refutations can launch fresh analyses. Frozen fold numbering, zero-mass deletion selection and shared contrast covariance look sound. Missing treatment support can fail training before deletion. A raised deletion or withheld parameter follows the existing status rules.

**Evidence limits.** Only `tests/studies/evidence/descriptions.py` matched both concepts in my Python study search. No registered study or test suite ran. I did not regenerate the plan's full simulation table, independently repeat parallel, survival or study-wrapper runs, or read the external papers. Sparse checkout omitted `tests/canonical/few_cluster_floor_ltmle/{pilot.csv.gz,replicates.parquet,property-replicates.parquet}` and `tests/canonical/mtp_tuning_extensions/{replicates.parquet,property-replicates.parquet}`, so I could not audit those raw draws. Git warned that its global ignore file was inaccessible. Both tracked status checks were clean.

### Commands and tools used

- PowerShell with `Get-Content`, `Get-ChildItem`, `Get-Command`, `Select-Object`, `Select-String`, `ForEach-Object`, `Measure-Object`, `New-Item`, .NET file I/O and `Get-FileHash`
- `git rev-parse HEAD`, `git archive`, `tar -xf`, `git apply`, `git ls-files -t`, `git --no-optional-locks status --short -uno`, `rg`
- Python 3.13 with bytecode disabled, single-thread BLAS and OpenMP, pinned source first for main and the patched archive first for held. Scratch scripts were `pair.py`, `spread.py`, `edge.py`, `binary.py`, `bound.py`, `wrong.py`, `q.py`, `vector.py`, `reload.py` and `cut.py`.
