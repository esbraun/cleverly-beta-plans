**Verdict: amend then implement.** Every rev 1 finding is fixed. The one-piece hazard walk is right and the study laws now expose the projection piece. Three gaps remain in the parts rev 2 added: the joint test's reference, support labels that bypass the kind rule, and one interval the caller list misses. None needs a new law or a change to the correction.

# X319 plan review 2

Plan rev 2 read at plans `99f46958`, code at cleverly-tmle `f82cf47f`. 2026-12-24. Counts: **0 blockers, 3 majors, 5 minors, 0 nits**.

Scope: the diff from `03fab571`, and the sections it touched. Abbreviations are the plan's. Scripts are in the appendix, run with `/home/user/wt318/.venv/bin/python` beside copies of the pilot files.

## Verified claims

| claim | verdict |
| --- | --- |
| the hazard walk solves one set of scores along the covariate that multiplies its residuals | right to first order. `_score_block` and `_direction_block` (`H:2931`, `H:3148`) carry the same covariate, and the walk's metric only picks the path within its span. The covariate moves with the hazards, but that term multiplies a mean-zero residual |
| `U = w X`, `D = Cov(dN) X` | right. The step carries no observation weight and the score does |
| several treatment nodes | right. The observed residual is shared by the slots of the observed prefix (`H:2987`), and the step sums over the same slots (`prefix_sum`) |
| trimmed weights | right. The trimmed weight sits in both the score and the step |
| the prototype gives back the shipped hazard curves | reproduced: largest gap 1.1e-13 on one cause and 1.7e-13 on two (`hz2.py`) |
| binary point fluctuation: model variance gives `V_g = L_g V` and X231's root without weights | right |
| tolerance relative to `V_g`, and `m_e` | right. A direction that `V_g` itself does not hold adds nothing to `m_e` |
| `eta` as a match of total variance to a Wishart | derivation right. Its use as a reference is not (finding 1) |
| `eta d_e / K_e` is `d_e` at q = 1 | only for equal shares (finding 1) |
| `rows_binary` has the key of `T49.known` | right: `P13`, binomial, stacked, iid, `known_mechanism`, `outcome_by_arm=True` |
| every projection, MSM and blip row holds `wald` and not `wald_t` | right, from the registry |
| the listed support rows | incomplete, and one is not a projection (finding 4) |
| no registry invariant forbids `wald` and `wald_t` on one row | right. The two tests of `test_support_dispositions.py` read rows with one of the kinds only, which is why finding 5 matters |
| in-sample floor 40 | sound: it equals the switch, so no in-sample deciding t is unlabelled |
| shares of the projection piece | reproduced for `rows_msm`, `rows_blip` and `packed_ltmle` within Monte Carlo error (`share.py`) |
| gate pass probabilities: 0.705, 0.946, 0.996, sum 0.10 over 27 gates | reproduced (`pp.py`). The 27 gates are counted right |
| `packed_ratio` gated from below | acceptable. The diagnosis precedes the declaration, the SE ratio is gated in full, and it licenses nothing |
| `rows_competing` is sound at equal cause rates | yes: 418 fits, no failure, SE ratios 0.961 to 0.992, coverage 0.952 to 0.967 (`comp.py`) |

## Majors

### 1. The joint test's `eta` over-rejects beyond two terms, and no cell can see it

`eta` matches the *average* variance of the whitened matrix's entries. One thin direction beside dense ones is averaged away as q grows: with one thin term, `eta = d_e q (q + 1) / 2`, which is 60 at `d_e = 4` and q = 5, so the reference is close to the chi-square. The statistic still holds a squared t on 4 df.

Rejection of a true null at 0.05, 400,000 draws of the working law (the thin directions independent, the others with a known variance; `joint3.py`):

| tested terms | thin terms | `d_e` | `eta` | the plan's rule | chi-square |
| --- | --- | --- | --- | --- | --- |
| 2 | 1 | 4 | 12 | 0.057 | 0.111 |
| 5 | 1 | 4 | 60 | 0.064 | 0.095 |
| 8 | 1 | 4 | 144 | 0.066 | 0.089 |
| 5 | 1 | 3 | 45 | 0.073 | 0.114 |
| 5 | 1 | 2.2 | 33 | 0.086 | 0.142 |
| 5 | 2 | 4 | 30 | 0.072 | 0.140 |
| 8 | 4 | 4 | 36 | 0.085 | 0.201 |
| 8 | 4 | 3 | 27 | 0.101 | 0.261 |

At a level of 0.01 the q = 5, `d_e = 4` case rejects 0.024. A full-matrix simulation with estimated cross terms agrees: 0.057, 0.064 and 0.067 at q = 2, 5 and 8 (`joint.py`). It is better than today's chi-square but it is not a 5% test, and a basis of a factor or a spline tests more than two terms.
The study gates q = 2 only, at the one point where the rule works, and its band [0.03, 0.07] passes a true 0.064 with probability 0.9995. So the gate would pass for a rule that fails beside it.

Two smaller faults sit in the same formula.

- The step `d_e / K_e` gives `d_e` at q = 1 only when the shares are equal. At shares 0.45, 0.25, 0.15, 0.10, 0.05 it gives 2.38 against 2.51, and with one share of 0.6 beside 20 of 0.02 it gives 1.97 against 2.61 (`e1.py`). The test of one term then disagrees with that coefficient's own t.
- Section 3 does not say what `eta` is on a repeated fit, where the statistic reads the median coefficients and the matrix-rule covariance (`E:2103`).

*Fix.* Read the statistic against its own law under the working model, not against one matched Wishart df. The `Gamma_g` are already held. Draw unit totals `N(0, Gamma_g)` with a fixed internal seed, form the leverage-corrected matrix and the statistic, and take the p-value from the draws. An additive reference (a squared t for each thin direction plus a chi-square) is a cheaper form if it passes the same check.
At q = 1 return the coefficient's t exactly. State the rule for repeats (the most cautious draw). Add a no-simulation-study test of size at q = 2, 5 and 8 with one and several thin terms at `d_e` of 3, 4 and 8, in which the current `eta` must fail. Gate one study cell with at least five tested terms, and narrow what the docs claim to what is checked.

### 2. The kind rule does not reach the score assessment, nor a curve point

Section 5 says that without a license "every estimate with `K_e` below 40 reads `experimental`, on every row". That rule sits in `support_for` (`_support.py:4224`). Two results that gain a deciding t do not pass through it.

- *Calibration coefficients.* `effect_curves.py:2202` takes their support from `score_assessment_support`, whose inputs are the scale, outcome, mechanism, weights, clusters and arms. It reads no df, kind or count. All four measured configurations return `supported` for an iid cross-fitted fit, and would still do so for a score that is nonzero on 12 rows.
  `ScoreAssessment.status` is set from the same codes. `_composition_labelled` does not run there either, so the row-count label of 24 is missing as well. For an unclustered fit nothing withholds at `K_e < 3`, because `restamp_cluster_reference` runs only with a cluster (`effect_curves.py:2237`).
- *Curve points.* `effect_curve` gives the whole curve one support, combined from the coefficients (`E:2233`). A point can be thin where no coefficient is, and it then reads a deciding t under a `supported` curve. Conversely, one thin coefficient makes every dense point `experimental`, which the plan does not say.

These are wrong support labels, which the standing rules put first.

*Fix.* Add a deciding-t code to `SCORE_REASONS`, set for each coefficient, with the label, the unclustered withholding and `status` following it. State the rule for the curve: a point's kind and row count decide its label, in the frame beside its interval, and the curve's own status is the combination. Test a thin score on a supported configuration, unclustered and clustered, and a thin point on a curve whose coefficients are dense.

### 3. `working_model_means` is a reported linear combination that section 3 omits

Section 1 ships the df "for every linear combination of coefficients the library reports". `cleverly.msm.working_model_means` (`src/cleverly/msm.py:2522`, public, in `docs/api/estimands.md`, drawn by `plotting.curve` at `plotting/_curves.py:1921`) reports `phi(a)' beta` with an interval at each treatment level. It is in neither section 3 nor section 6. It keeps the old rule beside the corrected covariance:

- a binary outcome reads the normal, because `minimum_reference_df` (`msm.py:2562`) does not see `deciding_df`;
- a continuous one reads `max(satterthwaite_df, 5)` (`msm.py:2591`), the floor this row removes;
- a clustered one gives every level the smallest df of the coefficients, the rule section 3 removes from the effect curve;
- one withheld coefficient removes every level's interval, and the reported status is that of the first coefficient only.

A treatment level with few rows is the ordinary case. The repeated-fit route goes through `contrast()`, so one split and three would disagree.

*Fix.* Give it the fit's `DecidingDesign`, with df, withholding and status at each level, as for a curve point. Add it to sections 3 and 6 (the working-model curve plot) and to the test that compares `contrast`, a curve point and a hand-built combination, with a thin arm.

## Minors

4. *The support list.* It leaves out the point MSM rows: `T16.logit_binary`, `T16.dose_logit`, `T16.dose_identity`, `T17` and `T18`, all of family `P10` with the kind `wald`, which lose the label on a thin coefficient. It names `T39.blip`, which is a learned-rule row (family `P11`, study `learned-rule-learners`) and holds no projection coefficient. Generate the list from the registry by family.
5. *The red-cell map.* `kinds_of` (`tests/studies/evidence/support_dispositions.py:1646`) reads an `interval_calibration` cell as `wald` unless its study or cell is in `T_REFERENCE_SLUGS` or `T_REFERENCE_CELLS`. If `rows_binary` is not added there, a red cell would demote `wald` on `T49.known` and leave the new `wald_t` standing. Both guard tests skip a row that holds both kinds. Add the cell, and extend the guard to such rows. `tests/studies/support_cases.py:3351` needs a thin case for `T49.known`.
6. *What `rows_binary` measures.* At 30 thin rows 4.4% of fits have a row count under 24 and read `experimental`. Their coverage is 0.754, against 0.949 for the other fits and 0.941 for all 1,400 (`share30.py`). The gate mixes the two. Report coverage by label, and say in the limits that the license rests on counts of 24 to 28.
7. *The variance scale of a binary outcome.* `S_k` is a pooled second moment of `r_i / c_i`. One event at a fitted value of 0.0001 raises it from about 1 to a median of 5.9 (`rare.py`). It cancels in `A`, but it scales the fluctuation piece against the projection piece in `gamma_g`, so one row can move `d_e` and `m_e`. The model variance needs no scale, as the hazard walk already assumes. Set `S_k = 1` for a binary point fluctuation and for a binary last node with one residual.
8. *Combinations across causes and blip nodes.* "Pieces are uncorrelated" holds within one coefficient vector. The projection residuals of two causes are both functions of the covariates: for V of cause 1 minus V of cause 2 the two pieces correlate at -0.70 (`hz2.py`). Two blip nodes share the last node's outcome residual in the same way.
A contrast across them gets a wrong `gamma_g`. The variance is unaffected, because the curve keeps the cross products. Use one projection piece with R = causes by cells, and one last-node piece for the blips, or give such a contrast the smallest df of its inputs and say so.

## Checks

| check | result |
| --- | --- |
| 1 code claims | findings 2, 3, 4. The other changed citations open where the plan says |
| 2 theory | no finding on the correction or the remainder. Finding 1 on the joint test |
| 3 sources | no finding: rev 2 adds no source |
| 4 scope | no finding |
| 5 tests | the new pull, tolerance and tuned-cap witnesses can fail. Missing tests are named in findings 1 to 3 |
| 6, 16 study | finding 1 (the joint gate) and finding 6. Otherwise no finding: laws, truths, shares, controls and red readings are sound, and the sizing pilot is rightly decisive |
| 7 plots and assessment | findings 2 and 3 |
| 8 docs | add the page and docstring of `working_model_means`, and the score assessment's status text |
| 9 open questions | below |
| 10 nuisances | no finding. The row ships and reads no learner. The study's regressions are declared correct arms |
| 11 hazard piece | no finding |
| 12 working covariance, tolerance | finding 7 only |
| 13 `eta` | finding 1. The edge near `eta = q - 1` is handled: more terms than df is refused |
| 14 `wald_t` | the license matches its key. Findings 2, 4, 5 |
| 15 in-sample label, callers | the label: no finding. The callers: findings 2 and 3 |

## Open questions

1. *A support row or `wald_t` for a clustered projection.* No, as the plan recommends. One packed design does not license a key that says nothing of how many clusters decide.
2. *The unclustered SNMM.* Yes, as its own row, opened with this plan's handoff.

## Appendix: scripts

`share.py` is the pilot's own. The other scripts ran in a directory holding copies of `rows/X319/pilot/*.py`.

`joint3.py`

```python
# joint test: "rule" of the plan against a reference drawn from the working law itself (fixed seed)
import numpy as np; from scipy import stats
rng=np.random.default_rng(4); N=400000
for d,q,m in ((4,2,1),(4,5,1),(4,8,1),(3,5,1),(2.2,5,1),(4,5,2),(4,8,4),(3,8,4),(8,8,4)):
    T=(rng.standard_t(d,(N,m))**2).sum(1)+rng.chisquare(q-m,N); K=d+1
    eta=q*(q+1)/(2*m/K)*d/K; den=eta-q+1
    print(f"q {q} thin {m} d {d}: eta {eta:.0f}, rule rejects {np.mean(T*den/(eta*q)>stats.f.ppf(.95,q,den)):.3f}, chi-square {np.mean(T>stats.chi2.ppf(.95,q)):.3f}, rule at 0.01 {np.mean(T*den/(eta*q)>stats.f.ppf(.99,q,den)):.3f}")
```

`joint.py`

```python
# size of the plan's joint test: one thin term (K equal deciding units) beside q-1 dense terms.
# exact finite design, normal corrected scores; also direct simulation with the full matrix.
import numpy as np; from scipy import stats
rng=np.random.default_rng(1)
N=400000
print("limit T = t_d^2 + chi2_(q-1)")
for K in (3,4,5,8,12,20,30):
    d=K-1; row=[]
    for q in (1,2,3,5,8,12):
        T=rng.standard_t(d,N)**2+(rng.chisquare(q-1,N) if q>1 else 0)
        eta=q*(q+1)/(2/K)*d/K; den=eta-q+1
        row.append("%.3f"%np.mean(T*den/(eta*q)>stats.f.ppf(.95,q,den)))
    print("K",K,"q=1,2,3,5,8,12:",row)
print("full matrix, n=1000 dense rows")
for K in (5,8):
  for q in (2,5,8):
    n=1000; X=np.zeros((n,q)); X[:K,0]=1; X[:,1:]=np.linalg.qr(rng.normal(size=(n,q-1)))[0]
    # unit scores s_g = x_g e_g with x whitened; leverage-corrected with one common variance
    B=X.T@X; W=np.linalg.inv(np.linalg.cholesky(B)); Z=X@W.T; h=(Z**2).sum(1)
    trs=h; eta=q*(q+1)/np.sum(2*trs**2); Ge=[(Z@W[:, :])[:, :]]
    g=(X@np.linalg.inv(B)); sh=g**2/(g**2).sum(0); Kj=1/(sh**2).sum(0); m=np.min((Kj-1)/Kj); eta*=m; den=eta-q+1
    rej=0; R=20000
    for a in range(0,R,500):
        e=rng.normal(size=(500,n)); s=e@Z; r=(e-s@Z.T)/np.sqrt(np.maximum(1-h,1e-9))
        S=np.einsum("ri,ip,iq->rpq",r**2,Z,Z); T=np.einsum("rp,rp->r",s,np.linalg.solve(S,s[...,None])[...,0]); rej+=np.sum(T*den/(eta*q)>stats.f.ppf(.95,q,den))
    print("K",K,"q",q,"eta %.1f"%eta,"size %.3f"%(rej/R))
```

`e1.py`

```python
import numpy as np; from cleverly.inference.cluster import deciding_clusters_df as D
for g in ([.2]*5,[.45,.25,.15,.1,.05],[.5,.2,.1,.1,.1],[.6]+[.02]*20,[.4]+[.01]*60):
    g=np.array(g)/sum(g); d=D(g); print("shares max %.2f"%g.max(),"d_e %.2f"%d,"eta at q=1 %.2f"%(d/(d+1)/np.sum(g**2)))
```

`pp.py`

```python
import numpy as np; from scipy import stats
def iv(k,R): return stats.beta.ppf(.005,k,R-k+1), stats.beta.ppf(.995,k+1,R-k)
R=60000; k=np.arange(int(.9*R),R); L,U=iv(k,R)
def gate(lo,hi): ok=k[(L>=lo)&(U<=hi)]; return ok.min(),ok.max()
def p(g,c): return stats.binom.cdf(g[1],R,c)-stats.binom.cdf(g[0]-1,R,c)
g=gate(.94,.97); print("thin gate accepts",g[0]/R,g[1]/R,{c:round(p(g,c),4) for c in (.943,.944,.945,.947,.965)})
print("sum of 27 at .945",27*(1-p(g,.945)))
j=np.arange(0,int(.2*R)); Lj,Uj=iv(np.maximum(j,1),R); ok=j[(Lj>=.03)&(Uj<=.07)]; print("joint gate accepts",ok.min()/R,ok.max()/R,{c:round(stats.binom.cdf(ok.max(),R,c)-stats.binom.cdf(ok.min()-1,R,c),4) for c in (.035,.057,.06,.064,.066,.068)})
# packed_ratio lower-only: worst accepted
lo=k[L>=.94].min(); print("packed_ratio passes from",lo/R)
# SE ratio
for R2 in (60000,): print("SE ratio half-width", 2.576*np.sqrt(.5/R2))
# n gates
```

`rare.py`

```python
# scale of the pooled second moment over c_i when one binary fitted value is near 0: share of the fluctuation piece in gamma
import numpy as np
rng=np.random.default_rng(1)
for floor in (1e-2,1e-4):
    r=[]
    for _ in range(200):
        n=2000; q=1/(1+np.exp(-(-2.5+1.8*rng.normal(size=n)))); q=np.maximum(q,1e-6); y=rng.random(n)<q; f=q.copy(); i=np.flatnonzero(y)[0]; f[i]=floor
        r.append(np.mean((y-f)**2/(f*(1-f))))
    print("one event at fitted",floor,": pooled S median %.2f"%np.median(r))
```

`hz2.py`

```python
# finite-difference check of the one-piece walk pull and closeness to the shipped curve, 1 and 2 causes
import numpy as np, proto2 as proto, laws2 as L
rng=np.random.default_rng(3)
for cell in ("rows_hazard","rows_competing"):
    kind,k,cl,b,w,f=L.CELLS[cell]; d=L.survival(rng,k,kind=="haz2"); L.fit(kind,d,cl,b,w,f); c=proto.CAP
    tot=0
    for U,D,r,S,M in c["pieces"]: tot=tot+np.einsum("nrq,nr->nq",U,r)@(c["Ji"]@M).T
    print(cell,"pieces",[p[0].shape for p in c["pieces"]],"curve gap",np.abs(tot-c["curve"]).max() if c["curve"] is not None else None,"solved",c["solved"])
    if kind=="haz2":
        P=c["pieces"]; q=c["Ji"].shape[0]; p=q//2; a=np.zeros(q); a[p-2]=1; a[2*p-2]=-1   # V one minus V two
        for nm,a in (("V one - V two",a),):
            for i in range(1,3): pass
            s1=np.einsum("nrq,nr->nq",P[1][0],P[1][2])@(c["Ji"]@P[1][4]).T@a; s2=np.einsum("nrq,nr->nq",P[2][0],P[2][2])@(c["Ji"]@P[2][4]).T@a
            print(nm,"projection pieces of the two causes correlate",np.corrcoef(s1,s2)[0,1])
```

`share30.py`

```python
# law rows_binary: share of fits whose rule K<24 (labelled), and coverage conditional on being supported
import sys, numpy as np, proto2 as proto, laws2 as L
from scipy import stats
seed,cell,reps=int(sys.argv[1]),sys.argv[2],int(sys.argv[3])
kind,k,cl,b,w,f=L.CELLS[cell]; k=int(sys.argv[4]) if len(sys.argv)>4 else k
rng=np.random.default_rng([77,seed]); out=[]
for _ in range(reps):
    d=L.point(rng,k,cl,b,w)
    try: E=list(L.fit(kind,d,cl,b,w,f).values()); q=proto.rule(None,())
    except Exception as e: continue
    n1=int(((d.A==1)&(d.V==1)).sum()); out.append((E[1].psi,q[1]["se"],q[1]["d"],n1))
np.save(f"/tmp/x319r2/s30_{cell}_{seed}.npy",np.array(out))
```

`an.py`

```python
import numpy as np; from scipy import stats
x=np.concatenate([np.load(f"/tmp/x319r2/s30_rows_binary_{s}.npy") for s in (1,2)]); psi,se,d,n1=x.T; t=psi.mean()
cov=np.abs(psi-t)<=stats.t.ppf(.975,d)*se; lab=d+1<24
print(len(x),"median K",np.median(d+1),"share K<24 (labelled experimental) %.3f"%lab.mean(),"coverage all %.3f supported %.3f labelled %.3f"%(cov.mean(),cov[~lab].mean(),cov[lab].mean()), "quantiles K",np.quantile(d+1,[.05,.25,.5,.75,.95]).round(1))
```

`an2.py`

```python
import glob,numpy as np; from scipy import stats
x=np.concatenate([np.load(f) for f in sorted(glob.glob("/tmp/x319r2/comp_*.npy"))]); print(x.shape)
rng=np.random.default_rng(0)
for j,nm in ((3,"V one"),(4,"aV one"),(8,"V two"),(9,"aV two")):
    psi,pl,se,d=x[:,j].T; D=np.where(d+1>=39.5,np.inf,d); t=psi.mean(); h=stats.t.ppf(.975,D)*se
    b=[ (lambda i: np.sqrt((se[i]**2).mean())/psi[i].std())(rng.integers(0,len(psi),len(psi))) for _ in range(500)]
    print(nm,"cov %.3f"%np.mean(abs(psi-t)<=h),"SE/SD %.3f"%(np.sqrt((se**2).mean())/psi.std()),"95%% boot %.3f %.3f"%tuple(np.quantile(b,[.025,.975])),"max|z| %.1f"%(abs(psi-t)/psi.std()).max(),"kurt %.1f"%stats.kurtosis(psi),"med d %.1f"%np.median(d))
```

`comp.py` (seeds 901 and 902, 265 seconds each; `an2.py` reads its output)

```python
import sys,time,numpy as np,proto2 as proto,laws2 as L
rng=np.random.default_rng([5,int(sys.argv[1])]); kind,k,cl,b,w,f=L.CELLS["rows_competing"]; t=time.time(); out=[]; bad=0
while time.time()-t<265:
    d=L.survival(rng,k,True)
    try: E=list(L.fit(kind,d,cl,b,w,f).values()); q=proto.rule(None,()); out.append([(e.psi,x["plain"],x["se"],x["d"]) for e,x in zip(E,q)])
    except Exception as e: bad+=1
np.save(f"/tmp/x319r2/comp_{sys.argv[1]}.npy",np.array(out)); print(len(out),bad)
```

The supported score configurations of finding 2:

```python
from cleverly.effect_curves import score_assessment_support as s, SCORE_ASSESSMENT_MEASURED as M
for k in M: print(k, s(scale=k[0],outcome=k[1],known_mechanism=k[2]=="known",weighted=False,clusters=None,missing=False,arms=2,cross_fitted=True)[0].label)
# supported, four times
```

## Remediation, plan rev 3

| finding | verdict | what changed |
| --- | --- | --- |
| 1 | adopted | the statistic is read against its own working law, by a chi-square tail averaged over drawn variance matrices (section 2). `joint.py` checks its size at 2, 5 and 8 terms, one and several thin. q = 1 gives the coefficient's t, and repeats take the largest p-value. New gated cell `packed_joint` with six terms, and the gate's upper end is 0.06. The pilot rejects 0.047, 0.048 and 0.051 |
| 2 | adopted | a deciding-t code in `SCORE_REASONS`, with label and withholding. A label for each curve point, and the curve's own support combined over coefficients and points (section 3), with tests |
| 3 | adopted | `working_model_means` reads df, withholding and status at each level (sections 3, 4, 6, 7) |
| 4 | adopted | the list is corrected and the design test generates it from the registry |
| 5 | adopted | `T_REFERENCE_CELLS`, the guard tests and a thin support case (section 3) |
| 6 | adopted | coverage reported by label, and the limits of the license state the counts |
| 7 | adopted | the scale of a binary outcome's variance is 1, and a unit diagonal where R exceeds 1 |
| 8 | adopted | one projection piece over all causes. A contrast across blip nodes takes the smallest `d_e` of its inputs |
