**Amend** · 2 blockers, 7 majors, 3 minors

Keep the scenario check, but fix declared-probability replay and the bounded outcome generator before implementation. In one binary example the actual interval covers 61.1% while every selected row covers about 93.4%. In another, a sound interval produces a low row more than 72% of the time. Both results come from binomial calculations with no simulation error.

### 1. Blocker · Declared assignment disappears on refit

§§2a, 3, 4, `plan.md:151,192,252`, `data/causal_data.py:2432–2445,2476`, `proto.py:87`. High confidence.

Subsetting preserves the declaration. Replacing treatment then drops it whenever a code changes. In a fair randomized sample of 200 this happens with probability 1 − 2⁻²⁰⁰. Even correct simulated treatment frequencies pass test 2 while the refit silently estimates treatment. A known-score ATT also loses a required input. The prototype separately passes the probabilities back, so its evidence bypasses this path.

Restore the subset declaration after replacement, preserve the outcome family explicitly and assert the refitted probabilities. The two columns show declaration present and range of fitted probabilities on the same draw.

```python
import numpy as np, pandas as pd
from dataclasses import replace
from cleverly.estimators import TMLE
r=np.random.default_rng(412)
n=200
d=pd.DataFrame(dict(X=r.normal(size=n),A=r.integers(2,size=n),Y=r.integers(2,size=n)))
f=TMLE(cross_fit=False,estimands=("ate",),random_state=1).fit(
 d,outcome="Y",treatment="A",covariates=["X"],treatment_probabilities=np.full(n,.5)).single()
s=f.data.subset(r.integers(n,size=n))
b=s.with_treatment(r.integers(2,size=n)).with_outcome(r.integers(2,size=n))
for z in (b,replace(b,known_treatment=s.known_treatment)):
 print(z.known_treatment is not None,round(np.ptp(f.estimator.refit(z).nuisance.propensity.values[:,1]),5))
```

```text
False 0.13742
True 0.0
```

### 2. Major · The screen can reward an incorrect table and reject a correct one

§5, `plan.md:269–295`, `scope.md:40`, `cautions.md` §4. High confidence.

Exact binomial calculations below have no simulation error. With independent outer samples the 48/60 tail at detection probabilities .50, .80, .90 and .92 is .00000159, .57644, .99432 and .99921. The quoted .90 and .92 calculations are sound. The 59/60 pools different laws with shared seeds (`proto.py:147,159`), omits the .65 case from run 3 and uses 150 draws. It cannot establish .90 detection per law at 400.

For 400 shown define q(p) = Pr(368 ≤ Bin(400,p) ≤ 396). At p = .95, .96, .97 this gives .99623, .99984, .99794. Equal mixing of .96 and .98 gives .97944 and Pr(Bin(60,q) ≥ 51) = .9999996. At q = .94 the latter is .99713. Variation needs a distribution and withholding needs a denominator.

* A correct minimum with population coverage .89 and four other rows at .95 gives Pr(Bin(400,.89) ≤ 359) = .70706. Even an oracle selecting that row clears 48/60 only .07131 of the time if the other rows never trigger (at most .000057 extra detection per sample by union bound). To get .80 detection needs a gain of .093 in detection. Reselecting the same best row cannot supply it.
* A broken generator returning .95 for all ordinary fitted rows and a .50 stress row in 20 of 60 ordinary samples, .95 elsewhere, easily clears both ordinary criteria. Even 20 alarming tables leave the median near .95. On thin laws a bogus zero minimum always wins. Neither comparison uses the 4,000-dataset reference. An accurate fitted row at .99 clears 51/60 only .00000284 of the time. A miss alone does not diagnose a generator fault.
* For the weak law with identical rows at .92, Pr(Bin(400,.92) ≤ 365) = .31527. Thirty such low counts are necessary and 31 sufficient for a median below .915, bounding success between .000934 and .00219. At .91 the bounds are .91258–.94689. For the ordinary median gate with identical .925 rows the analogous bounds are .73418–.81153. Dependence matters. A five-point upward error from .84 to .89 still clears the weak median gate with near certainty.
* At .95 the chance one row reads under .90 is .003603 at 150 and .00001417 at 400. Five rows give upper bounds .01802 and .000071. Identical rows have zero selection bias. Common draws need not reduce noise for opposite misses. A constant two-point correction is unjustified.

Predeclare a limit on the fraction of alarming ordinary tables, count absent and zero-shown rows separately, and check both directions against independently enumerated fixed populations. Test a deliberately corrupted row and a correct near-boundary row. Report uncertainty on detection and use a prespecified inconclusive region. State how this diagnostic adapts the owner's 1,000-draw, spread and uncautioned-subset requirements. The 60 outer samples address a different question. Run the weakest gates before the full screen and specify whether report-only X391/X406 misses can stop shipment.

### 3. Blocker · Continuous populations can be impossible

§§2, 4, `plan.md:75–77,88–91,252–255,262`, `utils/bounds.py:681–692,717–722`, `proto.py:43–47,74–85`. High confidence.

For any Y in [0,1], E(Y²) ≤ m, hence variance ≤ m(1−m). Beta precision is m(1−m)/v − 1. With residual SD .2 and m=.02 this is −.51. At a limit of 0 or 1 the variance must be zero. A bounded score with 100 people at g=.01 has ≤1 follower with probability .99¹⁰⁰ + .99⁹⁹ = .73576. Both endpoints are then required if that cell wins. Even zero residual variance at an interior mean needs a point mass. The prototype never exercises this generator.

Use endpoint and zero-variance atoms. Specify a feasible dispersion, for example calibrate a common variance fraction at baseline then hold it fixed. At baseline m=.5 and v=.04 the fraction is .16, precision 5.25, giving v=.003136 at .02 and 0 at either endpoint. Print the changed assumption and test second moments.

Without declared bounds the library pads the observed range. With observed [0,10], predictions −.5 and 8 fit its [−1,11]. Equal weights give 3.75. Pulling halfway toward 0 leaves −.25 outside the claimed range. Also a mean of 10 plus centred residuals ±2 produces 12 half the time. Distinguish limits on the group mean from support of predictions and draws. Keep the fitted means, describe the extrapolation, and specify whether residuals are pooled after centring as in the prototype. Two arms with residuals ±1 and ±3 in equal numbers then both get variance 5 instead of 1 and 9.

### 4. Major · One stratum follower can abort 2,000 refits

§§2a, 4, `plan.md:156–158,258`, `estimators/drtmle.py:1333–1337`, `estimators/_strata.py:338–347`, `validation/_failures.py:71–90`. High confidence.

One treated member in a stratum guarantees an empty training cell in its held-out fold. The current guarded fit raises a plain library ValueError. The proposed filter propagates it. The prototype catches everything. For this ordinary 6% stratum the exact chance of one treated and at least one control there is .01333 per redraw and .99534 at least once in 400. Those are cell probabilities, before competing preflight errors. Translate this specific support error to DataError or precheck the drawn split. The same failure then counts once. Keep unrelated errors fatal.

```python
import warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression as LR, LinearRegression as O
from cleverly.estimators import DRTMLE
from cleverly.validation._failures import recordable
r=np.random.default_rng(412)
d=pd.DataFrame(dict(S=np.arange(200)<12,X=r.normal(size=200),
 A=np.arange(200)%2,Y=r.integers(2,size=200)))
f=DRTMLE(cross_fit=True,n_folds=5,estimands=("ate",),random_state=1,
 reduced_outcome_learner=O(),reduced_mechanism_residual_learner=O(),
 outcome_learner=LR(),treatment_learner=LR()).fit(d,outcome="Y",
 treatment="A",covariates=["X","S"],strata=["S"]).single()
a=d.A.to_numpy().copy()
a[:12]=0
a[0]=1
try: f.estimator.refit(f.data.with_treatment(a))
except Exception as e:
 print(f["ate"].supplies_inference,type(e).__name__,recordable(e),str(e).split(' for a')[0])
 print("record after translation",recordable(__import__("cleverly").exceptions.DataError(str(e))))
g=f.nuisance.propensity.values[:,1]
u=g[:12].sum()/200
p=200*u*((1-u)**199-.94**199)
print(round(p,5),round(1-(1-p)**400,5))
```

```text
True ValueError False inside baseline stratum S=True: a cross-fitting fold has no trainable rows
record after translation True
0.01333 0.99534
```

### 5. Major · All five rows reassure despite visible treatment heterogeneity

§§2, 2a, 4, `plan.md:83–102,114–115,256–257`, `proto.py:32–41,58–60`. High confidence in this counterexample. Its frequency across applications is unknown.

Consider 20,050 independent records in three baseline categories with masses proportional to (50,12000,8000), true treatment scores (.04,.09,.10), treated risks (.5,.8,.095) and control risk .5. Use a correct fixed score predictor through the estimated route, a .10 floor, calibration off and an arm-only outcome fit. This isolates truncation with an omitted outcome predictor. A declaration would refuse that floor. The example has ordinary binary data and some deliberately simple learner settings.

For the following input the shipped interval misses .517955. The fitted risk is .494687. Expected treated counts accumulate to 2, 1082 and 1882. The 1024 threshold keeps only the first category. At 2048 it takes everyone. The omitted prefix has 855 events among 1082 followers. The last category has 76 among 800. Pooling nearly cancels the discrepancy.

```python
import numpy as np,pandas as pd,warnings
from sklearn.base import BaseEstimator,ClassifierMixin
from sklearn.dummy import DummyClassifier
from cleverly.estimators import TMLE
warnings.filterwarnings("ignore")
class Score(ClassifierMixin,BaseEstimator):
 def fit(self,X,y,sample_weight=None):
  self.classes_=np.array([0,1])
  return self
 def predict_proba(self,X):
  p=np.asarray(X)[:,0]
  return np.c_[1-p,p]
r=np.random.default_rng(412)
x=np.repeat([.04,.09,.1],[50,12000,8000])
a=np.zeros(len(x),int)
y=r.integers(2,size=len(x))
for p,k in zip([.04,.09,.1],[1,854,76]):
 i=np.flatnonzero(x==p)[:round(p*(x==p).sum())]
 a[i]=1
 y[i]=0
 y[i[:k]]=1
f=TMLE(cross_fit=False,estimands=("ey1",),outcome_by_arm=True,
 outcome_learner=DummyClassifier(),treatment_learner=Score(),
 g_bounds=(.1,.9),calibrate_propensity=False,random_state=1).fit(
 pd.DataFrame(dict(X=x,A=a,Y=y)),outcome="Y",treatment="A",covariates=["X"]).single()
e=f["ey1"]
print(e.psi,e.std_error,e.ci,e.interval_scale,e.effective_df)
print(np.unique(f.nuisance.propensity.values[:,1]),np.unique(f.nuisance.outcome.arms[1]))
```

```text
0.49468650371944745 0.010823868447715107 (0.47348076326186933, 0.5159113787158595) range_logit 1881.0
[0.04 0.09 0.1 ] [0.4946865]
```

Here is the independent calculation. For masses w and treated means m, K ~ Bin(n,w·g) and J given K ~ Bin(K,Σwgm/(w·g)). All treated clever covariates are 10. The estimate h=J/K solves the score exactly. The curve is 10A(Y−h), the leverage variance factor (K+1)/(K−1), and the interval uses t with K−1 df on logit scale (`inference/influence.py:2193–2206,2357–2371,3017–3037,3534–3546`). Thus the half-width there is t × √[100K(K+1)/((K−1)n(n−1)h(1−h))]. It reproduces the library upper limit on that scale. Summing the binomial masses gives the following coverages. **No simulation error**. K outside 1500–2300 has probability below 6×10⁻²². For these laws treated risks averaged among followers lie between .45 and .71, so excluding h outside [.20,.95] costs less than 10⁻⁷⁰ by the binomial concentration bound. The sum includes the central acceptance region.

| Group | Score before common SE division | Lower | Half | Fitted | Half | Upper |
|---|---:|---:|---:|---:|---:|---:|
| Selected first | .0008712 | .93386 | .93424 | .93442 | .93425 | .93390 |
| Everyone | .0007484 | .93428 | .93442 | .93442 | .93436 | .93437 |
| Skipped first two | .0082900 | .87675 | .92116 | .93442 | .91568 | .84988 |

The last line below also evaluates the ordinary law in finding 11.

```python
import numpy as np
from scipy.stats import binom as B,t,beta
from scipy.special import logit
def coverage(n,w,g,m):
 k=np.arange(1500,2301)[:,None]
 h=np.arange(300,2000)/k
 v=np.maximum(h*(1-h),1e-12)
 z=t.ppf(.975,k-1)*np.sqrt(k*(k+1)/(k-1)/(.01*n*(n-1)*v))
 p=w@g
 b=(w*g)@m/p
 ok=(h<.95)&(abs(logit(h.clip(.01,.99))-logit(w@m))<=z)
 lo=300+ok.argmax(1)[:,None]
 hi=1999-ok[:,::-1].argmax(1)[:,None]
 assert np.all(ok.sum(1)[:,None]==hi-lo+1)
 return round(float(((B.cdf(hi,k,b)-B.cdf(lo-1,k,b))*B.pmf(k,n,p)).sum()),6)
w=np.array([50,12000,8000])/20050
g=np.array([.04,.09,.1])
print(coverage(20050,w,g,[.5,.8,.095]))
q=931/1882
for k,j,i in [(2,1,1),(1882,931,3),(1082,855,2)]:
 l,u=beta.ppf(.025,j,k-j+1),beta.ppf(.975,j+1,k-j)
 print([coverage(20050,w,g,np.where(np.arange(3)<i,r,q))
        for r in [l,(l+q)/2,q,(u+q)/2,u]])
print([coverage(20000,np.array([.04,.96]),np.array([.00125,.1]),[r,.5])
       for r in [0,.25,.5,.75,1]])
```

```text
0.611208
[0.93386, 0.934245, 0.934416, 0.934254, 0.933896]
[0.934277, 0.934415, 0.934416, 0.934358, 0.934367]
[0.87675, 0.92116, 0.934416, 0.915675, 0.849877]
[0.560849, 0.842889, 0.940416, 0.842889, 0.560849]
```

Actual coverage is **.61121**. The interval misses in 38.88% of samples. The grid skips that prefix whenever the second category alone exceeds 1024/.09 people, since total expected followers cannot exceed 2005. The exception has probability ≤2.06×10⁻¹⁹. The first cell has exactly two followers split one each way with probability .13534. The problem is frequent under this law. With probability at least .9350 all of the following hold by binomial tails and a union bound. Category one has ≤75 people and ≤4 treated, category two has 11600–12400 people, K≥1600 and h in [.46,.54]. The last exclusion costs ≤2 exp(−2×1600×.04²). Both eligible sets then have both sides. In any of the five populations the redraw treatment share p lies in [.093591,.095], truth u in [.42,.58], and |u−b| ≤ .001170 where b is the treated risk. This follows from changing at most 75/20050 people by ≤.54 and weighting them by .04/p, or changing everyone equally.

For reproducibility I bounded conditional coverage by partitioning [.42,.58] into bins of width .00005. For each K from 1550 to 2200, keep central J/K in [.30,.70] whose interval contains the whole bin. These are consecutive counts. Their binomial probability is unimodal in b, so take the smaller probability at the two bin ends expanded by .001170, then the minimum over bins. Replace each K bound by the minimum from there to 2200. Average this nondecreasing bound at the smallest p and subtract the upper K tail at .095. Using unrounded inputs gives ≥.92828 per row. Thus Pr(any of five under .90) ≤5 Pr(Bin(400,.92828) ≤359) <.072 on this event. Across original samples the probability of a miss **and** five rows at least .90 exceeds .25 by subtraction, without assuming independent worlds.

At 400 shown, row simulation SEs would be 1.24 points for all five selected rows and 1.62–1.79 for the two repaired endpoints. For this input even an oracle picking the worse available group gets at most 5 × .003899 = .0195 probability of a row under .90 by the union bound. The .80 target needs at least .7805 more. Dropping the divisor cannot do it. Add the last tied prefix before the limiting threshold in g, here g < .10, and retain the divisor and the same limits. The winning upper row alone then triggers with probability .99790. Test the analogous upper clip and use the stratum's own counts. This demonstrates detection on this input, without claiming a full screen.

The diagnostic remains useful for the selected assumptions. Replace “the group that matters most” with “the group selected for this check” and say that differences within pooled groups and simultaneous errors in both arms can escape it.

### 6. Major · Fold-specific predictions can introduce an unobserved confounder

§2, `plan.md:56–68,101–102`, `estimators/base.py:869–878`, `proto.py:65–68,82–86`. High confidence.

The redraws are iid conditional on the original fit. Seeing a covariate twice does not copy treatment or outcome noise. But two *source* rows with identical recorded W can have different out-of-fold predictions. With hidden source index I the proposed causal mean in that cell is E[mᵢ], while the observed treated regression is E[gᵢmᵢ]/E[gᵢ]. Their difference is Cov(gᵢ,mᵢ)/E[gᵢ]. Equally common pairs (.2,.2) and (.8,.8) give .50 versus .68. This contradicts the no-missing-confounder claim and can make a sound procedure look biased. It also affects conditional effects. The structural truth for a simulation intervening on the hidden indices remains well defined.

A randomized discrete example has different scores in 20/20 cells in each split. The discrepancy is small here. Columns give inference shown, varying cells, zero-mass cells, proposed mean, observable standardization and the result after averaging both predictions separately within identical covariate cells. Do this before choosing groups, including stratum and observed design features in the key. Preserve declarations, and flag a declaration varying within otherwise indistinguishable cells. Repeat the truth check after each shift.

```python
import warnings,numpy as np,pandas as pd
from sklearn.tree import DecisionTreeClassifier as Tree
from cleverly.estimators import TMLE
warnings.filterwarnings("ignore")
r=np.random.default_rng(412)
x=np.repeat(np.arange(20),10)
a=r.integers(2,size=x.size)
y=r.binomial(1,.2+.5*a)
d=pd.DataFrame(dict(X=x,A=a,Y=y))
f=TMLE(cross_fit=True,n_folds=5,repeats=2,estimands=("ey1",),
 outcome_learner=Tree(),treatment_learner=Tree(),random_state=1).fit(
 d,outcome="Y",treatment="A",covariates=["X"]).single()
for nu in f.nuisances:
 g=nu.propensity.values[:,1].reshape(-1,10)
 m=nu.outcome.arms[1].reshape(-1,10)
 u=g.mean(1)
 v=m.mean(1)
 print(f["ey1"].supplies_inference,(np.ptp(g,1)>0).sum(),
       (u==0).sum(),round(m.mean(),6),round(((g*m).mean(1)/u).mean(),6),
       round(((u*v)/u).mean(),6))
```

```text
True 20 0 0.668685 0.670747 0.668685
True 20 0 0.663732 0.664765 0.663732
```

A separate effect remains even with unique source W. At n=1000 in ten equal random folds the probability of a training copy of a held-out source is 1−.999⁹⁰⁰ = .59361, versus zero for fresh continuous W. With equal treatment chances a same-arm copy occurs with probability 1−.9995⁹⁰⁰ = .36244. This can change prediction difficulty for local learners in either direction. For example, when independent cell risks vary equally between .1 and .9, predicting .5 gives squared error .25. With one earlier same-arm response the posterior prediction is .18 or .82 with error .1476. The empirical population is easier there. State the finite-support limitation. Grouping duplicates into folds would change the requested refit.

### 7. Major · A shown ratio can have undefined simulated truth

§§1–3, `plan.md:45,64–70,90–98,176`, `validation/_point_generated.py:517–519,551–581`, `proto.py:45,52`. High confidence.

The library can target a finite ratio from raw zero predictions. On ordinary 20% binary risks a most-frequent baseline classifier returns zeros whenever fewer than half the outcomes are events, probability above .999999 for n=200. This is a simple baseline learner, not an estimate of prevalence across learners. The tree also gives an entire tied group zero assignment probability. Even with a probabilistic outcome learner that happens in a 20-person cell with chance .05 of treatment with probability .95²⁰ = .35849.

Test positive population mass before normalizing ATT/ATC and check levels before calling truth or taking logs in each world. Refuse an undefined fitted log target, explain an unusable side, and explicitly define the zero-follower-weight case. The prototype falls back to an unweighted mean there. A floor inside a log cannot repair 0/0. The last column is the proposed eligibility check. It prevents both errors.

```python
import numpy as np,pandas as pd,warnings
from sklearn.tree import DecisionTreeClassifier as Tree
from sklearn.dummy import DummyClassifier
from cleverly.estimators import TMLE
warnings.filterwarnings("ignore")
r=np.random.default_rng(412)
x=np.repeat([0,1],[20,180])
d=pd.DataFrame(dict(X=x,A=x*r.integers(2,size=len(x)),Y=r.binomial(1,.2,len(x))))
f=TMLE(cross_fit=False,estimands=("rr","or","ey1"),
 outcome_learner=DummyClassifier(strategy="most_frequent"),
 treatment_learner=Tree(),random_state=1).fit(d,outcome="Y",
 treatment="A",covariates=["X"]).single()
print(np.unique(f.nuisance.propensity.values[:,1]),np.unique(f.nuisance.outcome.arms[1]))
from cleverly.validation._point_generated import PointTarget
m=f.nuisance.outcome.arms
for k in ("rr","or"):
 t=PointTarget(k,"all",1.,0.)
 w=np.ones(len(x))
 try: t.truth(m,w)
 except ZeroDivisionError:
  print(k,f[k].supplies_inference,round(f[k].psi,4),"undefined",
        all(0<a<1 for a in t.levels(m,w)))
```

```text
[0.         0.51111111] [0.]
rr True 1.8518 undefined False
or True 2.2093 undefined False
```

### 8. Major · Even the best single-arm choice can miss a contrast

§2 points 3–5, `plan.md:90–102`, `estimators/_nuisance.py:335–357`, `inference/influence.py:3113–3164,3209–3258`. High confidence in the limiting calculation. Finite-sample accuracy unmeasured.

Take two equally common covariate cells. In the first the probabilities of arms 1 and 0 are (.1−1.2/√n,.1), reversed in the second. A third arm takes the balance. At n=40,000 these are .094 and .10. Risks under both compared arms are .75 in cell one and .25 in cell two. The ATE is zero. Use the same arm-only regression, correct raw scores and .10 floor as in finding 5. Both compared columns become .10. Their plug-ins are the two sample arm proportions. Their residual curves have disjoint support. The leverage factors tend to one, the df diverge and the bounded difference interval has the usual first-order normal limit.

The treated share of the low-probability cell within either arm is ½−3/√n + O(1/n). Thus a risk difference d between its cells biases that arm by −3d/√n. For the real contrast d is +.5 and −.5, giving absolute bias 3/√n against SE √(5/n). Limiting coverage is Φ(1.96−b)−Φ(−1.96−b) = .73134 at b=3/√5.

Each fitted mean tends to .5. Ties leave only the lower cell or everyone. A limit in one lower cell tends to .75 or .25, so even the oracle moves one cell by only .25. Its b is .75/√4.84375 from the two arm variances at .625 and .5. Limiting coverage is .93659, halfway .94675, fitted or whole-arm .95000. These are analytic limits with zero Monte Carlo error. At 400 shown even five rows at the worst value trigger with probability at most 5 × .001864. Jointly moving the two lower cells gives .89346 and only .62709 detection. Also preserve each fitted arm's overall follower mean by compensating in its other cell. That recovers both risk profiles in the limit, .73134 coverage and detection above .99999. Check feasibility against both cell limits before doing this. A stratum with these conditional probabilities has the same issue with its own effective sample size.

At minimum add a two-arm challenge and explicitly limit the interpretation. A different divisor cannot supply the missing joint alternative.

### 9. Major · The limits do not describe all means the data allow

§2 points 1–4 and §3, `plan.md:9–10,85–98,207–215`, `proto.py:22–47`. High confidence.

For a bounded continuous score that is zero with probability .9 and uniform on (0,1) otherwise, the mean is .05. With two followers the t interval with one df is [0,0] with probability .81. Its coverage is at most .19, exactly bounded without simulation. With two expected followers, a fixed cell of 200 at .01 has exactly two with probability .27203, so this collapse alone occurs about .2203 of the time. The same failure occurs for zero-inflated costs. Only one side may be printed and a real upper risk disappears. The ordinary Student pivot needs iid normal observations for exactness. Selection among nested sets also precludes reading the selected Clopper–Pearson limits as simultaneous confidence limits.

Call these scenario anchors. For bounded independent followers, a fixed-cell Hoeffding radius √[log(40)/(2k)] in range units is .9603 at k=2 and includes .05 on the zero sample. At least use full endpoints for zero empirical spread and describe the assumption. For unbounded costs no finite distribution-free upper endpoint follows.

State which mean moves. At g=(.01,.09) and m=(.2,.8), fitted follower mean is .74 and people mean .50. Pull toward 1 to get .87 among expected followers and the people mean becomes .75. Labelling .87 as “their average outcome” misidentifies the estimand. Print both or explicitly label the weighting.

### 10. Minor · Several entry points miss the advertised refusal or replay

§§1, 2a, 3, `plan.md:32–47,149–155,185–194,232`. High confidence on routing, impact on actual users unmeasured.

* Direct `TMLE.fit` always returns `TMLEResultSet`, which deliberately forwards nothing (`estimators/base.py:2676–2694`). Document `.single().check_interval()` and the intermediate-level refusal. Post-fit contrasts and ratios return separate estimates (`base.py:1256,1430`). An alias that also names a stored estimate selects that stored estimate. Say so and print the source name.
* The mixin skips three saveable classes, `BlipProjectionResult`, `StructuralNestedMeanResult` and `EffectCurveResult` (`estimators/serialize.py:84–95`). Cover their refusals, including after load. Distinguish an exposure ranking from its individual stored fits (`exposure_ranking.py:608,757,814`). Add the method to the public result protocol (`study.py:302`) if promised there.
* A result from `refit(frozen_folds=..., frozen_seeds=...)` can retain these overrides without a split plan (`estimators/tmle.py:4617–4638,5627,8842–8858`). Refuse or explicitly clear on a private copy. Supply a distinct refit seed per draw, shared across worlds. The prototype fixes seed 1 (`proto.py:98`). Copy even when `_bandless` returns the original, then disable bootstrap and bands on the copy (`validation/refute.py:5632–5639`).
* Check case-control design and declared weight metadata explicitly. Equal weights make `is_weighted` false and subsetting recomputes case-control weights from the old outcome (`data/causal_data.py:1431–1439,2039–2047,2563`). Distinguish declared [0,1] continuous bounds from identity scaling using the stored estimator (`estimators/tmle.py:9789`). Exercise mixed-target refits where an unselected target can fail.

### 11. Minor · A low row can be routine when the original interval works

§§2a, 3, 5, `plan.md:130–136,217–226,280–285`, `run3-final-rule.txt:55–71,100–107`. High confidence for these laws. A valid warning about a different population is not a counting defect.

With the same arm-mean calculation as finding 5, take 20,000 rows, 4% at .00125 and the remainder at .10, both risks .5. The omitted group effect is now zero. Exact actual coverage is .940416. For a sample at these proportions, fitted risk .5 and no thin followers, the five population coverages are .560849, .842889, .940416, .842889 and .560849. Binomial summation has zero simulation error (K tail below 4×10⁻¹⁹). At 400 shown their expected simulation SEs in points are 2.48, 1.82, 1.18, 1.82 and 2.48.

A conservative frequency bound follows. With probability .73576 there is at most one thin follower. Excluding samples outside 700–900 thin people, 1700–2100 treated, or treated risk .46–.54 costs at most .000293 + .000011 + 2 exp(−2×1700×.04²). This leaves over .726. The first group wins since its score before SE division is at least .035×.435/1.25 = .01218 and the whole-arm limit moves less than .03 before division by at least 27. One available endpoint differs by at least .435. Its population mean differs from the observed treated risk of that world by at least .035×.435×(1−.00125/.09555) > .015.

In that world K lies in 1700–2100 except with probability .000031. Treated risk lies in [.459,.541]. For h in [.4,.6] the logit interval extends at most .023 on either side by the inverse-logit slope bound ¼. An error over .008 in the bias direction suffices to miss. The binomial Berry–Esseen lower bound is 1−Φ(.008√(2100/.248))−.56×.51/√(1700×.248) > .2169. Losing h outside [.4,.6] costs at most .000015 by Hoeffding. Thus endpoint coverage is below .80 and Pr(Bin(400,.80) < 360) = .99999995. Even allowing for rounding, more than 72% of these sound fits give a low row.

For less constructed cases the existing 150-draw checks show 3/12 alarms under poor overlap and 1/12 at each normal size. Exact 95% frequency intervals are [5.5%,57.2%] and [.2%,38.5%] respectively. The corresponding actual coverages from 200 samples are 96.5% ±1.30, 95.5% ±1.47 and 97.0% ±1.21 points (`coverage-ordinary.txt:8–10`). Good-overlap 0/12 still allows 26.5%. Label low rows by scenario and report the ordinary alarm frequency separately from fitted-row error.

### 12. Minor · Missing rows, boundary counts and test tolerances need rules

§§2–5, `plan.md:106–112,181–183,210–226,250–262`, `scope.md:34`, `proto.py:35–41,166–174`. High confidence.

* With no intervals shown the prototype's minimum treats 0/0 as 0%. That can reward complete failure. With 400/400 covered the plug-in SE is zero but a one-sided 95% lower bound is .99254. Mark zero shown unavailable and boundary uncertainty explicitly. Always expose requested, shown, failed, withheld, covered, both fractions and both SEs. For 380/400 shown and 361 covered the values are 95% ±1.12 and 90.25% ±1.48 points. Exactly 5% absent hides the latter under the proposed print rule. Tie direction text to its own row when opposite sides miss.
* In 200,000 iid rows a .004 × .003 cell has mean count 2.4 and probability .09072 of zero. Test the conditional sampler directly with forced cells and precomputed tolerances. Test nondefault confidence levels, zero weight and no reachable shift. A group with all identical scores must stay intact even when it exceeds budget one. Specify that fallback, deterministic equal-score resolution, and equality precision. The prototype chains adjacent gaps ≤10⁻⁹, merging even endpoints more than 10⁻⁹ apart.

### What checked out

**No finding on the basic feasibility of a scenario check.** In the committed evidence, the divisor takes detection on the .4% and 1% laws from 1/16 each to 11/12 and 12/12 (`run1-rule-largest-move.txt:29–41`, `run3-final-rule.txt:10–34`). The halfway rows take the 5% law from 2/12 to 6/12 (`run2-two-limits.txt:15–19`, `run3-final-rule.txt:1–7`). The 600-draw sweep gives 87.0% ±1.37 at risk .5 and 92.0% ±1.11 at .9 (`sweep.txt:1`). Even knowing which of these risks is worse only supports the possibility of a low row. It does not guarantee the rule reaches that risk.

The original-law coverage gives context for the prototype. Each scenario has its own truth. Below, ± gives one Monte Carlo SE in percentage points. These are recalculations from supplied summaries, without new simulation. The selected minima have no recoverable SE from marginal summaries. The last column gives only the single-row noise at that value, assuming 150 shown, before selection.

| Law | Original coverage ± SE | Median minimum | Single-row SE |
|---|---:|---:|---:|
| Empty | 60.0 ±2.45 | 58.7 | 4.02 |
| 4%, risk .65 | 37.8 ±2.42 | absent from final run | — |
| 4%, risk .35 | 75.5 ±2.15 | 8.7 | 2.30 |
| 2.1% | 70.8 ±2.27 | 70.0 | 3.74 |
| .4% | 76.7 ±2.11 | 75.3 | 3.52 |
| 1% | 80.7 ±1.97 | 84.0 | 2.99 |
| 5% | 83.5 ±2.62 | 89.0 | 2.55 |

Sources are `run1-rule-largest-move.txt:1–36` (400), `coverage-ordinary.txt:1` (200) and `run3-final-rule.txt:1–97`. The final rule detects the empty example 12/12 times, exact 95% frequency interval [.735,1]. For the weakest case 6/12 gives [.211,.789]. The quoted 1.8 points applies near .95. At 400 shown it is 1.09, and at 4,000 draws the worst single-proportion SE is .79 points.

**No finding on the interior truth algebra** given a correctly identified population. For two equally weighted rows inside a stratum take three-arm probabilities (reference,value,other) of (.6,.1,.3) and (.2,.5,.3), and (reference,value) risks (.2,.8) and (.4,.5). The means are .30 and .65, difference .35, RR 13/6, OR 13/3, ATT .11/.60 and ATC .38/.80. The third arm stays in the draw. Outside rows get zero target weight. Moving the first value risk to 1 changes the difference to .45, ATT to .13/.60 and ATC to .50/.80. These are finite sums with no simulation error. `PointTarget.truth` needs explicit weights, as in `validation/_point_generated.py:1028–1035`. Passing a mixture alone does not weight ATT. Known-score and indicator estimation have the same population target. Raw columns precede limits, and a binding limit on declared probabilities is already refused (`estimators/tmle.py:5362–5382`).

**No finding on delegating interval construction** to the refit's shown status and `.ci` (`inference/influence.py:3455–3484,3754–3760`). That keeps its variance corrections, transforms, reference law and df, including an unconverged estimate whose status still supplies inference. No separate interval theorem is needed. First-split predictions define one explicit population. Rerun all repeats and the original aggregation on each draw. Disclose split one, the initial plug-in effect, and any difference from the reported effect. Empty arms and constant binary outcomes reach recordable data errors (`data/causal_data.py:2468–2476`, `estimators/tmle.py:9130–9175`). The cluster, replicate-weight, two-phase, missing-data, collaborative, adaptive and unsupported-target exclusions are coherent for this scope.

**No finding on the named stopping rule** in `plan.md:168–169,292–293`. After one repair a second named failure ends shipment. Apply the cheap counterexamples before spending the full budget. The table lists 21 fits counting both risks, costing up to 2.52 million inner refits before the reference runs.

### What I could not check

Both specified revisions and the library import from the requested source were verified. Only short calculations, individual fits and the supplied evidence were used. No suite or study ran. There is no implementation to verify end-to-end, including parallel reproducibility, immutable saved bytes, the actual refusal text and runtime. The supplied summaries do not give paired draw outcomes, uncertainty of selected quantiles or default-400 alarm rates for the original laws. I could not establish performance on the report-only fold failures or a general chance of meeting all gates. The counterexamples quantify specific laws and do not estimate how common these designs are among users.