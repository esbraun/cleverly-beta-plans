**Verdict: amend then implement.** Every fix of review 2 is in the plan and the joint reference itself is right. One gap remains: the rule for when that reference is used. It leaves the chi-square on clustered fits where it rejects a true null in 9% to 13% of samples. The amendment is one paragraph and needs no new law.

# X319 plan review 3

Plan rev 3 read at plans `398f0e02`, code at cleverly-tmle `f82cf47f`. 2026-12-24. Counts: **0 blockers, 1 major, 4 minors, 0 nits**.

Scope: the diff from `99f46958` and the sections it touched. Abbreviations are the plan's. Scripts are in the appendix, run with `/home/user/wt318/.venv/bin/python` and `OMP_NUM_THREADS=1` beside copies of the pilot files.

## Verified claims

| claim | verdict |
| --- | --- |
| in the reference's law `S` does not depend on `t` | right. `Cov(u_g - G_g t, t) = G_g - G_g = 0`, and all is normal |
| `P = E[P(chi2_q > T^2 / (w' S^-1 w))]` | right: the squared length of `t` is chi-square on q and independent of its direction and of `S` |
| at q = 1 with equal shares it is `d_e`'s t | right |
| units with a small trace enter `S` by their expectation; at most 500 q are left | right: the corrected total has variance `G_g`, and the traces sum to q |
| size at 2, 5 and 8 terms on equal weights | reproduced. The 0.058 at 8 terms is the noise of 2,000 draws: with 20,000 draws it is 0.049 and 0.052 (`w.py a`) |
| size on packed and unequal clusters, two thin features | 0.050, 0.053 and 0.054 at 0.05, and 0.010 to 0.013 at 0.01. With weights of log SD 0.75 it is 0.047 (`w.py b`) |
| the leading eigenvector finds a thin combination | right for one thin direction. Two tied ones give a mix with a larger `K_e` (9.8 for two of 5), where the coefficients' own `K_e` catch it. Moot after finding 1 |
| the binary variance scale of 1 | right. `rows_binary` at 30 rows covers 0.942 and 0.954 on 1,325 and 1,380 new fits, SE ratios 0.980 and 1.018 (`rb.py`) |
| one projection piece for all causes | right: the expected corrected variance of a contrast across causes equals the truth. Two separate pieces miss it by 0.2% to 0.3% on the test designs, so the exact test of section 4 can fail (`cause2.py`) |
| `score_assessment_support` and `ScoreAssessment.status` are the sites to change | right (`effect_curves.py:1417`, `:2202`, `:2269`). The unclustered path has no other place that withholds |
| `working_model_means` (`msm.py:2522`), its repeated form, `plotting/_curves.py:1921` | right, all three open there |
| no other reader reports an interval on a combination of projection coefficients | none found among the callers of `covariance`, `estimate_covariance`, `minimum_reference_df`, `smooth_contrast` and `median_derived`. `contrast()` of point coefficients is always `experimental` (`_support.py:548`), so it needs no kind rule |
| `support_dispositions.py:1646`, `support_cases.py:3351` | right |
| 27 coverage gates, 900,000 + 180,000 + 170,000 fits | right |
| the joint gate passes above 0.99 for true rates from 0.033 to 0.055 | 0.996 at 0.055. At 0.033 it is 0.947 (finding 4) |

## Major

### 1. The switch to the new joint reference is a rule for one coefficient, and the chi-square fails far above it

Section 2 uses the new reference only when a tested coefficient or the leading direction has a `K_e` that rounds below 40. "Otherwise the test is today's", which is the chi-square at 40 or more clusters.
The switch at 40 was chosen for one estimate, where the normal in place of a t on 39 df costs 0.007 of coverage. The error of the chi-square grows with the number of tested terms, because the smallest directions of `S` are the ones that inflate `T^2`.

*In the library.* Dense clustered fits, clusters of 20, normal modifiers with no effect on the contrast, five folds, a known propensity (`lib.py`). No fit had a coefficient or a leading direction below 39.5, so the plan's rule leaves the chi-square on all of them:

| clusters | terms | fits | shipped test | corrected covariance, chi-square (what the plan ships) | corrected covariance, plan's reference |
| --- | --- | --- | --- | --- | --- |
| 60 | 5 | 1,921 | 0.087 | 0.084 | 0.053 |
| 60 | 8 | 1,391 | 0.127 | 0.123 | 0.060 |

*On exact finite designs*, 10,000 samples each, corrected covariance, rejection at 0.05 (`t.py`):

| design | least `K_e` | terms | chi-square | plan's reference |
| --- | --- | --- | --- | --- |
| 50 clusters of 40 | 46 | 3, 5, 8 | 0.070, 0.088, 0.144 | 0.047, 0.048, 0.053 |
| 60 clusters of 40 | 56 | 3, 5, 8 | 0.069, 0.090, 0.120 | 0.052, 0.050, 0.050 |
| 100 clusters of 20 | 87 | 3, 5, 8 | 0.060, 0.070, 0.087 | 0.051, 0.051, 0.051 |
| 200 clusters of 10 | 155 | 3, 5, 8 | 0.052, 0.061, 0.072 | 0.047, 0.050, 0.053 |
| 64 clusters, balanced cluster-level terms | 64 | 3, 5, 8 | 0.080, 0.112, 0.185 | 0.053, 0.052, 0.052 |

At 0.01 the last row rejects 0.023, 0.041 and 0.087. Rows as units show the same with thin factors: 3 levels of 42 rows reject 0.068 (`w.py d`).

So the plan ships a reference that is right at every design tested, and does not use it where today's is wrong by up to a factor of three. A fit of 39 clusters reads the Hotelling law and one of 41 the chi-square.
No planned check can see this. The size test and the gates cover thin designs only, and the planned test that "the dense test is unchanged" would lock the defect in.

*Fix.* Drop the trigger at 40 for q of 2 or more: read every joint projection test against the reference of section 2. When no unit has a trace above the small-unit bound, `S` is its expectation and the reference *is* the chi-square, so dense row-level fits of ordinary size keep today's value with no draw. Keep q = 1 on the coefficient's own p-value, keep "never below today's p-value", and leave replicate-weight fits on their own reference, as section 1 says of their variances.
Add to the no-simulation-study size test 60 and 100 equal clusters with 3, 5 and 8 dense terms, where the chi-square must fail at 60. Replace "the dense test is unchanged" by "unchanged where no unit is above the bound". Report the joint test in one `dense_*` clustered cell with at least five terms. The base-against-head probe of the other studies then also reads `heterogeneity_test` wherever a gate uses it.

## Minors

2. *Weighted rows.* `(I - G_g)^(-1/2)` and the independence of `S` and `t` hold for equal weights. With unequal ones the real pull is not `G_g`, and the test is conservative: at 0.05 it rejects 0.037 (8 terms, four thin, log SD 0.5), 0.040 (2 terms, one thin, log SD 1) and 0.032 (5 terms, one thin, log SD 1), where the least `K_e` is 4.6, 4.5 and 5.0 (`w.py a`). The direction is safe and matches the coefficient's own interval (0.976 on weighted thin rows in the pilot).
Section 2 calls it the statistic's "own law" without this limit. State it in the text and the docs, and add one weighted design to the size test with the bound "at most the level, plus error". Drawing the pieces' scores and applying the actual `L` and `A` would be exact and is an option if the added code is small.
3. *Cost and one failure of the reference.* The plan takes 0.1 CPU-seconds a test. That is the time of the pilot's 2,000 draws. At the declared 20,000 it takes 0.81 on `packed`, 1.42 on `packed_joint` and 0.50 on `rows_difference` (`cost.py`), so the three cells need about 45 CPU-hours and not 5, and the study about 87 and not 47.
A user's unclustered fit of 4,000 rows with 8 terms takes 12.5 seconds. Correct the cost and the runner plan. Draw in fewer replicates, or raise the small-unit bound, if a check shows the p-value moves by less than its reported digits, and state the memory of a block in `_memory.py`.
Also, `joint.py` takes a Cholesky factor of the summed small units and fails when they do not span the tested terms: three factor levels of 42 rows and nothing dense raise "Matrix is not positive definite" (`w.py d` before the edit noted in the appendix). Use a semidefinite root, and test the case where every tested term is thin.
4. *The joint gate's control and one figure.* The control row asks that "today's interval fails the thin coverage gate" in every `packed*` cell, but `packed_joint` gates no coefficient, and no control is declared for the joint gate elsewhere. Declare it: on the same fits today's chi-square p-value fails the joint gate in `packed` and `packed_joint`, with its interval wholly above 0.05 (0.103 and 0.135 in the pilot).
The gate accepts readings from 0.0318 to 0.0575, so its pass probability is 0.947 at a true rate of 0.033, not above 0.99. The claim holds from 0.034. The predicted misses are not affected at the pilot's 0.047 to 0.051.
5. *What the test reports.* `HeterogeneityTest` holds `reference_df`, and `__str__` prints a chi-square or a Hotelling reference (`effect_curves.py`, above `:166`). Under the new reference neither text is true, and section 3 names no field for it. Add one, such as the reference's name and the least `K_e`, and print it.
The pages that describe the reference are not in section 7's list for this change: `conditional-effects.md:15`, `:221` and `:919`, `docs/user-guide/conditional-effects.md`, `docs/api/results-assessment.md`, and the two notebooks that call the test (`conditional-effects.ipynb`, `subgroup-effects.ipynb`).

## Review 2's findings

| finding | state |
| --- | --- |
| 1 joint reference | fixed in its law, q = 1 and repeats. Its trigger is finding 1 above |
| 2 score assessment and curve points | fixed, with tests that can fail |
| 3 `working_model_means` | fixed on both routes, with the plot |
| 4 support list | fixed: the point MSM rows are in, and the list is generated |
| 5 red-cell map | fixed |
| 6 coverage by label | fixed |
| 7 binary scale | fixed |
| 8 causes and blip nodes | fixed |

## Checks

| check | result |
| --- | --- |
| 1 code claims | no finding: every changed citation opens where the plan says |
| 2 theory | finding 1. No finding on the estimand, curve, remainder or correction, which rev 3 does not change |
| 3 sources | no finding: rev 3 adds none |
| 4 scope | no finding |
| 5 tests | findings 1, 2, 3 name the missing cases. The other new tests can fail |
| 6, 14 study | findings 3 and 4. `packed_joint` separates the rule from the chi-square and from a 0.064 test. The license limits are stated |
| 7 plots and assessment | finding 5 (the test's own report). Otherwise no finding |
| 8 docs | finding 5 |
| 9 open questions | both answers stand: no support row for a clustered projection, and the unclustered SNMM as its own row. Its model check reads the same kind of chi-square when its df is infinite (`S:1618`), which that row should look at |
| 10 nuisances | no finding. No learner is shipped or read |
| 11 joint test | findings 1, 2, 3 |
| 12 binary scale, one piece over causes | no finding |
| 13 support rule | no finding |

## Appendix: scripts

All ran in a directory with copies of `rows/X319/pilot/*.py`. For `t.py` the `1e-15` in `joint.py` was `1e-12`, to pass the Cholesky failure of finding 3.

`w.py`

```python
# size of plan's joint test on exact finite designs with one unit = one row or one cluster, piece = projection only,
# the plan's own root A=(V W^-1)^(1/2), normal errors from the working law. Tests all but the intercept.
import sys, time, numpy as np; from scipy import stats; import joint
def root(M):
    e,Q=np.linalg.eig(M); return np.real((Q*np.sqrt(np.maximum(np.real(e),0))[...,None,:].astype(complex))@np.linalg.inv(Q))
def size(X,w,g,R=20000,N=20000,seed=3,lab="",mc=True):
    rng=np.random.default_rng(seed); n,p=X.shape; J=g.max()+1; U=X*w[:,None]; B=U.T@X; L=np.linalg.inv(np.linalg.cholesky(B)); X=X@L.T; U=U@L.T
    V=np.zeros((J,p,p)); np.add.at(V,g,np.einsum('ip,iq->ipq',U,U)); H=np.zeros((J,p,p)); np.add.at(H,g,np.einsum('ip,iq->ipq',U,X)); Vt=V.sum(0)
    if J==n:
        a=1/np.sqrt(1-2*(X*U).sum(1)+np.einsum('ip,pq,iq->i',X,Vt,X)); A=None
    else:
        W=V-H@V-V@np.swapaxes(H,1,2)+H@Vt@np.swapaxes(H,1,2)
        W=W+1e-13*np.eye(p); A=root(V@np.linalg.inv(W))
    Ji=np.linalg.inv(L)  # beta = L' s ; test coefs 1..
    K=L.T[1:]; Gm=K@V@K.T; Gs=Gm.sum(0); O=np.linalg.inv(np.linalg.cholesky(Gs)); G=O@Gm@O.T; q=p-1
    d=[1/np.sum((Gm[:,j,j]/Gs[j,j])**2) for j in range(q)]; ev,E=np.linalg.eigh((G@G).sum(0)); v=E[:,-1]; dl=1/np.sum(np.einsum('p,gpq,q->g',v,G,v)**2)
    tm=time.process_time(); f=joint.reference(G,N=N); tm=time.process_time()-tm
    def crit(a):
        lo,hi=0.,1e6
        for _ in range(60):
            m=(lo+hi)/2
            if np.mean(stats.chi2.sf(m/f,q))>a: lo=m
            else: hi=m
        return hi
    c5,c1=crit(.05),crit(.01); T=[]
    for b in range(0,R,250):
        e=rng.normal(size=(250,n)); s=e@U; r=e-s@X.T
        if A is None: Z=r*a
        if A is None: S=np.einsum('ri,ip,iq->rpq',Z**2,U,U,optimize=True)
        else:
            sg=np.zeros((250,J,p))
            for j in range(p): sg[:,:,j]=np.stack([np.bincount(g,x,J) for x in r*U[:,j]])
            sg=np.einsum('gpq,rgq->rgp',A,sg); S=np.einsum('rgp,rgq->rpq',sg,sg)
        C=K@S@K.T; be=s@K.T; T.append(np.einsum('rp,rp->r',be,np.linalg.solve(C,be[...,None])[...,0]))
    T=np.concatenate(T); print(f"{lab}: q {q} units {J} min coef K {min(d):.1f} lead K {dl:.1f} | plan {np.mean(T>c5):.4f} {np.mean(T>c1):.4f} | chi2 {np.mean(T>stats.chi2.ppf(.95,q)):.4f} {np.mean(T>stats.chi2.ppf(.99,q)):.4f} | ref cpu {tm:.1f}s",flush=True)
def rows(n,thin,q,rng):
    X=np.concatenate([np.ones((n,1)),np.zeros((n,len(thin))),rng.normal(size=(n,q-len(thin)))],1); s=0
    for j,k in enumerate(thin): X[s:s+k,1+j]=1; s+=k
    return X
if __name__=="__main__":
    rng=np.random.default_rng(7); n=1000; one=np.ones(n); I=np.arange(n)
    if sys.argv[1]=="a":
        size(rows(n,[5],8,rng),one,I,lab="equal, 8 terms one thin 5")
        size(rows(n,[5],8,rng),one,I,lab="equal, repeat",seed=11)
        for sd in (.5,.75,1.):
            for th,q in (([12],2),([12],5),([12,12,12,12],8)):
                w=np.exp(rng.normal(0,sd,n)); size(rows(n,th,q,rng),w,I,lab=f"weights sd {sd} thin {th}")
    if sys.argv[1]=="b":
        n=2000; g=np.arange(n)//10
        def cl(th,q):
            X=np.concatenate([np.ones((n,1)),np.zeros((n,len(th))),rng.normal(size=(n,q-len(th)))],1); c=0
            for j,ks in enumerate(th):
                for k in ks: X[c*10:c*10+k,1+j]=1; c+=1
            return X
        P=[10,10,9,8,7]
        size(cl([P],2),np.ones(n),g,R=10000,lab="clusters packed"); size(cl([P,P],6),np.ones(n),g,R=10000,lab="packed_joint-like")
        size(cl([[10,6,3,2,1]],5),np.ones(n),g,R=10000,lab="unequal clusters"); size(cl([P,P],6),np.exp(rng.normal(0,.75,n)),g,R=10000,lab="weighted packed_joint")
    if sys.argv[1]=="c":
        for J in (40,50,60,100):
            for q in (2,5,8,12):
                n=J*20; g=np.arange(n)//20; X=np.concatenate([np.ones((n,1)),np.repeat(rng.normal(size=(J,q)),20,0)],1); size(X,np.ones(n),g,R=10000,N=4000,lab=f"dense cluster-level, J {J}")
    if sys.argv[1]=="d":
        for k in (42,45,60):
            for q in (3,5,8): size(rows(2000,[k]*q,q,rng),np.ones(2000),np.arange(2000),R=10000,N=4000,lab=f"factor, {k} rows a level")
```

`t.py`

```python
# the trigger: designs where no tested coefficient and no leading direction is below 40
import numpy as np, sys; from w import size
rng=np.random.default_rng(5)
if sys.argv[1]=="1":
    for J,m in ((50,40),(60,40),(100,20),(200,10)):
        for q in (3,5,8):
            n=J*m; g=np.arange(n)//m; X=np.concatenate([np.ones((n,1)),rng.normal(size=(n,q))],1)
            size(X,np.ones(n),g,R=10000,N=4000,lab=f"row-level normal terms, {J} clusters of {m}")
else:
    import joint
    for J,k in ((64,None),(128,None),(256,None)):
        from scipy.linalg import hadamard
        for q in (3,5,8):
            m=8; H=hadamard(J)[:,:q+1].astype(float); n=J*m; g=np.arange(n)//m; size(np.repeat(H,m,0),np.ones(n),g,R=10000,N=4000,lab=f"balanced cluster-level terms, {J} clusters")
    for k in (42,60):
        for q in (3,5,8):
            n=2000; X=np.zeros((n,q+1)); X[:,0]=1
            for j in range(q): X[j*k:(j+1)*k,1+j]=1
            size(X,np.ones(n),np.arange(n),R=10000,N=4000,lab=f"factor levels of {k} rows")
```

`lib.py`

```python
# dense clustered fits (J clusters of 20), q normal modifiers with no effect on the contrast: the shipped heterogeneity_test,
# and the plan's corrected covariance read by chi-square ("today's reference", trigger off) and by the plan's own reference
import sys, time, numpy as np, pandas as pd; from scipy import stats; import laws2 as L, proto2 as proto, joint
from cleverly.estimators import TMLE; from cleverly.bases import Linear, Modifiers; from cleverly.effect_modification import EffectModification
seed,J,q=map(int,sys.argv[1:4]); rng=np.random.default_rng([9,seed,J,q]); t0=time.time(); out=[]; bad=0
md=[f"M{j}" for j in range(q)]
while time.time()-t0<88:
    n=20*J; c=np.repeat(np.arange(J),20); W=rng.normal(size=n); A=rng.binomial(1,.4,n); M=rng.normal(size=(n,q)); Y=.5*W+.8*A+rng.normal(size=n)+.5*rng.normal(size=J)[c]
    d=pd.DataFrame(dict(Y=Y,A=A,W=W,id=c)); d[md]=M
    try:
        r=TMLE(outcome_learner=L.Reg({}),treatment_learner=L.KnownG(),cross_fit=True,n_folds=5,random_state=1,simultaneous=False,q_bounds=(-16.,18.),effect_modification=EffectModification(Linear(md),Modifiers(md),"difference")).fit(d,outcome="Y",treatment="A",covariates=["W"]+md,id="id").single()
        h=r.heterogeneity_test(); x=proto.rule(c,[[1.]+[0.]*q]); C=proto.CAP["cov"][1:q+1,1:q+1]; b=np.array([e.psi for e in r.estimates.values()])[1:]; T=b@np.linalg.solve(C,b)
        G=proto.CAP["G"]; e,E=np.linalg.eigh((G@G).sum(0)); v=E[:,-1]; g=np.einsum('p,gpq,q->g',v,G,v); out.append((h.p_value,stats.chi2.sf(T,q),joint.pvalue(T,G,N=1000),min(z["d"] for z in x[1:q+1])+1,g.sum()**2/(g**2).sum(), -1 if h.reference_df is None else h.reference_df))
    except Exception as ex:
        bad+=1
        if bad<3: print(repr(ex)[:300])
a=np.array(out); np.save(f"out2/lib_{J}_{q}_{seed}.npy",a)
print(f"J {J} q {q}: fits {len(a)} bad {bad} | shipped test rejects {np.mean(a[:,0]<.05):.3f} | corrected, chi-square {np.mean(a[:,1]<.05):.3f} | corrected, plan reference {np.mean(a[:,2]<.05):.3f} | median min coef K {np.median(a[:,3]):.1f}, lead K {np.median(a[:,4]):.1f}, share of fits with neither below 39.5 {np.mean((a[:,3]>=39.5)&(a[:,4]>=39.5)):.2f} | library df {np.unique(a[:,5])[:3]}")
```

`cost.py`

```python
import numpy as np, time, joint
rng=np.random.default_rng(0)
def G(n,thin,q,g=None):
    X=rng.normal(size=(n,q)); 
    for j,ix in enumerate(thin): X[:,j]=0; X[ix,j]=1
    L=np.linalg.cholesky(X.T@X); Z=np.linalg.solve(L,X.T).T; H=np.einsum('ip,iq->ipq',Z,Z)
    if g is not None: O=np.zeros((g.max()+1,q,q)); np.add.at(O,g,H); H=O
    return H
c=np.arange(2000)//10; P=np.arange(44); P2=np.arange(1000,1044)
for lab,H in (("packed q2",G(2000,[P],2,c)),("packed_joint q6",G(2000,[P,P2],6,c)),("rows_difference q2",G(2000,[np.arange(30)],2)),("rows n=4000 q8, 30 thin",G(4000,[np.arange(30)],8)),("rows n=2000 q6",G(2000,[np.arange(30)],6))):
    for N in (2000,20000):
        t=time.process_time(); joint.reference(H,N=N); print(lab,N,"%.2f CPU s"%(time.process_time()-t),flush=True)
try: joint.reference(np.stack([np.outer(e,e)/5 for e in np.repeat(np.eye(3),5,0)]))
except Exception as e: print("ok/err",e)
```

`rb.py`

```python
# rev 3 binary rule on the study law: coverage, SE ratio at 30 rows
import numpy as np, sys, time, laws2 as L, proto2 as proto; from scipy import stats
rng=np.random.default_rng([3,int(sys.argv[1])]); o=[]; t=time.time()
while time.time()-t<85:
    d=L.point(rng,30,0,1,0)
    try: E=list(L.fit("em",d,0,1,0,5).values()); q=proto.rule(None,()); o.append((E[1].psi,q[1]["se"],q[1]["d"]))
    except Exception: pass
p,s,d=np.array(o).T; print(len(p),"coverage %.3f SE/SD %.3f"%(np.mean(abs(p-p.mean())<=stats.t.ppf(.975,d)*s),np.sqrt((s**2).mean())/p.std()))
```

`cause2.py`

```python
import numpy as np; rng=np.random.default_rng(2)
n,p,C=60,2,3; V=np.zeros(n); V[:6]=1; R=2*C; T0=rng.normal(size=(R,R)); S=T0@T0.T; S/=np.sqrt(np.outer(np.diag(S),np.diag(S)))
def sq(M): e,Q=np.linalg.eig(M); return np.real(Q@np.diag(np.sqrt(np.maximum(np.real(e),0)).astype(complex))@np.linalg.inv(Q))
w=np.exp(rng.normal(0,.5,n))
for lab,het in (("cause designs equal",0),("cause designs differ",1)):
    dm=np.stack([(.1+.8*rng.random(C))*(1+V[:,None]*het*(2*c-.5)) if het else np.tile([.3,.5,.7],(n,1)) for c in (0,1)],1)  # n,cause,cell
    U=np.zeros((n,R,4)); D=np.zeros((n,R,4))
    for c in (0,1):
        for k in range(C):
            ph=np.column_stack([np.ones(n),V*(1+k*.3)]); U[:,c*C+k,2*c:2*c+2]=w[:,None]*ph; D[:,c*C+k,2*c:2*c+2]=ph*dm[:,c,k][:,None]
    Bi=np.linalg.inv(np.einsum('nra,nrb->ab',U,D)); L=np.einsum('nra,nrb->nab',U,D)@Bi
    f=lambda V,T:V-L@V-V@np.swapaxes(L,1,2)+L@T@np.swapaxes(L,1,2); Vt=np.einsum('nra,rs,nsb->nab',U,S,U); Wt=f(Vt,Vt.sum(0)); a=np.array([0,1,0,-1.])@Bi
    for nm,Sg in (("joint",S),("separate",S*np.kron(np.eye(2),np.ones((C,C))))):
        Vs=np.einsum('nra,rs,nsb->nab',U,Sg,U); W=f(Vs,Vs.sum(0)); A=[sq(Vs[i]@np.linalg.pinv(W[i],rcond=1e-10,hermitian=True)) for i in range(n)]; E=sum(A[i]@Wt[i]@A[i].T for i in range(n)); g=np.einsum('a,nab,b->n',a,Vs,a)
        print(lab,nm,"expected/true %.6f K %.3f"%(a@E@a/(a@Vt.sum(0)@a),g.sum()**2/(g**2).sum()))
```

## Remediation, plan rev 4

| finding | verdict | what changed |
| --- | --- | --- |
| 1 | adopted | no trigger: every joint test of two or more coefficients reads the reference, which is the chi-square where no unit is above the small-unit bound (section 2). Dense clustered designs join the size test, a gated cell `dense_joint` joins the study (0.051 against 0.097 in 4,000 pilot fits), and the probe of the other studies reads their joint tests |
| 2 | adopted | the limit is stated and one weighted design is tested |
| 3 | adopted | fewer draws with eight directions each, a bound of 0.004 and a semidefinite root: 0.03 to 1.5 CPU-seconds a test. The cost of the study is 80 CPU-hours |
| 4 | adopted | a control for the joint gate, and the figure corrected |
| 5 | adopted | two fields and the printed text (section 3), and the pages (section 7) |

Open question 2 names the SNMM's chi-square model check for the same follow-up row.
