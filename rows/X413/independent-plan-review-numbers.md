# Amend — 0 blockers, 7 major, 2 minor

The count catches the original one-visit failures. Its claimed protection does not yet extend to mixed risks, fold imbalance or the longitudinal contrasts. Keep the current safeguards until the revised counts have paired evidence.

Coverage errors below are one Monte Carlo standard error. Exact sums and theoretical examples have no simulation error.

## 1. Major · Mixed risks and tied weights

**§2.1 · `plan.md:36–49,58`, `reach.py:25–31` · High confidence**

Of 4,000 people, 5% have known treatment chance .02. Half of this group have risk .99 and half have risk .01 rising to .91 on treatment. Everyone else has chance .5 and risk .1. The treated mean is .1425.

The treatment law is correct. A main-effects regression misses the interaction. Averaging predictions hides the low-risk subgroup. A stable sort lets input order decide which parts of a tie are inspected.

The current interval covers 519/600 (.865 ± .014). Results below use that same interval throughout.

| Screen | Marked | Silent hits / silent | Silent coverage ± MCSE |
|---|---:|---:|---:|
| Today's experimental label | 588 | 2/12 | .167 ± .108 |
| Shift above 1 | 14 | 513/586 | .875 ± .014 |
| Shift above .8 | 258 | 338/342 | .988 ± .006 |
| Separate risk blocks | 591 | 9/9 | 1, plug-in SE 0, inconclusive |
| Today's label or shift above 1 | 590 | 2/10 | .200 ± .126 |
| Today's label or shift above .8 | 600 | 0/0 | Undefined |
| Shift above 1, low-risk rows first | 591 | 8/9 | .889 ± .105 |

The shift alone, as in `gate.py:2`, leaves **73/600 silent misses (.122 ± .013)**. Today's label is a proxy for retained warnings. The 73 cannot be attributed to the full proposed system.

These risks stress the rule, and their frequency in practice is unknown. At n=6,250, share .032, same probabilities, target .1272 and seed 8414, the shift at 1 stayed silent throughout and coverage was 557/600 (.928 ± .011).

**Smallest fix.** Try .8 as already proposed. Also make ties independent of row order. Score complete equal-weight blocks and check their low- and high-risk parts separately. The latter cost 591 flags here, so check the cost on sound fits.

The script uses the supplied scan and its grid. Output after total hits gives marked, silent and silent hits in table order.

```python
import numpy as np, pandas as pd, warnings
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from reach import scan,I
warnings.filterwarnings("ignore")
r=np.random.default_rng(8431)
out=[]
for i in range(600):
    n=4000
    x=r.binomial(1,.05,n)
    z=r.binomial(1,.5,n)*x
    g=np.where(x,.02,.5)
    a=r.binomial(1,g)
    y=r.binomial(1,np.where(x,np.where(z,.99,.01+.9*a),.1))
    d=pd.DataFrame(dict(x=x,z=z,a=a,y=y))
    f=TMLE(cross_fit=False,estimands=('ey1',),
        outcome_learner=LogisticRegression(C=1e6),
        g_bounds=(.005,.995),random_state=1).fit(
        d,outcome='y',treatment='a',covariates=['x','z'],
        treatment_probabilities=g).single()
    e=f['ey1']
    D=np.asarray(e.influence_curve)
    q=np.asarray(f.nuisance.outcome.arms[1.])
    def flag(k):
        return scan(1/g[k],g[k],np.ones(n),q[k],D[k],1)[0]
    def block(b):
        if not b.any(): return False
        qb=q[b].mean()
        ds=np.exp(I([[g[b].sum(),
            np.clip(min(qb,1-qb),.01,.5)]]))[0]
        return b.sum()>np.linalg.norm(D[~b])*ds
    raw=flag(np.arange(n))
    split=any(block((x==1)&s) for s in (q<.5,q>=.5))
    l,u=e.ci
    out.append([e.support.label!='supported',raw>1,raw>.8,split,
                e.support.label!='supported' or raw>1,
                e.support.label!='supported' or raw>.8,
                flag(np.argsort(z,kind='stable'))>1,
                l<=.1425<=u])
o=np.array(out)
print(o[:,-1].sum())
for v in o.T[:-1]:
    print(v.sum(),(~v).sum(),o[~v,-1].sum())
```

```text
519
588 12 2
14 586 513
258 342 338
591 9 9
590 10 2
600 0 0
591 9 8
```

## 2. Major · The pivot and d*

**§2.1 · `plan.md:44–54`, `miss2.py:6–12`, `reach.py:7–20` · High confidence**

The printed entries reproduce the 21-risk search. They do not always give the stated worst risk.

For numerator shift μ and denominator σ in line 46, sum

\[
\Phi(\mu-1.959964\sigma)+\Phi(-\mu-1.959964\sigma)
\]

against the independent Poisson masses. Refining the maxima between grid points gives these deterministic counterexamples.

| m | q | d | r | Miss probability | Stored cutoff | Refined crossing |
|---:|---:|---:|---:|---:|---:|---:|
| 25 | .01 | 30 | .069547 | .10380 | 30.882 | 29.076 |
| 20 | .05 | 25.2 | .089387 | .10061 | 25.294 | 25.062 |
| 7 | .4 | 150 | .961299 | .10366 | 400 | 97.79 |

Each stays silent. The last is an extreme scale.

The pivot assumes equal untruncated weights, common risks and predictions, Poisson sampling and an independent normal remainder with fixed scale. Effective m matches only moments.

With constant raw chance g and applied denominator b, the residual sum needs factor g/b and its squared terms need (g/b)². At .01 limited to .05 these are .2 and .04.

**Smallest fix.** Refine local maxima over r and distinguish missing crossings from the search cap before interpolating. State the reference assumptions, use the no-follower limit at zero and keep clipping bias separate.

## 3. Major · The longitudinal evidence uses different counts

**§§2.1, 2a · `plan.md:60–62,85–91,138,159`, `visits.py:38–39,66–75` · High confidence**

Z1's always mean fires 600/600. The union must fire 600/600, yet the contrast fires 212/600. Its silent coverage 345/388 (.889 ± .016) becomes undefined. The same applies to 147/156 (.942 ± .019) on the second run.

Z5 must flag at least 455/600 contrasts, versus three reported.

The script uses the contrast curve unless `MEANS` is set. For one visit, `gate.py:2` reads unsuffixed files while `sim.py:57,77` puts the arm-curve run in suffixed files.

The 12 rule also needs a precise definition. With one previous weight 60, 950 weights 2 and current chance .5, half the expected squared weight takes the first and 25 others. The script adds chances and gets 13. Line 41 gives

\[
m=\frac{.5(30+25)^2}{900+25}=1.635.
\]

One passes and the other fires.

For the .6 check the script uses pooled observed outcome frequencies. At m=3, d=3 the score is .31 with q=.5 and .82 with q=.05.

**Smallest fix.** Define which mass to halve and whether 12 counts raw or effective followers. Recompute paired unions with each mean's curve, fitted chances, applied weights and predicted risks. Retain the existing results as proxy calculations only.

## 4. Major · Cluster evidence cannot establish conditional coverage

**§2.1 · `plan.md:93–101,151`, `panthr.py:12–24`, `panel.py:17–34` · High confidence**

A cell receives the median count of six other draws, with true chances, q=.45 and an independent-row variance proxy.

I reproduced 338/343 and 324/329 failing mean cells marked and 100/100 and 80/80 contrasts. Removing .6 changes **zero classifications across 7,761 cells**. The 12 rule alone marks 704 and 691 mean cells and 893 and 859 contrast cells.

For marginal coverage C and silence probability u, conditional coverage can be as low as

\[
\max\left(0,1-\frac{1-C}{u}\right).
\]

Even exact C=.94 and u=.5 allow .88. Cell averages cannot establish independence from cluster count among silent fits.

**Smallest fix.** Retain the cell screen and require paired clustered draws before dropping floors. At 15 and .5 the missed mean cells fall from ten to two, while flags on sound contrasts rise from 19% and 18% to 26% and 24%.

## 5. Major · Fold allocation

**§2.2 · `plan.md:119,128` · High confidence**

Moving X391's 8/72 split to 10/90 clears both checks. Today's interval is experimental and covers **.790 ± .029**, versus .935 ± .017 balanced. This requires strongly imbalanced folds, as can occur by site.

With m rows per fold and alternating arm counts k and m−k, fold contrast variance is σ²(1/k+1/(m−k)). The expected curve sum of squares is 4σ²(m−2) per fold. The retained ratio before leverage is

\[
\frac{4(m-2)k(m-k)}{m^3}.
\]

**Smallest fix.** Restore X391's separate-update allocation check against .8649. It flags 200/200 imbalanced and 0/200 balanced. The proposed fold check flags neither.

```python
import numpy as np, pandas as pd, warnings
from cleverly.estimators import TMLE
from cleverly.learners.crossfit import random_partition
from sklearn.dummy import DummyClassifier
from sklearn.base import BaseEstimator, RegressorMixin
warnings.simplefilter("ignore")

class Flat(RegressorMixin,BaseEstimator):
    def fit(self,X,y,sample_weight=None):
        self.fitted_=True
        return self
    def predict(self,X):
        return (5+np.asarray(X)[:,0])/20

r=np.random.default_rng(413)
j=np.array([v for _,v in random_partition(1000,10,seed=0)])
for k in (10,50):
    a=np.zeros((10,100),int)
    a[:5,:k]=1
    a[5:,k:]=1
    hits=[]
    for i in range(200):
        d=pd.DataFrame(dict(a=a.ravel(),x=r.normal(size=1000),
            y=(5+a+r.uniform(-1,1,a.shape)).ravel()),
            index=j.ravel()).sort_index()
        f=TMLE(n_folds=10,random_state=0,
            estimands=('ey1','ey0','ate'),
            simultaneous=False,cv_evaluation=True,
            targeting_scheme='fold',outcome_learner=Flat(),
            fluctuation='linear',q_bounds=(0.,20.),
            treatment_learner=DummyClassifier(strategy='uniform'),
            g_bounds=(.05,.95)).fit(d,outcome='y',
            treatment='a',covariates=['x']).single()
        e=f['ate']
        hits.append(e.ci[0]<=1<=e.ci[1])
    print(k,sum(hits),len(hits),e.support.label,
          4*98*k*(100-k)/100**3)
```

```text
10 158 200 experimental 0.3528
50 187 200 experimental 0.98
```

## 6. Major · Clipping bias can cancel in the count

**§2.2 · `plan.md:132`, `sim.py:59–60` · High confidence**

Write w=h(1−g/g_b). The clipping component is R·mean[w(r−q)] for correct raw chances.

Take two strata each of mass .05 with (g,g_b,q,r) equal to (.09,.10,.1,1) and (.99,.90,.9,0), h=R=1 and no clipping elsewhere.

At SE=.01 the printed expression gives zero. The absolute-weight script gives .50 SE. The attainable bias is .009 or **.90 SE**.

**Smallest fix.** For positive and negative magnitudes w⁺,w⁻ take R times the larger mean of

\[
w^+(1-q)+w^-q
\]

and

\[
w^+q+w^-(1-q).
\]

It fires at .90 here. Combine signed terms before maximizing for a contrast.

## 7. Major · Rare silence

**§2.2 · `plan.md:134,159,226`, `events.py:4–10` · High confidence**

With 199 silent draws in 2,000, zero hits passes the joint miss limit and skips the conditional check. With 400 silent draws, 320 hits fail the conditional check despite fewer silent misses.

Rare silence can select unusually bad intervals.

For X395's fixed 50/3,950 arms at .936/.99, summing independent binomial masses over samples with ten events and ten non-events per arm gives silence probability .001107 and conditional plain log-Wald coverage 4.03×10⁻²¹.

At 100/7,900 and .95/.99 the pair is .02819 and .84832. These are exact reference calculations.

Z5's actual proxy results are 127/145 (.876 ± .027) and 58/68 (.853 ± .043).

**Smallest fix.** Report joint misses separately and call insufficient silence inconclusive. Count only returned intervals in the conditional denominator and show withheld counts.

## 8. Minor · Scope of the event claim

**§2.2 · `plan.md:120,130` · High confidence**

With fixed 50 treated, exact probabilities of at least ten non-events at .936/.932/.940 are .00111/.00175/.00067.

With independent allocation the count is Bin(n, P(A=1)(1−p₁)). At n=8,000, allocation .0125, risk .95 the probability is .03178. At n=1,000, allocation .10, risk .92 the mean is eight and the probability is .28288.

**Smallest fix.** Limit the 3–6 claim to the failing subset and give the escape probabilities.

## 9. Minor · Policy truth

**§2.1 · `plan.md:103`, `x357.py:15` · High confidence**

The rule uses sample composition as truth while the curve includes composition variation.

**Smallest fix.** Use .9×.3+.1×.6=.33 for population inference. With seed 357 and 500 draws, coverage moves from .530 ± .022 to .532 ± .022 and silent coverage from 60/61 (.984 ± .016) to 59/61 (.967 ± .023).

## Checked and sound

- **Feasibility — no finding on the original seven means.** With (n, share, chance, baseline, risk increase) equal to (4000,.021,.015,.05,.8), (4000,.01,.02,.05,.8) and (2000,.05,.03,.10,.4), the pivot gives .679, .807 and .854. The 1,000-draw table gives .711 ± .014, .846 ± .011 and .857 ± .011. The seven rows leave zero silent misses. There is no interval repair or coverage gain to compare with an oracle.
- **Historical thin folds — no finding on the original examples.** X391's singleton, two-row, three-row and 8/72 cases trigger. The sub-.93 X406 final readings have fewer than 20 total units per fold on average, so some arm must fall below ten.
- **Weighted fold bias — no finding under the stated reference assumptions.** The bound follows by Cauchy–Schwarz for independent folds and population weight moments. A fixed .65 shift gives normal coverage about .900. No new critical value or degrees of freedom are proposed.
- **X395's primary failing laws — no finding on detection frequency.** The exact non-event probabilities support frequent firing on those laws, subject to findings 7 and 8.

### Additional numerical probes

One visit used seed pair (9413,draw), known chances, .5 outside the group and baseline risk b rising by Δ on treatment in the group. Each row has 80 draws.

The several-visit probes used (413,915,draw), .5 elsewhere, and the change only under always treating in the group. They used the supplied true-chance proxy with the union enabled, 120 draws each.

Coverage is unconditional. Silent counts are for the treated mean and contrast.

| Visits | n, share, chance, rare visit, b, Δ | Treated mean ± MCSE | Difference ± MCSE | Silent counts |
|---:|---|---:|---:|---:|
| 1 | 3000, .01, .01, 1, .10, .75 | .938 ± .027 | .938 ± .027 | 0, 0 |
| 1 | 1000, .15, .10, 1, .25, .60 | .975 ± .017 | .950 ± .024 | 80, 80 |
| 1 | 6000, .045, .02, 1, .25, .70 | .988 ± .012 | .975 ± .017 | 80, 80 |
| 1 | 2000, .08, .04, 1, .25, .70 | .950 ± .024 | .950 ± .024 | 80, 80 |
| 1 | 4000, .06, .03, 1, .40, .55 | .975 ± .017 | 1.000 ± 0* | 80, 80 |
| 2 | 1500, .07, .06, 1, .20, .70 | .933 ± .023 | .958 ± .018 | 0, 0 |
| 3 | 2500, .08, .08, 3, .70, −.65 | .950 ± .020 | .958 ± .018 | 119, 119 |
| 4 | 2000, .15, .10, 2, .25, .65 | .933 ± .023 | .892 ± .028 | 1, 1 |

\* Zero is the plug-in error with no observed misses.

For four visits, the .6 screen alone left seven silent, 12 alone left 49, and both left one. At three visits the silent mean covered 114/119 (.958 ± .018) and difference 115/119 (.966 ± .017).

## Could not check

The new cautions do not exist yet. Missing replicate tables prevent paired reconstruction of the published cluster and contrast results. The probes cannot establish how common the stress laws are in practice or the coverage of the complete fitted-caution system.

I ran no test suite or registered study.
