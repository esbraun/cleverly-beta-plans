**Verdict: amend then implement.** Dropping the trigger at 40 is right, and the reference holds its size on every unweighted design tried. One gap remains: sections 2 and 3 disagree on which degrees of freedom the Hotelling bound and the refusal read, and one reading makes the test useless or refused on the fits this row is for. The amendment is a few sentences and one test.

# X319 plan review 4

Plan rev 4 read at plans `8840da08`, code at cleverly-tmle `f82cf47f`. 2026-12-24. Counts: **0 blockers, 1 major, 5 minors, 0 nits**.

Scope: the diff from `398f0e02` and the sections it touched. Abbreviations are the plan's. New scripts are in the appendix; they ran beside copies of the pilot files with `OMP_NUM_THREADS=1`.

## Verified claims

| claim | verdict |
| --- | --- |
| size with thin terms 4.7% to 5.3% and 0.9% to 1.1%, chi-square 8.1% to 27.3% | reproduced (`joint.py thin`, 21 s) |
| size with 60 and 100 clusters 4.8% to 5.1%, chi-square 6.5% to 14.8% | reproduced (`joint.py dense`, 16 s): 0.0481 to 0.0503, and 0.0650 to 0.1475 |
| `dense_joint` in the pilot | the law in `laws2.py` is the plan's (60 clusters of 20, six dense terms). A new seed of 300 fits runs without a failure and rejects 0.050, against 0.083 by the chi-square. That is a check that it runs, not a reading |
| units below the 0.004 bound may enter by their expectation | right in effect. With every unit just below it (factor levels of 255 rows) the chi-square rejects 0.0514, 0.0532 and 0.0539 at 8, 20 and 30 terms (`bound.py`) |
| the p-value's Monte Carlo error is 0.4% to 4% near 0.05 | consistent: 0.6%, 1.5% and 3.0% on three designs (`mc.py`). Not further out: finding 4 |
| with unequal weights the reference is conservative | right in direction on seven dense weighted designs. The size stated is not the worst: finding 3 |
| the joint gate accepts 0.0318 to 0.0575 and passes above 0.99 from 0.034 to 0.055 | right |
| 16 cells of 60,000 fits, 180,000 dense, 170,000 reported, 27 coverage gates | right |
| the joint reference costs 30 CPU-hours | wrong: finding 2 |
| `type_i_error/heterogeneity__*` and `power/heterogeneity__*` are the other studies' joint cells | right: four cells, two terms, rows, n = 2,000 and 4,000. The gates are an upper end of at most 0.10 (now 0.055 and 0.056) and a lower end of at least 0.80 (now 0.912 and 0.907), so no verdict is near its edge |
| no other joint test of projection coefficients in `src` | right. The other chi-square readers are the SNMM's model check (`S:1618`, open question 2), survival PIT, arm-count tests and calibration |
| `E:2103`, `effect_curves.py:166`, `conditional-effects.md:15`, `:221`, `:919` | right |

## Major

### 1. The Hotelling bound and the refusal can read the thin coefficient's own df, and then the test has no size or is refused

Section 2 says a fit under 40 clusters takes "today's Hotelling" p-value as a lower bound and that "its refusal for more terms than df stays". It does not say on which df. Section 3 says the refusal names "which coefficient sets it", so there a coefficient sets the df.

Today's code reads the smallest `reference_df` stamped on the tested coefficients, for the refusal and for the F (`heterogeneity_test` in `effect_curves.py`, `stamped` and `reference_df`). Today that is the fit's J - 2. After this row it is not: section 3 passes `deciding_df` to `ClusterReference`, which stamps the smaller of `d_e` and the fit's df (`I:688`, its docstring). So an implementation that keeps the lines the plan says stay will read `d_e`:

| clusters | tested terms | least `d_e` | chi-square | Hotelling on J - 2 | Hotelling on the least `d_e` |
| --- | --- | --- | --- | --- | --- |
| 24 | 4 dense | 18.4 | 0.133 | 0.053 | 0.041 |
| 24 | 2, one on five clusters | 6.8 | 0.099 | 0.067 | 0.017 |
| 24 | 4, one on five clusters | 7.1 | 0.146 | 0.062 | 0.0006 |
| 30 | 5, one on five clusters | 6.2 | 0.158 | 0.067 | 0.0000 |
| 38 | 6, one on five clusters | 5.7 | 0.160 | 0.070 | refused |

(`few.py`: rejection at 0.05 under the reference's own law, whose size is 0.05 by construction.) Section 2 rejects this same rule, "one at the smallest `d_e`", for the fits above 40 clusters.

At 40 clusters or more the same guard refuses `packed_joint`, with six terms and a `d` near 4. The study would show that. Under 40 clusters nothing would: section 4 has no joint test there, and the study has no such cell. A dense few-cluster user is affected too, because `d_e` is below J - 2 on ordinary designs.

*Fix.* Say in section 2 that the Hotelling bound and the refusal read the *fit's* df (effective clusters less 2, the smallest over repeats, before any `d_e`), only below 40 effective clusters, and that no `d_e` enters the joint test except through `Gamma_g` and the withholding below three. Remove "says which coefficient sets it" from section 3, and name where the fit's df is read, since the stamp no longer holds it. `HeterogeneityTest.reference_df` then holds that df or `None`.
Add to section 4 exact designs with 24 and 38 clusters, dense and with one thin term, at 4 to 6 terms: size at most the level plus error, and *not below 0.03*. The mutation that reads the stamped df must fail. Add that a fit of 200 clusters with six tested terms and one `d_e` of 4 gives a p-value and no refusal.

## Minors

2. *Cost.* "A test takes 0.03 to 1.5 CPU-seconds" and "0.3 to 0.6 in the four cells" are low (`cost.py`, alone on the machine):

   | design | units drawn | CPU-seconds | peak memory of the process |
   | --- | --- | --- | --- |
   | `dense_joint` | 60 | 0.48 | 127 MB |
   | `packed` | 130 | 0.59 | 127 MB |
   | `packed_joint` | 200 | 1.43 | 134 MB |
   | `rows_difference` | 30 | 0.12 | 134 MB |
   | 2,000 rows, 8 terms | 849 | 1.80 | 190 MB |
   | 2,000 rows, 15 terms | 1,841 | 9.19 | 351 MB |
   | 5,000 rows, 20 terms | 2,302 | 17.0 | 508 MB |

   The four cells need 2.62 x 60,000 / 3,600 = 44 CPU-hours and not 30, so the study is about 94. A repeated fit multiplies a test by its splits: 11 splits of the last design take 3 minutes. Correct the figures, put the draw block (draws x units x terms) in the `_memory.py` row, which names only the pieces and per-unit blocks, and size the block by bytes rather than 250 draws. Review 3 asked for the memory and rev 4 does not have it.
3. *Weights on dense fits.* The limit is stated from two thin designs (3.8% and 1.5%), but rev 4 now sends every dense weighted fit to this reference. On dense clustered designs it rejects, at 0.05 (`w.py`): 0.046 and 0.024 with row weights of log SD 0.5 and 1 (60 clusters, 5 terms), 0.033 with cluster-level weights of log SD 0.5 (60 clusters, 8 terms), and 0.022 at log SD 1 (60 clusters with 5 terms, 100 with 8). The chi-square rejects 0.111 to 0.227 there, so the new reference is still the better one, but a user of cluster-level weights loses power. State the dense range in the docs, and make one of the weighted test designs dense with cluster-level weights.
4. *Small p-values.* With a term on four rows, the relative Monte Carlo error is 11% and 17% at p = 0.001 and 89% and 209% at p = 0.00001 (`mc.py`: 2 terms at 20,000 matrices, and 8 terms at 5,000). There the mean rests on a few draws of `S`, so a single run is usually too small. "It has no floor" is therefore not an advantage in the tail. On a dense design the error is 2% at 0.00001. Compute the error of the mean beside the p-value (blocks of draws give it) and report the p-value as below a bound, or draw more, where that error exceeds a stated share such as 20%. The docs say what is resolved.
5. *"Equals today's to the bit" and the margin.* Section 4 asks that the test "equals today's to the bit where no unit is above the bound", and section 2 that such fits "keep today's value". The covariance in `T^2` is the corrected one, so the statistic itself moves by `O(p/n)` and that test would fail against the base. Say that the p-value equals `chi2.sf` of the same statistic, and that "never below today's" means the chi-square or Hotelling reading of the same corrected statistic.
   The plan's formula also reads `T^2` alone. Under a declared stopping rule the shipped test reads `max(0, sqrt(T) - m)^2` (`residual_margin`, `point-treatment-tmle.md:1047`). State that the reference reads that value, with a case in `test_rule_widened_interval.py`.
6. *Code and docs entries.* Section 6 says the only new field is `ParameterEstimate.deciding_df`. `HeterogeneityTest.reference` and `.deciding_units` are new public fields too. Section 7 names lines 15, 221 and 919 of `conditional-effects.md`, but line 217 states the chi-square and line 650 the repeated fit's reading, which now takes the largest p-value over the draws. The docstring of `TMLEResult.heterogeneity_test` (`E:2068`) and `docs/user-guide/conditional-effects.md:113` state the old reference as well; the page is listed and the docstring is not.
   `test_a_many_cluster_heterogeneity_test_keeps_the_chi_square` (`tests/unit/test_conditional_contrast.py:564`) asserts the rule this row removes. Name it as changed.

## Review 3's findings

| finding | state |
| --- | --- |
| 1 trigger at 40 | fixed for 40 clusters and more. Below 40, finding 1 above |
| 2 weighted rows | fixed for thin designs. Dense ones: finding 3 |
| 3 cost and the Cholesky failure | the semidefinite root is fixed and tested. The figures and the memory are not: finding 2 |
| 4 joint control and the gate figure | fixed. The control has power near 1 at the pilot's 0.097 to 0.135 |
| 5 what the test reports | fixed in section 3. Two omissions: finding 6 |

## Checks

| check | result |
| --- | --- |
| 1 code claims | finding 1. No other finding on a changed citation |
| 2 theory | finding 1. Rev 4 does not change the estimand, curve, remainder or correction |
| 3 sources | not touched |
| 4 scope | no finding |
| 5 tests | findings 1, 3 and 5 |
| 6, 12 study | finding 2. `dense_joint` separates the rule from the chi-square, its gate and control are powered, and the red reading names it. The other studies' joint cells are safe |
| 7 plots and assessment | finding 6 |
| 8, 13 docs and code entries | finding 6 |
| 9 open questions | both answers stand. The addition on the SNMM's model check is right |
| 10 nuisances | not touched: no learner is added or read |
| 11 joint test | findings 1 to 5. An unweighted dense user of 40 clusters or more loses only time, and gains the right size |

## Appendix: scripts

`w.py`, `cost.py`, `mc.py`, `bound.py`, `few.py`, in this order, with their output.

```python
import numpy as np,sys,joint
rng=np.random.default_rng(5)
def run(J,m,q,sd,kind):
    n=J*m; g=np.repeat(np.arange(J),m); X=rng.normal(size=(n,q))+rng.normal(size=(J,q))[g]
    w=np.exp(sd*rng.normal(size=J))[g] if kind=="cluster" else np.exp(sd*rng.normal(size=n)) if kind=="row" else np.exp(sd*X[:,0]) if kind=="x" else np.exp(-sd*np.abs(X[:,0])*1.0)
    joint.size(X,g,w,R=10000,name=f"{J} clusters of {m}, terms {q}, {kind} weights {sd}")
for a in ((60,4,5,.5,"row"),(60,4,5,1.,"row"),(60,4,8,.5,"cluster"),(60,4,5,1.,"cluster"),(60,4,5,.5,"x"),(60,4,5,.7,"inv"),(100,4,8,1.,"cluster")): run(*a)
```

```python
import numpy as np,time,joint,resource
rng=np.random.default_rng(0)
def G(X,g=None):
    L=np.linalg.cholesky(X.T@X); Z=np.linalg.solve(L,X.T).T; H=np.einsum('ip,iq->ipq',Z,Z)
    if g is not None: O=np.zeros((g.max()+1,)+H.shape[1:]); np.add.at(O,g,H); H=O
    return H
def rows(n,q,thin=0):
    X=rng.normal(size=(n,q)); 
    if thin: X[:,0]=0; X[:thin,0]=1
    return X
c=np.arange(2000)//10
cases=[("dense_joint 60cl q6",G(rng.normal(size=(1200,6)),np.arange(1200)//20)),("packed 200cl q2",G(rows(2000,2,44),c)),("packed_joint 200cl q6",G(rows(2000,6,44),c)),("rows_difference q2",G(np.c_[rows(2000,1,30),rng.uniform(-1,1,2000)])),
("rows n1000 q8",G(rows(1000,8))),("rows n2000 q8",G(rows(2000,8))),("rows n4000 q8",G(rows(4000,8))),("rows n2000 q15",G(rows(2000,15))),("rows n5000 q20",G(rows(5000,20))),("1000 clusters q12",G(rows(5000,12),np.arange(5000)//5))]
for l,H in (cases if __name__=="__main__" else []):
    t=time.process_time(); f=joint.reference(H); t=time.process_time()-t
    print(l,"units drawn",int((np.trace(H,axis1=1,axis2=2)>4e-3).sum()),"CPU %.2f"%t,"peak MB %d"%(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024),flush=True)
```

```python
import numpy as np,joint; from scipy import stats; from cost import G,rows
rng=np.random.default_rng(1)
def rep(l,H,R=12):
    q=H.shape[1]; F=[joint.reference(H,seed=s) for s in range(R)]; big=np.concatenate(F)
    for a in (.05,.001,1e-5):
        t=joint.crit(big,q,a); p=np.array([np.mean(stats.chi2.sf(t/f,q)) for f in F]); print(l,"p",a,"chi2 p %.2g"%stats.chi2.sf(t,q),"rel MC SE %.3f"%(p.std(ddof=1)/p.mean()),flush=True)
rep("rows n400 q2 thin4",G(rows(400,2,4)))
rep("rows n1000 q8 thin4",G(rows(1000,8,4)),6)
rep("rows n1000 q8",G(rows(1000,8)),6)
```

```python
# factor with L levels of m rows, one-way layout: every unit below the bound, so the reference is the chi-square
import numpy as np; from scipy import stats
rng=np.random.default_rng(2)
for L,m in ((9,255),(21,255),(31,255)):
    R=200000; M=rng.normal(size=(R,L))/np.sqrt(m); s=rng.chisquare(m-1,size=(R,L))/(m-1)/m  # HC2-type unbiased
    w=1/s; mu=(w*M).sum(1)/w.sum(1); T=(w*(M-mu[:,None])**2).sum(1); q=L-1
    print(L,"levels of",m,"trace a row %.5f"%(1/m-1/(L*m)),"chi-square rejects %.4f, at 0.01 %.4f"%(np.mean(T>stats.chi2.ppf(.95,q)),np.mean(T>stats.chi2.ppf(.99,q))))
```

```python
# 24 clusters of 10, three dense terms and one thin term (rows in five clusters): Hotelling at J-2 or at the coefficient's d, the plan's reference
import numpy as np,joint; from scipy import stats
rng=np.random.default_rng(8)
def go(J,q,thin):
    m=10; n=J*m; g=np.repeat(np.arange(J),m); X=np.c_[np.ones(n),rng.normal(size=(n,q))]
    if thin: X[:,1]=0; X[:5*m,1]=1
    X=X-0; Q=X[:,1:]-X[:,1:].mean(0)  # intercept partialled out
    H=np.einsum('ip,iq->ipq',Q@np.linalg.inv(np.linalg.cholesky(Q.T@Q)).T,Q@np.linalg.inv(np.linalg.cholesky(Q.T@Q)).T); G=np.zeros((J,q,q)); np.add.at(G,g,H)
    f=joint.reference(G); c=joint.crit(f,q,.05); hot=lambda nu: nu*q/(nu-q+1)*stats.f.ppf(.95,q,nu-q+1) if nu>=q else np.inf
    # coefficient d
    B=np.linalg.inv(Q.T@Q); d=[]
    for j in range(q):
        s=np.array([((Q[g==k]@B[j])**2).sum() for k in range(J)]); p=s/s.sum(); cc=p**2/(1-p); d.append(1/((p**2).sum()+cc.sum()**2-(cc**2).sum()))
    # law: draw T^2 = chi2_q * f
    T=rng.chisquare(q,size=(400,f.size//100))
    ff=rng.choice(f,size=T.shape); T=T*ff
    print(J,"clusters q",q,"thin",thin,"min d %.1f"%min(d),"| size: chi2 %.3f, Hotelling J-2 %.3f, Hotelling at min d %.4f (refused if d<q: %s)"%(np.mean(T>stats.chi2.ppf(.95,q)),np.mean(T>hot(J-2)),np.mean(T>hot(min(d))),min(d)<q))
for a in ((24,2,1),(24,4,1),(30,5,1),(24,4,0),(38,6,1)): go(*a)
```

```text
w.py
60 clusters of 4, terms 5, row weights 0.5: reference 0.0457 and 0.0088 at 0.05 and 0.01, chi-square 0.1113 and 0.0402
60 clusters of 4, terms 5, row weights 1.0: reference 0.0241 and 0.0024 at 0.05 and 0.01, chi-square 0.1283 and 0.0504
60 clusters of 4, terms 8, cluster weights 0.5: reference 0.0330 and 0.0055 at 0.05 and 0.01, chi-square 0.2038 and 0.0930
60 clusters of 4, terms 5, cluster weights 1.0: reference 0.0217 and 0.0027 at 0.05 and 0.01, chi-square 0.2272 and 0.1118
60 clusters of 4, terms 5, x weights 0.5: reference 0.0326 and 0.0057 at 0.05 and 0.01, chi-square 0.1618 and 0.0717
60 clusters of 4, terms 5, inv weights 0.7: reference 0.0474 and 0.0088 at 0.05 and 0.01, chi-square 0.1058 and 0.0343
100 clusters of 4, terms 8, cluster weights 1.0: reference 0.0223 and 0.0028 at 0.05 and 0.01, chi-square 0.2010 and 0.0898

mc.py
rows n400 q2 thin4 p 0.05 chi2 p 0.0029 rel MC SE 0.015
rows n400 q2 thin4 p 0.001 chi2 p 1.7e-39 rel MC SE 0.107
rows n400 q2 thin4 p 1e-05 chi2 p 0 rel MC SE 0.885
rows n1000 q8 thin4 p 0.05 chi2 p 0.0092 rel MC SE 0.030
rows n1000 q8 thin4 p 0.001 chi2 p 1.4e-35 rel MC SE 0.165
rows n1000 q8 thin4 p 1e-05 chi2 p 0 rel MC SE 2.089
rows n1000 q8 p 0.05 chi2 p 0.043 rel MC SE 0.006
rows n1000 q8 p 0.001 chi2 p 0.00063 rel MC SE 0.012
rows n1000 q8 p 1e-05 chi2 p 3.8e-06 rel MC SE 0.019

bound.py
9 levels of 255 trace a row 0.00349 chi-square rejects 0.0514, at 0.01 0.0108
21 levels of 255 trace a row 0.00373 chi-square rejects 0.0532, at 0.01 0.0112
31 levels of 255 trace a row 0.00380 chi-square rejects 0.0539, at 0.01 0.0111

few.py
24 clusters q 2 thin 1 min d 6.8 | size: chi2 0.099, Hotelling J-2 0.067, Hotelling at min d 0.0171 (refused if d<q: False)
24 clusters q 4 thin 1 min d 7.1 | size: chi2 0.146, Hotelling J-2 0.062, Hotelling at min d 0.0006 (refused if d<q: False)
30 clusters q 5 thin 1 min d 6.2 | size: chi2 0.158, Hotelling J-2 0.067, Hotelling at min d 0.0000 (refused if d<q: False)
24 clusters q 4 thin 0 min d 18.4 | size: chi2 0.133, Hotelling J-2 0.053, Hotelling at min d 0.0414 (refused if d<q: False)
38 clusters q 6 thin 1 min d 5.7 | size: chi2 0.160, Hotelling J-2 0.070, Hotelling at min d 0.0000 (refused if d<q: True)
```

## Remediation, plan rev 5

| finding | verdict | what changed |
| --- | --- | --- |
| 1 | adopted | the refusal and the Hotelling bound read the design df, kept on the estimate as `design_df`, below 40 effective clusters only (sections 2 and 3). Size tests at 24 and 38 clusters with the stamped df as a mutation. The prototype rejects 4.9% to 5.4% there |
| 2 | adopted | cost 94 CPU-hours, the time of a test at many terms, and draw blocks sized by bytes and counted in `_memory.py` |
| 3 | adopted | the dense range is stated and a dense design with cluster-level weights is tested |
| 4 | adopted | the test computes its own Monte Carlo error, doubles its draws, and reports a bound where it cannot resolve the p-value |
| 5 | adopted | the test compares with `chi2.sf` of the same statistic, and the stopping-rule margin is in the formula |
| 6 | adopted | sections 4, 6 and 7 |
