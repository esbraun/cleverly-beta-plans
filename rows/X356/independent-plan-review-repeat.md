# X356 independent plan review, second round

Scripts and outputs: [evidence-review/repeat](evidence-review/repeat/). The report calls that folder `scratch`.

# Verdict: amend

**1 blocker, 4 majors, 3 minors.** The proposed change is worth implementing after amendment. The principal problem is the scope of the invariance claim. I would retain weighted QR, narrow the promise, strengthen the inference argument, and change the acceptance tests before writing the implementation.

I reviewed `plans` at `df9aed6b` and `tmle` at `fcae02df915bfdb07c1e94d8c87d6d709453331f`, treating X359 rev 5 as the preceding change throughout.

## B1 — The advertised invariance does not hold on admitted designs

**Blocker · §§1, 2, 2a.3, 4 · `plans/rows/X356/plan.md:28-33,39,92,105` · Confidence high**

There are two distinct problems with promise 1.

First, a change of origin need not be an upper-triangular change of basis, even when the projection space and the parameter being compared stay the same.

Consider the declared order

\[
(1,VU,V,U).
\]

Replacing \(V\) by \(V+5\) replaces the second column by \(VU+5U\). The fourth column has been added to the second. The interaction coefficient is the same parameter in both projections. The QR construction nevertheless presents different targets to the trees.

This order is admissible through `UserBasis` (`tmle/src/cleverly/bases.py:1515`). The plan mentions products after their factors, but its first sentence promises origin invariance without that restriction. It also excludes changing the order, which is a different operation. Here the declared order never changes.

Second, with no constant, an origin change can change the estimand itself. For example, project \(\tau(V)=1+V\) onto \(V\) alone, with \(E[V]=0\) and \(E[V^2]=1\). The slope is 1. Project onto \(V+2\) alone and it is \(3/5\). Both one-column designs have reciprocal condition number 1. No change to the reductions can reconcile those answers.

### Numerical witness

This is a short calculation of X359's corrected form, using the proposed `basis.py` transform. It has three arms, five folds, five distinct propensity values per contrasted arm, zero weights and fixed primary predictions. The initial residual is projected off the score columns so that (8) holds. The comparison is on the interaction coefficient.

`qr=0` uses today's raw reduction targets. `qr=1` uses rev 4. The third calculation puts the factors before the product.

```python
import sys,numpy as np
sys.path.append("plans/rows/X356/evidence/after-X359")
from basis import gs
from sklearn.tree import DecisionTreeRegressor
R=np.random.default_rng(356)
n=600
w=np.ones(n)
w[::13]=0
f=np.arange(n)%5
def run(order,h,qr):
    X=np.c_[np.ones(n),v+h,u,(v+h)*u][:,order]
    T=gs(X,w) if qr else np.eye(4)
    C=np.zeros_like(X)
    for a,s in [(0,-1),(1,1)]:
        g=G[:,a]
        for k in range(5):
            j=(A==a)&(f!=k)&(w>0)
            l=f==k
            z=np.unique(g[j])
            d=z[abs(g[l,None]-z).argmin(1)]
            def tree(t):
                return DecisionTreeRegressor(
                    max_depth=1,min_samples_leaf=10,random_state=0
                ).fit(g[j,None],t[j]*r[j]).predict(d[:,None])
            U=np.column_stack(
                [tree(t) for t in (X@T).T]
            )@np.linalg.inv(T)
            C[l]+=s*(A[l,None]==a)*U/g[l,None]-s*U
    b=np.linalg.solve(
        X.T@(w[:,None]*X),X.T@(w*tau)-C.T@w
    )
    e=(X*(tau+H*r-X@b)[:,None]-C)@np.linalg.inv(
        X.T@(w[:,None]*X)
    )
    j=order.index(3)
    return b[j],np.linalg.norm(w*e[:,j])
for seed in range(10):
    v,u,y=R.normal(size=(3,n))
    G=np.c_[.3+.06*np.clip(v.round(),-2,2),
            .35+.06*np.clip(u.round(),-2,2)]
    A=(R.random((n,1))>G.cumsum(1)).sum(1)
    H=(A==1)/G[:,1]-(A==0)/G[:,0]
    X=np.c_[np.ones(n),v,u,v*u]
    y=.05*y
    b=np.linalg.lstsq((w*H)[:,None]*X,w*y,rcond=None)[0]
    r=y-H*(X@b)
    tau=(1/G).sum(1)*(X@b)
    out=[]
    for order,qr in [
        ([0,3,1,2],0),([0,3,1,2],1),([0,1,2,3],1)
    ]:
        m,se=run(order,0,qr)
        out.append(abs(run(order,5,qr)[0]-m)/se)
    print(np.round(out,8))
```

Output, in empirical influence-curve SEs:

```text
[0.02821356 0.00361459 0.        ]
[0.00395836 0.00018304 0.        ]
[0.01794511 0.00331118 0.        ]
[0.15280872 0.00023198 0.        ]
[0.04751651 0.0130672  0.        ]
[0.5524048  0.01178795 0.        ]
[0.50340374 0.01296157 0.        ]
[0.08685411 0.02482417 0.        ]
[0.00701265 0.02753298 0.        ]
[0.13773771 0.01508983 0.        ]
```

All ten ordinary Gaussian draws exceed the promised tolerance with the product first. None does with the product last. The largest remaining discrepancy is about 27,500 times the specified tolerance.

These are calculations of the proposed estimator, without the library's finite-sample leverage adjustment. The point discrepancies themselves do not depend on that adjustment.

**Smallest fix.** Promise invariance for recodings whose actual design matrices satisfy \(\phi'=\phi B\), with positive-diagonal upper-triangular \(B\) **after the constant-first permutation**, and compare the same linear functional in both coordinates. Explicitly exclude origin changes which fail that condition, including absent lower-order terms and products before their factors. Include the example above as a negative test.

This is a blocker for the claim, not a reason to abandon QR. The restricted claim is useful and the factors-first calculation supports it.

## M1 — A tied tree split defeats even the restricted numerical promise

**Major · §§1, 2a.3, 4 · `plans/rows/X356/plan.md:30,92,105` · Confidence high**

The plan recognizes tied gains but leaves the numerical promise intact and deliberately tests continuous indices. The failure can be much larger than the floating-point perturbation.

Take three sites with probabilities \(1/4,1/3,1/2\), 200, 120 and 64 rows, and 40 treated rows at each. The modifier is balanced at \(-1,+1\) within each arm and site. Use a constant initial prediction of \(1/2\) and the residuals below. These are valid bounded outcomes. Both score equations (8) are exactly zero.

The treated modifier-weighted target has site means \((-7,2,11)/32\). A depth-one least-squares tree has two equal-gain splits. Every index is observed in the training arm, so the nearest-index safeguard does nothing.

```python
import sys,numpy as np
sys.path.append("plans/rows/X356/evidence/after-X359")
from basis import gs
from sklearn.tree import DecisionTreeRegressor
g=np.repeat([.25,1/3,.5],[200,120,64])
a=np.concatenate([np.arange(n)<40 for n in [200,120,64]])
v=(-1.)**np.arange(len(g))
r=a*v*np.repeat([-7,2,11],[200,120,64])/32
def run(h,i,qr):
    X=np.c_[np.ones(len(v)),v+h][i]
    T=gs(X,np.ones(len(v))) if qr else np.eye(2)
    Z=X@T
    if qr==2: Z=np.round(Z,10)
    D=g[i,None]
    def fit(y):
        j=a[i]
        return DecisionTreeRegressor(
            max_depth=1,min_samples_leaf=40,random_state=0
        ).fit(D[j],y[j]).predict(D)
    U=np.column_stack(
        [fit(z*r[i]) for z in Z.T]
    )@np.linalg.inv(T)
    c=(U[:,1]-h*U[:,0])*(a[i]/g[i]-1)
    d=v[i]*r[i]/g[i]-c
    return np.array([-c.mean(),d.std(ddof=1)/len(v)**.5])
print((v*r/g).sum(),(r/g).sum())
for qr in [0,1,2]:
    R=np.random.default_rng(356)
    p=[R.permutation(len(v)) for _ in range(20)]
    b=np.array([[run(h,i,qr) for h in [0,98.2]] for i in p])
    j=np.abs(np.diff(b[:,:,0],axis=1)).ravel()/b[:,0,1]
    print(qr,(j>1e-6).sum(),j.max().round(4),
          b[j.argmax()].round(6))
```

Output:

```text
0.0 0.0
0 10 0.677 [[-0.03125   0.012982]
 [-0.022461  0.014277]]
1 7 0.677 [[-0.03125   0.012982]
 [-0.022461  0.014277]]
2 0 0.0 [[-0.03125   0.012982]
 [-0.03125   0.012982]]
```

The first two columns of each small matrix are the corrected slope and its ordinary empirical SE. The numerator of the comparison changes by 0.008789. The corresponding illustrative upper Wald limits are approximately \(-0.0058\) and \(+0.0055\).

This is a deliberately tied design. Seven failures in 20 row permutations measure sensitivity **conditional on that tie**, not its prevalence among patients. The existing continuous-index evidence reports zero failures in 800 tree fits. Both observations matter. A trial with a handful of assignment probabilities is an ordinary use of declared probabilities, although exact equal gains are less common.

Rounding to ten decimal places removes this particular discrepancy. I would **not** add rounding to the estimator on that evidence. Rounding has discontinuities of its own and changes the linear mapping.

**Smallest fix.** Qualify the numerical promise for discontinuous learner decisions, including equal and nearly equal split gains. Retain the continuous-index regression test, add this deliberately tied case, and document that an individually large difference can result. Apply the same qualification to negative units. Antisymmetry in exact arithmetic cannot guarantee identical floating-point decisions.

## M2 — The shared-transform inference argument needs one more step

**Major · §2 · `plans/rows/X356/plan.md:41-42`; `plans/rows/X359/plan.md:66-70` · Confidence high**

The old B4's random eigenvector and equation (10) problems are gone on the declared-probability route. The new argument still conflates a population identity with a held-out empirical-process bound.

Write \(t=(T,\epsilon_8)\), let \(t_0\) be the limiting shared vector, and let \(q_{-k,t}\) denote a reduction trained outside fold \(k\). For the usual cross-fitting proof one must control, for each arm and fold,

\[
\frac{1}{\sqrt n}\sum_{i\in k}
 w_i\frac{1\{A_i=a\}-g_a(W_i)}{g_a(W_i)}
 \{q_{-k,\hat t}(W_i)-q_{-k,t_0}(W_i)\}.
\]

For a fixed \(t\), the conditional-mean identity is correct. For \(\hat t\) learned using the validation observations, the summands are no longer automatically conditionally independent given the training rows.

The stated stability assumption supplies a vanishing population \(L_2\) distance. A direct Cauchy–Schwarz bound on the display is of order \(\sqrt n\) times the empirical \(L_2\) distance. Even a distance of \(n^{-1/4}\) satisfies the stated convergence but gives a bound of order \(n^{1/4}\). A vanishing bound needs additional reasoning.

There is a particularly simple way to supply it for the new transform under familiar assumptions. Freeze \(\epsilon_8\), condition on the training observations and all the validation covariates and exogenous weights, and assume independent assignments conditional on those variables. The QR transform is then fixed. With probabilities bounded away from zero, the conditional variance is bounded by

\[
\frac{K}{n}\sum_{i\in k}
 w_i^2\{q_{-k,\hat T}(W_i)-q_{-k,T_0}(W_i)\}^2.
\]

Convergence of **this empirical quantity** is sufficient. Independent clusters require the analogous bound on cluster sums. A declaration for the weighted law alone does not necessarily imply the stronger conditional-on-weight assignment assumption.

The shared targeting coefficients still need X359's own justification. They depend on outcomes and assignments, so the conditioning argument for \(T\) alone cannot justify them. A local stochastic-equicontinuity condition on the composite fitted functions would cover both vectors. An appropriate uniform stability or smooth expansion can also do the job.

**Smallest fix.** State the empirical-process condition explicitly, or give the conditional variance argument with its additional hypotheses and a separate condition for the globally fitted targeting coefficients. Say which argument applies to pooled reductions, foldwise reductions and clustered data. X359 already excludes a general flexible-learner justification for pooled training at `plans/rows/X359/plan.md:138`.

For a fixed linear smoother with common design and fitting weights, the transform cancels algebraically, so no additional inference argument is needed on that route. This protects the most important registered evidence. I found no numerical evidence of a new general coverage failure from QR itself.

## M3 — The old score-check problem is still reachable

**Major · §§2a.2, 4 · `plans/rows/X356/plan.md:79-87,105`; `tmle/src/cleverly/validation/score.py:172-173,675-700` · Confidence high**

The first-round check says M3 went away with the alternation. The absolute score comparison remains in ordinary TMLE targeting, which X359 explicitly reuses for the corrected form.

At the default relative stopping rule the diagnostic compares a raw maximum score, multiplied by the outcome span, with

\[
10^{-3}\max_j(\mathrm{SE}_j)/\sqrt n.
\]

A change of modifier unit multiplies a score column and divides the corresponding slope SE. The comparison is not invariant. When all residual scores are tiny, both codings pass. A capped fit need not do that.

Here is an actual library calculation with declared probabilities and primary predictions independent of the modifier coding. `guard=()` isolates the targeting route which X359 retains.

```python
import numpy as np,pandas as pd,warnings
from sklearn.dummy import DummyRegressor
from cleverly.estimators import DRTMLE
from cleverly.effect_modification import EffectModification
from cleverly.bases import Linear,Modifiers
from cleverly.validation import score_check
warnings.simplefilter("ignore")
for tol in [1,20]:
    rows=[]
    for seed in range(10):
        rng=np.random.default_rng(seed)
        v,a,e=rng.normal(size=(3,600))
        a=(a>0)*1.
        y=a*(1+v)+e
        vals=[]
        for s in [1,.001,.0001]:
            x=DRTMLE(
                guard=(),outcome_learner=DummyRegressor(),
                cross_fit=False,simultaneous=False,
                random_state=0,max_iter=tol,step_bound=.5,
                effect_modification=EffectModification(
                    Linear(["V"]),Modifiers(["V"]),"difference")
            ).fit(
                pd.DataFrame(dict(Y=y,A=a,V=s*v)),
                outcome="Y",treatment="A",covariates=["V"],
                treatment_probabilities=np.full(600,.5)
            ).single()
            z=score_check(x).rows[0]
            vals.append(round(float(z.score/z.threshold),6))
        rows.append(vals)
    print(tol,rows[0],(np.array(rows)<=1).sum(0))
```

Output:

```text
1 [742.996619, 0.742997, 0.0743] [ 0  9 10]
20 [8e-06, 0.0, 0.0] [10 10 10]
```

With one iteration and a step bound, nine of ten ordinary Gaussian datasets change the first score-check decision at the plan's own unit of \(1/1000\). With 20 iterations all ten pass in every coding. This is a nondefault cap, not evidence that nine in ten default fits fail.

The current comparison is independent of the reduction mapping. Changing only `fit_reduced` cannot repair it. The exact guarded proportion after X359 cannot be measured here because its corrected SEs have yet to be implemented.

**Smallest fix.** Restrict the exact pass-decision test to converged fixtures with a margin from the threshold. Add a capped fixture and document the diagnostic limitation. If the intention is universal invariance of the diagnostic, that needs a separate change to the score statistic and its reference scale. Preserve the existing warning and withholding behavior.

## M4 — The estimated-mechanism equivalence overstates what X359's span operation preserves

**Major · §§1, 2, 4 · `plans/rows/X356/plan.md:35,44,105`; `plans/rows/X359/plan.md:100,194` · Confidence high**

Two statements need narrowing.

**Consistency.** Linearity of conditional expectation establishes the identity between the *population targets* in the two bases. It does not establish that the actual learner is consistent in both. For example, a learner restricted to monotone increasing functions can consistently estimate two increasing conditional means \(x\) and \(2x\). Subtracting three times the first from the second produces \(-x\), outside that class. On a uniform index in \([0,1]\), the best increasing least-squares approximation to \(-x\) is the constant \(-1/2\), with squared error \(1/12\).

That distinction is relevant because §4 expressly admits shape-constrained learners.

**Numerical span.** X359 retains singular directions above \(10^{-9}\) of the largest after individually normalizing columns. An invertible triangular recoding preserves mathematical span but need not preserve this numerical rank.

For example, take two orthogonal directions and let the reduced solve's columns, expressed in those directions, be

\[
L=\begin{pmatrix}1&0\\0&10^{-8}\end{pmatrix},
\qquad
L'=\begin{pmatrix}1&98.2\\0&10^{-8}\end{pmatrix}.
\]

The transformation is exactly the permitted positive-diagonal origin shift. The calculated singular values after the prescribed normalization are

| Columns | Singular values | Ratio | Rank kept |
|---|---|---:|---:|
| \(L\) | \(1,1\) | 1 | 2 |
| \(L'\) | \(1.41421356,7.20068005\,10^{-11}\) | \(5.09165\,10^{-11}\) | 1 |

An original projection design with a standardized modifier shifted by 98.2 can still pass the projection rank check. That check cannot guarantee the condition of the fitted reduced-regression columns. Nearly constant reductions and nearly redundant equations are precisely among the cases X359 is addressing.

This counterexample concerns X359's thresholded solve, not QR accuracy. I have not shown how frequently a material point discrepancy results under ordinary full fits. X359 explicitly accepts the loss of very thin directions. The problem here is claiming invariance across that operation.

**Smallest fix.** Require consistency for the transformed targets, or specify a learner class with the necessary closure property. Qualify the estimated-form equivalence by stable numerical rank and solver decisions. Add a test at the two sides of the numerical rank threshold. If full invariance there is required, form the numerical span in canonical coordinates before reporting scores in original coordinates. The example then keeps rank 2 in both codings.

The interval remains withheld on this route as planned.

## m1 — The strongest feasibility numbers need a scale and admission check

**Minor · §2a.1 · `plans/rows/X356/plan.md:57-73`; `plans/rows/X356/evidence/after-X359/after359.py:23-24,30-44`; `tmle/src/cleverly/msm.py:185,235-239` · Confidence medium**

The summary numbers are largely transcribed correctly. In particular, `results.txt:36-47,136-141` gives the following for `two`, continuous, 1,000 rows.

| Reduction | Centred spread | °F spread | QR spread | °F SE/spread |
|---|---:|---:|---:|---:|
| Tree | 0.973 approximately | 2.471 | 0.973 | 0.507 |
| Boosting | 0.954 | 3.472 | 0.954 | 1.031 |

The boosting width ratio calculated from those figures is

\[
\frac{3.472(1.031)}{0.954(0.943)}=3.979.
\]

The reported 2.2-SE median displacement, 48-SE tree maximum and five-fold deterioration agree with the supplied tables. The harm is real in the prototype.

My reservation is that `CODE` uses slopes of **0.09** and **0.4** to obtain the advertised SDs of 0.9 and 4. That requires an incoming modifier SD of 10. The `two` branch bypasses the age-origin adjustment, and the allowed files do not establish its incoming SD. `after359.py` also solves the projection in the original well-conditioned coordinates and does not call the shipped rank check for each recoding.

For a simple intercept and modifier, I calculated the following from the population Gram matrix:

| Mean | SD | Mean/SD | Reciprocal condition |
|---:|---:|---:|---:|
| 98.2 | 0.09 | 1,091.1 | \(8.709\,10^{-11}\) |
| 98.2 | 0.9 | 109.1 | \(8.707\,10^{-9}\) |
| 140 | 0.4 | 350 | \(4.164\,10^{-10}\) |
| 140 | 4 | 35 | \(4.158\,10^{-8}\) |

The first is below today's \(10^{-10}\) cutoff. I could not establish which row applies to `two` without opening the unlisted X359 evidence modules. I therefore do not claim that the 3.47 figure is wrong.

**Smallest fix.** Print the actual mean, SD, weighted reciprocal condition, and number of admitted fits for each law and coding. Set the recoding from the intended incoming scale explicitly. Retain the `score` results as independent evidence that the issue reaches realistic admitted designs.

Also replace “It does not fade with the sample” with the observed comparison at 1,000 and 4,000 rows. Two sample sizes do not establish an asymptotic claim.

## m2 — The route inventory misses several readers and boundary cases

**Minor · §§2a.2, 3, 4, 6 · `plans/rows/X356/plan.md:75-87,98-111,123` · Confidence high**

The production entry point is correctly identified. I found no second library call to `fit_reduced` supplying an alternative production basis. The following routes or cases are absent from the proposed test inventory.

| Missing case | Source | What to verify |
|---|---|---|
| Partial family refits and carried families | `tmle/src/cleverly/estimators/reduced.py:653-698,889-895`; `estimators/drtmle.py:1461-1488` | Transform only fresh `qr` and `gr2`. Never remap a carried family or `gr1`. |
| Direct low-level calls | `tmle/src/cleverly/estimators/reduced.py:641-652`; `tests/unit/test_reduced_projection.py:73-96,241` | Handle singular, zero-length and over-wide supplied bases explicitly. These calls do not necessarily pass through `EffectModificationSet.evaluate`. |
| Repeated omitted-variable bound | `tmle/src/cleverly/sensitivity/omitted_variable.py:1479-1548` | Each draw is retargeted and its point compared with the stored value at `rtol=1e-9, atol=1e-12`. This reader does more than consume the returned set. |
| Learner assessment with frozen folds and seeds | `tmle/src/cleverly/validation/_learner_assessment.py:689-723` | Refit the same design and recover the same reduction predictions. |
| Refutation refits | `tmle/src/cleverly/validation/refute.py:6891-6893,7173-7197` | Recompute the transform on replacement or subset data, including frozen splits. |
| Empty deciding cells and single-valued outcomes | `tmle/src/cleverly/inference/influence.py:7437-7467` | Preserve the withholding status for the same estimable contrast. Exercise recodings which move that status between individual coordinates. |
| Capped or otherwise unconverged fits | `tmle/src/cleverly/fluctuation/iterative.py:1065-1116` | Preserve the exit and warnings. See M3. |
| Declared guard containing only `"g"` | `plans/rows/X359/plan.md:35-38` | Verify no transform or reduction learner runs when the guard in force is empty. |
| Missing treatment | `tmle/src/cleverly/estimators/drtmle.py:445-454` | Include alongside missing outcomes in the refusal list. |

The map-back detail also deserves an explicit test. With the constant declared last, `basis.py:3-6` returns a **row-permuted triangular transform**. A direct triangular solve on that full matrix is incorrect. For example, an already orthonormal design ordered as \((V,1)\) has transform \(\left(\begin{smallmatrix}0&1\\1&0\end{smallmatrix}\right)\), with zero diagonal. The implementation must retain the permutation and restore the original order after multiplication by the triangular factor.

I found no demonstrated production crash from these omissions because the implementation does not yet exist.

**Smallest fix.** Add the missing cases to the route matrix, including an end-to-end constant-last map-back test. Specify the permutation in the transform's return contract.

## m3 — The study probe and early stop need sharper interpretations

**Minor · §§2a.4, 5, 8 · `plans/rows/X356/plan.md:94,115-119,131` · Confidence high**

The proposed probe is a reasonable *compatibility* check. It cannot independently validate the new nonlinear estimator.

For a common fixed linear smoother \(S\), with target matrix \(Y\),

\[
S(YT)T^{-1}=S(Y).
\]

Consequently, leaving the old targets in place altogether passes a perfectly executed compatibility probe on the registered linear reductions. Doubling the reported SE checks the comparison machinery but cannot distinguish that mutation.

The same cancellation also explains why the probe should pass when the implementation is correct. This is useful evidence. It just answers a narrower question than the coding test.

The early stopping rule has a separate ambiguity. The ten seeds, law, outcome type, folds, tree settings and aggregation of “within 0.1” are not fixed. The supplied in-sample `two` tree median move at °F is **0.048 SE** despite the maximum of 48 SE. A median-based reading would close the row on the very evidence used to justify it.

For illustration, if large errors occur on 5% of independent draws, ten draws have probability \(0.95^{10}=0.599\) of missing every one. Even at 10%, that probability is 0.349. The evidence does not supply the relevant exceedance frequency.

**Smallest fix.**

- Freeze a reproducible admitted nonlinear witness for the first red test, including its seed and minimum pre-change discrepancy. Prefer a boosting witness as well as a tree witness.
- Require removal of the QR call to fail that test on the post-X359 baseline.
- Keep the paired study probe, and mutate a coefficient and plug-in SE in addition to the reported SE. Define missing/withheld values, nonfinite results, zero denominators and the complete expected cell set.
- Treat a nonlinear witness which fails to reproduce as a reason to check the fixture and post-X359 behavior before closing the row.

The proposed probe is substantially better than the rev 3 evidence gate. I have not demonstrated a registered cell which would incorrectly pass or fail the revised comparator.

## What I checked and found sound

### Round-one disposition

| Previous finding | Round-two assessment |
|---|---|
| B1, random axes at ties | **Closed for the transform.** No eigenspace selection remains. Tree decision ties are a separate issue, M1. |
| B2, target sign | **Closed in principle.** The explicit antisymmetry condition is appropriate, subject to the numerical qualification. |
| B3, repeated medians | **Closed as scoped.** Per-split invariance and the warning about coordinatewise medians are appropriate. |
| B4, random rotation and inference | **Partly closed.** The original selection mechanism is gone. The residual shared-vector proof gap is M2. |
| B5, weighted targeting | **Closed for the proposed change.** The transform no longer changes the targeting design. |
| M1, raw rank and normal equations | **Scoped out for rejected designs.** The separate numerical-rank issue in the estimated form remains, M4. |
| M2, rounding the canonical transform | **Closed.** No rounding step is proposed. |
| M3, score decisions | **Still reachable**, M3 above. |
| M4, 45-degree rotation test | **Closed.** No such invariance is claimed. |
| M5, evidence gate | **Largely closed.** See m3 for the remaining limits. |
| Minor, covariance mapping | **Closed.** No fitted targeting coefficients or their covariance are transformed. |

### Mathematical construction and feasibility

**No finding** on the exact positive-triangular QR identity. With the constant first and full weighted rank, the positive-diagonal QR factor is unique. The initial column normalization does not invalidate that argument when its scaling is included in the transform. Zero-weight rows can be evaluated without division by their weights.

**No finding** on the declared-form estimand or the sign of the correction. For a fixed fitted function and correct declared probabilities, \(P_0C=0\). The corrected coefficient and curve in X359 have the correct common projection matrix and correction sign. The adjustment must use the corrected coefficient in the plug-in residual, as X359 specifies.

**No finding** on the need for an additional critical value or degrees-of-freedom adjustment just because QR was introduced. X359 retains the original influence-curve, leverage and clustering machinery. For example, `tmle/src/cleverly/inference/cluster.py:2518-2570` gives 10 reference degrees of freedom at 12 equally sized clusters, with \(t_{0.975,10}=2.228139\), and a normal reference at 40 equal clusters. The prototype's use of 1.96 is suitable for its illustrative independent-row calculations. It cannot establish the actual clustered or leverage-adjusted coverage.

**No finding** on feasibility in the sense of an impossible statistical target. X356 primarily seeks coding invariance. It does not need to outperform an oracle in efficiency.

For comparison, in the two-arm, equal-weight independent-row case, the truth-informed correction using the same assignment safeguard is the conditional projection of the original curve on the allowed mechanism-score space. If \(D\) is the original curve and \(C_*\) that projection, then

\[
\operatorname{Var}(D-C_*)=
\operatorname{Var}(D)-\operatorname{Var}(C_*).
\]

The uncorrected TMLE, which sets \(C=0\), already has relative spread 1 by construction. The proposed tree result of 0.973 requires a variance reduction of about 5.3% relative to that benchmark. The boosting result of 0.954 requires about 9.0%. Neither conflicts with the oracle bound. The much larger apparent gain over the badly coded tree fit is a factor of \(2.471/0.973=2.54\) in spread, predominantly recovery of avoidable coding harm.

I could not calculate a law-specific oracle spread from the permitted material. I would not claim the observed method attained an oracle bound.

### Simpler repair

For the single-modifier designs driving the early challenge, weighted centering and scaling is exactly the proposed constant-first QR construction, up to the representation of the constant. That simpler calculation should do just as well there.

For several terms, independent column centering and scaling does not remove a lower-order contribution introduced by shifting a product. The three-arm witness shows why declared-order residualization is useful. Sequential weighted residualization with normalization is algebraically equivalent to QR, and offers no evident implementation advantage over a stable QR factorization.

**No finding** that the row needs a more elaborate canonicalization, rotation, sign-selection rule or learner-specific change.

### Remaining route checks

**No finding** of a separate production bypass for the in-sample, pooled, foldwise, multiarm, bootstrap, delete-cluster, replicate-weight, truncation-curve, simulated-confounding or ordinary retarget routes. They converge on the same reduction entry point or rebuild the fit. The foldwise training targets and prediction slabs have the expected separate term axes at `tmle/src/cleverly/estimators/reduced.py:808-859`.

The kept learner key is indeed an integer term index. Documenting its new interpretation is necessary. The returned `ReducedSet` and carried copies should remain in user coordinates.

The restrictions on strata, missing outcomes, log ratios, bivariate reductions, one-step and evaluation fits agree with the current projection refusal code. The plan correctly preserves `guard=()` and arm means outside its scope.

## What I could not check

- X359 and X356 have no implementation in the supplied library. I could not measure the final guarded labels, exits, leverage-adjusted intervals, correction records or actual paired study probe.
- The dependencies imported by `after359.py`, `gsinv.py` and `est356.py` include X359 evidence files outside the permitted reading list. I checked the supplied scripts and numerical summaries and performed independent calculations. I did not execute those multiprocessing studies.
- The lean checkout omits, among others, `tests/canonical/projection_methods/property-replicates.parquet`, `tests/canonical/projection_methods/replicates.parquet`, `tests/canonical/few_cluster_point_estimands/property-audit-rows.parquet`, `property-moments.parquet`, `pilot-cells.csv.gz` and `pilot-data-readings.csv.gz`. I could not verify replicate-level tails, admission rates, or reproduce the registered comparisons from those files.
- I ran no test suite or study, made no network requests, and changed no files. The request to leave files unchanged conflicts with creating `scratch/report.md`, so this final message is the complete report.