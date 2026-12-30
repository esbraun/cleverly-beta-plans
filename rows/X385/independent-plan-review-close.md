# X385 closing check of the independent plan review

Scripts and outputs: [evidence-review/close](evidence-review/close/). The report calls that folder `scratch`.

Floors — **not closed**. Working models — **not closed**.

## 1. Floors

The stale extrema problem is gone. Rebuilding through the driver also handles paired controls, losses, early stopping and resolution, provided the pilot and declarations are complete. Two dependencies still matter.

**Inheritance.** `src/cleverly/_inference_status.py:445–466,790–805` overlays `ENTRY_RAISES` on the displayed means and contrasts. But `_model_floor` takes the identity maximum from raw `FLOORS`. The invariant in `tests/unit/test_few_cluster_longitudinal_committed_record.py:243–255` applies to the final entries. For example, in sample on `k1_l2_censored_end`, a rule mean raised to 40 with an identity rerun returning 6 leaves 6 for a coefficient that can be exactly that mean. Give the rule its own column alongside separate lines for always and never. This meets the five-term check in `longitudinal/estimator.py:7540–7559`. The study's multiregimen projection need never reproduce that particular coefficient. This is a possible rerun outcome. The existing test would reject it. Take the maximum over **final** mean and contrast entries after merging all raises. Merge by key and link with max, since the first matching model raise wins. The three existing stochastic raises already have identity at 40.

**How many.** `floors.py` reads shipped entries and screens the first 1,000 property seeds at the floor, equal sizes only, using the ordinary rule and stochastic support. Each row gives in-sample then cross-fitted. Positions are rule mean, rule contrast, stochastic mean, stochastic contrast, identity, log and logit. A plus means a varying node with a constant supported level, a dot no witness in this screen, a dash already 40, and m a categorical coefficient entry below 40. The contrast against never reads the same mean. The study's cumulative events are restricted to those still at risk through finite treatment and outcome. Static followers have only one level per visit, and continuous policies contribute none.

```python
import numpy as np
from collections import Counter
from cleverly._inference_status import LONGITUDINAL_ESTIMAND_FLOORS as F
from tests.studies import few_cluster_longitudinal_designs as D
from tests.studies import clustered_panel_laws as law
def mask(d,j,s):
    seed=D.draw_seed(d.name,'equal40',j,s,'property')
    x={k:v.to_numpy() for k,v in law.draw(d,j,'equal40',seed).items()}
    A=[]
    r=next(r for r in law.regimens(d) if r.name=='rule')
    ok=np.ones(len(x['W1']),bool)
    found=set()
    for t in range(1,d.nodes+1):
        a=x[f'A{t}']
        A.append(a)
        ok &= a==law.rule_level(r,d,t,x['W1'],x['W2'],x.get(f'L{t}',0))
        if t not in d.horizons(): continue
        for y in (['Y'] if d.outcome=='end' else
                  [f'Y{t}'] if d.outcome=='survival' else [f'R{t}',f'D{t}']):
            for k,z in [('r',ok),('s',np.all(np.isin(A,[0,d.top]),axis=0))]:
                live=z & np.isfinite(x[y])
                if not live.any() or not np.ptp(x[y][live]): continue
                for b in A:
                    for level in (0,d.top):
                        v=x[y][live & (b==level)]
                        if v.size and not np.ptp(v): found.add(k)
    return found
stats=Counter()
for d in law.DESIGNS_BY_NAME.values():
    if d.continuous: continue
    marks=[]
    cache={}
    for f in D.FAMILIES:
        def floor(k): return F[f,d.package,k]
        row=''
        for k in ('rule_mean','rule_contrast','stochastic_mean','stochastic_contrast'):
            j=floor(k)
            if j==40: row+='-'; continue
            for s in range(1000):
                if (j,s) not in cache: cache[j,s]=mask(d,j,s)
                if k[0] in cache[j,s]: row+='+'; break
            else: row+='.'
            stats[k,row[-1]]+=1
        for link in ('identity','log','logit'):
            b=floor('msm_'+link)<40
            row+='m' if b else '-'
            if b: stats['links',link]+=1
        if row[4]=='m' and '+' in row: stats['identity exposed']+=1
        marks.append(row)
    print(d.name,*marks,flush=True)
print(stats)
```

```text
k1_l2_none_end ....mmm ....mmm
k1_l2_censored_end ++..mmm ++..mmm
k1_l3_none_end ....mmm ++..mmm
k1_l3_censored_end ....mmm ++..mmm
k2_l2_none_end ++..mmm ++..mmm
k2_l2_censored_end ++..mmm ++..mmm
k2_l3_none_end ....--- ....---
k2_l3_censored_end ....mm- ....---
k3_l2_none_end .+..mmm ++..---
k3_l2_censored_end .+..mmm ++..m-m
k3_l3_none_end .------ +------
k3_l3_censored_end ------- +------
k2_l2_none_survival ++++mmm ++++mmm
k2_l2_censored_survival ++++mmm ++++mmm
k2_l3_none_survival ++++mmm ++++mmm
k2_l3_censored_survival ++++mmm ++++mmm
k3_l2_none_survival ++++mmm ++++mmm
k3_l2_censored_survival +++.mmm +++.mmm
k3_l3_none_survival +-+---- +-.----
k3_l3_censored_survival ------- -------
k2_l2_none_competing ++++mmm ++++mmm
k2_l2_censored_competing ++++mmm ++++mmm
k2_l3_none_competing ++++--- ++++---
k2_l3_censored_competing ++++--- ++++---
k3_l2_none_competing ++++--- ++++---
k3_l2_censored_competing ++++--- ++++---
k3_l3_none_competing +-+---- +-+----
k3_l3_censored_competing ------- -------
Counter({('rule_mean', '+'): 40, ('rule_contrast', '+'): 36, ('links', 'identity'): 32, ('links', 'log'): 31, ('links', 'logit'): 31, 'identity exposed': 27, ('stochastic_mean', '+'): 27, ('stochastic_contrast', '.'): 22, ('stochastic_contrast', '+'): 22, ('stochastic_mean', '.'): 21, ('rule_mean', '.'): 11, ('rule_contrast', '.'): 8})
```

That gives **125 candidate raises** in the screen and 94 categorical coefficient entries below 40, including 27 identity entries exposed to a screened raise. The shipped ceilings are **95 rule, 92 stochastic and 94 coefficient entries**, 281 total. Section 5's 95/95/120 counts the raw records. The 120 include 12 continuous entries and 14 more already at 40 after overlays. Treating every categorical projection as needing a fit would put all 94 in the default queue. A screen hit still needs a retained fit, and dots can change with adverse rules, sizes, streams and later looks. These are counts of entries before exceptions, not counts of intervals lost. A raise alone adds an experimental label between the old and new floors.

**Shipped check.** `audit.py` finds a retained rule and contrast in the first look. It then simulates just the final mean overlay in memory and fits the five-term example on a varying draw with 15 clusters. The identical estimates get different labels. The last check streams the committed undecided lists by row. No deferred omission sits at or above its current shipped floor. That conclusion depends on the old gates.

```python
from pathlib import Path
exec(Path('scratch/floors.py').read_text().split('stats=')[0])
from cleverly.msm import MSM
from cleverly import _inference_status as S
H=D.FAMILIES[0]
d=law.DESIGNS_BY_NAME['k1_l2_censored_end']
def draw(d,j,s):
    return law.draw(d,j,'equal40',D.draw_seed(d.name,'equal40',j,s,'property'))
s=next(i for i in range(1000) if 'r' in mask(d,6,i))
r,dropped=D.fit_draw(d,draw(d,6,s),6,H,'known')
print('screen',s,dropped,[(k,e.supplies_inference) for k,e in r.estimates.items() if 'rule' in k])
def design(l,t,h):
    w=np.asarray(h['W1'])
    z=np.ones_like(w)
    return np.c_[z*(l=='rule'),z*(l=='never'),z*(l=='always'),
                 w*(l=='never'),w*(l=='always')]
msm=MSM(design=design,terms=tuple('rnabc'),
        link='identity',design_kind='known')
only=tuple(r.name for r in law.regimens(d) if r.name not in ('rule','never','always'))
S.LONGITUDINAL_ESTIMAND_FLOORS=dict(F)
S.LONGITUDINAL_ESTIMAND_FLOORS[H,d.package,'rule_mean']=40
for i in range(20):
    x=draw(d,15,i)
    fits=[D.subject(d,15,H,'estimated',exclude=only,reference=None,msm=m).fit(
        x,id=law.ID,**law.columns(d)) for m in (None,msm)]
    if i==0: print(fits[1].estimand_floor_reasons)
    if fits[1].estimand_floors['msm_regimen[r]']<40:
        print('retained',i)
        for r,k in zip(fits,['ey_regimen[rule]','msm_regimen[r]']):
            e=r.estimates[k]
            print(k,r.estimand_floors[k],round(float(e.psi),7),e.supplies_inference,e.inference)
        break
d=law.DESIGNS_BY_NAME['k3_l3_none_survival']
exec(Path('scratch/floors.py').read_text().split('stats=')[0].replace(
    'if t not in d.horizons()', 'if t!=3'))
print('last cumulative',np.cumsum(['r' in mask(d,39,i) for i in range(3000)])[999::1000])
import csv
for name in ['designs','msm']:
    root=Path('tmle/tests/canonical/few_cluster_longitudinal_'+name)
    with (root/'property-not-decided.csv').open() as f:
        rows=list()
        n=above=0
        for r in csv.DictReader(f):
            fit,key,what=r['cell'].split('-',2)
            family=next(h for h in D.FAMILIES if fit.startswith(h))
            k='msm_'+fit.split('_')[-1] if name=='msm' else next(
                e.kind for e in D.estimands(key) if e.name==what.split('__')[0])
            j=int(what.split('__j')[-1])
            n+=1
            above+=int(j>=F[family,law.DESIGNS_BY_NAME[key].package,k])
        print(name,n,above)
```

```text
screen 275 () [('ey_regimen[rule]', True), ('ate_regimen[rule vs never]', True)]
{}
retained 0
ey_regimen[rule] 40 0.5647598 True few_cluster_estimand_plugin
msm_regimen[r] 6 0.5647598 True influence_curve
last cumulative [230 427 640]
designs 31466 0
msm 58833 0
```

At the last horizon of `k3_l3_none_survival` the first two cumulative counts already exceed 10% and the third reproduces 640/3,000. These are masks. If the masked draws are misses, 2,360/3,000 is the coverage ceiling. The shortfall rules out an early pass there.

**Pilot dependence.** Section 5's exemption checks deciding looks at or above the floor. The pilot has no deciding look. In `tests/studies/few_cluster_longitudinal_pilot.py:237–246,314–331` the worst paired ratio over the entire ladder and both mechanisms determines licensing, and heavy tails propagate up two steps. Even an entry with zero flagged property draws can be too low.

`gate.py` first exercises the inheritance calculation, then constructs a seeded decision counterexample using the in-sample `k2_l2_none_survival` rule mean ladder (floor 7). Let both mechanisms have the same pilot summaries. Only at six clusters does the new rule remove one shown pair. Its IID SE is 1.2, all others .699 and cluster SE is 1. At all higher pilot counts the ratio is .65. At 39 the property stream has ratio .85, with no newly withheld draws. All other required cells can pass above six, with a different estimate licensed on each size law. The two decision rows print removal, worst pilot ratio, licence and decisions at 1,000 through 8,000.

```python
import numpy as np,pandas as pd
from tests.studies import few_cluster_moments as fm,few_cluster_sequential as seq
from tests.studies import few_cluster_longitudinal_pilot as pilot
from cleverly import _longitudinal_floors as L, _inference_status as S
H='ltmle_in_sample'
d=(1,2,'censored','end')
L.ENTRY_RAISES+=((H,d,'rule_mean',40),)
print('raised mean, identity',L.ENTRY_RAISES[-1][-1],S._model_floor(H,d,'msm_identity',6))
arms=(fm.POSITIVE_ARM,fm.CONTROL_ARM)
def moments(n,iid,drop=False):
    e=np.repeat(np.random.default_rng(385).choice([-1.,1.],n//2),2)
    e[1::2]*=-1
    x=pd.DataFrame(dict(cell='a',estimate=e,truth=0.,replicate=np.arange(n)))
    for arm,se in zip(arms,(1.,iid)):
        for key,val in zip(fm.ARM_FIELDS,[se,0,1,0,2.]):
            x[key+'__'+arm]=val
        if drop:
            x.loc[0,'withheld__'+arm]=1
            x.loc[0,'covered__'+arm]=0
    return fm.moments(x,arms=arms,audit=n).iloc[0].to_dict()
for drop in (False,True):
    row=moments(400,[1.2]+[.699]*399,drop)
    ratio=fm.paired_ratio(row,.95).ratio
    cells=pd.DataFrame(dict(family=H,kind='rule_mean',design='k2_l2_none_survival',
       estimand='r',sizes='equal40',fit=H+'_known',clusters=list(range(6,21))+[30,39],paired_ratio=[ratio]+[.65]*16))
    license=bool(pilot.licensing_table(cells).licensed.iloc[0])
    print(drop,round(ratio,6),license,
        [seq.decide(moments(n,.85),look=n,lost=0,licensed=license).decision
         for n in seq.LOOKS])
```

```text
raised mean, identity 40 6
False 0.700252 False ['pass', 'pass', 'pass', 'pass', 'pass']
True 0.699 True ['open', 'open', 'open', 'fail', 'fail']
```

The old stream locks pass at 1,000. With C1 now gated, it fails at 5,000. The highest failing count is 39, requiring 40. This is a decision-level construction, not a claim that this pilot switch occurred in the records. It also shows why screening additional property draws after an unchanged locked pass is unnecessary **only with unchanged gates**. Screen all pilot dependencies first, including lower counts, adverse removal, step selection and follow bounds. Send affected entries to 40 unless the full pilot and driver are rerun. Keep lower property decisions only when they cannot affect any gate or resolution. Treat unresolved dependencies as touched.

**Independence.** A fresh computation on the same keyed streams reuses the old prefix. Deciding looks can move. Eligibility, the starting floor and even CPU cost depend on earlier outcomes and stopping times. Freezing the list prevents further discretionary choice. It gives no independent confirmation or original error guarantee. Section 5 point 5 gets the main claim right. Say explicitly that newly reached draws can be new and that the original error rates do not carry over.

## 2. Working models

The original cases close. Rev 3 catches 86/86 and 44/44, with no sibling flags. The global row count misses a saturated block. In particular, `zero` adds design rows with **zero projection weight**. On every row that can enter the equation this is exactly the two-group intercept and slope model. Counting all rows as written in §2.2 and in `probes/rev3/proto.py` leaves 29/40 draws with a constant treated group, all 29 intervals shown and 0/29 covering. The same failure occurs when a separate regimen or visit has a smooth term. These are groups the equation identifies separately, without searching for covariate subgroups.

In `models.py` the columns after draws count flat draws, shown and covering there today, caught there by loading alone, rev 3 and the proposed extension, rev 3 flags on the first term there, extension flags on varying draws, and total covered today. All fits use shipped inference. The wrapper only captures the solved projection. The one-visit rule follows A equal to 1[W > .5]. The tilt reads both arms. A high-group rule mean is 7.5 versus 5, so the slope is 2.5, or log(1.5) on the log scale. Independent Z leaves these targets unchanged. The tilt gives a treated probability of 2/3 and slope 10/3.

```python
import warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from cleverly.longitudinal import LTMLE, SDR, IPSI, DynamicRegimen, Repeated
from cleverly.interventions import Incremental
from cleverly.longitudinal import estimator as E
from cleverly.msm import MSM
from sklearn.linear_model import LinearRegression, LogisticRegression
original=E._msm_estimates
def capture(data, fits, **kw):
    global m
    m=fits[0]
    return original(data,fits,**kw)
E._msm_estimates=capture
rule=DynamicRegimen("r",(lambda h: 1.*(h["W"]>.5),),rule_kind="known")
def flags(j):
    X=m.model.design
    n,c,p=X.shape
    B=m.model.weighted_design.reshape(-1,p)
    L=abs(np.linalg.solve(m.projection.jacobian,B.T)[j])
    on=L>1e-9*L.max()
    U,g=np.unique(X.reshape(-1,p),axis=0,return_inverse=True)
    live=np.unique(g[m.model.weights.ravel()>0])
    Q=np.linalg.qr(U[live])[0]
    solo=live[np.sum(Q*Q,axis=1)>1-1e-12]
    def test(mask):
        for k,f in enumerate(m.fits):
            rows=mask[k::c].copy()
            if est!=IPSI: rows &= a==((w>.5) if m.model.cells[k].label=='r' else 0)
            yy=y if f.horizon==last else early
            for b in (0,1):
                z=yy[rows & (a==b)]
                if z.size and np.ptp(z)==0: return True
        return False
    return (test(on),any(test(on & (g==i)) for i in live) if len(U)==p else test(on),
            test(on) or any(test(on & (g==i)) for i in solo))
for case,draws in [('part',120),('part5',120),('slope',60),('SDR',40),('IPSI',40),
                   ('mixed',40),('scale',40),('weight',40),('log',40),('zero',40),
                   ('multi',40),('time',40),('tiny',40),('smooth',40),('copy',1)]:
    est={'SDR':SDR,'IPSI':IPSI}.get(case,LTMLE)
    last=2 if case=='time' else 1
    p=.05 if case=='part5' else .01
    counts=np.zeros(9,int)
    for s in range(draws):
        rng=np.random.default_rng(38500+s)
        a,v=rng.integers(2,size=(2,400))
        w=rng.random(400)
        hot=(a==1)&(v==1)&((w>.5)|(est==IPSI))
        y=np.where(hot,10/p*rng.binomial(1,p,400),rng.gamma(2,2.5,400))
        z=rng.uniform(-1,1,400)
        early=rng.gamma(2,2.5,400)
        if case=='smooth': y=early
        def design(l,t,h):
            V,Z=map(np.asarray,(h['V'],h['Z']))
            I=np.ones_like(Z)
            if case.startswith('part'): return np.c_[1-V,V]
            if case=='multi': return np.c_[I,V,I*(l!='r'),Z*(l!='r'),V*(l!='r')]
            if case=='time': return np.c_[I,V,I*(t==1),Z*(t==1),V*(t==1)]
            if case=='zero': return np.c_[I,V+(Z>.9)*2]
            if case=='tiny': return np.c_[I,V+1e-11*(1-V)]
            if case=='copy': return np.c_[I,V,V]
            if case=='smooth': return np.c_[I,Z]
            if case in ('mixed','scale','weight','log'):
                return np.c_[I,V,(1-V)*Z*(1000 if case=='scale' else 1)]
            return np.c_[I,V]
        opts={}
        if case in ('zero','weight'):
            def weights(l,t,h):
                Z=np.asarray(h['Z'])
                return 1.*(Z<=.9) if case=='zero' else 2+Z
            opts=dict(weights=weights,weights_kind='known')
        terms=tuple('abcde'[:design('r',1,dict(V=v,Z=z)).shape[1]])
        msm=MSM(design=design,terms=terms,design_kind='known',
                link='log' if case=='log' else 'identity',**opts)
        try:
            plans={'r':Incremental(2.) if est==IPSI else rule}
            if case=='multi': plans['n']=(0,)
            r=est(plans,msm=msm,n_folds=1,
                random_state=0,q_bounds=(-1 if case!='log' else 0,2000),
                outcome_learner=LinearRegression(),treatment_learner=LogisticRegression()).fit(
                pd.DataFrame(dict(A=a,V=v,W=w,Y=y,Z=z,B=early)),
                outcome='Y' if last==1 else Repeated(['B','Y']),
                treatment=['A'] if last==1 else 'A',baseline=['V','W','Z'],time_varying=[[]]*last)
        except Exception as e:
            print(case,type(e).__name__,str(e).split(" (")[0]); break
        j=int(case!='tiny')
        e=r.estimates['msm_regimen['+terms[j]+']']
        truth=7.5 if case.startswith('part') else (10/3 if est==IPSI else 2.5)
        if case=='log': truth=np.log(1.5)
        if case=='smooth': truth=0
        if case=='tiny': truth=5-2.5e-11/(1-1e-11)
        flat=np.ptp(y[hot])==0
        F=flags(j)
        shown=e.supplies_inference
        hit=shown and e.ci[0]<=truth<=e.ci[1]
        counts+=np.array([flat,flat and shown,flat and hit,*[flat and x for x in F],
            flat and flags(0)[1],not flat and F[2],hit],int)
    else: print(case,draws,*counts,flush=True)
```

```text
part 120 75 75 0 75 75 75 0 0 45
part5 120 11 11 0 11 11 11 0 0 109
slope 60 44 44 0 0 44 44 0 0 16
SDR 40 29 29 0 0 29 29 0 0 11
IPSI 40 13 13 0 0 13 13 0 0 27
mixed 40 29 29 0 0 0 29 0 0 11
scale 40 29 29 0 0 0 29 0 0 11
weight 40 29 29 0 0 0 29 0 0 11
log 40 29 29 0 0 0 29 0 0 11
zero 40 29 29 0 0 0 29 0 0 11
multi 40 29 29 0 0 0 29 0 0 11
time 40 29 29 0 0 0 29 0 0 11
tiny 40 29 29 28 0 0 0 0 0 39
smooth 40 0 0 0 0 0 0 0 0 37
copy DataError the working model's terms ['a', 'b', 'c'] are collinear across the regimens
```

In `mixed` the high group has its own fitted value and the rest have a line. The slope subtracts that line's intercept. Scaling the line, weighting by 2+Z and using a log link still give 29/40 hidden and 0/29 covered each. In `multi` and `time` the extra cell has its own intercept, V effect and Z slope. The target cell is saturated. Within that cell the target slope loads on both groups. Exact duplicate columns are refused. The smooth control keeps all 40 intervals under the extension.

**Smallest extension for these cases.** Form distinct rows on positive observation and projection mass across the actual projection. Keep the pooled check. Also test each distinct row whose removal lowers column rank, within each cell the coefficient reads. Equivalently its indicator is in the design column space, since a direction can vanish everywhere else and rescale to one there. This includes every row under full saturation. The script uses unit diagonal of the unweighted projector on distinct live rows as a small numerical probe. In production verify borderline cases with a scaled rank test. An ordinary line with three or more distinct abscissas loses no rank on deleting one. A fixed offset adds no free column and can affect the link derivative. The shipped MSM has no offset argument.

**Hazard check.** `hazard.py` varies only the first visit's basis. At visit two the rule risks are .15 + .85 × .13 and .15 + .85 × .25. Counts out of 30 are flat, shown there, covered there, caught there by rev 3 and the extension, and total covered.

```python
from pathlib import Path
exec(Path('scratch/models.py').read_text().split('for case,draws')[0].replace(
    'z=yy[rows & (a==b)]','z=yy[rows & (a==b) & np.isfinite(yy)]'))
est=LTMLE
last=2
for mode in ('saturated','partial'):
    counts=np.zeros(6,int)
    def design(l,t,h):
        V,Z=np.asarray(h['V']),np.asarray(h['Z'])
        I=np.ones_like(V)
        return np.c_[I,V*(t==2),I*(t==1),(V if mode=='saturated' else Z)*(t==1)]
    msm=MSM(design=design,terms=tuple('abcd'),link='logit',design_kind='known')
    for s in range(30):
        g=np.random.default_rng(38500+s)
        a,v=g.integers(2,size=(2,400))
        w,z=g.random((2,400))
        early=g.binomial(1,.15,400)
        hot=(v==1)&(a==1)&(w>.5)
        y=np.where(early,np.nan,g.binomial(1,np.where(hot,.01,.25)))
        r=est({'r':rule},msm=msm,n_folds=1,random_state=0,survival_model='hazard',
            targeting='one_step',outcome_learner=LogisticRegression(),
            treatment_learner=LogisticRegression()).fit(
            pd.DataFrame(dict(A=a,V=v,W=w,Z=z,B=early,Y=y)),outcome=['B','Y'],
            baseline=['V','W','Z'],treatment='A',time_varying=[[],[]])
        e=r.estimates['msm_regimen[b]']
        def logit(p): return np.log(p/(1-p))
        truth=logit(.15+.85*.13)-logit(.15+.85*.25)
        flat=not np.ptp(y[hot & (early==0)])
        shown=e.supplies_inference
        hit=shown and e.ci[0]<=truth<=e.ci[1]
        if flat: counts[:5]+=[1,shown,hit,*flags(1)[1:]]
        counts[5]+=hit
    print(mode,*counts)
```

```text
saturated 20 20 20 20 20 30
partial 20 20 20 0 20 30
```

Replacing V by Z at visit one hides all 20 flagged slopes at visit two. All 20 cover here. The rule is precautionary.

**Loading tolerance fails both ways.** In `tiny` the fitted intercept is (low − 10⁻¹¹ high)/(1 − 10⁻¹¹). Its genuine high-group loading disappears. On 29/40 flat draws it stays shown, with 28/29 covering. A small loading alone cannot bound an unbounded cost.

In `tolerance.py` the intercept is exactly the low mean. High rows have zero mathematical loading and a constant treated outcome in 10/10 draws. The columns give seed index, computed high/low absolute loading ratios by solve and by explicit inverse, shown today and covering 5.

```python
from pathlib import Path
exec(Path("scratch/models.py").read_text().split("for case,draws")[0])
for s in range(10):
    g=np.random.default_rng(38500+s)
    a,v=g.integers(2,size=(2,400))
    w=g.random(400)
    y=np.where((v==1)&(a==1)&(w>.5),0.,g.gamma(2,2.5,400))
    def design(l,t,h):
        return np.c_[np.ones(400),.7*np.asarray(h['V'])]
    def weights(l,t,h):
        return np.where(np.asarray(h['V'])==1,1e8,1.)
    msm=MSM(design=design,terms=('low','slope'),design_kind='known',
            link='identity',weights=weights,weights_kind='known')
    r=LTMLE({'r':rule},msm=msm,n_folds=1,random_state=0,q_bounds=(-1,2000),
        outcome_learner=LinearRegression(),treatment_learner=LogisticRegression()).fit(
        pd.DataFrame(dict(A=a,V=v,W=w,Y=y)),outcome='Y',
        treatment=['A'],baseline=['V','W'],time_varying=[[]])
    J=m.projection.jacobian
    b=m.model.weighted_design[:,0].T
    e=r.estimates['msm_regimen[low]']
    def ratio(L): return '%.2g'%(abs(L[0,v==1]).max()/abs(L[0,v==0]).max())
    print(s,ratio(np.linalg.solve(J,b)),ratio(np.linalg.inv(J)@b),
          e.supplies_inference,e.ci[0]<=5<=e.ci[1])
```

```text
0 2.5e-08 3.3e-08 True True
1 2.3e-08 8.7e-09 True True
2 3.1e-09 1.4e-08 True False
3 3.1e-09 1.4e-08 True True
4 5.5e-10 2.2e-08 True True
5 2.6e-08 3.1e-08 True True
6 2.3e-08 1.6e-08 True True
7 6.4e-09 2.2e-08 True True
8 3.1e-09 1.4e-08 True True
9 6.6e-09 1.3e-08 True True
```

Today 10/10 are shown and 9/10 cover. A 10⁻⁹ cutoff spuriously withholds 9/10 by solve and 10/10 by inverse multiplication here. For saturated designs solve on distinct live rows directly. The inverse design gives the structural zeros independently of the group masses and link derivatives. For other projections use a scaled factorization, verify ambiguous cancellations at higher precision and treat unresolved support conservatively. No single relative cutoff separates these examples.

## Minors and tests

- T9 catches a shared regimen mask, indiscriminate withholding, and loading alone. The partition, sibling and slope assertions distinguish these. It lets the global saturation rule pass, along with counting zero-weight rows, using a least-squares Jacobian on the specified identity examples, and either tolerance error. A rule grouping every distinct row also passes fully saturated fixtures. Add the mixed, zero, multi, time, smooth and tolerance pairs above. For a link-sensitive test, use three rows (1,x) with x = −1, 0, 1 in equal numbers. The middle slope loading vanishes under least squares. Under log with nonzero slope, the off-diagonal of J is proportional to exp(β₁) − exp(−β₁), so the loading is nonzero. Assert it directly.
- Section 1 excludes arbitrary covariate groups. On a strict global-count reading, the positive-mass mixed examples fall outside that promise. They show why saying every nonsaturated fit smooths every group misleads. The zero-mass example alone changes the verdict because deleting rows absent from the equation restores the exact promised saturated case. Define the boundary by estimable group indicators as above. No search over treatment histories is needed.
- Reprice the 384-hour list using effective floors. Specify tie-breaking, shared keys and pilot costs. Keep a refused or incomplete route at 40. Distinguish the conservative label from a measured failure.

## Limits

I did not run the two studies in full, certify every screen hit, or predict which entries a new run will rescue. The pilot counterexample establishes possibility. The overlay simulates a permitted outcome. There is no finished implementation or executable T9. The numerical probes use the specified laws and first-order loadings. They do not establish general coverage or validate leverage corrections.

## Commands and tools

PowerShell only. I used `git -C plans rev-parse HEAD`, `git -C tmle rev-parse HEAD`, `git -C plans diff -U0 08a42a37 5b5b5a3d -- rows/X385/plan.md`, `rg`, `Select-String`, `Get-Content`, `Get-ChildItem`, `Import-Csv`, `Where-Object`, `Group-Object`, `Select-Object`, `ForEach-Object`, `Get-Process`, `Get-Date`, `Get-Item`, `New-Item`, `Out-Null`, `Set-Location`, `Tee-Object` and .NET file and text operations. I ran `env/Scripts/python.exe -u scratch/<script>.py` for floors, audit, gate, models, hazard and tolerance, including development runs. Python 3.13 used the absolute equivalents of `tmle/src` and `tmle` first on PYTHONPATH, bytecode off, temporary directory `tmp` and one OpenBLAS and OpenMP thread. The scripts print standard output above. Files are LF. No network or worktree writes.
