# X397 independent plan review

Scripts and outputs: [evidence-review](evidence-review/). The report calls that folder `scratch`.

**Verdict — stop.** Rev 1 meets its own stop condition. Return to the plan before implementing either change.

**1 blocker · 7 major · 0 minor**

I checked X397 at `ea114721` against cleverly-tmle at `2e70534f`. Library references are relative to `src/cleverly`. Probe references are under `plans/rows/X397`. Scripts below use the supplied fit helper and independent calculations. A changes the loss screen. B removes weightless equation blocks.

### Blocker 1 · The explicit stop condition fires

High confidence. X397 §2a Q3–4, `plan.md:116–119`, `inference/_projection_leverage.py:849–862,1689–1697`. Two terms, nine or ten positive rows in **every** fold, randomized treatment, constant effect 1, independent uniform errors. One singleton arm suffices. For seed 32025 I also ran the in-memory trial patch. Main gives 0.661204, variance 0.05329455, CI [0.204492, 1.117215], 85.206 deciding rows. Trial keeps estimate and variance, raises the lost share from .00973198 to .01014955 and withholds. This meets the stated stop criterion even though the fold has over four rows per term.

`ordinary.py` uses the supplied fit helper for frozen random splits, dummy learners and a known intercept/treatment MSM. On this linear path the two arm means per fold cost 20 residual df in total. The singleton's fraction of outcome variance is its squared inverse training propensity divided by their sum. Thus old/frac is the outcome fraction of total variance. The script changes exactly that part. Counts give qualifying splits, main shown, covered, newly lost, covered among losses, and main shown above 1%.

```python
import sys,warnings
warnings.simplefilter("ignore")
sys.path.insert(0,"plans/rows/X397/probes")
from lib import fit,model,np,pd
for n in (90,100):
    count=np.zeros(6,int)
    for j in range(500):
        r=np.random.default_rng(32000+j)
        f=r.permutation(np.arange(n)%10)
        a=r.integers(2,size=n)
        m=np.bincount(2*f+a,minlength=20)
        if min(m)!=1 or sum(m==1)!=1: continue
        count[0]+=1
        z=pd.DataFrame(dict(y=5+a+r.uniform(-1.73,1.73,n),a=a,x=np.arange(n),w=1.))
        e=list(fit(z,f,msm=model,fluctuation="linear").estimates.values())[1]
        c=e.deciding[0]; d=c.design; b=c.coefficients
        v=d.units.quadratic(b[None]).sum()
        lost=max(b@l@b for l in d.lost)
        # arm-specific outcome variance contributions proportional to 1/g^2
        g=(a.sum()-m[1::2])/(n-n//10)
        u=np.where(a,1/g[f],1/(1-g[f]))**2
        frac=u[m[2*f+a]==1].sum()/u.sum()
        old=lost/v
        new=old/(1-20/n*(1-old/frac))
        if not e.supplies_inference: continue
        hit=e.ci[0]<=1<=e.ci[1]
        count[1:]+=np.array([1,hit,new>.01,hit and new>.01,old>.01],int)
        if new>.01 and count[3]==1: print(n,j,m.tolist(),old,new,e.ci)
    print(n,count,flush=True)
```

```text
90 25 [1, 8, 7, 2, 4, 5, 3, 6, 5, 4, 2, 7, 5, 4, 3, 6, 5, 4, 4, 5] 0.009731981195392151 0.010149554981654653 (0.2044921339850138, 1.1172149840050283)
90 [121  81  77   6   5   0]
100 71 [5, 5, 6, 4, 6, 4, 8, 2, 6, 4, 5, 5, 9, 1, 3, 7, 6, 4, 6, 4] 0.009868564283547087 0.010289269178446076 (0.5570920533963236, 1.4591590585237426)
100 [84 56 53  4  3  0]
```

The screen alone finds 10 losses in 1,000 splits, eight covering. This is a lower bound on changes in this sample and too little evidence for nominal conditional coverage. The smallest containment I checked is to keep main for these well-filled, single-loss fits. It restores all ten including two misses. Keep the saturation guard and measure conditional coverage before accepting such an exception.

### Major 2 · The proposed residual df can cross three in the wrong direction

High confidence. X397 §§1–3, `plan.md:21,35–62,125–126`, `inference/_projection_leverage.py:1134–1153,1508–1541`, `inference/influence.py:1097–1101`.

Stack the block residual maps \(M=I-D(U'D)^{-1}U'\) with rows of D and U given by the pulls and scores. Put \(W=\mathrm{diag}(w)\), \(A=M'WM\). With fixed design, correctly centered initial errors of covariance \(\Sigma\), the numerator has mean \(\mathrm{tr}(A\Sigma)\). Misspecification adds \(\mu'A\mu\). For iid variance \(\sigma^2\), \(\mathrm{tr}A=\sum w_i\varphi_i\), so the proposed mean correction works for positive trace in the linear working model. Gaussian quadratic-form variance is \(2\mathrm{tr}(A\Sigma A\Sigma)\) by diagonalizing the whitened form. Moment df are \(\mathrm{tr}(A\Sigma)^2/\mathrm{tr}(A\Sigma A\Sigma)\). Exact scaled chi-square needs equal positive eigenvalues. The plan substitutes \(\mathrm{tr}(M'W^2M)\) for \(\mathrm{tr}(A^2)\).

* For weighted least squares with fixed design, WM is symmetric and M is idempotent, so A=WM and the denominators agree even for unequal weights. For a weighted mean with U=(1,9), D=(1,1), trace 1.8 and denominator 3.24 give df 1. Change the relative pulls to D=(1,1/9). Now M has rows (.5,−4.5) and (−1/18,.5). Trace 22.7778 and plan denominator 41 give **12.6543** for one residual direction. The corrected scale can be dominated by a single squared difference. With one residual direction the corrected scale is still a single squared normal, CV 141%. With two equal directions CV is 100%. With none it is undefined.
* Even equal weights need orthogonal projection. Let U=(1,1), D=(1,.1), possible for unequal logistic derivatives up to common scale. Trace is \(2(1+.01)/1.1^2=1.6694\) at rank one. Two blocks give 3.339 versus actual 2. The Gaussian probability below 1% is .00995 here. The cited .001370 and .07966 are correct for exact Gaussian df 3 and 1. The library checks **df plus one** against three and permits deciding df 2. That convention supplies no residual cutoff.
* For independent errors of unequal variance the scale averages variances with weights \(A_{ii}\), giving zero weight to a completely absorbed observation in an orthogonal fit. Three independent two-row means with within-pair correlation .9 estimate .1 times marginal variance, while the pair means have 1.9 times their iid variance. Unequal cluster sizes or correlations change df too. With perfect duplicates within each pair the scale vanishes. Cluster loss matrices cannot restore information absent in that scale.

Smallest fix is to use the trace ratio for the declared iid working model and label it a moment approximation. Keep the scale-free check where the covariance is unsupported. State independence, fixed pulls, local linearization, centering and distributional assumptions. Estimated logistic pulls and cross-fitted nuisances do not confer an exact finite-sample law. Below three §2 tests a share, so §1's blanket withholding is also inaccurate.

### Major 3 · A few residuals can all miss the variation, even with equal variances

High confidence in the mechanism, medium in the rates. X397 §§2–2a, `plan.md:55–60,111–116`, `inference/_projection_leverage.py:271–296,849–862`. Twenty pairs, k additional rows in fold zero, iid two-component continuous noise. Think of a common low measurement and a 20% chance of a higher one. The two arm counts in the large fold are 2+2, 3+2 and 3+3. Within-arm component agreement has probability ((.8^a+.2^a)(.8^b+.2^b)), giving .4624, .3536 and .2704. Then all residual information comes from tiny jitter. No split-dependent variance is needed. The same mechanism applies to rare outcomes. This fold geometry is unusual, so the rates below are conditional on it.

`edge.py` runs on main, then with `trial` as argument. The following shared `trial.py` applies the supplied diff in memory to the pinned source and rebinds imports. Neither checkout changes.

```python
import sys,re
from pathlib import Path
import cleverly.inference._projection_leverage as pl
import cleverly.inference.influence as inf
src=Path(pl.__file__).read_text(encoding="utf8").splitlines()
patch=Path("plans/rows/X397/probes/trial.patch").read_text().splitlines()
for i in reversed([j for j,s in enumerate(patch) if s.startswith("@@")]):
    pos,n=map(int,re.findall(r"\d+",patch[i])[:2])
    chunk=[]
    for line in patch[i+1:]:
        if line.startswith("@@"): break
        if not line.startswith("-"): chunk.append(line[1:])
    src[pos-1:pos-1+n]=chunk
exec("\n".join(src),pl.__dict__)
inf.correct=pl.correct
import cleverly.estimators.tmle as est
est.PointLeverage=pl.PointLeverage
for mod in list(sys.modules.values()):
    if getattr(mod,"__name__","").startswith("cleverly"):
        for k in ("PointLeverage","correct"):
            if getattr(getattr(mod,k,None),"__module__",None)==pl.__name__:
                setattr(mod,k,getattr(pl,k))
```

```python
import sys
sys.path.insert(0,"plans/rows/X397/probes")
from lib import fit,model,np,pd
if len(sys.argv)>1: import trial
for k in (2,3,4):
    out=np.zeros(4,int)
    for j in range(100):
        r=np.random.default_rng(7300+j)
        f=np.r_[np.repeat(np.arange(20),2),np.zeros(k,int)]
        a=np.arange(len(f))%2
        y=5+a+2*(r.random(len(f))<.2)+r.uniform(-.001,.001,len(f))
        z=pd.DataFrame(dict(a=a,y=y,w=1.,x=np.arange(len(f))))
        e=list(fit(z,f,msm=model,fluctuation="linear").estimates.values())[1]
        if e.supplies_inference:
            hit=e.ci[0]<=1<=e.ci[1]
            out+=np.array([1,hit,abs(e.psi-1)<=1.96*np.sqrt(.64*sum((np.bincount(f)/len(f))**2*(1/(np.bincount(f)//2)+1/((np.bincount(f)+1)//2)))),e.variance<.04],int)
    print(k,out,flush=True)
```

```text
main                 trial
2 [46 41 46 40]      2 [0 0 0 0]
3 [41 36 41 37]      3 [41 36 41 37]
4 [33 30 33 31]      4 [33 30 33 31]
```

Columns count shown, covered, covered with known variance among shown, and shown with variance below .04. Each line has 100 attempts. The oracle uses the fold-size-weighted difference of arm means, independent errors and variance .64 (jitter adds 0.00000033). It keeps the same eligibility screen. The normal critical value is a diagnostic. At three df the gain needed to reach .925 is two covers, and the oracle gains five. At four it needs one and gains three. Conditioning on tiny fitted residuals selects the sample, so unconditional unbiasedness cannot license those intervals. Below three the guard removes 41 covers and five misses. The smallest conservative fix tested by the design is to use the outcome-only share for all these cases. At least 38 of 44 rows are singleton scores with near-balanced propensities, so it withholds all 300. This costs real intervals. Add this law on both sides of the switch before choosing a cutoff.

### Major 4 · Score assessment changes silently and the joint test does not check every contrast

High confidence. X397 §§2a, 3, 6, `plan.md:92–103,124–126,163`. The call graph itself demonstrates the scope gap.

* `study.py:7801` → `effect_curves.py:2596,2829–2889` builds a **solved** `PointLeverage.fluctuation` for pooled score risks and calibration, alongside separate projection and plug-in pieces. It calls `correct` directly, including clusters and replicates. A flag set inside that constructor reaches these estimates even without a working-model argument. Restrict opt-in to intended callers or add score assessment to tests, docs and the study inventory.
* `estimators/tmle.py:11893–11900,11982–11986,12275–12300`, `targets/base.py:668–694`, `inference/influence.py:7154–7165,7416–7446` include continuous dose (initial residual, `solves=False`, exempt it), conditional differences and ratios, fixed reduced-regression corrections, pooled strata and marginal ratio versus subset solves. Some indexed calls bypass leverage. A failed fold can coexist with a small pooled score (`tmle.py:11696–11736`), and declared stopping widens intervals (`11940–11947`). A solved-piece flag does not prove convergence. Specify precedence and test failed, stopped, empty and unobserved cells separately.
* `longitudinal/msm.py:911,1254,1585` including SDR, `longitudinal/hazard.py:4788,6209` including joint causes, and `longitudinal/blip.py:895` use `correct_working_model` at `inference/_projection_leverage.py:1234`. Keep these unmarked even with a single residual column.
* `effect_curves.py:314–322,416–438` screens selected coefficients then calls the joint law per split. It never calls `combine` on all directions. With total I and loss .008 times the two-by-two all-ones matrix, each axis passes at .8%, while the sum fails at 1.6%. This is a matrix counterexample to the claimed implication, not an observed fit. Curve points do evaluate the combination directly at lines 632–639. Correct the table and test the joint policy explicitly. If every tested direction must pass, check the largest generalized loss eigenvalue on that span.

### Major 5 · Some saturated modifier fits have an exact regression interpretation

High confidence. X397 §2a Q3 and §9, `plan.md:112,177`, `inference/influence.py:7385–7435`. With one continuous modifier, two rows per fold, balanced randomized pairs, fixed initial 5.5 on the outcome scale and a linear update, the two independent equations interpolate the pseudo-outcomes (2(2A-1)(Y-5.5)). The fitted conditional difference at each observed modifier equals that row's pseudo-outcome. Projecting onto intercept and x is OLS on **independent rows**. By contrast, in the arm MSM the same noisy difference occurs twice. Here replacement is algebraic. It does not require a lucky variance match.

`em.py` uses the shared helper and `trial.py` above. Counts give shown, covered, agreement with OLS and coverage of the regression t interval.

```python
import sys
sys.path.insert(0,"plans/rows/X397/probes")
from lib import fit,np,pd,DummyRegressor
from cleverly.effect_modification import EffectModification
from cleverly.bases import Linear,Modifiers
from scipy.stats import t
if len(sys.argv)>1: import trial
for n in (20,):
    out=np.zeros(4,int)
    for j in range(100):
        r=np.random.default_rng(45000+j)
        x=r.normal(size=n)
        a=np.arange(n)%2
        y=5+a+r.normal(size=n)
        z=pd.DataFrame(dict(x=x,y=y,a=a,w=1.))
        b=fit(z,np.arange(n)//2,fluctuation="linear",
              outcome_learner=DummyRegressor(strategy="constant",constant=.275),
              effect_modification=EffectModification(Linear(["x"]),Modifiers(["x"])))
        e=list(b.estimates.values())[0]
        X=np.column_stack([np.ones(n),x])
        V=np.linalg.inv(X.T@X)
        u=2*(2*a-1)*(y-5.5)
        beta=V@X.T@u
        h=t.ppf(.975,n-2)*np.sqrt(V[0,0]*sum((u-X@beta)**2)/(n-2))
        out+=np.array([e.supplies_inference,e.supplies_inference and e.ci[0]<=1<=e.ci[1],
                       abs(beta[0]-e.psi)<1e-7,abs(beta[0]-1)<=h],int)
        if j==0: print(e.psi,beta[0],e.inference,h,flush=True)
    print(n,out,flush=True)
```

```text
0.9962851690369506 0.9962851690369499 sparse_arm_plugin 1.0561277198517007
20 [100  95 100  94]
0.9962851690369506 0.9962851690369499 few_deciding_units_plugin 1.0561277198517007
20 [  0   0 100  94]
```

All 100 fits lose the interval in this small paired design. This is a conditional rate, with a deliberately correct fixed midpoint. The smallest exception tested is to use the usual residual variance and t with 18 df in this exact iid Gaussian linear subcase. It recovers 94 covers and has theoretical 95% coverage under the stated model. It gives no general license for learned offsets, unequal propensity, nonlinear targeting or arbitrary saturation. Either delimit this exception or describe the genuine loss and narrow the best-possible claim.

### Major 6 · B restores an undercovered interval even with equal variance and no lost rows

High confidence. X397 §§2a, 3, 5, `plan.md:80–87,123,151–159`, `inference/_projection_leverage.py:1447–1481,1686–1697`, `inference/influence.py:1772–1821,2856–2871`, `inference/delta.py:453–472`.

Use the plan's smallest restored cell. Independent continuous outcomes have effect 1 and variance 1 in each arm, with a 20% tail in opposite directions. This models groups near opposite ends of a scale. With probability .8⁸ = .16777 none of the eight weighted rows sees its tail. The observed difference is then near 2 with almost no residual variation. Even allowing ±.052 jitter per row, the effect error exceeds .895. The absolute curve terms are at most .406 before weight normalization, SE below .148 and the skew-widened critical value below 4.03. The interval misses on this whole event. This is a risk for a small weighted subgroup, not a population frequency estimate. The random-split frequency for this exact pattern in large studies is tiny.

`rare.py` counts shown, covered, covered substituting true variance .5 with the same directional critical value, and covered with a .51 minimum half-width.

```python
import sys
sys.path.insert(0,"plans/rows/X397/probes")
from lib import fit,model,np,pd
if len(sys.argv)>1: import trial
r=np.random.default_rng(39077)
f=np.repeat(np.arange(5),4)
a=np.arange(20)%2
out=np.zeros(4,int)
for j in range(100):
    u=r.uniform(-3**.5,3**.5,20)
    u=(2.5*((r.random(20)<.2)-.2)*(1-2*a)+.03*u)/np.sqrt(1.0009)
    z=pd.DataFrame(dict(y=5+a+u,a=a,w=1.*(f<2),x=np.arange(20)))
    e=list(fit(z,f,msm=model,fluctuation="linear").estimates.values())[1]
    if e.supplies_inference:
        lo,hi=e.ci
        hit=lo<=1<=hi
        err=abs(e.psi-1)
        q=(e.psi-lo if e.psi>1 else hi-e.psi)/np.sqrt(e.variance)
        out+=np.array([1,hit,err<=q*np.sqrt(.5),err<=max(.51,q*np.sqrt(e.variance))],int)
        if not hit and out[0]-out[1]==1:
            print(j,np.round([e.psi,e.variance,e.effective_df,lo,hi],6))
print(out)
```

```text
main  [0 0 0 0]
trial 10 [1.964121e+00 2.190000e-04 7.000000e+00 1.929162e+00 1.999584e+00]
      [100 90 100 90]
```

The modest widening failed. The smallest safe containment tested is to retain withholding in this eight-row cell, losing all 90 covers as well. With known bounds a conservative alternative is Hoeffding's interval. For range 2.604 per arm and four independent rows per arm its half-width is 2.501, which covers even the no-tail event. Those bounds require outside knowledge.

**Independent feasibility calculation.** For these balanced, constant-nuisance cells let k=2mF and n include weightless rows. The estimate is the mean fold difference. Its true variance is 4/k. Each active curve term before weight normalization is twice a signed within-arm residual divided by √(1−1/m), plus the centered fold difference divided by √(1−1/k). At m=1 omit the first term. The cross product sums to zero. For m>1 expected reported/true variance is n/(n−1) times [1+(F−1)/(k−1)]. The extra term counts some fitted noise twice. At m=1 only the second term remains. Thus the variance ratio can exceed one even as coverage fails.

`mc.py` uses 20,000 draws per row in small batches. Columns give m, F, tail indicator, mean variance ratio, coverage using the library formula before withholding, coverage substituting true variance with the same critical values, coverage using independent fold differences with t(F−1), and mean effective df.

```python
import numpy as np
from scipy.special import stdtrit
r=np.random.default_rng(61073)
for m,F,h in [(1,5,0),(1,20,0),(2,2,3),(2,4,1),(3,3,2),(30,4,1)]:
    k=2*m*F; n=k+2*m*h
    for rare in range(1+(m==2)):
        total=np.zeros(5)
        for j in range(100):
            u=r.uniform(-3**.5,3**.5,(200,F,m,2))
            if rare:
                u=(2.5*((r.random(u.shape)<.2)-.2)*[1,-1]+.03*u)/np.sqrt(1.0009)
            b=u.mean(2)
            d=b[:,:,1]-b[:,:,0]
            e=d.mean(1)
            x=np.broadcast_to(((d-e[:,None])/np.sqrt(1-1/k))[:,:,None,None],u.shape)
            if m>1: x=x+2*(u-b[:,:,None,:])*[-1,1]/np.sqrt(1-1/m)
            x=x.reshape(200,k)
            s=(x*x).sum(1)
            df=np.maximum(5,2*s*s/((x*x-s[:,None]/k)**2).sum(1))
            if k<40: df=np.minimum(k-1,df)
            q=stdtrit(df,.975)
            a=(x**3).sum(1)/(6*s**1.5)
            t=q+np.maximum(0,-np.sign(e)*a*(2*1.959964**2+1))
            v=s*n/((n-1)*k*k)
            oracle=4/k
            paired=stdtrit(F-1,.975)*d.std(1,ddof=1)/np.sqrt(F)
            total+=[sum(v/oracle),sum(abs(e)<=t*np.sqrt(v)),
                    sum(abs(e)<=t*np.sqrt(oracle)),sum(abs(e)<=paired),sum(df)]
        print(m,F,rare,np.round(total/20000,5))
```

```text
1 5 0 [0.49136 0.8279  0.9861  0.9464  8.99996]
1 20 0 [0.49835 0.8383 0.9593 0.9464 64.528]
2 2 0 [1.19625 0.9506 0.98885 0.9489 6.98537]
2 2 1 [1.20351 0.8308 0.99085 0.7093 6.55835]
2 4 0 [1.26476 0.9681 0.9767 0.95025 14.82915]
2 4 1 [1.26038 0.96905 0.97575 0.9361 12.83042]
3 3 0 [1.15348 0.9662 0.97525 0.94855 16.85799]
30 4 0 [1.01563 0.953 0.9525 0.95225 569.61611]
```

In the skewed eight-row cell the required gain is .0942 and the oracle gains .16005. At saturation the uniform 20-fold shortfall is .0867 and the oracle gains .1210 before A. Keeping A's veto would show zero even with truth. The fold t alternative gains .1081 there but fails badly on the skewed eight-row law. Fold independence needs justification with shared training data. All four planned uniform cells are feasible. This calculation checks the mechanism and does not consume the reserved study draws.

### Major 7 · The study runner and fallback cannot enforce the decision

High confidence. X397 §§2a, 4–5, 8, `plan.md:119,137–145,149–159,173`, `probes/cells.py:1–4`, `probes/lib.py:14–29`.

* The runner fixes seed 5000+j, groups unlike cells under one R, has no exponential mode and reads only the last coefficient. In particular group c mixes 500- and 2,000-fit cells. Exceptions are counted separately. A run with 500 exceptions has zero shown. Require a cell manifest, explicit disjoint seed streams, a supported outcome range for the exponential law, successful fits and expected reasons per named coefficient and contrast. An always-wide interval passes the coverage gate. Add a variance or width check and the small skewed cell. For independent draws the exact one-cell probability is `binom.sf(1849,2000,p)`, .997298 at .94 and .00006378 at .90. Four independent .94 cells pass with .98923 probability.
* T2 is weak against its named mutation. In the equal-arm linear uniform case with an extra pair, dropping the fallback but retaining rescaling gives scale (S=(d_0^2+d_1^2)/4) for within-arm differences in the only enlarged fold. Outcome variance is 4S, lost fraction 38/42. Projection variance P is at most 12 since differences lie between ±2√3. A mutant escapes only if (S ≤ .01P/[4(38/42-.01)]≤ .03353). The joint difference density is bounded by 1/12, so escape probability is at most (4π(.03353)/12=.0352). Even this loose bound gives at least .48 probability that 20 independent seeds miss the mutant. Force near-identical outcomes within the enlarged arm cells and unequal singleton differences, then assert both shares.
* T3 checks the scale but cannot check df. T4 needs a threshold crossing. T5 must compare variance by the stated factor, SE and centered half-width by its square root. Deleting zero rows in (2,2,3) produced `DataError: need at least 10 observations; got 8` at `data/causal_data.py:1051`. Use (2,4,1) for deletion and a hand oracle for eight.
* T6 needs a partially saturated cluster and a binary linear replicate case. T7 cannot distinguish a correct guard from the old unread block by status alone. T8 needs a rescaled basis and clustered version. T9 should assert the unread direction. T10 should assert zero lost share where there is no structural loss.
* Failure of (1,20,0) or its extra-pair variant implicates A directly because B is inactive. Shipping A alone then ships the failed rule. Run A-only gates first and stop on any such failure. Only a B-specific failure can justify A alone. The existing usual-size stop already fires before implementation.

### Major 8 · The binary feasibility result depends on the units of the basis

High confidence for the prototype. X397 §§2–4, `plan.md:62,125–126,143`, `probes/trial.patch:137–160`. Dividing the last quadratic by the squared score norm a second time gives φ = −1 + 1/‖U‖² at saturation. A change of units can turn zero into a positive value. The equal-variance branch also skips clusters and replicates. The written φ formula avoids that division.

```python
import sys
sys.path.insert(0,"plans/rows/X397/probes")
from lib import fit,np,pd,MSM,DummyClassifier
if len(sys.argv)>1: import trial
for scale in (1,.1):
    def design(a,d):
        return scale*np.column_stack([np.ones(len(d["x"])),np.broadcast_to(a,len(d["x"]))])
    model=MSM(design=design,terms=("i","a"),link="identity",design_kind="known")
    count=np.zeros(3,int)
    for j in range(20):
        r=np.random.default_rng(1994+j)
        a=np.arange(40)%2
        z=pd.DataFrame(dict(y=1.*(r.random(40)<.3+.4*a),a=a,x=np.arange(40),w=1.))
        e=list(fit(z,np.arange(40)//2,msm=model,fluctuation="linear",
                   outcome_learner=DummyClassifier(),q_bounds=None).estimates.values())[1]
        c=e.deciding[0]
        count+=np.array([e.supplies_inference,e.supplies_inference and e.ci[0]<=.4/scale<=e.ci[1],
                         c.design.unestimable_shares(c.coefficients)[0]>.01],int)
    print(scale,count,flush=True)
```

```text
scale   main         trial        fixed
1       [20 16 0]    [0 0 20]     [0 0 20]
0.1     [20 16 0]    [20 16 0]    [0 0 20]
```

Counts give shown, covered, above the loss threshold. Same 20 randomized outcome draws per scale. The problem appeared every time in this saturated paired design. For the fixed run I used `adjust.py` in place of `trial.py`, changing `"\n".join(src)` to `"\n".join(src).replace(" / np.sum(u0[at]**2, axis=1) * 1.0","")`. This fixes the scalar example. For all routes compute a separate equal-variance loss and total. Subtract the actual binary working total before adding the new one. A scalar scale gap times the equal-variance shape cannot in general remove the original row-specific Q*(1−Q*) contributions.

### No finding

* **Weightless block bookkeeping.** Positive-weight rows define blocks after subsetting. Zero weights add no score or pull. A positive-weight block with no observed outcome must remain unread. In `b.py` (seed 20712, balanced uniform linear MSM) I checked the formula above against the trial. Main withheld all four padded cases. For (m,F,h)=(2,2,3), trial gave estimate 1.203993, variance .328303, eight deciding rows, effective df 7 and upper critical 2.381776. For (2,4,1) the estimate was 1.347770, variance .407513 versus .412946 after deletion, 16 deciding rows, df 15 and upper critical 2.132867. For (3,3,2) variances were .303296 versus .310433, df 17. For (30,4,1) they were .016346 versus .016360, 240 deciding rows, deciding df 239 and effective df 539.227 because the cap ends at 40 units. The skew correction explains the asymmetric critical values. All available deletion comparisons matched the variance factor. This verifies implementation arithmetic in these cells.
* **Estimand and downstream records.** The intervention projection and its gradient stay fixed. Causal interpretation still requires consistency, exchangeability, positivity, observation assumptions and identifiable design. Inference still needs nuisance-rate and remainder control. `inference/influence.py:7241–7262,5994–6020` keeps the first-order curve for refit routes and retains split records when all splits have them. `inference/results.py:1048–1074` rereads eligible combinations. `inference/cluster_jackknife.py:628–650,804` and `inference/replicate.py:1060–1090` distinguish variance-only loss from extrapolation in a refit. Preserve that distinction on replay. `estimators/serialize.py:289–316` loads as saved without migration. Use defaults for old records and test both old and new copies.
* **X380 order.** Compatible under X380 §2, `plan.md:118–137`. Renumber blocks and compute X397 loss metadata inside the linear correction first. Keep original unit matrices, replicate form and curve intact. Apply X380 once to the complete system per split using its original T, never the loss-adjusted denominator. Preserve X397 fields when replacing the curve and any stored reported variance. Then apply first-order retention where required and read loss, silent shares and df for each combination. Mixing cannot recover a missing direction. A subset must never choose a new mixing weight.

### Limits

I did not run a suite or registered study. The reported historic counts and the no-rerun claim remain unverified. Sparse checkout omitted `tests/canonical/{conditional_projection,score_assessment,score_assessment_compositions,tmle3_msm,tmle3_stratified_msm,hazard_msm,blip_projection}/replicates.parquet`, corresponding property tables and compressed pilot data. I reviewed X380 from its plan only. Cluster, replicate, persistence, joint, convergence and repeat behavior were source checks. I did not estimate their real-world prevalence. No sandbox refusal occurred.

### Commands and tools used

PowerShell with `Get-Content`, `Get-ChildItem`, `Resolve-Path`, `Select-Object`, `Select-String`, `ForEach-Object`, `[IO.File]::WriteAllText`, `rg -n`, `git -C plans rev-parse HEAD`, `git -C tmle rev-parse HEAD`, `git -C tmle ls-files -t`. Single-threaded `env/Scripts/python.exe -c` for imports, matrix traces, chi-square and binomial probabilities. Python scripts `ordinary.py`, `check.py`, `edge.py`, `em.py`, `b.py`, `mc.py`, `rare.py`, `binary.py` and `fixed.py`, with `trial.py` and `adjust.py` for in-memory comparisons. NumPy, SciPy, pandas, scikit-learn and cleverly.
