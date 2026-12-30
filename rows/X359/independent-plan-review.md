# X359 independent plan review

Scripts and outputs: [evidence-review/independent](evidence-review/independent/). The report calls that folder `scratch`.

**Verdict — amend**

**1 blocker, 14 major, 1 minor**

The shift is feasible on the proposed study law. Hold implementation until the finite-root check, inference conditions and study design are amended. A correctly declared trial with 1,000 rows can have no shifted solution even when today's ordinary and guarded fits both report intervals.

Reviewed X359 rev 3 against cleverly-tmle `3447345d2`. The checked-out plan differs from `a28057039` only in the X351 and X333 merge notes at lines 269–270. Source references omit `src/cleverly/`.

### 1. Blocker · An impossible shift escapes the finite-root check

Sections 2–3, `plan.md:65,127,161`, `fluctuation/iterative.py:1572–1597`, `fluctuation/_score.py:328–368`, `_inference_status.py:2586–2601`. High confidence.

A four-site trial uses near-balanced allocation except at a small 4:1 site. The outcome is a fair coin and the modifier has prevalence 5%. A cubic trained without one site's arm can extrapolate wildly. In the equivalent two-indicator basis the attainable sums HᵀQ are strictly between the negative and positive column sums. At 1,000 rows draw 36 needs 186.88 where the maximum is 44.01. The remaining score is at least 0.14286 in the modifier column. Today's ordinary and guarded fits both report inference. The proposed pseudo-response sends values outside [0,1] to a test that treats interior values as holding directions fixed and signs everything else by equality to zero. It finds **zero** separated rows. The plan's ordinary failure label allows a Wald interval even though the expansion now has a first-order error.

Counts below are unshifted failures, then additional failures for cubic, linear and constant reductions per 1,000 draws. Linear chosen in advance eliminated all additional failures. These frequencies apply to this stress design. Check that HᵀW(Y−Hc) is in the relative interior of HᵀW[0,1]ⁿ whenever a finite root is uncertain, for example by maximizing a common interior slack. Withhold affected intervals on infeasibility or unresolved root status, including refits. Do not switch learners after seeing failure. The script uses the invertible recoding only for solving and calls today's detector in intercept/slope coordinates.

`site.py`

```python
import numpy as np, pandas as pd, warnings
from cleverly.estimators import DRTMLE
from cleverly.effect_modification import EffectModification
from cleverly.bases import Linear,Modifiers
from sklearn.linear_model import LogisticRegression
from sklearn.dummy import DummyClassifier
from tests.studies.drtmle_one_wrong import CubicLeastSquares
warnings.filterwarnings("ignore")
from scipy.special import expit
r=np.random.default_rng(359)
for n in (300,1000):
    count=np.zeros(4,int)
    for i in range(1000):
        w=r.normal(size=n)
        g=r.choice([.49,.50,.51,.80],n,p=[.32,.33,.34,.01])
        a=r.random(n)<g
        y=(r.random(n)<.5).astype(float)
        v=(r.random(n)<.05).astype(int)
        X=np.eye(2)[v]
        H=X*np.where(a,1/g,-1/(1-g))[:,None]
        t=H.T@y
        lo=H.clip(max=0).sum(0)
        hi=H.clip(min=0).sum(0)
        def bad(t): return np.any((t<=lo)|(t>=hi))
        if bad(t):
            count[0]+=1
            continue
        offset=np.log(y.mean()/(1-y.mean()))
        l,u=np.full(2,-50.),np.full(2,50.)
        for j in range(46):
            b=(l+u)/2
            z=H.T@expit(offset+H@b)<t
            l[z]=b[z]
            u[~z]=b[~z]
        R=X*(y-expit(offset+H@b))[:,None]
        for k,d in enumerate((3,1,0),1):
            C=0.
            for m,p,s in [(a,g,1),(~a,1-g,-1)]:
                B=np.vander(p,d+1,increasing=True)
                C+=s*((m-p)/p)@B@np.linalg.lstsq(B[m],R[m],rcond=None)[0]
            count[k]+=bad(t-C)
            if k==1 and n==1000 and count[1]==1: print(lo,t-C,hi)
            if k==1 and n==1000 and count[1]==1:
                from cleverly.fluctuation._score import separated_rows
                h=H@np.array([[1.,0.],[1.,1.]])
                ys=y-H@np.linalg.solve(H.T@H,C)
                print(ys.min(),ys.max(),separated_rows(h,ys,np.ones(n)).sum())
            if k==3 and count[1]==1 and n==1000:
                print(i)
                f=pd.DataFrame(dict(v=v,w=w,a=a*1.,y=y,p=g,q=1-g,s=g))
                for guard in [(),("Q","g")]:
                    fit=DRTMLE(outcome_learner=DummyClassifier(strategy="prior"),
                        reduced_outcome_learner=CubicLeastSquares(),guard=guard,
                        reduced_treatment_learner=LogisticRegression(),
                        reduced_mechanism_residual_learner=CubicLeastSquares(),
                        effect_modification=EffectModification(Linear(["v"]),Modifiers(["v"]),"difference"),
                        cross_fit=False,random_state=1,simultaneous=False).fit(
                        f,outcome="y",treatment="a",covariates=["v","w","s"],
                        treatment_probabilities={0:"q",1:"p"}).single()
                    print(guard,[(round(e.psi,4),e.inference) for e in fit.estimates.values()])
                count[1]+=10000
    count[1]%=10000
    print(n,count)
```

```text
300 [  2 344   0   0]
[-975.69427771  -59.81352541] [ -1.40633105 186.87600115] [912.34313725  44.01280512]
-1.9557624606405803 2.9557624606405803 0
36
() [(-0.0447, 'influence_curve'), (-0.0407, 'influence_curve')]
('Q', 'g') [(-0.0503, 'influence_curve'), (0.0396, 'influence_curve')]
1000 [ 0 46  0  0]
```

### 2. Major · Direct retarget can truncate a declared probability

Sections 2 and 2a.2, `plan.md:60,118–120,201`, `estimators/tmle.py:5246–5266,9741–9744,9939–9944`, `sensitivity/positivity.py:1711–1729`. High confidence.

Fit and the public truncation sweep check the bounds. Direct retarget bypasses preflight. Here 223 of 1,000 ordinary law-two rows move at a deliberately tight bound. The fresh fit refuses, while today's cached call returns estimates. A liberal bound gives identical fits. For this logistic law the per-row chance of leaving [0.3,0.7] is 2Φ(−0.8473/√0.52) ≈ 0.24, so virtually every 1,000-row sample is affected when that bound is requested.

Even with the raw declaration in C's residual, the population drift is Σₐ sₐ E[φ(1−g₀ₐ/ḡₐ)(Qₐ−Q₀ₐ)]. At g₀ = 0.2, ḡ = 0.3 and treated error 0.15 alone, it is 0.05. Check the actual effective bounds at dispatch, before refitting reductions. That rejects the second case and leaves the first unchanged. Apply the option refusals there too.

`direct.py`

```python
import sys,warnings
sys.path.append("plans/rows/X359/evidence")
import measure as m
import numpy as np
warnings.filterwarnings("ignore")
f,_=m.draw("two","continuous",1000,np.random.default_rng(359))
cfg=dict(guard=("Q",),**m.reduced("linear"))
r=m.fit(f,"continuous","two",**cfg)
for b in [(.01,.99),(.3,.7)]:
    print(np.sum((f.p1<b[0])|(f.p1>b[1])))
    for direct in [False,True]:
        try:
            if direct:
                d,_=r.estimator.retarget(r.data,r.nuisance,
                    estimands=("cate_projection",),g_bounds=b,g_bounds_conditional=b)
            else:
                d=m.fit(f,"continuous","two",g_bounds=b,**cfg).estimates
            print(direct,[round(float(e.psi),5) for e in d.values()])
        except Exception as exc:
            print(direct,type(exc).__name__,str(exc)[:90])
```

```text
0
False [0.84137, 1.00166, 0.53478]
True [0.84137, 1.00166, 0.53478]
223
False CapabilityError treatment_probabilities has 223 values outside the truncation bounds [0.3, 0.7] (smallest
True [0.88582, 0.48567, 0.95453]
```

### 3. Major · The precision claim fails for a pair of three arms

Sections 2 and 2a.2, `plan.md:74,119`, `inference/influence.py:6494–6512`. High confidence.

Take an independent centered modifier and an equally likely binary site. Let the two probabilities be 0.3 for arm 1 and 0.3 or 0.5 by site for arm 0. The third arm takes the balance. Let the true minus fitted outcome means be e₀ = ±0.1 by site and e₁ = −3e₀. These are feasible around a fitted 0.5. Both terms of population score (8) vanish. The consistent intercept reductions are 0 and e₀ respectively. Write Zₐ = Iₐ/gₐ − 1. The assignment part of D is e₁Z₁ − e₀Z₀ and C is −e₀Z₀. Since E[Z₁Z₀|W] = −1, Var C = 0.01667 and Cov(D,C) = −0.01333. Subtracting C **adds 0.04333** to the variance. This persists with perfect reductions. Today's armwise correction also lacks a general projection guarantee. Limit the efficiency statement to binary complementary probabilities, where both indices generate the same information. In general require the joint orthogonal projection for that claim. The zero-mean argument survives.

### 4. Major · A false declaration can lose real protection

Sections 1, 2 and 7, `plan.md:35–36,68–71,78,259`, `estimators/targeting.py:2421–2457`, `fluctuation/reduced.py:193–203`. High confidence.

Consider guard g alone, an independent centered modifier, equally likely W = ±1, true g₁ = 0.5+0.25W and declared 0.5. Use a linear fluctuation on a continuous outcome with both true means 0.5+0.2W and initial predictions high by δW. With h = 2(2A−1), E[h(Y−Q)] = −δ and E[h²] = 4. The new update is −δ/4 and the contrast is **−δ instead of zero**. For δ = 0.1 this loses 0.1. For δ = 0.1n⁻¹ᐟ⁴ the initial outcome learner is consistent and the bias in root-n units diverges.

Each arm prediction still identifies W. Exact reduced regressions give gᵣ₂/gᵣ₁ = 2−1/gₐ. Subtract the signed arm equations (10) from (8) and today's solved fit has the true inverse-probability score, hence zero population bias. This population comparison assumes today's loop solves. The loss requires a false declaration. Users following a known randomization design avoid it. Say explicitly in the guard note and guide that no protection against an incorrect probability column remains and that the interval assumes the declared target-law probabilities are correct. For uncertain probabilities direct users to the estimated route and explain its withheld interval. Keep the sample-law refusal before reducing the guard.

### 5. Major · The cross-fitting argument needs more than a split flag

Sections 2, 2a.2–3 and 6, `plan.md:68–71,116,138,247`, `estimators/drtmle.py:1037–1041`, `estimators/targeting.py:2287–2301,3729–3750`. High confidence.

P₀ integrates a fresh observation with the functions fixed. For a fitted-row counterexample take continuous g uniform on [0.3,0.7] and a treated-arm learner returning the residual r at a unique training index and zero elsewhere. The row's treated contribution to C is I₁r(1−g)/g. For a fixed treated residual mean b conditional on W its expectation is b/2, which need not vanish. The fresh-row integral is zero. A fixed finite polynomial can also have finite-sample self-influence. Donsker plus convergence controls its asymptotic order.

Pooled training targets already contain predictions trained on the held-out fold. Even a leave-two-out slab carried through a pooled first fluctuation inherits its fitted coefficient. For example a linear initial fluctuation has ε = Σh(Y−Q)/Σh², so changing held-out Yᵢ changes a training target by −hⱼhᵢ/Σh² per unit. A discontinuous reduction need not preserve the small size of that perturbation. The ordinary fold-independence proof does not apply automatically.

Even genuine splitting alone is insufficient. In two equal folds with fair assignment let Zₖ be the standardized sum of 2A−1 in fold k. An unstable constant treated reduction can use the sign of the other fold's treated-count excess. The standardized sum of C is then (Z₁ sign Z₂ + Z₂ sign Z₁)/√2. Its limiting variance is 1+2/π = 1.637, versus row variance 1. Section 2's fixed-limit condition properly excludes this example. Preserve it in the support text, including for trees, and require convergence of the weighted score in the independent-unit norm. Either target the training slabs without the held-out units or prove stability under the shared update. Keep pooled flexible fits outside that guarantee. Test held-out perturbations by cluster. Cross-fitted fits already read experimental.

### 6. Major · The Donsker gate admits a regression following individual rows

Sections 2a.3, 4 and 6, `plan.md:138,206,247`, `_support.py:1891–1900,1982–1990,2252,2309–2319`. High confidence about the gate, medium about end-to-end coverage.

Today's classifier accepts a degree-zero spline pipeline with 100 bins on 500 rows, about 2.5 observations per arm per bin. With a correct fixed initial 0.5 and independent binary outcomes, the shift's raw 95% Wald coverage falls to 0.892 and 0.877 against 0.942 and 0.928 for today's plain equation (8). A five-bin design gives 0.948 and 0.952. The two zeros per run verify the fast regression against the actual pipeline. This isolates the rule and the current label input, without library SE corrections or conditioning on other label gates. A fixed 100-bin class can be Donsker asymptotically. That fact provides no small-cell protection, and increasing knots with n gets the same class label. Restrict the in-sample evidence claim to low-dimensional reductions actually covered, qualify high effective dimension as experimental and test a spline alongside the tree.

`bins.py`

```python
import numpy as np
from scipy.special import expit
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import SplineTransformer
from sklearn.linear_model import LinearRegression
from cleverly._support import nuisance_class
r=np.random.default_rng(359)
n=500
for k in [100,5]:
    learner=make_pipeline(SplineTransformer(knots=np.linspace(.3,.7,k+1)[:,None],extrapolation='continue',degree=0),LinearRegression(fit_intercept=False))
    print(k,nuisance_class(learner))
    results=[]
    for i in range(600):
        g=r.uniform(.3,.7,n)
        a=r.random(n)<g
        X=np.c_[np.ones(n),r.normal(size=n)]
        y=r.binomial(1,.5,n)
        H=X*np.where(a,1/g,-1/(1-g))[:,None]
        def solve(C):
            b=np.zeros(2)
            for j in range(6):
                q=expit(H@b)
                b+=np.linalg.solve(H.T@(H*(q*(1-q))[:,None]),H.T@(y-q)-C.sum(0))
            t=expit(X@b/g)-expit(-X@b/(1-g))
            M=np.linalg.inv(X.T@X)
            beta=M@X.T@t
            D=(X*(t-X@beta)[:,None]+H*(y-expit(H@b))[:,None]-C)@M
            return expit(H@b),abs(beta)<1.96*np.linalg.norm(D,axis=0)
        q,plain=solve(np.zeros_like(H))
        R=X*(y-q)[:,None]
        C=np.zeros_like(H)
        for p,m,s in [(g,a,1),(1-g,~a,-1)]:
            j=np.searchsorted(np.linspace(.3,.7,k+1)[1:-1],p)
            B=np.eye(k)[j[m]]
            count=B.sum(0)
            avg=(B.T@R[m])/count.clip(min=1)[:,None]
            if i==0:
                pred=learner.fit(p[m,None],R[m]).predict(p[:,None])
                print(np.max(abs(pred-avg[j])).round(4))
            C+=s*avg[j]*((m-p)/p)[:,None]
        results.append(np.r_[plain,solve(C)[1]])
    print(np.mean(results,0).round(3))
```

```text
100 donsker
0.0
0.0
[0.942 0.928 0.892 0.877]
5 donsker
0.0
0.0
[0.952 0.967 0.948 0.952]
```

### 7. Major · Consistency needs a restriction on the fitted tilt directions

Section 2, `plan.md:84–86`, `estimators/targeting.py:2408–2455,2471–2475`. High confidence in the population example, low expected incidence with fixed polynomials.

Solving (8) controls the product of the **final** nuisance errors. It does not establish that a consistent initial nuisance remains consistent. Here is a limiting four-cell calculation. Take independent fair signs W and s = 2A−1, an independent centered modifier, continuous outcomes with mean 0.5+0.1W in both arms, initial Q = 0.5 and consistent ĝ = 0.5+(2+W+U)/n with continuous U uniform on (0,0.1). The first linear (8) update tends to zero. A deliberately overfit reduced learner can read W from its index and recognize training indices. Let its treated intercept prediction be ĝu/n where u is zero for W negative and 1.5 for training indices or 0.5 otherwise for W positive. Set other predictions to zero. The prediction tends uniformly to zero, but RMS normalization preserves u. This is a stress test of the unrestricted claim.

The limiting tilt solves Σu(A−g*) = 0 at t = 0.90818. The tilted probabilities for W positive depend on the observed arm. With constant gᵣ fits, gᵣ₁ = 0.5 and both intercept gᵣ₂ values are nonzero, so (10) adds two arm intercepts. Modifier equations vanish by independence. Despite zero final residual scores, the contrast is −0.03737 with Q guard and −0.20213 with both. Truth is zero. With honest training membership absent, the direction depends only on W and t = 0, giving zero on both routes. Today's loop refits Qᵣ at the moved state and cannot be equated with this one-pass limit. Today's empty guard also gives zero here.

Require overlap, negligible residuals, uniform laws of large numbers for the **normalized** fitted directions and stable prediction away from observed arms. With those conditions, correct g makes the population logistic tilt optimal at zero even for wrong Q. Correct Q makes the final outcome risk optimal at zero even for wrong g. A product of two small errors alone does not give a root-n rate. Keep estimated inference withheld. Describe (9) and (10) as frozen-column equations.

`point.py`

```python
import numpy as np
from scipy.optimize import brentq
from scipy.special import expit
s=np.array([1.,-1.,1.,-1.])
w=np.array([1.,1.,-1.,-1.])
u=(w>0)*(1+s/2)
t=brentq(lambda x:u@(s/2+.5-expit(u*x)),0,10)
p=expit(t*u)
y=.1*w
print(t.round(5) if hasattr(t,'round') else round(t,5),p.round(5))
for g in [p,np.full(4,.5)]:
    h=np.where(s>0,1/g,-1/(1-g))
    print(round(h@y/4,5))
    for both in [False,True]:
        X=np.c_[h,s,np.ones(4)] if both else h[:,None]
        b=np.linalg.lstsq(X,y,rcond=None)[0]
        print(round(b[0]*np.mean(1/g+1/(1-g))+(2*b[1] if both else 0),5),
              round(abs(X.T@(y-X@b)).max(),6))
```

```text
0.90818 [0.79613 0.61161 0.5     0.5    ]
-0.03297
-0.03737 0.0
-0.20213 0.0
0.0
0.0 0.0
0.0 0.0
```

### 8. Major · The singular-value cutoff cannot bound prediction changes

Sections 2 and 3.2–3, `plan.md:84–88,159–160,270`, `fluctuation/reduced.py:281–289`, `fluctuation/mechanism.py:839–864`. High confidence.

Take balanced z = ±1 and columns 1 and 1+10⁻¹⁰z. After unit RMS scaling the singular ratio is about 5×10⁻¹¹. With event rates 0.25 and 0.75 by z the full logistic fit has logits z log 3, available via coefficients ±10¹⁰ log 3. The reduced fit is effectively 0.5, a **0.25** prediction change. The omitted raw score is only about 2.5×10⁻¹¹. Today's unregularized problem admits the large coefficients. Discarding this direction is defensible for stability, but the stated bound is false. Scaling also changes the minimum-norm convention. For columns x,2x and predictor x, standardized least norm maps back to (0.5,0.25), versus raw least norm (0.2,0.4).

State a weighted residual-score bound by Cauchy–Schwarz and verify the original equations after mapping. Preserve (8) first and residualize (10) against it. Handle zero columns, all-zero rank, zero-weight rows and counterfactual directions unseen in the fitting rows. A three-arm pair needs K separate maps for (9), potentially different ranks, and p+Kp outcome columns if retaining today's all-arm corrections. For K=3,p=2 that is 8, versus the stated 6. One binary solve on globally mixed columns cannot enforce these separate equations. Apply each map to the held-out predictions too. Check `target_weights=True` before rotating a disjoint design into overlapping columns, which `fluctuation/submodel.py:1641–1649` refuses.

### 9. Major · A correct bounded solve can fail the first stop test

Sections 2a.4, 3.3 and 4, `plan.md:152,160,200`, `evidence/est.py:21–28`, `fluctuation/mechanism.py:730–774`, `estimators/reduced.py:617,993`. High confidence.

The prototype clips **after** solving the raw tilt. Today's solver, required by the plan, solves the clipped moment itself. With generic cubic reductions the binary tilt spans 1/g, 1/(1−g), 1, g and g². I isolated that step using the correct logistic prediction on law two. Rows show n, converged raw fits out of 200, counts above 1e−8 for the prototype score, bounded score and difference in probabilities, then maxima. At 600 rows the two mechanisms differ on 116 draws, by up to 0.078. The curve reads those denominators. I excluded three raw Newton failures at 1,000. The prototype also trains Qᵣ on clipped g, where the library trains on raw g. Fix the reference to use the intended index and a bounded score root, which eliminated every measured residual above threshold. Include binding and slack fixtures. Freeze five seeds per law consistently across sections 2a and 4. Make the prototype's tolerance, floor and raw curve convention explicit.

`tilt.py`

```python
import numpy as np
from scipy.special import expit,logit
from cleverly.fluctuation.mechanism import solve_bounded_mechanism
r=np.random.default_rng(359)
for n in [600,1000,4000]:
    lo=5/(np.sqrt(n)*np.log(n))
    rows=[]
    for i in range(200):
        v,w=r.normal(size=(2,n))
        g=expit(.6*v-.4*w)
        a=(r.random(n)<g).astype(float)
        g=g.clip(lo,1-lo)
        H=np.c_[1/g,1/(1-g),np.ones(n),g,g*g]
        X=np.linalg.qr(H)[0]*np.sqrt(n)
        b=np.zeros(5)
        for j in range(40):
            p=expit(logit(g)+X@b)
            S=X.T@(a-p)/n
            if abs(S).max()<1e-12: break
            b+=np.linalg.lstsq(X.T@(X*(p*(1-p))[:,None])/n,S,rcond=None)[0]
        if abs(S).max()>1e-10: continue
        z=p.clip(lo,1-lo)
        fit=solve_bounded_mechanism(a,g,X,np.ones(n),bounds=(lo,1-lo))
        F=lambda q: abs(X.T@(a-q)/n).max()
        rows.append([F(z),F(fit.propensity),abs(z-fit.propensity).max()])
    x=np.array(rows)
    print(n,len(x),(x>1e-8).sum(0),x.max(0).round(5))
```

```text
600 200 [116   0 116] [0.00224 0.      0.07839]
1000 197 [99  0 99] [0.00156 0.      0.06865]
4000 200 [37  0 37] [0.00015 0.      0.01218]
```

### 10. Major · The shifted stopping rule bypasses the proposed patch

Sections 3.4, 4 and 8, `plan.md:161,207,269`, `estimators/targeting.py:611,1985–1991`, `fluctuation/iterative.py:1010–1015,1391–1399`, `fluctuation/_basis.py:226–263`. High confidence.

Removing the DR override as planned restores `free_basis=True`. Both the ruled and bounded walks then skip `_rule_state`. `FreeBasis.rule` builds both raw contributions and a separate whitened array using the response. Neither sees the new field. For one direction on four independent units let h²c = 0.25, h(Y−Q) = (1,1,−1,−1), C = (0.75,0.75,−0.25,−0.25). Both scores are −0.25. Today's pseudo-response path gives SD 1.155, threshold 1.155/(2 log 4) = 0.4165 and passes. Correct subtraction gives SD 0.577, threshold 0.2082 and fails. This follows from `fluctuation/_score.py:820–835` away from the tolerance override. Apply the correction before both covariance calculations, whiten it with the same map and sum by cluster. Test the joint ratio and selected iterate with and without a step bound. Keep the floor computed on real outcomes, using `floor.continued()` at the second solve.

### 11. Major · The preflight still requires unused learners

Sections 1, 3.8–10 and 4, `plan.md:35–36,175–196,205`, `estimators/drtmle.py:1855–1858,1888–1906,1922`. High confidence.

With declared probabilities, a binary outcome classifier, a regressor for Qᵣ and the residual slot unset, today's preflight raises `CapabilityError` because the fallback classifier cannot regress gᵣ₂. I encountered this on an earlier site draw with the residual learner omitted. It happens on every such declaration before training. With just guard g even the Qᵣ check must go. Changing the fit and support readers listed in section 3 leaves this independent check intact. Test both configurations without specifying redundant learners. Build the checked slots from the families actually trained, reducing the two checks to one or zero. Preserve both on estimated routes that actually train both. Apply the same filter to learner resolution at `drtmle.py:1627–1647` and planning at 1298–1310.

### 12. Major · The reduced-only construction and the correction readers lack a complete path

Sections 3.5–10 and 6, `plan.md:169–195,252`. High confidence. The following are deterministic source checks.

- On every initial Qᵣ-only call, `estimators/reduced.py:629–660,690–694` calls that selection partial and raises without a previous set. The full branch indexes missing `gr1` and `gr2` for production and every inner slab at 898–925. Making the dataclass optional is insufficient. Define Qᵣ alone as a full declared construction, including its slabs. In `estimators/drtmle.py:1358–1382` multiply Qᵣ and gᵣ₂ calls by p. Two arms and three terms require 12 declared regression fits in sample over two passes, versus 4 counted by a per-arm loop. Pass the effective guard through the refit closure at 1449–1488.
- `estimators/tmle.py:12508–12535` currently passes only the returned mechanism, bounds and guard to the correction builder. Thread the frozen index through this shared call. At ĝ = 0.4, g* = 0.5, I = 1 and Qᵣ = 0.2 the three expressions are 0.20 today, 0.25 as intended and 0.30 if the index also replaces the residual. Test all three. Recompute original-coordinate scores and thresholds after span solves. `validation/drtmle.py:918–943` indexes pK entries even when rank is smaller.
- The record holds p shift values, while today's diagnostic has pK arm rows. With arm means 0.03 and 0.01 the identity is 0.03−0.01 = 0.02, never two comparisons with 0.02. Today's `solved=True` fails a nonzero correction bar and `False` says the curve omits the term (`validation/drtmle.py:410–439`, `validation/score.py:1163–1189`, `validation/_score_summary.py:627–638`, `_summary/vocabulary.py:1511–1514`). Add an explicit shifted diagnostic, a signed pair identity per term per draw and its own explanation. Subtract the target before taking a norm or rule ratio at `validation/score.py:694–708,921–935`.

### 13. Major · The negative control needs an independent curve

Section 5, `plan.md:220,234–236`, `tests/studies/projection_methods.py:571–615,633–655`, `tests/studies/evidence/property_verdicts.py:1211–1216,1279–1292`. High confidence.

Today's helper adds the fit's correction back to its reported curve. If a mutation drops subtraction from both targeting and inference but still populates the correction record, the positive is ordinary TMLE and can calibrate. The helper then tests D+C against the spread of D. For an orthogonal correction with SD(D)/SD(D−C) = 1.235, that ratio is √(4−3/1.235²) = 1.426. It passes the intended >1.07 control too. The exact-law and identity tests can catch this error independently. Also, the helper adds scaled corrections directly to outcome-unit curves. For outcome range 20 and the same example the correct fit would give √(1+(1.235²−1)/400) = 1.00066, failing the control. This was invisible on binary outcomes. The library itself unscales at `inference/influence.py:7380–7384`.

Build D directly at the returned Q*, on the original scale with matching leverage and variance conventions. That gives 1.235 on the example and 1 under the joint omission. Mutate both omissions together. Register the interval as `inflated_se_control` with the entire 99% ratio interval above 1.07. Use group-specific terms, phi, truth and draw logic. The current two-term helper and diagnostic reading alone cannot run or gate the third coefficient.

### 14. Major · The advertised size is not confirmed by X32a at the stated ratios

Section 5, `plan.md:220,238–243`, `tests/studies/projection_methods_pilot.py:171–179,198–223`, `tests/studies/repeated_sizing.py:785–860`. High confidence.

Treat the plan's ratios as the results of its proposed 3,200-draw pilot. The columns give plug-in pass probability, X32a predictive pass probability at 5,600, and required draws. Rows are the new group, all five calibration arms, and three perfectly calibrated arms. Each arm has one cell, so the within-arm correlation is the identity. This deterministic sizing calculation runs no study.

`size.py`

```python
import numpy as np
from tests.studies import repeated_sizing as s
from tests.studies.evidence.registry import Margins
m=Margins()
for a in [[.986,.972,.979],[.985,1.014,.986,.972,.979],[1.,1.,1.]]:
    x={f"x{i}__a{i}":r for i,r in enumerate(a)}
    corr=lambda labels:np.eye(len(labels))
    g=s.calibration_groups(x,3200,corr)
    print(round(np.prod(s.calibration_pass(m,5600,np.array(a))),4),
          round(s.calibration_family_pass_probability(m,5600,g,s.heterogeneity_bound(g)),4),
          s.calibration_replicates(m,x,3200,corr))
```

```text
0.9736 0.8261 10800
0.9726 0.7879 11600
1.0 0.9891 4000
```

The high plug-in probability is plausible. Accounting for pilot uncertainty drops the new group below even 0.90. Today's rule targets 0.95. A different actual pilot could give another size. Declare in advance whether the new group is sized separately, preserve existing counts and allow 10,800 on these illustrative inputs or return to planning. Do not describe a future pilot as already confirming 5,600. The 0.95–1.05 stop screen is separate from the registered 0.93–1.07 ratio and 0.92–0.98 coverage bands. At 5,600, exact two-sided 99% coverage limits inside the band require 5,204–5,459 covers. State which pilot and extension govern each stop.

### 15. Major · The few-cluster rerun has already finished

Section 5, `plan.md:221–224,243`, `docs/roadmap.md:52`, `tests/canonical/reruns-pending.md:28–30`, `tests/unit/test_few_cluster_point_estimands_record.py:124–156`. High confidence.

Fix 6 is done. Only the longitudinal MSM remains in that ledger. The registered and latest point-floor files both give 20 for this projection, with different records (62 versus 61 in column 7). The test combines first-run, recorded and family floors. Editing the first run would rewrite history. A new regeneration needs an owner and budget. At seven counts × seven laws × 8,000 draws that is 392,000 guarded fits, about 54.4 CPU hours at the plan's 0.5 seconds each, before any other refits. The 3.89-hour probe buys one count, up to 11.67 hours for three. The separate projection-methods budget is plausible at 25,350 seconds including 0.55 s per new fit, or 7.04 hours. Two 3,200-draw pilots at that rate take 0.98 hours.

Keep the historical files, add a separate probe minimum to the maximum rule and register the changed cells anew. Use the same positivity replacements, splits and shown/all-draw accounting for both fits. A loss of 0 with both covering 0.88 passes the relative probe, so retain the absolute study gates. Today's 14 positives at 20 clusters show all 8,000 intervals each and cover 0.93475–0.956. The proposed half-width is correct for a two-sided normal 99% interval with 5% discordance, 2.576√(0.05/2000) = 0.01288. Specify how failures, zero discordance and a red above the chosen floor are handled.

### 16. Minor · The test and reader inventory is stale

Sections 3–4 and 8, `plan.md:182,210,269`. High confidence.

`tests/unit/test_drtmle_projection.py:256–260,765–780` also requires a non-None declared tilt and eight correction rows. `test_projection_basis.py:1319` asserts the old false flag. `test_projection_methods_design.py:207–238,505–524,933–969` pins the group set, arms, ungated reading and first-run mutations including the primary. Update those assertions while keeping the estimated three-arm six-score test at `test_drtmle_projection.py:597`. Keep the clipping edit specific to shifted projections. A global change at `sensitivity/positivity.py:1261–1268` changes the arm-mean g-only diagnostic too, since that fit has a reduction and no tilt. I did not measure a downstream interval change.

## Checks that passed and remaining limits

**Shift expansion — no finding under the stated safeguards plus the conditions above.** I derived this before reading the plan's proof. Write P for the target law, Pₙ for normalized weighted averaging, Mₙ = Pₙφφᵀ and R = Pₙ[h(Y−Q*)−C]. Plugging the projection normal equations into D gives

Mₙ(β̂−β₀) = (Pₙ−P)[D(Q*,g₀,β₀)−C] − R.

For the raw true probabilities, conditional averaging cancels the Q error and E[C|W] = 0 for fixed reductions. This holds for a pair with all arms in the averaging population. With weights it requires the probabilities of the weighted law. Use mean-one weights once in the score and curve, and independent cluster totals for clustered sampling. Require consistency of the potential-outcome interpretation, conditional exchangeability, overlap, nonsingular limiting Gram matrix, finite second moments, no dominant unit, convergent score functions and R negligible relative to sampling error. A looser stopping rule need not give a machine-zero mean. Test the recorded residual under that rule and the raw first-order curve under strict solving.

**Feasibility — no finding on law two.** In `two.py` I used seed 7359, 800 draws per size, independent standard normal V,W, logistic allocation 0.6V−0.4W, unit normal noise, mean V+W+1.5VW+A(1+V+0.5W), main-effects least squares, cubic reductions and two logistic updates. The oracle used true arm means and conditional mean residuals with the same sample range extended by 10% each side, 10⁻⁶ prediction clipping, declared probabilities and targeting. These are raw Wald intervals with 1.96, Monte Carlo error about 0.008.

| n | Ordinary coverage | Shift coverage | Oracle coverage | Shift SD / ordinary | Oracle SD / ordinary |
|---|---|---|---|---|---|
| 1,000 | .938 .935 .902 | .936 .920 .934 | .946 .949 .946 | .885 .874 .774 | .510 .349 .303 |
| 4,000 | .955 .944 .930 | .946 .942 .941 | .955 .955 .954 | .866 .872 .808 | .511 .335 .313 |

At 4,000 the proposed spread ratios .88, .91, .80 need reductions of 12%, 9%, 20%. The oracle achieved 49%, 67%, 69%. The shift's SE ratios were 1.012, .984, .949. These draws support feasibility. They cannot resolve the 99% gate. The old 193-interval comparison is confirmed by `evidence/results.txt:25–26`.

**Current routes and status.**

- No finding on the dispatcher, pooled targeting, repeated splits, weighted pair signs or original-scale Jacobian (`tmle.py:10082–10090,11208–11258`, `influence.py:7335–7387`). Keep X333's positive-weight rank refusal. Test default and partial guards through `DRTMLEMethod`, in-sample, pooled two-fold, nested three/five-fold, randomized complete data, continuous fixed bounds and linear fluctuation. Preserve the existing refusals for strata, incomplete data, log ratio, one-step, bivariate and evaluation. Keep ordinary arm means and empty guards unchanged.
- No finding on retaining the variance engine. The reported curve includes leverage adjustments. The shift is a fixed contribution in `influence.py:7415–7418`. Check empty saturated cells, one-outcome deciding rows, separations and failed solves independently. X343 applies at 7421–7440. X340, X347 and X355 add no point-projection equation. At `_inference_status.py:1391,1431,2698–2726` withheld statuses precede shown ones and reduced regression precedes estimated weights. Only an otherwise eligible measured fit below its kind floor gets the shown experimental interval. Use the existing effective t reference capped by deciding df and at most J−2 for the few-cluster route. At J=20, t₁₈ = 2.101 before tighter caps. Preserve design-specific replicate df.
- Test stored copies in contrasts, curve predictions, bands and repeated estimates, including X363 support labels, cached retarget, bootstrap, delete-one-cluster, linearized and refitted replicate weights, truncation, simulated confounding, omitted-variable bounds, learner-share refits and refutations. Compare point, curve, availability and reason. `inference/cluster_jackknife.py:628–676` distinguishes unusable refit points from withheld variances. `validation/_fit_record.py:493–495`, `estimators/drtmle.py:308–328`, `validation/_learner_assessment.py:538–545,1676–1680` and `effect_modification.py:280–305` still describe reductions even on some empty effective guards. The tilt refusal at `sensitivity/_tilt_targeting.py:423` also checks the class. Preserve refusals with accurate wording. The support-key change is needed at `_support.py:2887–2892` with a row-specific override of `_support_families/_build.py:75–83`.
- No finding on the count of two registered studies. The X313 later-code screen is a separate diagnostic. The thin-cell study uses other estimators. The recorded known ratios are .992 and .973, the GLM ratios 1.128 and .979. At 1.134 with spread constant .74 and 17,600 draws the SD is .00633 and the expected 99% lower end is 1.118, safely above 1.07. Keep the wrong-Q witness, shrunken-SE control, both-correct bias gate, slow ladder and unchanged C-TMLE comparison. Run the impossible-target and bounded-reference checks before the pilot. An unexplained reference mismatch, failed predictive sizing, pilot interval wholly outside the stop band or red calibration arm should stop the row before granting support.

**Limits.** No implementation exists to test end to end. I ran no suite or registered study. I could not recompute paired historical results or individual refits from the absent `projection_methods/{property-replicates,replicates}.parquet` and `few_cluster_point_estimands/{property-audit-rows,property-moments,replicates}.parquet`, `pilot-cells.csv.gz` and `pilot-data-readings.csv.gz`. The old source diff lacked a local Git object, so I used the changed-file list, commit history and current source. A process metadata query was denied. No numerical check depended on it. I changed neither worktree.

**Commands and tools used**

- PowerShell with `Get-Content`, `Read-Lines`, `Select-String`, `Import-Csv`, `Get-ChildItem`, `Get-Item`, `Get-Process`, `Get-CimInstance` (denied), `Get-Date`, `New-Item`, and .NET file reads and writes in scratch.
- `rg`, `git rev-parse`, `git hash-object`, `git log`, `git diff`, `git ls-files -t`, `git status`.
- `env/Scripts/python.exe scratch/<name>.py` for `cone`, `site`, `bins`, `two`, `tilt`, `point`, `gate`, `size` and `direct`. Python 3.13 with bytecode disabled, absolute `tmle/src` and `tmle` first on PYTHONPATH, single-thread BLAS and OpenMP, NumPy, SciPy, pandas, scikit-learn and local library and sizing helpers.
