**Amend · X412 rev 2 · 0 blockers, 4 majors, 2 minors**

## Round one

| Finding | Status | Reason |
|---|---|---|
| 1. Blocker — declared assignment lost | Closed | Restore the subset declaration and assert it on the refit. |
| 2. Major — screen accepts wrong tables | Partly closed | A checks both directions and C caps alarms. Calibration and missing results remain below. |
| 3. Blocker — impossible populations | Closed | Every admitted binary risk has a Bernoulli law. |
| 4. Major — one follower in a stratum | Closed | Strata are refused. |
| 5. Major — skipped group | Closed for the reported law | Every prefix competes. The selected two cells give exact upper-row coverage .849877. |
| 6. Major — fold confounding | Closed | Both predictions are averaged within cells, with declared assignment included. |
| 7. Major — undefined ratio | Closed for the reported ratios | Check the fitted levels and omit undefined scenarios. |
| 8. Major — opposite groups | Closed | Both arms move together in opposite directions. |
| 9. Major — limits overstate what the data allow | Partly closed | The t limits are gone and the printed mean is clear. The user-facing claim still exceeds the construction. |

## Major 1 · The printed assurance contradicts the selected group's limits

§§2–3, `plan.md:95–111,254–268`, `exact_rows.py:6–12`. **High confidence.**

The example has 855 events among 1,082 followers. Its Clopper–Pearson interval is [.764707, .814111]. The common fitted risk 931/1882 = .494687 and the halfway risk about .654399 are both below the lower endpoint.

The halfway row with exact coverage .915675 contradicts “which your data do not rule out” under the plan’s own rule. Selection also precludes a simultaneous 95% interpretation. A zero-chance subgroup can remain unconstrained even when other people in the prefix pin down the follower mean.

The numerical demonstration is direct. With \(q=931/1882\), the construction gives

\[
L=B^{-1}_{855,228}(.025),\qquad
U=B^{-1}_{856,227}(.975),\qquad
q_{\rm half}=(q+U)/2<L.
\]

These calculations and the exact coverage have zero simulation error.

**Smallest fix.** Keep the rows. Say:

> These are scenarios. We move risks toward limits calculated from the observed followers. Fitted and halfway risks can lie outside those limits. The table shows average risk over everyone in each group.

This changes no coverage.

## Major 2 · The new refusal misses zero population mass

§§1–2, `plan.md:45–51,96–100`, `validation/_point_generated.py:517–519`. **High confidence.**

A majority-class propensity learner on an ordinary 20/80 split gives zero weight to the entire ATT or ATC target. The library still shows both intervals. The new score divides by zero and the specified truth helper raises before drawing.

This is a missing refusal, with no false coverage number.

With this learner and 500 rows, the chance the minority reaches half is at most \(\exp(-90)\) by Hoeffding. This is conditional on choosing that baseline learner.

**Smallest fix.** Refuse when the sum of the conditioning probabilities is zero. The guard catches 2/2 here and retains both at positive mass. Test both alongside test 5.

```python
import numpy as np,pandas as pd,warnings
from sklearn.dummy import DummyClassifier as D
from cleverly.estimators import TMLE
from cleverly.validation._point_generated import PointTarget
warnings.filterwarnings("ignore")
r=np.random.default_rng(412)
x=r.normal(size=500)
for p,name,j in [(.2,"att",1),(.8,"atc",0)]:
 a=r.binomial(1,p,len(x))
 y=r.binomial(1,.3+.1*a)
 f=TMLE(cross_fit=False,estimands=(name,),treatment_learner=D(strategy="most_frequent"),
  calibrate_propensity=False,random_state=1).fit(pd.DataFrame(dict(X=x,A=a,Y=y)),
  outcome="Y",treatment="A",covariates=["X"]).single()
 w=f.nuisance.propensity.values[:,j]
 print(name,f[name].supplies_inference,f[name].ci,w.sum())
 try: print(PointTarget(name,"all",1.,0.).truth(f.nuisance.outcome.arms,w))
 except ValueError as e: print(e)
```

Output:

```text
att True (-0.04149178859871723, 0.14411082202452513) 0.0
the target population holds no row
atc True (0.0655515377408491, 0.25414655021680765) 0.0
the target population holds no row
```

## Major 3 · A can certify the wrong group and miss missing intervals

§5, `plan.md:320–323,337–350`. **High confidence.**

A inherits the command’s groups. For example, dropping all but the full prefix on the ten-fold ATE case makes the reference reproduce that same choice. A direct test on the grid protects that fixture only.

Even with correct groups, a refit wrapper independently discarding half the intervals preserves conditional coverage exactly. At .95 it turns all-draw coverage from .95 to .475.

The following calculation shows why the amended gates can miss this fault.

| Quantity | Correct | Broken |
|---|---:|---:|
| Probability of showing an interval | 1 | .5 |
| Coverage among shown intervals | .95 | .95 |
| Coverage among all draws | .95 | .475 |
| Probability of none shown in 400 | 0 | \(2^{-400}\) |

Conditional on 200 shown, the probability of a low row is

\[
\Pr\{\operatorname{Bin}(200,.95)\le179\}=.00115991.
\]

C’s missing-row test is effectively blind to this loss. B rewards low coverage and does not verify attrition. Test 8’s stub cannot detect a failure upstream of the counter.

These are exact probabilities, with zero simulation error.

**Smallest fix.** Independently enumerate the winning sets from the original data and compare identities, row lists and truths deterministically. Compare failure, withholding, shown and all-draw rates as well.

With 4,000 draws a drop from 1 to .5 is about 63 standard errors. Specify how to handle absent original intervals, missing rows and zero denominators before running B and C.

## Major 4 · A visible two-cell risk difference disappears outside the selected group

§§2–2a, `plan.md:91–119,200–202`. **High confidence.**

I found two ordinary binary laws where every displayed scenario reassures although actual coverage is below .80.

Both use independent rows, two covariate cells, a correct treatment score bounded below at .1, an arm-only outcome mean and an untreated risk of .5. The estimand is `ey1`.

| Input | Law 1 | Law 2 |
|---|---:|---:|
| Rows | 30,000 | 40,000 |
| Cell shares | .8, .2 | .75, .25 |
| Treatment chances | .09, .10 | .094, .10 |
| Treated risks | .2, .9 | .1, .8 |
| **Actual coverage** | **.673798** | **.764834** |
| Lowest scenario | .907580 | .915034 |
| Halfway lower | .924115 | .934409 |
| As fitted | .928793 | .938867 |
| Complement restored, lower limit | .657154 | .756089 |
| Complement restored, upper limit | .690027 | .773660 |

Every coverage above is a binomial sum with **zero simulation error**. Omitted tails are negligible at the precision shown.

The second cell is observed and homogeneous. In law 2 it has 800 events in 1,000 treated people, yet remains at .28325. Moving the first cell alone restores too little of the difference. No alternative prefix helps because moving everyone keeps a constant risk.

I rate this major because the table correctly describes its constructed populations. The failing interpretation is that the selected scenarios reveal this visible source of undercoverage.

### Frequency under ordinary samples

For each law, 24/24 seeded input tables had every constructed population above .90, and 24/24 had the complementary scenario below .90. Each exact 95% binomial frequency interval is [.858, 1].

At expected counts, even allowing for shared seeds, the probability that all three 400-draw readings are at least .90 is at least .68924 and .87278 respectively, by the union bound.

The corresponding per-row Monte Carlo SEs at 400 draws would be:

| Scenario | Law 1 | Law 2 |
|---|---:|---:|
| Lowest | .0145 | .0139 |
| Halfway lower | .0132 | .0124 |
| Fitted | .0129 | .0120 |

### Comparison with the library

With the bound active everywhere, the fitted mean is \(h=J/K\) and the clever covariate is 10 on followers. The library's logit half-width is

\[
t_{.975,K-1}
\sqrt{\frac{K(K+1)}
{.01n(n-1)(K-1)h(1-h)}}.
\]

The two current fits gave the following results, matching this calculation.

| Law | Estimate | SE | df |
|---|---:|---:|---:|
| 1 | .352174 | .008368 | 2759 |
| 2 | .283246 | .006964 | 3819 |

\(K\) is binomial with chance \(E[g]\), and \(J\) given \(K\) is binomial with chance \(E[gm]/E[g]\). Sum the accepted counts.

**Smallest fix tried.** Setting the complement to its own observed rate while retaining the chosen group's limits reveals both failures, as shown in the table. The smallest change I would ship is to state this limitation under the table and report this law alongside B. A complementary move needs its own evidence.

### Reproduction

The script uses two current library fits and exact calculations on counts, with no simulated refits.

```python
import numpy as np
from scipy.stats import beta,binom as B,t
from scipy.special import logit
import pandas as pd,warnings
from cleverly.estimators import TMLE
from sklearn.dummy import DummyClassifier
from sklearn.base import BaseEstimator,ClassifierMixin
class Score(ClassifierMixin,BaseEstimator):
 def fit(self,X,y,sample_weight=None):
  self.classes_=np.array([0,1])
  return self
 def predict_proba(self,X):
  p=np.asarray(X)[:,0]
  return np.c_[1-p,p]
warnings.filterwarnings("ignore")
r=np.random.default_rng(412)
for n,s,g,a,b in [(30000,.8,.09,.2,.9),(40000,.75,.094,.1,.8)]:
 p=s*g+(1-s)*.1
 k=np.arange(int(n*p)-650,int(n*p)+651)
 c=t.ppf(.975,k-1)*np.sqrt(k*(k+1)/(k-1)/(.01*n*(n-1)))
 def cov(s,a,b):
  p=s*g+(1-s)*.1
  h=(s*g*a+(1-s)*.1*b)/p
  u=logit(s*a+(1-s)*b)
  def edge(sign):
   l=np.ceil(.035*k)
   z=np.floor(.65*k)
   for _ in range(13):
    j=(l+z)//2
    v=j/k
    left=logit(v)-u<sign*c/np.sqrt(v*(1-v))
    l,z=np.where(left,j+1,l),np.where(left,z,j)
   return l-1
  return (B.pmf(k,n,p)@(B.cdf(edge(1),k,h)-B.cdf(edge(-1),k,h))).item()
 def rows(N,K,J,H,I):
  w=N/n
  q=(J+I)/(K+H)
  L,U=beta.ppf([.025,.975],[J,J+1],[K-J+1,K-J])
  R,T=beta.ppf([.025,.975],[J+I,J+I+1],[K+H-J-I+1,K+H-J-I])
  assert U<q<.5 and w*(q-L)/np.sqrt(1+N*g*q)>max(T-q,q-R)/np.sqrt(1+(N*g+(n-N)*.1)*q)
  return [cov(w,x,q) for x in (L,(L+q)/2,q)]+[cov(w,L,I/H),cov(w,U,I/H)]
 N=round(n*s)
 K,H=round(N*g),round((n-N)*.1)
 x=np.repeat([g,.1],[N,n-N])
 A=np.zeros(n,int)
 Y=np.random.default_rng(412).integers(2,size=n)
 for start,k0,j0 in [(0,K,round(a*K)),(N,H,round(b*H))]:
  A[start:start+k0]=1
  Y[start:start+k0]=0
  Y[start:start+j0]=1
 f=TMLE(cross_fit=False,estimands=("ey1",),outcome_by_arm=True,
  outcome_learner=DummyClassifier(),treatment_learner=Score(),
  g_bounds=(.1,.9),calibrate_propensity=False,random_state=1).fit(
  pd.DataFrame(dict(X=x,A=A,Y=Y)),outcome="Y",treatment="A",covariates=["X"]).single()
 e=f["ey1"]
 print(e.psi,e.std_error,e.ci,e.effective_df)
 v=rows(N,K,round(a*K),H,round(b*H))
 print(n,np.round([cov(s,a,b)]+v,6),round(1-sum(B.cdf(359,400,v[:3])),5))
 z=[]
 for _ in range(24):
  N=r.binomial(n,s)
  K,H=r.binomial(N,g),r.binomial(n-N,.1)
  z.append(rows(N,K,r.binomial(K,a),H,r.binomial(H,b)))
 z=np.array(z)
 print((z[:,:3].min(1)>=.9).sum(),(z[:,3]<.9).sum(),z.min(0).round(5))
```

Output:

```text
0.35217391304347817 0.00836769198420443 (0.3359458566233018, 0.3687505707129511) 2759.0
30000 [0.673798 0.90758  0.924115 0.928793 0.657154 0.690027] 0.68924
24 24 [0.903   0.9233  0.92855 0.63883 0.67345]
0.2832460732984292 0.006963984533448199 (0.26979375537768424, 0.29709623724820305) 3819.0
40000 [0.764834 0.915034 0.934409 0.938867 0.756089 0.77366 ] 0.87278
24 24 [0.9138  0.9341  0.93877 0.74682 0.76454]
```

## Minor 1 · Gate probabilities need their conditions

§5, `plan.md:320–325,337–350`. **High confidence.**

All probabilities below are exact sums to displayed precision, without simulation error.

### A. Agreement with an independent calculation

Sum independent \(\operatorname{Bin}(4000,p)\) and \(\operatorname{Bin}(4000,q)\) masses where the observed proportions satisfy

\[
|x-y|>3.5\sqrt{\frac{x(1-x)+y(1-y)}{4000}}.
\]

| True probabilities | Probability A rejects |
|---|---:|
| .95, .95 | .000458 |
| .95, .92 | .97575 |
| .95, .98 | .99996 |
| .95, .93 | .60767 |
| .95, .94 | .06150 |

With true variances the first three are .000445, .97347 and .99994.

The three-point power claim needs direction and denominators. At 4,600 shown per side the downward case reaches .99113.

Specify the SE, use the known variance for exact rows and handle boundaries explicitly. For example, at exact .999, plugging in the observed variance rejects even at 4,000 hits, an event with probability \(.999^{4000}=.01828\). This boundary is illustrative, outside the three exact grid rows.

### B. Detection

For independent \(X,Y\sim\operatorname{Bin}(60,p)\), the chance to pass is

\[
\Pr(X\ge48)+
\sum_{i=42}^{47}\Pr(X=i)\Pr(Y\ge96-i).
\]

| Detection probability | Chance to pass |
|---|---:|
| .50 | .00000159 |
| .75 | .26551 |
| .80 | .68730 |
| .90 | .99983 |
| .92 | .999995 |

**No finding on the arithmetic.**

### C. Ordinary laws

The stated probabilities .99790, .97031, .60645 and .03084 at .03, .05, .10 and .20 hold for the low-row cap alone.

A .03 chance of a table with a zero-shown row caps success at

\[
\Pr\{\operatorname{Bin}(60,.03)\le2\}=.73147
\]

even with no alarms.

Seven independent ordinary laws at .05 alarms and no missing rows clear together with probability .80977.

**Smallest fix.** Report both margins and the joint decision. Treat A misses as discrepancies to investigate, since a correct calculation can miss.

## Minor 2 · Thin arms can supply intervals

§2a, `plan.md:194`, `thin_errors.txt:1–7,22–32`. **High confidence.**

The evidence contradicts the blanket error-or-withholding description. In-sample TMLE shows 3/4 with two followers and 4/4 with four. Five-fold DR-TMLE shows one of four with four followers.

**Smallest fix.** Keep shown intervals in the denominator. Add one real thin-arm success to the counting test alongside the empty-arm failure.

## What checked out

- **Binary generator.** No finding. Every admitted risk defines the required Bernoulli law.
- **Group calculation.** No finding on the running sums for positive target mass, keeping ties together or considering every prefix.
- **Contrasts.** No finding on the opposite moves for monotone comparisons.
- **Cell averaging.** No finding on the identity \(E[gm\mid\text{cell}]=E[g\mid\text{cell}]E[m\mid\text{cell}]\) after averaging. The declared vector must travel with its sampled row. A constant .5 test alone cannot catch a permutation. Add two distinct declarations on identical covariates.
- **Printed ranges.** No finding. I recomputed the five Clopper–Pearson ranges at 379, 376, 378, 272 and 237 hits in 400. They agree after rounding. The zero-shown convention is sound.
- **X413.** No finding on excluding heavy tails from the binary handoff.
- **Routes.** I checked the amended routes against `causal_data.py:1431–1439,2029–2047,2441–2476`, `tmle.py:4617–4638`, `_nuisance.py:222–270` and `serialize.py:63–95`. The refusal list covers declared weights, case-control, strata, clusters, frozen plans and overrides, and the saved classes.
- **Feasibility.** The prototype’s first three-arm run lost the third arm in 5,400 draws. The corrected run retained it with zero failures. The evidence supports feasibility on those examples. It cannot establish per-law detection at 400 draws.
- **Stopping rule.** Keep X391 and X406 report-only. A second B or C miss after the one repair ends the command.

## Form I would clear

**Both original blockers are closed.** I would clear the binary, unstratified scenario table with the zero-mass refusal, corrected wording and independent checks above. No new group search is required for that limited claim.

If those changes are unavailable, keep the existing intervals and direct users to `CoverageStudy` alone.

## What I could not check

I verified the specified revisions and the interpreter’s import source. I ran no suite or study. The command does not exist yet, so actual replay, parallelism, serialization, full screen outcomes and the effect of arbitrary learners remain unverified.

The report, result file, scripts and outputs are saved in the writable review folder. Both checkouts remain unchanged.
