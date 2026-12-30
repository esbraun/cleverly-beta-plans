# X393 independent plan review, round two

Scripts and outputs: [independent-review-2](independent-review-2/). The report calls that folder `scratch`.

**Stop · 1 blocker, 5 major, 3 minor**

X393 rev 2 can withhold the intended simple-arm intervals. It misses a failed contributor after isotonic projection. Fix that dependency before implementation. The evidence supports a narrow safeguard and leaves its coverage benefit uncertain.

Plan references are under `plans/rows`, library sources under `src/cleverly`. Standalone scripts are in `scratch`.

### Blocker · Isotonic pooling keeps an interval that reads a failed refit

High confidence. §§2a, 3.1–3, 4, `X393/plan.md:7,55–58,72–74,81–84`, `longitudinal/estimator.py:5065–5121,6443–6458,11411–11435`.

With ordinary binary survival data and an optional monotone curve, a later excluded fit can enter an earlier level. Projection replaces the point but leaves the earlier steps intact. At seed 400 the full fit has no exclusion. One deletion averages .33893 with the excluded .33362. Its .33627 enters the horizon-one jackknife. Today the interval shows. The proposed local check finds zero bad deletions and would still show it. The same error affects contrasts reading that level. This violates the stated rule even with a valid upper bound (true risks .30 and .342). It does not establish poor coverage.

Smallest fix tried. Union the flags over actual projection blocks, as for the shift at line 5114, before computing status. For two ordinary horizons the union when moved is exact. In 32 draws this changes the failed set six times and changes zero failures to one three times. Use actual pool membership to avoid joining unrelated ties. T3 should keep horizon one only when it does not read horizon two.

Output gives seed, first pooled pair and projected value, full-fit flags for each horizon and movement, deletion counts under the plan and fix, calls including the full fit, and current horizon-one availability.

`pool.py`

```python
import warnings,numpy as np,pandas as pd
from sklearn.linear_model import LinearRegression,LogisticRegression
from cleverly.longitudinal import LTMLE
import cleverly.longitudinal.estimator as E
warnings.simplefilter("ignore")
old=E._project_fits
def spy(fits):
    out,m=old(fits)
    f,g=out.values()
    def bad(z):
        return any(s.fluctuation and s.fluctuation.failure=="bound_excludes_data"
                   for s in z.steps)
    cases.append((bad(f),bad(g),bool(m)))
    if m and bad(g) and not bad(f):
        hits.append([round(v.psi_scaled,5) for v in fits.values()]+[round(f.psi_scaled,5)])
    return out,m
E._project_fits=spy
for seed in range(393,425):
    r=np.random.default_rng(seed)
    i=np.arange(96)
    w=r.normal(size=len(i))
    y=r.binomial(1,.30,len(i))
    z=np.maximum(y,r.binomial(1,.06,len(i)))
    d=pd.DataFrame(dict(g=i//12,w=w,a=i%2,y=y,z=z))
    hits=[]
    cases=[]
    x=LTMLE({"one":[1]},n_folds=1,random_state=0,isotonic=True,horizons=[1,2],
        treatment_learner=LogisticRegression(),outcome_learner=LinearRegression(),
        node_bounds={1:(0.,.36)},cluster_variance="jackknife").fit(
        d,baseline=["w"],treatment="a",outcome=["y","z"],id="g")
    if hits:
        print(seed,hits[0],cases[0],sum(a for a,b,m in cases[1:]),
              sum(a or (m and b) for a,b,m in cases[1:]),len(cases),
              next(iter(x.estimates.values())).supplies_inference)
```

```text
400 [0.33893, 0.33362, 0.33627] (False, False, False) 0 1 9 True
404 [0.35719, 0.35143, 0.35431] (False, False, False) 0 1 9 True
412 [0.3549, 0.35443, 0.35467] (False, True, False) 4 5 9 True
416 [0.3586, 0.35764, 0.35812] (False, True, False) 0 1 9 True
418 [0.35441, 0.34308, 0.34874] (False, False, False) 1 3 9 True
421 [0.35925, 0.35395, 0.3566] (False, True, False) 1 2 9 True
```

### Major · A hazard can lose the same spread without losing its last event

High confidence. §§1, 2a, 3, 7, `X393/plan.md:13,57,67,73,97`, `longitudinal/hazard.py:3115–3125,4034–4051`, `hazard_backward.py:571–579`.

The hazard mark checks empty or full cells. A positive risk below a positive floor can still pin the walk. In 50 ordinary balanced draws at risk .10, six had eight treated events. I fitted just these six. Four full fits converged. Two of those four missed .10 only with the bound, a lower bound of 2/50 on the observed frequency in this screen. No exclusion was recorded. At seed 412 each of two deletions leaves 6/105 = .05714 below .065. The SE falls 38%, with almost identical estimates. The proposed rule keeps today's interval. This is within §2a's disclaimer, but undermines §1's rationale for distinguishing the cases. These selected counts do not estimate unconditional coverage.

Smallest fix tried. Dropping the bound recovers 4/4 covers from 2/4 among the converged fits. For a warning, identify an infeasible score on the actual support. With a single constant-level intercept, compare its weighted event proportion to both endpoints. Avoid using the global `bounds_pinned` flag for all arms. If the scope stays narrow, document this example and call the hazard criterion an empty/full-cell check. Output in bounded then unbounded pairs gives seed, events, full convergence, refits, exclusions, failures, estimate, SE and upper limit.

`edge.py`

```python
import numpy as np, pandas as pd, warnings
from cleverly.longitudinal import LongitudinalData,LTMLE
from sklearn.linear_model import LogisticRegression
warnings.simplefilter("ignore")
ref=LTMLE.refit
def see(self,*a,**kw):
    x=ref(self,*a,**kw)
    h=next(iter(x.fits.values())).hazard
    flags.append((h.failure,h.bound_excludes_data))
    return x
LTMLE.refit=see
for s in range(393,443):
    r=np.random.default_rng(s)
    i=np.arange(240)
    a=i%2
    w=r.normal(size=len(i))
    y=r.binomial(1,np.where(a,.10,.32))
    if y[a==1].sum()!=8: continue
    d=LongitudinalData.from_frame(pd.DataFrame(dict(w=w,g=i//30,a=a,y=y,z=np.maximum(y,r.binomial(1,.2,len(i))))),
        baseline=["w"],treatment="a",outcome=["y","z"],id="g")
    for b in ({1:(.065,1.)},None):
        flags=[]
        x=LTMLE({"one":[1]},horizons=[1],n_folds=1,random_state=0,
            treatment_learner=LogisticRegression(),outcome_learner=LogisticRegression(),
            survival_model="hazard",cluster_variance="jackknife",node_bounds=b).fit(d)
        e=next(iter(x.estimates.values()))
        print(s,sum(y[a==1]),x.converged,len(flags),sum(bool(v) for _,v in flags),
              [f for f,_ in flags if f],round(e.psi,5),round(e.std_error,5),
              round(e.ci[1],5))
```

```text
411 8 False 8 0 ['bounds_pinned', 'bounds_pinned', 'bounds_pinned', 'bounds_pinned', 'bounds_pinned', 'bounds_pinned'] 0.06547 0.00616 0.08054
411 8 True 8 0 [] 0.06214 0.01668 0.10296
412 8 True 8 0 ['bounds_pinned', 'bounds_pinned'] 0.0668 0.01074 0.09309
412 8 True 8 0 [] 0.06681 0.01725 0.10903
414 8 False 8 0 ['bounds_pinned', 'bounds_pinned', 'bounds_pinned'] 0.06547 0.00754 0.08393
414 8 True 8 0 [] 0.06528 0.01319 0.09755
417 8 True 8 0 ['bounds_pinned', 'bounds_pinned', 'bounds_pinned', 'bounds_pinned'] 0.06664 0.01423 0.10147
417 8 True 8 0 [] 0.06663 0.02538 0.12874
438 8 True 8 0 ['bounds_pinned', 'bounds_pinned', 'bounds_pinned'] 0.06625 0.0132 0.09855
438 8 True 8 0 [] 0.06627 0.02249 0.1213
442 8 True 8 0 ['bounds_pinned', 'bounds_pinned'] 0.06836 0.01347 0.10131
442 8 True 8 0 [] 0.06836 0.01998 0.11726
```

### Major · The fold repair changes unbounded fits and T1 can miss the path

High confidence. §§2a, 3.0, 4, `X393/plan.md:9,58,64,71,81`, `longitudinal/sequential.py:6788–6809,6840–6946`, `fluctuation/iterative.py:294`, `estimators/tmle.py:11654–11736`, `estimators/serialize.py:322–344`.

The function is `_fold_fluctuations`. Two folds alone still pool a static plan's solve. I used a fold-average policy returning arm 1. The spy records recursive solves too. Today's joined failure is None in every counted fit. First non-None changes 2/32 even with default targeting and no bound, and 4/32 with the cap. The bounded case confirms the later failure. This is a diagnostic and serialization change. No numerical change shown. Adding fields also changes new stored records, including the shared point fold record. The point constructor currently joins its own reasons separately.

Smallest fix. Keep the joined failure as shipped and collect a private exclusion bit only on bounded refits before the fold solves are discarded. That leaves 0/32 changes in each unbounded group and identifies the four bounded cases here. Alternatively narrow the compatibility promise and explicitly version/test the records. T1 needs an actual fold-average plan, two recorded folds, a clean first fold and an independently checked later exclusion. Include an earlier different failure so a check of only the repaired join fails.

`fold.py`

```python
import warnings,numpy as np,pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.interventions import FittedPolicy,ModifiedPolicy
from cleverly.longitudinal import LTMLE,DynamicRegimen
warnings.simplefilter("ignore")
p=ModifiedPolicy("one",apply=lambda a,h: np.ones(len(a)),policy_kind="known")
q=DynamicRegimen("q",(FittedPolicy("f",fit=lambda f:p,target="fold_average"),))
import cleverly.longitudinal.sequential as S
solve=S._fluctuate_node
def spy(*args,**kw):
    u=solve(*args,**kw)
    if "fold " in kw["label"]: reasons.append(u.failure)
    return u
S._fluctuate_node=spy
for controls in [{},dict(max_iter=4,step_bound=.1),dict(node_bounds={1:(.03,1.)})]:
    changed=[]
    for seed in range(393,425):
        r=np.random.default_rng(seed)
        i=np.arange(144)
        d=pd.DataFrame(dict(g=i//12,w=r.normal(size=len(i)),a=i%2,
            y=r.binomial(1,np.where(i%2,.08,.32))))
        reasons=[]
        x=LTMLE([q],n_folds=2,random_state=0,simultaneous=False,
            treatment_learner=LogisticRegression(),outcome_learner=LinearRegression(),
            **controls).fit(d,baseline=["w"],treatment=["a"],outcome="y",id="g")
        u=next(iter(x.fits.values())).steps[0].fluctuation
        if u.failure is None and any(reasons):
            changed.append((seed,reasons))
    print(controls,len(changed),changed[:1])
```

```text
{} 2 [(403, [None, 'separation_suspected'])]
{'max_iter': 4, 'step_bound': 0.1} 4 [(394, [None, 'max_iter_reached'])]
{'node_bounds': {1: (0.03, 1.0)}} 4 [(397, [None, None, 'bound_excludes_data'])]
```

### Major · A zero-scale replicate can remove a valid interval

High confidence. §§2a, 3–4, `X393/plan.md:56,74–75,82`, `data/replicates.py:323–333`, `inference/replicate.py:308–319,1047–1068`.

An allowed custom design adds one zero-coefficient column to JK1. The column affects neither the full centre with `mse=True` nor the live-column mean with False. The worker still tests every column before multiplying by its scale. The trial lost the interval solely to column 12 in four of 48 balanced draws screened for at least four events overall and fewer than two in the first half. I ran all four qualifying fits. This needs a special design. Standard JK1 has no such zero. This is a new consequence of using the existing all-column failure rule.

Smallest fix tried. Remove the extra column while holding design df fixed. All four original SEs return. In code restrict the new veto to positive scales and keep zero-weight arithmetic finite. Do not confuse a zero scale with a live replicate assigning zero weight to some rows. Output compares today's SE, the proposed failed indices and the repaired SE. The in-memory hook models §3 on these serial, single-fold fits.

`zero.py`

```python
import warnings, numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ReplicateDesign
from cleverly.longitudinal import LTMLE, LongitudinalData
import cleverly.longitudinal.estimator as E
warnings.simplefilter("ignore")
old, ref = E._separated, LTMLE.refit
def mark(self,*a,**kw):
    E._separated = lambda f: old(f) or any(
        s.fluctuation.failure=="bound_excludes_data" for s in f.steps)
    try: return ref(self,*a,**kw)
    finally: E._separated = old
for seed in range(393,441):
    r=np.random.default_rng(seed)
    i=np.arange(144)
    d=pd.DataFrame(dict(w=r.normal(size=144),a=i%2,wt=1.))
    d["y"]=r.binomial(1,np.where(d.a,.07,.32))
    if d.y[1::2].iloc[:36].sum()>=2 or d.y[1::2].sum()<4: continue
    names=tuple("r"+str(k) for k in range(12))
    for k,n in enumerate(names): d[n]=(i//12!=k)*12/11
    d["extra"]=2.*(i<72)
    def fit(fn,pad):
        LTMLE.refit=fn
        rw=ReplicateDesign(names+("extra",)*pad,"other",scale=11/12,
            rscales=(1.,)*12+(0.,)*pad,degf=11,mse=True)
        data=LongitudinalData.from_frame(d,baseline=["w"],treatment=["a"],
            outcome="y",weights="wt",replicates=rw)
        x=LTMLE({"one":[1]},n_folds=1,random_state=0,
            outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),
            node_bounds={1:(.03,1.)},replicate_variance="refit").fit(data)
        e=next(iter(x.estimates.values()))
        return round(e.std_error,7) if e.supplies_inference else e.replicate.failed_replicates
    print(seed,fit(ref,1),fit(mark,1),fit(mark,0))
```

```text
408 0.0219978 (12,) 0.0219978
420 0.0311473 (12,) 0.0311473
426 0.022155 (12,) 0.022155
432 0.0234278 (12,) 0.0234278
```

### Major · Supplied splits bypass both replicate restrictions

High confidence. §§2a, 3, 8, `X393/plan.md:56–59,74,101`, `longitudinal/estimator.py:8078,8106,9246,9439–9457,12934–12967`, `X369/plan.md:140–142,244`.

Public `refit` accepts multiple cross-fitted draws despite nominal one-fold JK1. The median uses both, the variance and veto use only the first. Reversal changed the failed list in 1/4 and the shown SE in 2/4. This requires supplied splits. The variance defect predates X393. X369's T9 covers jackknife and fitted targets and leaves this static replicate route open.

Smallest fix. Validate realized draws before fitting. Require one single-fold draw for replicate refits and one draw for jackknife, including frozen seeds. That rejects all four invalid pairs and admits all four single draws. Per seed the rows show the legal single with marking, today's pair, marked pair and marked reversal. Last column is SE or failed columns.

`split.py`

```python
import warnings,numpy as np,pandas as pd
from sklearn.linear_model import LinearRegression,LogisticRegression
from cleverly import ReplicateDesign
from cleverly.learners.crossfit import Folds
from cleverly.longitudinal import LTMLE,LongitudinalData
warnings.simplefilter("ignore")
import cleverly.longitudinal.estimator as E
old, ref = E._separated, LTMLE.refit
def mark(self,*a,**kw):
    E._separated = lambda f: old(f) or any(
        s.fluctuation.failure=="bound_excludes_data" for s in f.steps)
    try: return ref(self,*a,**kw)
    finally: E._separated = old
i=np.arange(144)
f,g=[Folds(np.random.default_rng(k).permutation(np.arange(12)%2).repeat(12),2)
     for k in (1,2)]
for seed in range(393,397):
    r=np.random.default_rng(seed)
    d=pd.DataFrame(dict(a=i%2,w=r.normal(size=len(i)),wt=1.,
        y=r.binomial(1,np.where(i%2,.16,.32))))
    names=tuple("r"+str(k) for k in range(12))
    for k,n in enumerate(names): d[n]=(i//12!=k)*12/11
    data=LongitudinalData.from_frame(d,baseline=["w"],treatment=["a"],
        outcome="y",weights="wt",replicates=ReplicateDesign(names,"JK1",mse=True))
    m=LTMLE({"one":[1]},n_folds=1,random_state=0,
        outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),
        node_bounds={1:(.14,1.)},replicate_variance="refit")
    for fn,folds in [(mark,(Folds.single(len(i)),)),(ref,(f,g)),(mark,(f,g)),(mark,(g,f))]:
        LTMLE.refit=fn
        x=m.refit(data,frozen_folds=folds)
        e=next(iter(x.estimates.values()))
        print(seed,len(x.repeats),round(e.psi,6),e.replicate.failed_replicates or round(e.std_error,6))
```

```text
393 1 0.207391 0.041721
393 2 0.204601 0.045981
393 2 0.204601 0.045981
393 2 0.204601 0.04616
394 1 0.159706 (10,)
394 2 0.160411 0.045486
394 2 0.160411 (10,)
394 2 0.160411 (10,)
395 1 0.153053 (3, 5, 6)
395 2 0.151607 0.046969
395 2 0.151607 (6,)
395 2 0.151607 (3, 5, 6)
396 1 0.236307 0.048364
396 2 0.231767 0.050239
396 2 0.231767 0.050239
396 2 0.231767 0.051195
```

### Major · The declared gate is incomplete and compares different samples

High confidence. §§2–2a, 5, 7, `X393/plan.md:28–50,87–97`, `probes/declared-refit-rule.md:7–9`, `probes/refit_rule.py:38–55`, `probes/output-refit-rule-{1,2,3}.txt`.

The declaration gives 2 × 4 mean cells. Seven appear. The missing 20-cluster .10 cell has 590 clean and 10 open paired fits in the earlier 600-draw screen (`output-bound.txt:40–43`). That screen uses different seeds and selects on both intervals being shown. It cannot complete this gate.

The script compares all bounded losses with only those unbounded fits that show an interval. At 8 clusters and .08, .814 cannot be a fraction of 63 (51/63 = .810, 52/63 = .825). At .10, .750 cannot be a fraction of 38 either. Even .955 for hazards could be 85/89 or 84/88. The bounded result is 82/89. It misses the absolute cutoff of .92 by .00135. With all 89 paired it clears the relative hurdle by one net cover (3/89 = .03371, 2/89 = .02247). One reversal or one missing comparator can matter. This is a descriptive screen.

For a withholding rule, kept coverage is the only possible gain on the displayed subset. At 20 clusters and .05, 27/85 lost and 112/115 kept give 139/200 today. Reaching .92 over 200 by repair needs 45 more covers. Even perfect decisions to abstain lose at least 49 intervals to reach .92 conditional coverage (139/152 < .92). With the proposed exclusions fixed, an oracle retaining every other safeguard can show at most 115/200, so even perfect coverage there cannot give 184 covered outputs. On the same kept set the rule changes coverage by exactly zero.

Smallest fix. Complete the grid, publish paired counts and both missingness directions, and judge the absolute cutoff separately. Freeze the denominator, the .03 comparison and the stop before more draws. Count errors and zero retained intervals as failures. Report retained yield beside coverage. Stop at the first failed declared cell or incorrect dependency. Run the two-horizon and zero-scale examples first. The current script can skip errors and does not enforce a stop. A wrong implementation withholding only the worst outcomes can pass the conditional test, and a valid .95 method can miss it by sampling error.

### Minor · Give counts of intervals, covers and fallback availability separately

High confidence. §§2, 8, `X393/plan.md:39–46,101`, `X369/plan.md:38,276`, `X369/probes/results.md:52–54`, `X393/probes/output-refit-rule-{1,2,3}.txt`.

The six mean groups lose 334 contrasts, with 123 + 61 + 37 + 6 + 81 + 12 = 320 covers. The ten at .15 cover only 6/10. I cannot reproduce 99 lost hazard intervals from these tables. They show 89 + 17 = 106 lost risks with 82 + 14 = 96 covers, plus 106 contrasts with 87 + 16 = 103 covers. The 99 at §1 is a separate independent-row experiment. For fitted policies, 437 bounded intervals disappear, 424 cover, and 167 of 168 with a shown fallback cover before removal. The 269 without that fallback lose their only shown interval of the pair. The fixed comparisons select their own silent groups, not matched subsets of 245 and 192.

Smallest fix. Publish these denominators and distinguish loss relative to today from recovery by dropping the bound. Direct differences read both arms with coefficients ±1. A fold average gives each fold mass 1/V. A two-node risk h₁ + (1−h₁)h₂ reads h₂ with coefficient .8 at h₁=.2. A zero-dependence rule cannot save these groups generally. Exempting all contrasts would save 334 including the four misses in ten. I found no justified constant-free exemption for all three classes. Count exact zero contributions separately.

`price.py` reads the archived draws. Columns are design, plan, shown silent count, covers, paired count and paired bounded covers.

`price.py`

```python
import tarfile,math
from scipy.stats import t
with tarfile.open("plans/rows/X369/probes/open-refits/samples.tar.xz") as archive:
    for prefix in ("bound-4","bound-rare-4"):
        data={}
        for name in archive.getnames():
            if name.startswith(prefix):
                for line in archive.extractfile(name):
                    seed,mode,arm,*v=line.decode().split()
                    if v[0]=="error": continue
                    conv,k,n,err,se,df=map(float,v)
                    data[seed,mode,arm]=(conv and k>0,math.isfinite(se),
                        bool(abs(err)<=t.ppf(.975,df)*se))
        for arm in ("fitted","one"):
            rows=[(s,c) for (s,m,a),(flag,shown,c) in data.items()
                  if m=="limited" and a==arm and flag and shown]
            paired=[c for s,c in rows if data[s,"default",arm][1]]
            print(prefix,arm,len(rows),sum(c for s,c in rows),len(paired),sum(paired))
```

```text
bound-4 fitted 245 234 105 104
bound-4 one 93 54 93 54
bound-rare-4 fitted 192 190 63 63
bound-rare-4 one 191 169 191 169
```

### Minor · The unaffected arm can move by one rounding unit

High confidence. §§1–4, `X393/plan.md:9,74–75,81`, `inference/cluster_jackknife.py:516–517,750–777`, `inference/replicate.py:1064–1068`.

I reproduced the main mechanism independently. In 16 law D fits, eight new vetoes took eight covering contrasts. Three unaffected SEs changed in the last bit when the complete covariance block shrank. The largest difference was 1.39e−17. This has no practical impact. Compare unchanged refit inputs exactly and covariance to rounding tolerance. The check below recomputes just the surviving diagonal at the original matrix width. Never use the placeholder zeros for inference on failed columns.

`law.py`

```python
import warnings,numpy as np,pandas as pd
from sklearn.linear_model import LinearRegression,LogisticRegression
from cleverly.longitudinal import LTMLE
import cleverly.longitudinal.estimator as E
warnings.simplefilter("ignore")
old,ref=E._separated,LTMLE.refit
def mark(self,*args,**kw):
    E._separated=lambda f: old(f) or any(s.fluctuation.failure=="bound_excludes_data" for s in f.steps)
    try: return ref(self,*args,**kw)
    finally: E._separated=old
n=m=t=0
from cleverly.inference.cluster_jackknife import jackknife_covariance
for seed in range(90000,90016):
    r=np.random.default_rng(seed)
    i=np.arange(96)
    a=i%2
    d=pd.DataFrame(dict(g=i//12,w=r.normal(size=len(i)),a=a,
        y=r.binomial(1,np.where(a,.08,.32))))
    def fit(fn,b):
        LTMLE.refit=fn
        x=LTMLE({"zero":[0],"one":[1]},n_folds=1,random_state=0,
            treatment_learner=LogisticRegression(),outcome_learner=LinearRegression(),
            node_bounds=b,cluster_variance="jackknife").fit(
            d,baseline=["w"],treatment=["a"],outcome="y",id="g")
        return list(x.estimates.values())
    b={1:(.03,1.)}
    u,v,c=fit(ref,b)
    h,k,l=fit(mark,b)
    if v.supplies_inference and not k.supplies_inference:
        n+=1
        t+=c.ci[0]<=-.24<=c.ci[1]
        if seed==90000: print(k.jackknife.failures,l.inference)
        a=h.jackknife.covariance.leave_one_out
        fixed=np.sqrt(jackknife_covariance(np.nan_to_num(a)[:,[0,1,2]])[0,0])
        assert abs(fixed-u.std_error)<1e-15
        if u.std_error!=h.std_error:
            print(seed,u.std_error,h.std_error)
            m+=1
print(n,t,m)
```

```text
((1, 'withheld its interval'), (2, 'withheld its interval')) jackknife_refit_plugin
90009 0.07645399302385399 0.076453993023854
90011 0.07329063459152545 0.07329063459152543
90012 0.052655833178843925 0.05265583317884393
8 8 3
```

### Minor · The warning loses the reason and sometimes names the wrong unit

High confidence. §3.3–4, `X393/plan.md:74–75`, `longitudinal/estimator.py:8252–8298,8365–8404`, `inference/cluster_jackknife.py:621–625,755–771`, `inference/replicate.py:721–727`.

The trial above shows the only surviving reason. The two workers discard the fits and return estimates. Genuine separation and a new bound failure share a status. A list of failed codes cannot distinguish them. Fay can retain every cluster. Return a separate per-name cause from each worker and intersect it with the actual failures. Name replicate columns or deleted clusters as appropriate. Do not store an estimate-specific reason as a shared exception. For a survey design suggest linearized replicate variance. Test mixed causes and the warning text.

## Checks with no finding

- **Target and arithmetic.** No finding on retaining the reported statistic, controls, covariance formula or reference. For law D the arm truth is p, the contrast p−.32 and the two-node risk .2+.8p. With independent representative clusters, stable regular estimation, adequate support and no dominant cluster, the delete-one covariance uses (J−1)/J times the centred sum of outer products. Eight equal clusters give t₆ = 2.447 at 95%. Twelve equal clusters and two folds give t₁₀ = 2.228. Replicate weights require a valid design and its declared scale. They use scale × Σ rscaleᵣ dᵣdᵣᵀ with deviations from the full estimate for MSE and the live mean otherwise. Twelve contributing JK1 groups give t₁₁ = 2.201. BRR and ordinary Fay use indicator rank minus one, stratified JKn groups minus strata, subject to caps. Bootstrap weights also combine design df with R−1 harmonically (`inference/cluster.py:2518–2569,2645–2725`, `data/replicates.py:1034–1053`, `inference/replicate.py:308–319,401–425`). State these assumptions and the need for inactive bounds for ordinary smooth inference. A failed solve retains initial predictions, which can vary. No general variance ordering or conditional coverage guarantee follows.
- **Isolation.** No finding on using a private copy in the two loops. The outer stored estimator comes from the parent. Clear the flag on any retained inner template, since shallow copies preserve it (`longitudinal/estimator.py:8237–8241,8355–8362,9568,11984–11993,12111–12120`). Ordinary bootstrap is incompatible with these variances. Bootstrap weight columns, JKn and custom designs do reach the replicate worker. Positive-mass clusters alone get deletions. Empty follower checks and raised fits can already fail the entire column. Existing constant, separated, unsupported and nonfinite cases keep their safeguards. A zero-event cell differs from having no followers.
- **Other callers omitted from §2a.** Study methods, stored refits, refutations including bootstrap stability and measurement error, simulated confounding, learner checks switching to linearized variance, stored restricted means, post-fit differences, smooth contrasts and ratios need replay checks. See `methods.py:2007–2009`, `validation/refute.py:4006,4369,4465,6893`, `sensitivity/_simulated_confounding_longitudinal.py:818`, `validation/_learner_assessment.py:496,627`, `longitudinal/estimator.py:11871–11935`, `inference/results.py:629–650,794–838,927–945`. No additional direct worker found. Jackknife bands are skipped and a t reference bars the default band. Point `cv_evaluation` shares the record but has no node bound. Working models, separable plans, survival collaborative and drift estimators, SDR, IPSI and baselines refuse the combination. Learned regimens, joint learners and continuous treatments meet refit restrictions.
- **Hazard indexing.** No finding on the inclusive time cutoff for unpooled targets. For held levels use positive policy mass, for slots and prefixes map through `cells` at each node, and for backward passes use panel-local keys at sub-node zero. Negative keys denote specific regimens. The probe treats them as universal. Preserve the existing limit check. Earlier competing causes affect survival. At the last node the other cause has no direct term in cumulative incidence, though joint targeting can couple the hazards. Describe the all-cause veto as conservative (`longitudinal/hazard.py:1039–1061,4025–4029,5399–5421`, `hazard_backward.py:1262–1286`).
- **X369 and tests.** Rev 6 agrees on retaining caps and dropping T7. Test the later-fold veto with held policies whichever merges second. A fit relearning the policy has a different target. T1 detects a dropped arm mark with the fold correction above. T2 can catch one missing worker if each design has a positive-scale new failure and no old failure. T3 needs separate arm, horizon, cause and backward controls with no pre-existing limit veto. T4 catches full-fit leakage but a wide bound alone cannot catch a missing veto. T5 catches a blanket rejection only with an asserted capped, nonseparated refit and a shown baseline. Add mixed warnings, stored round trips, frozen draws, both centres, zero weights and projection. No joint study declaration found by same-file search.

## Limits

I checked the two supplied revisions, the earlier review and response, then opened `evidence.md` after the independent findings. These are serial probes and source checks. I did not run a test suite, registered study, full grid, parallel workers, actual persistence round trip or every competing-risk, backward, Fay and bootstrap variant. The trial hooks emulate the proposed mark only along the tested paths. Small selected samples show mechanisms and observed counts. They cannot establish population prevalence. Missing checkout files marked S prevented checking raw study rows, including `tests/canonical/asymmetric-refit/canonical-ltmle/settle.csv`, `boundary_node_ltmle/pilot.csv.gz`, `learner_assessment_reassignment/run/L1-1000-P-ins.jsonl` and `adaptive_iptw/property-replicates.parquet` under `tests/canonical`. Git could not read the global ignore file. Both tracked status checks returned clean.

## Commands and tools used

- PowerShell with `Get-ChildItem`, `Get-Content`, `Get-Command`, `Select-Object`, `Select-String`, `ForEach-Object`, `Measure-Object`, `Resolve-Path`, `Join-Path` and .NET file writes in scratch.
- `git rev-parse HEAD`, `git ls-files -t`, `git status --short --untracked-files=no`, `rg -n`, `rg -l`.
- Python 3.13 with bytecode disabled, one numerical thread and source paths first. Inline calculations and `python -u` on `band.py`, `near.py`, `edge.py`, `fold.py`, `pool.py`, `price.py`, `law.py`, `zero.py` and `split.py`. NumPy, pandas, SciPy, scikit-learn, cleverly and tarfile.
