**Amend — 1 blocker, 6 majors, 5 minors.**

## Round one

Numbers follow the original reports. The first five reading findings were blockers. All other entries below were majors.

| Review | Closed | Partly closed | Open |
|---|---|---|---|
| Ties | — | Tied edge | — |
| Numbers | 1 mixed risks and tied weights, 3 longitudinal inputs and union, 5 fold allocation, 6 signed limits | 2 pivot, 4 cluster evidence, 7 rare silence | — |
| Reading, blockers | 1 sensitivity licences | 2 contrast evidence, 3 floor retirement, 4 study controls, 5 replay | — |
| Reading, majors | 7 consumers, 9 missing treatment arrays, 10 limits, 12 bootstrap losses, 14 merged-law tests | 6 comparisons, 8 crosswalk, 11 contrast and repeats, 13 fallback and baseline, 15 test oracles | — |

The half-count defect below concerns ties in expected squared weights. The original equal-weight prefix defect is closed.

## Findings

### 1. Blocker — sorting the data changes a displayed mark

§2.1, `plan.md:63`, `rule2.py:51–53`. High confidence.

A sequentially randomized trial has strata of 64, 128 and 80 people, first chances .5, .25, .5 and second chances .125, .5, .5. Risk is .45 throughout. At visit two the first two strata both contribute c²g = 32 per eligible row, but contribute .125 and .5 followers. Stable sorting gives priority to whichever came first.

Reversing the first fit leaves today’s interval [.249599, .558487], label and shift .287463 unchanged. The half count changes **7.375 → 16.75**, removing `poor_overlap`. Reversing the eligible arrays changed the decision in **1,109/1,200** draws (92.4%, MCSE .008). This requires tied contributions with different chances, as in this stratified design. It changes a user-facing caution even if other cautions remain.

Prorate the crossing block by the fraction of its squared weight needed. The first count becomes 11.303906 either way. Across the draws this leaves 416 silent, coverage .9663 ± .0088. Test both orders. Also correct the single-row sentence. If one row holds half the mass its count is at most one, so it fires.

### 2. Major — a whole high-weight group disappears above 25

§§2.1, 2a, `plan.md:45–52,178`, `rule2.py:40–47`. High confidence.

With 3,000 people, 32% treated with probability .03 and the rest with .5, constant risk .04 gives 28.8 expected treated in the first group but only 1.152 treated events. The probability of none is (1−.32×.03×.04)³⁰⁰⁰ ≈ .316. Both chances are known and neither bound binds. The complete group usually enters beyond 25.

The treated mean covered **912/1,200** and the shift never fired. The ATE covered 683/800 with no parent mark. Today’s label was experimental throughout. This establishes a failure of the isolated mark. I cannot infer absence of every future caution.

Lowering the threshold to .8 cannot recover a skipped prefix. I tried scanning through 50 with d* frozen at 25 beyond the grid. It marked all draws of the four failing one-visit means and the failing ATE, and left the balanced ATE silent 800/800. This is a sensitivity check. Extend and calibrate the table, including a rare-event law above the boundary, before adopting that change. Zero silent draws provide no conditional coverage evidence.

### 3. Major — the refined knots still miss the interpolation test

§§2.1, 4, `plan.md:52,233`, `rule2.py:14–26,34–47`. High confidence.

At m=7, q=.25 the log midpoint is √(13.245607 × 68.959138) = 30.2226. Direct `solve((7,.25))` gives 19.7425. The prescribed line is 53% high and `worst(7,30.2226,.25)` gives miss probability .11587. At (6,.4) interpolation gives 47.4036 versus 72.7552, erring in the other direction. Neither meets 3%. The knot checksum cannot detect either.

Insert these midpoints, refine where the direct solution bends or reaches the cap, and validate on separate points. The first inserted knot restores 19.7425 there. Describe the search as refining the three highest sampled values. Those need not be distinct local maxima.

### 4. Major — one-visit evidence measures a different mark

§§2.1, 2a, 5, `plan.md:65–84,116,153,261`, `sim2.py:23–35`. High confidence.

The ATE run requests only the difference. It reconstructs each parent curve from initial predictions. At seed 8643 this changed five decisions in 800 fits. Actual parents give 636/663 silent hits, reconstructed parents 631/658. The longitudinal code does use each fitted parent.

Also, one-visit `fire` includes limit bias. The two limited 4% laws show zero silent draws in print, but 38 and 33 for the study’s shift alone. See the reruns below.

Request both means, compare their final curves and scales with native and derived routes, and tabulate shift, limits and union separately. For X357, `x357.py:2,15–19` still imports the earlier scan and uses sample truth. The .33 population correction is right. Apply it in the executable evidence too.

### 5. Major — the paired runs cannot clear every higher floor

§§2.1, 2a, 5, `plan.md:101–114,170,179,261–262`, `paired.py:11–24,29–35`, `pairtab.py:3–6`. High confidence.

The paired tables support an association for the combined mark. They neither separate half count from shift nor stratify on effective J. At nominal J=40, equal sizes, about .207×(1−.845)/(1−.919) = 40% of mean misses were flagged. At J=8 the corresponding share is 80%. Similar pooled silent coverage cannot establish the cause.

The pairs cover in-sample categorical end outcomes and explicitly exclude stochastic plans. `_longitudinal_floors.py:231–241` raises three stochastic means to 40 after 6–23% withholding at 39. There are **zero** pairs for those entries. Survival, competing risks, cross-fitting and projections also have higher floors outside this comparison.

Keep every untested merged floor. Release only matched routes with informative results in the effective-count range that loses the caution. Record both component flags, effective J, old floor and shown status together.

In §2a distinguish the global design-effect approximation from actually summing the remaining curve by cluster. For cluster vectors (1,−1) and (1,1), deleting each first row leaves squared cluster sums totaling 2, while deleting both rows of the second cluster leaves 0. Both delete half the row squares and receive the same global scaling.

### 6. Major — a defective clustered mark can pass

§§2a, 4–5, `plan.md:179,230–241,261–269`. High confidence.

Mark every clustered fit and leave every other branch correct. Every clustered cell has zero silent misses and passes the .04 gate. No quiet law or mandatory off failure is assigned to that branch. At 20 equal clusters this would flag 100% of means against 34% observed.

An empty clustered implementation also has no required off failure of its own. It can pass where unmarked coverage clears the line. A cell with no shown intervals contributes zero silent misses. A global always-on implementation fails quiet and a global empty implementation conflicts with the required off controls.

At the cap, 400 silent draws with zero hits pass the joint gate. Even 1,599/1,999 passes while 1,600/2,000 fails. This is a valid joint-loss rule, but cannot establish conditional protection for retiring floors. At true .90 the single-reading pass probability is .99413. Nine independent readings give .9484 jointly, so the claimed overall .95 does not follow.

Add clustered quiet and sensitive controls, reject absent or unreadable counts and missing controls, and require shown and silent minima before retiring a safeguard. Freeze each estimate’s first 2,000 silent draws. Retain the joint reading for reporting. Mutate each branch separately, including the exported mark.

### 7. Major — the edge check selects poor silent samples

§2.2, `plan.md:139,313`, `mapping.md:22,58,63`, `ties/results.txt:17–29`. High confidence.

For the cited two-score law at q=.5, a true edge one SE away leaves about 1,312/8,000 silent at n=500, covering .833 ± .010. At n=4,000 about 1,232 cover .835 ± .011. At the exact edge 4.5% are silent with zero coverage.

Here the TOC is .2−.4|f−.5| for top-score share f. Silence at the edge selects the large absolute errors. At two SE the new flag does improve detection from .006 to .506 at n=500.

Keep the proximity information, report the conditional failure and use a plain tie note pending owner authorization for the added use of `experimental` under `cautions.md:28–36`. Include the one-SE block-width condition in the mapping.

The ordinary fractional tie rule still gives the requested mass. For blocks 30,40,30 and q=.5 it gives 30+20=50, not 70 (`targeting_curves.py:300–310,1598`). State the fraction used.

## Minor findings

- **8. Mapping** — `mapping.md:78–85`, high confidence. `structural.py:1222–1232` uses deciding-row floors 0, 24 and 40. The 40 can apply without clusters. `effect_curves.py:1733–1759` separates the 800-cluster study boundary from the 40-cluster reference. `_support.py:486–501` concerns learned rules. Give each source reason its own expected outcome, including which old thresholds disappear.
- **9. Repeats** — §2a, `plan.md:164,189,241`, high confidence. Two marked splits of four trigger correctly, but counts 3 and 9 have no unique middle record. Specify ordering and an even tie-break, for example the lower median by count/line after merging within each split.
- **10. Comparisons** — §3.5, `plan.md:201,224–226`, medium confidence. Exclude `assumptions` alongside `cautions` in the cache and exact replay. `inference/influence.py:3743–3751` and `longitudinal/estimator.py:16728–16739` enumerate fields regardless of `compare=False`. Test annotations differing alone. I found no changed production refusal.
- **11. Warning replay** — §4, `plan.md:250–253`, `mapping.md:88`, high confidence. Explicitly allow deletion of `OutcomeTailWarning` in the occurrence comparison. An exception for wording cannot remove an occurrence. Keep the six text checks and sparse flag.
- **12. Evidence counts and budget** — §§2.1, 5, `plan.md:99,262–270`, high confidence. Of 126 estimates, 55 have under 100 silent draws, 45 have 1–99 and ten have zero. The pooled 911/958 is correct. Count 31 one-visit laws including F16, 19 several-visit laws and 48 gated clustered cells. At 15 fits/s the last two plus 12-cluster reporting cost 13.30 CPU-hours at the cap before one-visit fits or retry. Reprice by family and state what stays if time expires.

## All laws run

Silence means a shown interval without the §5 mark under review. Coverage is conditional on silence, ± one binomial Monte Carlo SE. A dash means no conditional estimate. Runs used the current library. Small smoke checks and reproductions reused prefixes of these draws.

For one visit, X has prevalence s, treatment chances p inside and .5 outside, with known probabilities and bounds (.005,.995). Risks are outside, inside untreated and inside treated. Normal outcomes have unit noise and the listed means. Seeds 6490–6495 target the treated mean, 8641–8644 the ATE. The latter use the union of actual parents.

| Seed | n, s, p | Risks or means | Silent / shown | Coverage ± SE |
|---|---|---|---:|---:|
|6490|3000, .32, .03|.04, .001, .05|1200/1200|**.7692 ± .0122**|
|6491|3000, .32, .03|.04, .04, .04|1200/1200|**.7600 ± .0123**|
|6492|4000, .20, .04|.02, .002, .04|1200/1200|**.8017 ± .0115**|
|6493|2000, .05, .03|normal 0, 0, 3|1200/1200|.9300 ± .0074|
|6494|2000, .05, .03|normal 0, 0, 0|1200/1200|.9692 ± .0050|
|6495|3000, .35, .03|.05, .005, .06|1200/1200|**.8558 ± .0101**|
|8641|3000, .32, .03|.04, .04, .04|800/800|**.8538 ± .0125**|
|8642|2000, .05, .032|.10, .10, .60|7/800|.7143 ± .1707|
|8643|2000, .08, .04|.10, .12, .72|663/800|.9593 ± .0077|
|8644|2000, .05, .50|.10, .10, .60|800/800|.9575 ± .0071|

Two visits used fitted logistic mechanisms, first chance .5 and second .5 outside X. Seed 9217 has n=3000, s=.32, second chance .08 inside, risk .04 throughout. Seed 9218 has n=1500, s=.2, second chance .5, risk .2 rising to .3 for X under both treatments. Seed 892 is finding 1. The reverse and prorated rows reuse the same draws.

| Seed | Estimate | Silent / shown | Coverage ± SE |
|---|---|---:|---:|
|9217|always|600/600|**.8817 ± .0132**|
|9217|never|600/600|.9500 ± .0089|
|9217|difference|600/600|.9250 ± .0108|
|9218|always|600/600|.9467 ± .0092|
|9218|never|600/600|.9600 ± .0080|
|9218|difference|600/600|.9433 ± .0094|
|892|always, original|0/1200|—|
|892|always, reversed|1109/1200|.9423 ± .0070|
|892|always, prorated|416/1200|.9663 ± .0088|

The seven closing laws used `sim2.one`, seed 2001, 500 shown each. The shift-only and combined readings differ in the first two rows. The last column gives overall coverage ± SE. A plug-in SE of zero from all hits on two or four draws conveys little precision.

| Group | Silent | Coverage ± SE | Overall |
|---|---:|---:|---:|
|4%, treated risk .65|38|.8684 ± .0548|.376 ± .0217|
|4%, treated risk .35|33|.8788 ± .0568|.730 ± .0199|
|8%|0|—|.618 ± .0217|
|2.1%|0|—|.726 ± .0199|
|.4%|4|1 ± 0|.794 ± .0181|
|1%|2|1 ± 0|.818 ± .0173|
|5%|0|—|.876 ± .0147|

## Seeded reproduction for findings 1, 2 and 4

Pass the rev 2 evidence directory as the script’s argument. The first two lines of output give current label, interval, half count, shift and prorated count. The last two give seed, current supported count, silent and hits using fitted parents, silent and hits using reconstructed parents, extended silent count and disagreements. For the single mean both parent columns use its own curve.

```python
from pathlib import Path
import warnings, numpy as np, pandas as pd
from scipy.special import ndtr
from cleverly.estimators import TMLE
from sklearn.linear_model import LogisticRegression
from sklearn.dummy import DummyClassifier
from cleverly.longitudinal import LTMLE
from cleverly.learners import GLM
warnings.filterwarnings("ignore")
import sys
p=Path(sys.argv[1])
s=(p/"rule2.py").read_text()
exec(s.split("if __name__")[0].replace("norm.cdf","ndtr"))
T=np.array([[solve((m,q)) for q in QS] for m in MS])
exec("I=RegularGridInterpolator"+s.split("I=RegularGridInterpolator")[1].replace("np.load(F)","T"))
v=(p/"visits3.py").read_text()
exec(v[v.index("def counts"):v.index("def one")])
r=np.random.default_rng(892)
n=272
x=np.repeat([0,1,2],[64,128,80])
g=np.choose(x,[.5,.25,.5])
p2=np.choose(x,[.125,.5,.5])
d=pd.DataFrame(dict(X=x,A1=r.binomial(1,g),A2=r.binomial(1,p2),
    Y=r.binomial(1,.45,n),g0=1-g,g1=g,p0=1-p2,p1=p2))
for a in (d,d.iloc[::-1].reset_index(drop=True)):
    f=LTMLE({"always":1,"never":0},reference="never",n_folds=1,
        outcome_learner=DummyClassifier(strategy="prior"),pseudo_learner=GLM(),
        simultaneous=False,random_state=1).fit(a,outcome="Y",baseline=["X"],
        treatment=["A1","A2"],time_varying=[[],[]],
        treatment_probabilities={"A1":{0:"g0",1:"g1"},"A2":{0:"p0",1:"p1"}})
    e=next(e for k,e in f.estimates.items() if k.startswith("ey") and "always" in k)
    h,u=counts(f,"always",np.asarray(e.influence_curve),a,n)
    z=a.A1==1
    b=a.p1[z].to_numpy()
    w=1/(a.g1[z].to_numpy()**2*b)
    fixed=b[w==32].sum()*w.sum()/(2*w[w==32].sum())
    print(e.support.label,*np.round([*e.ci,h,u,fixed],6))
exec(s[s.index("def scan"):s.index("def limit_bias")].replace("def scan","def extended")
     .replace("ok=m<=25","ok=m<=50").replace("m[ok],qb","np.minimum(m[ok],25),qb"))
for j,n,s0,p0,b,l,t,B in [(6491,3000,.32,.03,.04,.04,.04,1200),
                          (8643,2000,.08,.04,.1,.12,.72,800)]:
    r=np.random.default_rng(j)
    diff=0
    out=[]
    for i in range(B):
        x=r.binomial(1,s0,n)
        g=np.where(x,p0,.5)
        a=r.binomial(1,g)
        y=r.binomial(1,np.where(x,np.where(a,t,l),b))
        single=j==6491
        f=TMLE(cross_fit=False,estimands=("ey1",) if single else ("ey1","ey0","ate"),
            outcome_learner=LogisticRegression(C=1e6),treatment_learner=LogisticRegression(),
            g_bounds=(.005,.995),random_state=1).fit(pd.DataFrame(dict(X=x,A=a,Y=y)),
            outcome="Y",treatment="A",covariates=["X"],treatment_probabilities=g).single()
        e=f["ey1" if single else "ate"]
        truth=b if single else s0*(t-l)
        flags=[]
        for k in ([1] if single else [0,1]):
            G=g if k else 1-g
            q=np.asarray(f.nuisance.outcome.arms[float(k)])
            D=np.asarray(f["ey"+str(k)].influence_curve)
            A=D if single else (a==k)/G*(y-q)+q-q.mean()
            flags.append([fn(1/G,G,np.ones(n),q,d*d,d@d,n,1)[0]>1
                          for fn,d in [(scan,D),(scan,A),(extended,D)]])
        u,v,w=~np.any(flags,axis=0)
        diff+=int(u!=v)
        out.append([e.ci[0]<=truth<=e.ci[1],e.support.label=="supported",u,v,w])
    C,S,U,V,W=np.array(out).T
    print(j,S.sum(),U.sum(),C[U].sum(),V.sum(),C[V].sum(),W.sum(),diff)
```

```text
experimental 0.249599 0.558487 7.375 0.287463 11.303906
experimental 0.249599 0.558487 16.75 0.287463 11.303906
6491 0 1200 912 1200 912 0 0
8643 1 663 636 658 631 663 5
```

## Checks with no finding and limits

- **No finding** on the three refined crossings 29.076, 25.062 and 97.789, whole c blocks within each prediction scan, the longitudinal parent union, or the 60/2 half-count fixture giving 13.
- **No finding** on the separate-update fold check. For alternating k and 100−k the retained ratio is .98×4k(100−k)/100². It gives .3528, .6272, .8232 and .9408 at k=10,20,30,40. Only the last clears .8649. The two signed bias extrema follow by choosing risk 0 or 1 separately by sign. The .28288 event example uses random allocation.
- **No finding** on the added no-treatment routes, final variance timing, native contrast failure sentences, three bootstrap losses, sensitivity field access, preserved private records, or separating X395. The one-visit stop and longitudinal fallback are clear once the gates are made informative. The exact one-sided cutoff is 1,766. At .85 the chance of passing is .00001165, small but positive.
- I checked the requested diff at the stated commits and verified the import. The lean checkout lacked the refined array, so I rebuilt its 128 entries with the supplied solver. I could check the paired summaries, not the absent replicate tables or the 124-cell minimum. No implementation, post-merge baseline, test suite, registered study or A/B replay was run. Frequencies describe these laws only.
