# Amend

**3 blockers · 9 major · 3 minor**

Hold the mixed-level rule. The whole-arm change can proceed separately with its own checks. Both cutoffs admit poor conditional coverage on shipped estimators. The cost exception and a later contrast also let through intervals that miss in every selected draw.

Reviewed rev 6 at 5f530580 against cleverly-tmle at 3447345d2c14550a38615519bbf6ad4a63f2a50f. Plan references are relative to X345. Library references are relative to the library repository. Coverage is nominally 95%. Errors after ± are one Monte Carlo standard error.

## Blocker · §§2.2a, 5 · Both cutoffs admit serious undercoverage

High confidence. `plan.md:103–114,260`. Two visits, balanced fixed allocation within strata, first treat then follow L2, final treatment odds 1:6. The rare subgroup has 28 subjects after the first treatment, four followers at risk .5. The other N followers have risk 42/N. Off-rule outcomes are zero, one off-rule observation missing. Truth averages over the fixed L2 mix. This is a sparse high-risk subgroup, not a claim about typical prevalence. Even with randomized assignment and 42 expected background events, the four agree in 1/8 of samples. There is no supplement at four.

Each header gives N, engine, constant draws out of 12,000, distinct datasets and median share. Lines give count, conditional 95% coverage and binomial MCSE for today's shown intervals, rev 6 shown, rev 6 retaining actual supported status, and shown after replacing min by .25 for m<6. Empty groups have no coverage estimate. Counts cache identical sufficient cell tables for real library fits. The rule preserves supported intervals covering .665 ± .012 at share .00586, and labels but still shows .619 ± .012 at .058. Both engines fail. Today's public intervals have the same problem.

The true Bernoulli variance is .25 instead of roughly .0023 in the first case. Nothing orders two strata's risks. Use .25 for these unsupplemented small cells, which withholds every failing group here. For larger m, remove the borrowed cap too and validate conditional bias separately. A confidence limit for an unweighted risk is not a conditional coverage guarantee.

### binary.py

```python
import warnings,numpy as np,pandas as pd
from collections import Counter
from cleverly.longitudinal import SDR,LTMLE,DynamicRegimen
from sklearn.linear_model import LinearRegression,LogisticRegression
warnings.filterwarnings("ignore")
rng=np.random.default_rng(345)
for N,H in [(18000,6),(2400,6)]:
 m=4
 L=np.repeat([0,1],[N+N//H,m*(H+1)])
 a=(np.arange(len(L))%(H+1)==H).astype(int)
 w=((np.arange(len(L))//(H+1))%100==1).astype(int)
 f=pd.DataFrame(dict(W=np.tile(w,2),L2=np.tile(L,2),B=np.repeat([1,0],len(L)),A=np.tile(a,2)))
 f["C1"]=f["C2"]=1
 f.loc[len(f)-1,"C2"]=0
 rule=DynamicRegimen("mix",(1,lambda h:h["L2"]),rule_kind="known")
 cells=[np.flatnonzero((L+a==0)&(w==j)) for j in (0,1)]
 truth=(42+m*H*.5)/(N+m*H)
 z=rng.binomial(m,.5,12000)
 flat=z[(z==0)|(z==m)]
 counts=Counter(zip(flat,*[rng.binomial(len(c),42/N,len(flat)) for c in cells]))
 for cls in [SDR,LTMLE]:
  rows=[]
  for (u,x,b),freq in counts.items():
   y=np.zeros(len(f))
   y[cells[0][:x]]=y[cells[1][:b]]=1
   hot=np.flatnonzero(L*a)
   y[hot]=u/m
   y[-1]=np.nan
   f["Y"]=y
   r=cls({"mix":rule},outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),censoring_learner=LogisticRegression(),n_folds=1,random_state=0).fit(f,outcome="Y",treatment=["B","A"],censoring=["C1","C2"],baseline=["W"],time_varying=[[],["L2"]])
   e=next(iter(r.estimates.values()))
   t=next(s for s in next(iter(r.fits.values())).steps if s.time==2)
   v=np.mean((y[np.r_[*cells]]-t.targeted[np.r_[*cells]])**2)
   d=sum(t.clever[hot]**2)/len(f)**2
   share=lambda p:p*d/(p*d+e.variance)
   lo,hi=e.plugin_interval
   rows.extend([(e.supplies_inference,e.support.label=="supported",share(v),lo<=truth<=hi,share(.25))]*freq)
  shown,supported,s,hit,fix=np.array(rows).T
  print(N,cls.__name__,len(flat),len(counts),round(np.median(s),5),flush=True)
  for group in [shown>0,(shown>0)&(s<=.1),(shown*supported>0)&(s<=.01),(shown>0)&(fix<=.1)]:
   n=group.sum()
   p=hit[group].mean()
   print(n,round(p,4),round(np.sqrt(p*(1-p)/n),4),flush=True)
```

```text
18000 SDR 1490 186 0.00586
1490 0.6644 0.0122
1490 0.6644 0.0122
1489 0.6649 0.0122
0 nan nan
18000 LTMLE 1490 186 0.00586
1490 0.6644 0.0122
1490 0.6644 0.0122
1490 0.6644 0.0122
0 nan nan
2400 SDR 1525 190 0.05822
1525 0.619 0.0124
1525 0.619 0.0124
0 nan nan
0 nan nan
2400 LTMLE 1525 190 0.05826
1525 0.619 0.0124
1525 0.619 0.0124
0 nan nan
0 nan nan
```

## Blocker · §2.2a · Ordinary rounded costs evade the exception

High confidence. `plan.md:116,233`. A rule treats a small baseline group. Elsewhere cost is 3 or 7. In the group it is c plus 500 with probability .1, otherwise c. Even the finite declared bounds allow this. This resembles a small care subgroup with a routine charge and an occasional admission. Output gives units, odds against treatment, c, observation weight, constant out of 5,000, publicly shown today and under rev 6, coverage and MCSE. Weight 3 uses duplicate rows in each independent cluster. Two followers at exactly 5 occur with probability .81, yet their value occurs in only 2/402 scored units. Zero of 4,022 constant draws cover (one-sided 95% upper limit .00075). One unit is worse evidence of variance still. A mostly-zero background would trigger the guard at 19 matching units among 400 plus the two, but 18 fails it.

Remove the exception for inference. This changes shown counts to zero in all four selected groups. If preserving singleton intervals matters, require an explicit scientifically justified bound and account for the possible shift. The cost of blanket withholding is real, including continuous singleton draws in `probes/rev6/results.md:47–54`.

### rounded.py

```python
import warnings,numpy as np,pandas as pd
from collections import Counter
from cleverly.longitudinal import LTMLE,DynamicRegimen
from sklearn.linear_model import LinearRegression,LogisticRegression
warnings.filterwarnings("ignore")
rng=np.random.default_rng(743)
N=400
for m,H,c,wt in [(1,4,0,1),(2,4,5,1),(2,1,5,3),(2,1,0,3)]:
 w=np.repeat([0,1],[N+N//H,m*(H+1)])
 a=(np.arange(len(w))%(H+1)==H).astype(int)
 f=pd.DataFrame(dict(W=w,A=a,id=np.arange(len(w)),wt=1+(wt-1)*w))
 rule=DynamicRegimen("mix",(lambda h:h["W"],),rule_kind="known")
 k=rng.binomial(N,.5,5000)
 j=rng.binomial(m,.1,5000)
 mu=(N*5+m*H*wt*(c+50))/(N+m*H*wt)
 rows=[]
 for (x,b),freq in Counter(zip(k,j)).items():
  if b not in [0,m]: continue
  y=np.full(len(w),3.)
  y[np.flatnonzero(w+a==0)[:x]]=7
  y[w*a==1]=c+500*b/m
  f["Y"]=y
  r=LTMLE({"mix":rule},outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),n_folds=1,random_state=0,q_bounds=(-1,1000)).fit(f if wt==1 else pd.concat([f,f],ignore_index=True),outcome="Y",treatment=["A"],baseline=["W"],time_varying=[[]],**({} if wt==1 else dict(id="id",weights="wt")))
  e=next(iter(r.estimates.values()))
  lo,hi=e.plugin_interval
  rows.extend([(e.supplies_inference,lo<=mu<=hi)]*freq)
 shown,hit=np.array(rows).T
 p=hit[shown].mean()
 print(m,H,c,wt,len(rows),shown.sum(),p,np.sqrt(p*(1-p)/shown.sum()),flush=True)
```

```text
1 4 0 1 5000 5000 0.1022 0.004283810453323069
2 4 5 1 4022 4022 0.0 0.0
2 1 5 3 4063 4063 0.011813930593157764 0.0016950915541897316
2 1 0 3 4096 4096 0.009521484375 0.0015173818514724264
```

## Blocker · §§2.2a, 3 line 12b · A contrast per 100 escapes the check

High confidence. `plan.md:118,198,235`. `src/cleverly/longitudinal/estimator.py:2988–3034` builds later contrasts from selected means. Neither builder in line 12b runs. Two known stochastic regimens treat 4% and 2%. Their ten treated rows agree in 1,285/6,500 draws. All are shown today. Maximum mean share .06486, minimum contrast share .94558. The ordinary user asking for the difference **per 100** gets 0/1,285 coverage (MCSE 0, exact one-sided 95% upper .00233). In contrast, using raw units invokes the two-component interval and covers .9883 ± .0030. A label alone would leave the per-100 interval.

Carry the coefficient and cell information through the delta method like unseen histories (`src/cleverly/inference/results.py:734–791`). Recompute on the output gradient in each draw, including ratios, restricted means, totals and later functions of those outputs. This withholds 1,285/1,285 here. Test the report, loaded result and repeated draws. Counting a shared residual once after subtracting coefficients is correct when both read the same cell. Counting twice here would square .04+.02 instead of .04−.02 and multiply the numerator by nine. The following script prints n, shown, maximum mean and minimum contrast shares, coverage and MCSE. The raw check is the same script removing both factors of 100 from function and share, using gradient (1,−1) and truth −.001.

### per100.py

```python
from collections import Counter
import warnings,numpy as np,pandas as pd
from cleverly.interventions import Stochastic
from cleverly.longitudinal import SDR,DynamicRegimen
from sklearn.linear_model import LinearRegression,LogisticRegression
warnings.filterwarnings("ignore")
g=np.random.default_rng(345)
N,m=400,10
n=N+m
def mix(q,label):
 return DynamicRegimen(label,(Stochastic(lambda h:np.tile([1-q,q],(n,1)),label,density_kind="known"),))
z=g.binomial(m,.15,6500)
u=z[(z==0)|(z==m)]
f=pd.DataFrame(dict(A=(np.arange(n)>=N).astype(int),W=(np.arange(n)%10==0).astype(int)))
out=[]
for (a,b,c),freq in Counter(zip(g.binomial(40,.2,len(u)),g.binomial(360,.2,len(u)),u)).items():
 y=np.zeros(n)
 for j,k in enumerate((b,a)):y[np.flatnonzero(f.W==j)[:k]]=1
 y[N:]=c/m
 f["Y"]=y
 r=SDR({"hi":mix(.04,"hi"),"lo":mix(.02,"lo")},reference="lo",outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),random_state=0,n_folds=1).fit(f,outcome="Y",treatment=["A"],baseline=["W"],time_varying=[[]])
 h,l=[f"ey_regimen[{s}]" for s in ["hi","lo"]]
 d=r.contrast(lambda x:100*(x[0]-x[1]),[h,l],gradient=lambda x:np.array([100.,-100.]))
 def parts(lab):
  s=next(iter(r.fits[lab].steps))
  return s.clever[N:],min(3/m,np.mean((s.targeted[:N]-y[:N])**2))
 x,v=parts("hi")
 t,w=parts("lo")
 def share(x,v,e):
  b=sum(x*x)*v/n**2
  return b/(b+e.variance)
 lo,hi=d.plugin_interval
 out.extend([(d.supplies_inference,max(share(x,v,r[h]),share(t,w,r[l])),share(100*(x-t),max(v,w),d),lo<=-.1<=hi)]*freq)
shown,s1,s2,cover=np.array(out).T
print(len(u),sum(shown),max(s1),min(s2),cover.mean(),cover.std()/np.sqrt(len(u)))
```

```text
1285 1285.0 0.06485905714817516 0.9455799575510002 0.0 0.0
```

## Major · §5 · An open cell can raise a floor

High confidence. `plan.md:271–275`, `studies.md:28–51`. The proposed 100/1,000 replay cannot establish a failing count. In `tests/studies/few_cluster_sequential.py:47–64,200–205,404–444` there is no 100 look. A first look at 1,000 can pass or stay open. Failure starts at 3,000, and the final look is 8,000. The X340 precedent actually waited for failure at 3,000 (`src/cleverly/_longitudinal_floors.py:229–234`).

For example, turning 20 covered draws into misses takes G1 from 950/1,000 to 930/1,000. The lower limit falls below .90. Treating that as failing to pass and going up one rung raises the floor even if the same .93 passes at 3,000. The same first 1,000 can instead lead to 2,520/3,000 and a real red. Even the screen misses a true 2% loss with probability .98^100 + 100(.02).98^99 = .403. This affects the label at ordinary small cluster counts. It does not prove a particular entry rises.

Use the short runs only to prioritize. Recompute the first deciding look with the actual statuses and widened intervals, including gains, lost fits, all required cells and comparisons. Keep OPEN distinct, publish any precautionary override separately. See `tests/studies/few_cluster_longitudinal_record.py:3–37`. Include the recomposed comparison against always as well as direct fits (`tests/studies/few_cluster_longitudinal_designs.py:524–543,606–619`). The example below isolates coverage with other components passing.

### floor.py

```python
from scipy.stats import beta,norm
for n,h,z in [(100,100,3.89),(1000,950,3.89),(1000,930,3.89),(3000,2790,3.89),(3000,2520,3.29)]:
 a=norm.sf(z)
 print(n,h,round(beta.ppf(a,h,n-h+1),5),round(beta.isf(a,h+1,n-h),5) if h<n else 1)
```

```text
100 100 0.90573 1
1000 950 0.91781 0.97264
1000 930 0.89352 0.95737
3000 2790 0.91019 0.94679
3000 2520 0.81696 0.86131
```

## Major · §§2.2a, 4 T14d · A supplement can hide another level

High confidence in the arithmetic, moderate on prevalence. `plan.md:107–114,236`. Three treatments, stochastic probabilities proportional to (3000,40,18), observed counts (3000,4,6), risks (.01,.5,.1). Both small groups are constant in 6.62%. Among those, the four alone exceed .10 before the six are supplemented. Afterwards all pass. Coverage rises from .0554 to only .1198. A shipped fit with less clipping confirms .1125 → .0807. Even alone at m=6, shifting treatment from 6/406 to 180/580 gives conditional coverage .1221 after supplement. Those shifts intentionally stress overlap. The supplement works in the last four-level control. No claim about marginal coverage follows.

Keep s1 before. Compare the remaining numerator to the same original variance for withholding. This blocks all 66,163 unsafe crossings. For m=6 by itself this change does nothing. Until calibrated, withhold also when the original share is large even for supplemented cells (all 31,482 here, also the 1,592 conservative controls). Do not advertise all new supplemented intervals as experimental while s1≤.01 can leave them supported.

The first script implements saturated stratum means, the current curve variance and logit interval (`src/cleverly/inference/influence.py:3282–3299`), then adds §2.2a. Each header gives background count, joint constant draws per million, median shares, numbers shown after and before dilution, followed by coverage and MCSE today and with widening. The second prints actual status, estimate, SE, remaining shares before and after, and supplement SD. The eligibility arithmetic itself passes. The first counts are 5, 6, 8 at 90%, 95%, 99% and equality at m=5, alpha=.0625 qualifies. For h>.5 the maximum is .25. Even h≤.5 only bounds a variance conditional on a risk restriction.

### order.py

```python
import numpy as np
from scipy.special import logit
from cleverly.inference.node_variance import hazard_bound
for a in [.1,.05,.01,.0625]:
 print(a,next(m for m in range(1,30) if hazard_bound(m,a)<=.5))
rng=np.random.default_rng(861)
# Saturated stochastic intervention. Counts, risk, density ratio relative to background.
for N,p,cells in [(3000,.01,[(4,.5,10),(6,.1,3)]),(400,.5,[(6,.5,30)]),(1000,.1,[(6,.3,35)]*3)]:
 B=1000000
 z=np.array([rng.binomial(m,r,B) for m,r,H in cells])
 flat=np.all([(x==0)|(x==m) for x,(m,r,H) in zip(z,cells)],axis=0)
 if flat.sum()<1000:
  print("skip")
  continue
 x=rng.binomial(N,p,flat.sum())
 n=N+sum(m for m,r,H in cells)
 D=N+sum(m*H for m,r,H in cells)
 true=(N*p+sum(m*r*H for m,r,H in cells))/D
 est=(x+sum(t[flat]*H for t,(m,r,H) in zip(z,cells)))/D
 v=x/N*(1-x/N)
 V=N*v*n/(n-1)
 add=left=full=0
 for m,r,H in cells:
  h=hazard_bound(m,.05)
  full+=m*H**2*np.minimum(3/m,v)
  if h<=.5:add+=m*H**2*h*(1-h)
  else:left+=m*H**2*np.minimum(3/m,v)
 s1=full/(full+V)
 s2=left/(left+V+add)
 def coverage(var):
  return abs(logit(est)-logit(true))*est*(1-est)*D<=1.959964*np.sqrt(var)
 print(N,len(x),np.round([np.median(s1),np.median(s2)],5),sum(s2<=.1),sum(left/(left+V)<=.1))
 for hit in [coverage(V),coverage(V+add)]:
  print(round(hit.mean(),5),round(hit.std()/np.sqrt(len(x)),5))
```

```text
0.1 5
0.05 6
0.01 8
0.0625 5
3000 66163 [0.1314  0.08411] 66163 0
0.05541 0.00089
0.11976 0.00126
400 31482 [0.93088 0.     ] 31482 31482
0.0 0.0
0.1221 0.00185
1000 1592 [0.95658 0.     ] 1592 1592
0.00503 0.00177
0.99937 0.00063
```


### mix.py

```python
import numpy as np,pandas as pd,warnings
from cleverly.longitudinal import LTMLE,DynamicRegimen
from cleverly.interventions import Stochastic
from sklearn.linear_model import LinearRegression,LogisticRegression
from scipy.special import logit
warnings.filterwarnings("ignore")
rng=np.random.default_rng(861)
for N,m,H in [(3000,[4,6],[10,3]),(400,[6],[30])]:
 n=N+sum(m)
 q=np.r_[N,np.multiply(m,H)]
 q=q/q.sum()
 y=np.zeros(n)
 y[rng.choice(N,30 if N==3000 else 200,replace=False)]=1
 f=pd.DataFrame(dict(W=np.arange(n)%2,A=np.repeat(np.arange(len(q)),[N]+m),Y=y))
 rule=DynamicRegimen("mix",(Stochastic(lambda h:np.tile(q,(n,1)),"mix",density_kind="known"),))
 r=LTMLE({"mix":rule},outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),random_state=0,g_bounds=(.0001,.9999),n_folds=1).fit(f,outcome="Y",treatment=["A"],baseline=["W"],time_varying=[[]])
 e=r.estimate
 t=next(iter(r.fits["mix"].steps))
 v=np.mean((t.targeted[:N]-y[:N])**2)
 a=6
 h=1-.025**(1/a)
 add=h*(1-h)*sum(t.clever[-a:]**2)/n**2
 left=v*sum(t.clever[N:-a]**2)/n**2
 print(N,e.inference,e.psi,e.plugin_std_error,left/(left+e.variance),left/(left+e.variance+add),np.sqrt(add))
```

```text
3000 influence_curve 0.009810868335190999 0.0017825444900808815 0.11249957370832497 0.08073989241279039 0.0011867249620839424
400 influence_curve 0.34482196298504536 0.017598223772259333 0.0 0.0 0.06312454728464809
```

## Major · §§2.2a, 5 · The published study count omits inherited losses

High confidence. `plan.md:118,268–289`, `studies.md:9–24,61–72`. The rule explicitly passes a withheld mean to its contrast. The correction stream therefore loses at least **three contrasts**, not zero. The small-sample stream has 29 independent crossings on 27 draws, before inheritance. A derived contrast can pass its own check but still lose its public interval. `probes/rev6/count_sdr.py:39–46` tabulates shares without inheritance. `level_rule.py:46–68,108–151` also screens out tiny uncommon binary cells, masks out the other coefficient when only one side is flat, signs supplement loadings where `src/cleverly/inference/node_variance.py:167–180` takes absolute gradients, and inherits withholding but not a mean's label. In a shared cluster with equal opposing unit loadings the prototype adds zero versus the shipped four before division by n². The larger sigma is a conservative proxy only after subtracting both coefficients over the union. No finite sigma is justified by the other rows alone.

The changed reader at `tests/studies/sdr_repeated_properties.py:719–731` removes a fatal access error in three draws. That operational change is disclosed. **No finding of an easier numerical bias gate.** The original reader would abort, not record three bias failures. Both members of each pair have the retained SE within 6e−17 of the artifact, exactly equal between accessors on this installation. Require bit equality between live accessors and numerical tolerance for stored rows. Count public intervals separately from diagnostics. Explicitly pass statuses and reasons to descendants, then audit every changed gate with the corrected rule before claiming unchanged verdicts. The diagnostic shortcut is not universal. `src/cleverly/_inference_status.py:2599–2601` makes a constant arm's plug-in interval NaN. A supplemented level also changes band membership. Three fitted frames or a low expected count cannot establish an exact zero. See `probes/rev6/results.md:105–126` for unfinished screens.

Below, only individual flagged samples were fitted. Lines give stream, flagged draws, crossings, distinct crossing draws, caught control errors and examples. Individual correction lines give replicate, seed, rows compared, both SEs and largest artifact difference. The comparison for the simple contrast uses the fact that never has zero coefficient at A1=1.

### recount.py

```python
import warnings,numpy as np,pandas as pd
warnings.filterwarnings("ignore")
from dataclasses import replace
from tests.studies import sdr_repeated_properties as S
from tests.studies.evidence.schema import reported_inference
from cleverly._inference_status import CONSTANT_NODE_STATUS
from cleverly.exceptions import CapabilityError
for spec in S.FIT_SETS:
 family,arm,n=spec
 if not (family=="correction_necessity" or (family,arm) in [("double_robustness","both_wrong"),("small_sample_calibration","in_sample")]):continue
 table=pd.read_parquet(S.STUDY.artifacts/"property-replicates.parquet",filters=[("property","=",family)])
 hits=0
 over=[]
 bad=0
 for (p,) in S._payloads((spec,)):
  f=S._draw(p)
  mask=f.A1==1
  active=[]
  for t in (2,3):
   a,y=f[f"A{t}"],f[f"Y{t}"]
   mask=mask&(a==(f[f"Y{t-1}"]>0))&y.notna()
   for j in [0,1]:
    z=mask&(a==j)
    if y[z].nunique()==1:active.append((t,z.to_numpy(),(mask&~z).to_numpy()))
  if not active:continue
  hits+=1
  r=S.fit(f,"mechanism_correct" if family=="correction_necessity" else arm)
  for t,z,other in active:
   fit=next(v for v in r.fits.values() if v.horizon==t and v.regimen.label==S.RULE_LABEL)
   step=next(v for v in fit.steps if v.time==t)
   assert np.array_equal(z|other,step.clever!=0)
   v=min(3/z.sum(),np.mean((step.pseudo_outcome[other]-step.targeted[other])**2))
   d=v*sum(step.clever[z]**2)/len(f)**2
   if t!=3:continue
   for label in ["rule_t3","rule_vs_never_t3"]:
    e=r[S.label_estimand(label)]
    s=d/(d+e.variance)
    if s<=.1:continue
    over.append((p[2],label,round(float(s),5)))
    if family!="correction_necessity":continue
    x=replace(e,inference=CONSTANT_NODE_STATUS)
    try:x.std_error
    except CapabilityError:bad+=1
    pair=table[(table.replicate==p[2])&table.cell.str.startswith(label+"__")]
    print(p[2],p[4],len(pair),e.std_error,reported_inference(x)[0],max(abs(pair.std_error-reported_inference(x)[0])))
 print(spec,hits,len(over),len(set(x[0] for x in over)),bad,over[:5],flush=True)
```

```text
('small_sample_calibration', 'in_sample', 2000) 56 29 27 0 [(96, 'rule_t3', 0.15319), (136, 'rule_t3', 0.14049), (209, 'rule_t3', 0.2286), (209, 'rule_vs_never_t3', 0.10277), (228, 'rule_t3', 0.15313)]
('double_robustness', 'both_wrong', 1000) 29 1 1 0 [(153, 'rule_t3', 0.10144)]
8 608841307 2 0.03396548333178463 0.03396548333178463 5.551115123125783e-17
217 1680650963 2 0.025308475288404384 0.025308475288404384 2.7755575615628914e-17
815 959409187 2 0.029372631999390674 0.029372631999390674 3.469446951953614e-17
('correction_necessity', 'paired', 1000) 26 3 3 3 [(8, 'rule_t3', 0.11767), (217, 'rule_t3', 0.11346), (815, 'rule_t3', 0.10612)]
```

## Major · §2.4 · The displayed threshold can belong to the discarded column

High confidence in the defect, limited evidence on natural frequency. `plan.md:164–171,240`, `src/cleverly/validation/score.py:687–710,921–955,958–980`. The relative rule uses a common bar in outcome units. A declared scaled variance rule selects the column with the largest ratio, and sometimes displays a ratio against 1. The influence-curve rows then only diagnose. Reusing the row bar after dropping an arm gives 13.69 instead of .50 for a solved retained column. Conversely a discarded bar .05 with ratio 3 and retained bar .001 with ratio 2 yields .04 instead of 2. A fit with the latter threshold ordering would conceal failure.

Today the full declared ratio is 3 in both T16-style injections. The first line per case shows real bars, selected bar, literal ratio and corrected ratio. Counts are unmodified false alarms, disagreements at .5 and 2, then disagreements after correction. No false alarms in 100 ordinary fits. The issue concerns non-negligible residuals. Recompute max absolute score times outcome span divided by **each retained column's own threshold**. Retain fold-specific checks or the whole check if only the pooled ratio survives, also for missing outcomes and reduced rows. Ensure the broad exception in `src/cleverly/estimators/tmle.py:1536–1550` cannot silently swallow an indexing failure.

### bars.py

```python
import numpy as np,pandas as pd,warnings
from cleverly.estimators.tmle import TMLE
from cleverly.validation.score import score_check
from sklearn.linear_model import LogisticRegression,LinearRegression
from dataclasses import replace
warnings.filterwarnings("ignore"); counts=np.zeros(4,int)
for seed in range(100):
 g=np.random.default_rng(seed); a=g.binomial(1,.5,1000)
 f=pd.DataFrame(dict(A=a,W=g.normal(size=len(a)),Y=np.where(a,g.normal(40,8,len(a)),5.)))
 r=TMLE(estimands=["ey"],q_bounds=(0,100),n_folds=2,stopping="scaled_var",outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),random_state=0).fit(f,outcome="Y",treatment="A",covariates=["W"]).single()
 t=r.repeats[0].fluctuations["mean"]
 row=score_check(r).rows[0]
 counts[0]+=abs(t.score[1])*100>row.threshold
 for j,b in enumerate([.5,2.],1):
  ratios=np.array([3.,b])
  changed=replace(t,score=t.thresholds*ratios/100,rule_ratio=3.)
  rep=replace(r.repeats[0],fluctuations={"mean":changed})
  check=score_check(replace(r,repeats=(rep,)))
  bar=check.rows[0].threshold
  literal=abs(changed.score[1])*100/bar
  fixed=abs(changed.score[1])*100/t.thresholds[1]
  counts[j]+=(literal>1)!=(b>1)
  counts[3]+=(fixed>1)!=(b>1)
  if seed==0:print(t.thresholds,bar,literal,fixed)
print(counts)
```

```text
[0.00178121 0.04878495] 0.001781210872276267 13.694322128015473 0.5
[0.00178121 0.04878495] 0.001781210872276267 54.777288512061894 2.0
[  0 100   0   0]
```

## Major · §3 lines 12b, 18 · The survey stamp and bound replay erase the new reason

High confidence. `plan.md:198,205`. Nine JK1 groups, treatment at random, a 2% subgroup, treated risk .05. Of 100 ordinary panels, 69 have a constant treated level and 66 meet the label range. Installing the proposed label at the named hook loses **66/66** reasons. In seed 1 the level share is .0565. The preliminary few-cluster status beats sparse-arm, and the replicate design removes it, leaving influence_curve as today. See `src/cleverly/inference/replicate.py:115–117,745–747,868–893` and `src/cleverly/longitudinal/estimator.py:9361–9409`. This demonstrates a lost status and reason, not 66 supported labels.

The second script conditions on four zero outcomes in the small subgroup (probability 1/16 at risk .5). Loosening cumulative bounds takes the share from .0076 to .0149. `estimator.py:15845–15890,15982–15999` copies support from the original bound. All four replay reasons disappear. A different reason already makes these labels experimental. Preserve the facts independently of the winning status, then reapply after design and replay support are built. This leaves zero missing reasons in both scripts. Use a level-specific sentence. `src/cleverly/_inference_status.py:2440–2446` says “Up to a tenth” even when s1 is .93 and a supplement is the only reason to show the interval. `estimator.py:7395–7423` also says the entire regression was constant.

### survey.py

```python
import numpy as np,pandas as pd,warnings
from cleverly import ReplicateDesign
import cleverly.longitudinal.estimator as E
from cleverly.longitudinal import SDR,DynamicRegimen
from cleverly.inference.replicate import linearized_variance
from cleverly.estimators._arm_leverage import with_sparse_note
from cleverly._inference_status import CONSTANT_OUTCOME_REASON as note
from sklearn.linear_model import LinearRegression,LogisticRegression
warnings.filterwarnings("ignore")
old=E._judge_unseen_means
def judge(data,estimates,contributors,support_of,scaler):
 global share,before
 out=old(data,estimates,contributors,support_of,scaler)
 for key,e in out.items():
  s=contributors[key][0].steps[0]
  eta=s.clever*data.weights
  i=(eta!=0)&(a==0)
  v=np.mean((s.targeted[i]-s.pseudo_outcome[i])**2)
  d=v*sum(np.bincount(psu,weights=eta*a)**2)/len(a)**2
  share=d/(d+linearized_variance(e,data.replicates))
  before=e.inference
  if .01<share<=.1:out[key]=with_sparse_note(e,note)
 return out
J=9
psu=np.repeat(np.arange(J),100)
cols=tuple("jk"+str(j) for j in range(J))
rule=DynamicRegimen("mix",(lambda h:h["W"],),rule_kind="known")
def fit():
 return SDR({"mix":rule},outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),random_state=0,n_folds=1).fit(data).estimate
flat=label=lost=fixed=0;
for seed in range(100):
 g=np.random.default_rng(seed)
 a=g.binomial(1,.5,len(psu))
 w=g.binomial(1,.02,len(psu))
 y=g.binomial(1,np.where(a,.05,.3))
 if np.ptp(y[a*w==1]):continue
 flat+=1
 f=pd.DataFrame(dict(A=a,W=w,Y=y,wt=1.))
 for j,k in enumerate(cols):f[k]=(psu!=j)*J/(J-1)
 data=E.LongitudinalData.from_frame(f,outcome="Y",treatment=["A"],baseline=["W"],weights="wt",time_varying=[[]],replicates=ReplicateDesign(columns=cols,type="JK1"))
 E._judge_unseen_means=old
 base=fit()
 E._judge_unseen_means=judge
 e=fit()
 if .01<share<=.1:
  label+=1
  lost+=note not in e.support.reason
  fixed+=note not in with_sparse_note(e,note).support.reason
  if label==1:print(seed,round(share,4),base.inference,before,e.inference)
print(flat,label,lost,fixed)
```

```text
1 0.0565 influence_curve few_cluster_plugin influence_curve
69 66 66 0
```


### replay.py

```python
import warnings,numpy as np,pandas as pd
from cleverly.longitudinal import SDR,DynamicRegimen
from cleverly.longitudinal.estimator import _refit_bound,_with_support_of
from cleverly.estimators._arm_leverage import with_sparse_note
from cleverly._inference_status import CONSTANT_OUTCOME_REASON as note
from sklearn.linear_model import LinearRegression,LogisticRegression
warnings.filterwarnings("ignore")
N,m,H=9600,4,6
l=np.repeat([0,1],[N+N//H,m*(H+1)])
a=(np.arange(len(l))%(H+1)==H).astype(int)
f=pd.DataFrame(dict(W=np.tile(np.arange(len(l))%2,2),L2=np.tile(l,2),B=np.repeat([1,0],len(l)),A=np.tile(a,2)))
f["C1"]=f["C2"]=1
f.loc[len(f)-1,"C2"]=0
rule=DynamicRegimen("mix",(1,lambda h:h["L2"]),rule_kind="known")
for seed in range(4):
 f["Y"]=np.random.default_rng(seed).binomial(1,np.where(f.L2,.5,.05)).astype(float)
 f.loc[len(f)-1,"Y"]=np.nan
 hot=(f.B*f.A*f.L2==1).values
 f.loc[hot,"Y"]=0
 r=SDR({"mix":rule},g_bounds=(.1,.9),outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),censoring_learner=LogisticRegression(),n_folds=1,random_state=0).fit(f,outcome="Y",treatment=["B","A"],censoring=["C1","C2"],baseline=["W"],time_varying=[[],["L2"]])
 def share(fit,e):
  t=next(s for s in fit.steps if s.time==2)
  i=(t.clever!=0)&~hot
  v=np.mean((t.targeted[i]-t.pseudo_outcome[i])**2)
  d=v*sum(t.clever[hot]**2)/len(f)**2
  return round(d/(d+e.variance),5)
 b=_refit_bound(r,r.repeats[0],(.01,.99))
 e=r.estimate
 u=b.estimates[e.name]
 x=with_sparse_note(u,note)
 y=_with_support_of(x,e,few={e.name:None})
 print(seed,share(r.fits["mix"],e),share(b.fits["mix"],u),e.support.label,u.support.label,x.support.label,y.support.label,note in y.support.reason,note in with_sparse_note(y,note).support.reason)
```

```text
0 0.00759 0.01489 experimental experimental experimental experimental False True
1 0.00759 0.0149 experimental experimental experimental experimental False True
2 0.00759 0.0149 experimental experimental experimental experimental False True
3 0.00759 0.0149 experimental experimental experimental experimental False True
```

## Major · §3 lines 12–13 · The stored clever covariate is not always the residual coefficient

High confidence. `plan.md:105,196–199` specifies the right mathematical object but omits where to recover it. The prototype uses weight times clever everywhere (`probes/rev6/level_rule.py:20–28`). In `src/cleverly/longitudinal/baselines.py:731–740` the default Hájek curve divides by observed mass M. Its last coefficient is wC/M. With declared randomization .4, 8% treated by the rule and n=400, **81 of 1,296** constant draws out of 2,500 disagree at .10. All are shown today. Output examples give shown, M, prototype and corrected shares. Apply 1/M before squaring, which changes .09069 to .10567 and .11251 to .09886. With an estimated saturated propensity M=1, which would mask this bug.

Carry a route-specific coefficient out of each curve builder. Horvitz–Thompson uses wC directly. For final cause incidence the Hájek coefficient also includes prior survival (`baselines.py:764–782`). In stacked g-computation the coefficient is the GLM score multiplier times the propagated information solve, and may be signed or vanish (`:286–312`). The treatment learner is diagnostic only (`docs/technical-reference/sequential-baselines.md:83–116`). A fold-average fit uses n w/(V fold mass) times clever (`src/cleverly/longitudinal/sequential.py:5658–5686`). At masses .25 and .75 with two folds the first multiplier doubles and its squared share numerator quadruples. Test each against perturbations or its estimating equation, independently of the stored step.

### hajek.py

```python
import warnings,numpy as np,pandas as pd
from cleverly.longitudinal import SequentialIPW,DynamicRegimen
from cleverly.learners import GLM
warnings.filterwarnings("ignore")
rng=np.random.default_rng(747)
rule=DynamicRegimen("mix",(lambda h:h["W"],),rule_kind="known")
n=400
out=[]
for seed in range(2500):
 w=rng.binomial(1,.08,n)
 a=rng.binomial(1,.4,n)
 y=rng.binomial(1,np.where(a,.05,.2))
 i=(a*w==1)
 if not i.any() or np.ptp(y[i]): continue
 f=pd.DataFrame(dict(W=w,A=a,Y=y))
 r=SequentialIPW({"mix":rule},random_state=0).fit(f,outcome="Y",treatment=["A"],baseline=["W"],time_varying=[[]],treatment_probabilities=np.full((n,1),.4))
 e=r.estimate
 s=r.fits["mix"].steps[0]
 c=s.clever
 d=sum(c[i]**2)*min(3/i.sum(),np.var(y[(a==w)&~i]))/n**2
 mass=c.mean()
 out.append((e.supplies_inference,mass,d/(e.variance+d),d/(mass**2*e.variance+d)))
x=np.array(out)
bad=(x[:,2]>.1)!=(x[:,3]>.1); print(len(x),x[:,0].sum(),sum(bad),x[bad][:2])
```

```text
1296 1296.0 81 [[1.         1.075      0.11251038 0.09885673]
 [1.         0.91875    0.09068999 0.10566973]]
```

## Major · §§2.1–2.2a · A pooled binomial limit need not bound the weighted variance

High confidence. `plan.md:53–56,101–109`. At m=400, 399 independent units have risk .001 and one has risk .5. All zeros occur with probability .5(.999)^399 ≈ .335. Even though the unweighted mean risk is below h=.00918, the high-risk unit can dominate the variance. With relative weight 40 the true sum of squared weights times variances is about 400.4 against h(1−h)(399+1600) ≈ 18.2. Cluster sizes can play the same role. This is a limitation of the claimed sizing even with a correct unweighted limit.

A stratified sample, one rare type per arm, intervention probability .85. Cache equivalent outcome counts, use the shipped logit limits on the original and augmented variances. The same 1,989/6,000 all-zero draws at equal weights and at 40:1 give coverage .9915 and .4932 respectively after widening. Output gives weight, selected, shown today, coverage today, proposed and at .25, then MCSEs. All hits gives a one-sided 95% lower limit .9985. Unequal sampling with risk concentrated in a small stratum is the concerning case. The ratio 40 is a stress test. Use .25 under unrestricted heterogeneity or withhold if this worst case matters. Equal weights here show how conservative .25 can be.

For §2.1 itself the residual term's second moment is E[1{A=a} h² Var(Y|A,W)], including treatment probability. A cost has no distribution-free ceiling without support assumptions. A genuine known range [L,U] gives variance at most (U−L)²/4. A numerical scaling range alone need not be a population bound. Retain conservative withholding but qualify the impossibility claim.

### weight.py

```python
import numpy as np,pandas as pd,warnings
from functools import lru_cache
from cleverly.longitudinal import LTMLE,DynamicRegimen
from cleverly.interventions import Stochastic
from sklearn.linear_model import LinearRegression,LogisticRegression
from cleverly.inference.node_variance import hazard_bound
from dataclasses import replace
warnings.filterwarnings("ignore")
g=np.random.default_rng(408)
m=400
q=.85
a=np.repeat([0,1],m)
w=np.tile(np.arange(m)==0,2).astype(int)
rule=DynamicRegimen("mix",(Stochastic(lambda h:np.tile([1-q,q],(len(h["W"]),1)),"mix",density_kind="known"),))
b=hazard_bound(m,.05)
@lru_cache(None)
def check(k,z,size):
 y=np.zeros(len(w))
 y[0]=z
 y[1:k+1]=1
 f=pd.DataFrame(dict(A=a,W=w,Y=y,wt=1+(size-1)*w))
 r=LTMLE({"mix":rule},outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),random_state=0,n_folds=1).fit(f,outcome="Y",treatment=["A"],baseline=["W"],weights="wt",time_varying=[[]])
 e=r.estimate
 t=r.fits["mix"].steps[0]
 c=(t.clever*r.data.weights)[m:]/len(w)
 truth=.5*(1-q)+q*(.5*size+.001*(m-1))/(size+m-1)
 def covers(v):
  l,h=replace(e,variance=e.variance+v*sum(c*c)).plugin_interval
  return l<=truth<=h
 return e.supplies_inference,covers(0),covers(b*(1-b)),covers(.25)
flat=(g.binomial(1,.5,6000)+g.binomial(m-1,.001,6000))==0
x=g.binomial(m-1,.5,sum(flat))
z=g.binomial(1,.5,sum(flat))
for size in [1,40]:
 r=np.array([check(k,u,size) for k,u in zip(x,z)])
 p=r[r[:,0],1:]
 print(size,len(r),len(p),np.round(p.mean(0),4),np.round(p.std(0)/np.sqrt(len(p)),4))
```

```text
1 1989 1989 [0.9291 0.9915 1.    ] [0.0058 0.0021 0.    ]
40 1989 1989 [0.0498 0.4932 1.    ] [0.0049 0.0112 0.    ]
```

## Major · §§2a, 3, 4 T9 · The fast bootstrap can fail before the proposed guard helps

High confidence. Pre-existing, independent of the new variance calculation. `plan.md:178,196–201,227`. One binary baseline covariate, binary treatment and outcome, constant declared randomization, in-sample exact linear learners. Even n=500 has at most eight distinct rows, six here. Every such eligible fit reaching this compression fails. `src/cleverly/longitudinal/frequency.py:199,377` calls subset, which requires ten rows (`data.py:2792–2793`). The identity fallback at `estimator.py:11458–11473` starts too late.

Return the original panel with identity indices when distinct count is below the minimum. The script emulates that branch, then injects the planned cell for this frame. Both runs take the fast path, all 30 draws agree, no failures, same point, SE .02535 → .02638. Diagnostic bootstrap flag and widened SE survive serialization. Fix independently or track separately before relying on T9 for discrete panels.

### dedup.py

```python
import warnings,numpy as np,pandas as pd
from cleverly.longitudinal import LTMLE,DynamicRegimen
import cleverly.longitudinal.estimator as E
import cleverly.longitudinal.sequential as S
from cleverly.estimators.serialize import dumps,loads
from sklearn.linear_model import LinearRegression
warnings.filterwarnings("ignore")
g=np.random.default_rng(382)
n=500
w=g.binomial(1,.2,n)
a=g.binomial(1,.5,n)
f=pd.DataFrame(dict(W=w,A=a,Y=np.where(w,0,g.binomial(1,.3,n))))
rule=DynamicRegimen("mix",(lambda h:h["W"],),rule_kind="known")
fast=E.run_index_bootstrap
used=[]
def run(*args,**kw):
 used.append(True)
 return fast(*args,**kw)
E.run_index_bootstrap=run
def fit():
 return LTMLE({"mix":rule},outcome_learner=LinearRegression(),pseudo_learner=LinearRegression(),random_state=0,n_folds=1,n_bootstrap=30,n_jobs=1).fit(f,outcome="Y",treatment=["A"],baseline=["W"],treatment_probabilities=np.full((n,1),.5))
import cleverly.longitudinal.frequency as F
from cleverly.exceptions import DataError
try:fit()
except DataError as err:print(err)
orig=F.distinct_rows
def safe(data):
 try:return orig(data)
 except DataError as err:
  if "need at least 10" not in str(err):raise
  return data,np.arange(data.n)
F.distinct_rows=safe
base=fit()
def cells(fit):
 t=fit.steps[0]
 return (S.BoundaryCell(1,(t.clever!=0)&(a==1),0.),)
S.boundary_cells=cells
r=fit()
loaded=loads(dumps(r))
for x in [base,r,loaded]:
 e=x.estimate
 print(e.psi,e.plugin_std_error,e.bootstrap.boundary_node,x.bootstrap.n_failed)
print(len(used),np.array_equal(base.bootstrap.draws[r.estimate.name],r.bootstrap.draws[r.estimate.name]))
```

```text
subset has 6 rows; need at least 10
0.20188540971482563 0.02534985252133228 False 0
0.20188540971482563 0.02637594161644786 True 0
0.20188540971482563 0.02637594161644786 True 0
2 True
```

## Major · §§2.2a, 3 lines 12 and 15 · A zero-weight event can look like separation

High confidence. `plan.md:95–99,140,196–201`. On a two-visit survival panel with late risk .01, 38/100 draws have exactly one final event among always-treated survivors. A deletion replicate giving that unit zero weight differs from physically deleting it **38/38** times. This is a targeted deletion test, not a 38% failure rate for random deletions. Output gives constant times, cells, last root flag, status, point, SE and availability. Removing the row restores the pooled cell and the interval. The tiny change in the point is real.

`src/cleverly/longitudinal/sequential.py:5281–5288,5318–5324` checks trained rows before weights, and `estimator.py:7146–7152` still reads this list. Line 12 can find the new whole-node fact while the unchanged separation reader sees no exemption. Line 15 only adds cells for partial levels. Align the effective whole-node mask for the exemption and pooled supplement, never excusing a partially constant time. Test a zero-weight event against deletion and verify the solver's behavior before promising unchanged points. If changing the fit is excluded, explicitly document the retained no-root outcome.

### survival.py

```python
import warnings,numpy as np,pandas as pd
from cleverly.longitudinal import LTMLE
from cleverly.longitudinal.sequential import constant_nodes,boundary_cells
from sklearn.linear_model import LinearRegression,LogisticRegression
warnings.filterwarnings("ignore")
g=np.random.default_rng(99)
def fit(f):
 r=LTMLE({"yes":1},outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),random_state=0,n_folds=1).fit(f,outcome=["Y1","Y2"],treatment=["A","B"],baseline=["W"],weights="wt",time_varying=[[],[]])
 t=next(v for v in r.fits.values() if v.horizon==2)
 e=next(v for k,v in r.estimates.items() if "t=2" in k)
 return constant_nodes(t),len(boundary_cells(t)),t.steps[-1].fluctuation.rooted,e.inference,e.psi,e.plugin_std_error,e.supplies_inference
hits=total=0
for j in range(100):
 n=400
 a,b=g.binomial(1,.5,(2,n))
 y=g.binomial(1,.2,n)
 z=g.binomial(1,.01,n).astype(float)
 z[y==1]=np.nan
 i=np.flatnonzero(a*b*(y==0)*(z==1))
 if len(i)!=1:continue
 f=pd.DataFrame(dict(A=a,B=np.where(y,np.nan,b),Y1=y,Y2=z,W=g.normal(size=n),wt=1.))
 f.loc[i,"wt"]=0
 total+=1; current=fit(f)
 drop=fit(f.drop(i))
 if hits==0:print(current,drop)
 hits+=int(not current[-1] and drop[-1])
print(total,hits)
```

```text
((), 0, False, 'separated_score_plugin', 0.2036858980711714, 0.02793626566241866, False) ((2,), 1, True, 'influence_curve', 0.2036858871403621, 0.033378137071108684, True)
38 38
```

## Minor · §§2.2a, 4 · T14e conflates nonconvergence with separation

High confidence. `plan.md:140,196,237`. The ordinary positive-weight intercept fluctuation has a finite root when a scored level varies. The score changes sign at the two limits. In `src/cleverly/fluctuation/iterative.py:594–596` rooted means no separation record. A declared bound can exclude the root without creating such a record (`src/cleverly/longitudinal/sequential.py:4969–5039`). In 40 of 100 ordinary panels with a flat treated level, imposing the deliberately incompatible bound [.25,.9] produced 40 such failures and zero separated statuses. The plan correctly leaves separation separate. To make T14e discriminating, use a fold-average fit with separation inside one fold (`sequential.py:6762–6779,6918`) or inject a separation record, and assert the precondition. Handle bound exclusion explicitly if the intent really includes every missing root. The script's final counts give qualifying panels, exclusions, separations, shown exclusions, missed exclusions if checked explicitly, and pooled constants.

### root.py

```python
import warnings,numpy as np,pandas as pd
from cleverly.longitudinal import LTMLE,DynamicRegimen
from cleverly.longitudinal.estimator import _separated
from cleverly.longitudinal.sequential import constant_nodes
from sklearn.linear_model import LinearRegression,LogisticRegression
warnings.filterwarnings("ignore")
rng=np.random.default_rng(466)
counts=np.zeros(6,int)
rule=DynamicRegimen("mix",(lambda h:h["W"],),rule_kind="known")
for j in range(100):
 a=rng.binomial(1,.5,400)
 w=rng.binomial(1,.1,400)
 y=rng.binomial(1,np.where(a,.05,.2))
 if not sum(a*w) or np.ptp(y[a*w==1]):continue
 f=pd.DataFrame(dict(A=a,W=w,Y=y))
 for i,bound in enumerate([None,{1:(.25,.9)}]):
  r=LTMLE({"mix":rule},node_bounds=bound,outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),random_state=0,n_folds=1).fit(f,outcome="Y",treatment=["A"],baseline=["W"],time_varying=[[]])
  fit=r.fits["mix"]
  t=fit.steps[0].fluctuation
  fail=t.failure=="bound_excludes_data"
  if counts[0]<=1:print(j,bound,constant_nodes(fit),t.failure,t.rooted,_separated(fit),r.estimate.inference)
  counts+=np.array([i==0,fail,_separated(fit),fail and r.estimate.supplies_inference,fail and not (_separated(fit) or fail),bool(constant_nodes(fit))])
print(counts)
```

```text
0 None () None True False influence_curve
0 {1: (0.25, 0.9)} () bound_excludes_data True False influence_curve
2 None () None True False influence_curve
[40 40  0 40  0  0]
```

## Minor · §§2.2, 3 lines 3–5 · Modifier patterns need their own edge cases

High confidence in the helpers. `plan.md:187–189,220,243`. The separate comparison at `src/cleverly/estimators/tmle.py:12966–12997` uses exact uniqueness and also serves calibration (`src/cleverly/effect_curves.py:3026–3040`). Route this comparison through one_value as well. Otherwise changing .3 to .1+.2 in a single modifier cell removes both codes. Empty-weight patterns are legal at the weight validator (`src/cleverly/msm.py:2374–2382`). With two terms, three patterns and only two contributing cells the unlimited helper reports both codes while limit=2 aborts. The plan's stated positive-cell qualification is necessary. Filter zero-mass patterns before counting or leave the scan unlimited for those designs. Pin this case in T19. I did not establish that a public fit accepts every synthetic design.

Zero weights and missing observations pass the direct helper check. A separate extreme-scale limitation is that a scored 10^15 elsewhere makes even 0 and 1 constant by the proposed tolerance. Document the scale assumption. A declared measurement resolution would be safer for mixed scales.

### edges.py

```python
import numpy as np
from types import SimpleNamespace
from cleverly.estimators.tmle import _coefficients_on_constant_cells as codes
from cleverly.inference._projection_leverage import distinct_rows
from cleverly.inference.influence import constant_outcome_cells
a=np.tile([0,0,1,1],3)
x=np.repeat(np.arange(3),4)
D=np.stack([np.ones_like(x),x],axis=1)
d=np.stack([D,D],axis=1)
w=np.stack([x<2,x<0],axis=1).astype(float)
y=np.array([.3,.3,1,0,1,0,1,0,0,1,0,1])
def read():
 return sorted(codes(y,a,x>=0,x>=0,msm=SimpleNamespace(design=d,weights=w,arms=(0,1)),contrast=None))
print(read(),distinct_rows(d,w,np.arange(len(x)),limit=2))
y[1]=.1+.2
print(read(),np.ptp(y[:2]),8*np.finfo(float).eps)
z=np.array([5.,5.,7.,np.nan,0.,1.])
wt=np.array([1.,1.,0.,1.,1.,1.])
print(sorted(constant_outcome_cells(z,[0,0,0,0,1,1],np.arange(6),weights=wt,observed=np.isfinite(z))))
for M in [1.,1e6,1e15]:
 print(M,8*np.finfo(float).eps*M,1<=8*np.finfo(float).eps*M)
```

```text
[0.0, 1.0] None
[] 5.551115123125783e-17 1.7763568394002505e-15
[0]
1.0 1.7763568394002505e-15 False
1000000.0 1.7763568394002505e-09 False
1000000000000000.0 1.7763568394002505 True
```

## Minor · §§2a, 5, 8 · A stopped or incomplete gate needs an explicit decision

High confidence. `plan.md:179,289,324–326` alternates between turning red and any change. It does put the highest-risk refits early. It leaves a fatal reader failure, missing evidence, and a new conditional coverage failure with unchanged registered bias outside that test. Freeze the comparator and public availability counts first. Stop on a lost pass or uncomputable required gate, report other changes separately, and check the conditional examples before the expensive floor replay. Repeat the affected checks after point and consumer changes. No evidence that a gate actually turned red.

## What passed and what the implementation must preserve

- **No finding on the core point-arm decision.** A constant sample cannot distinguish a known structural zero from a missed tail. The scores, residual read sets and outcomes in original units are the right starting point. Preserve empty reads for observed-law means, keep the ATT/ATC metadata separate, and intersect observation, weight, stratum and intermediate masks on the same indices. See `src/cleverly/estimators/direct_effect.py:365–379`, `targets/builtin.py:1078–1116` and `estimators/tmle.py:11840–11917` under the same source root.
- **No finding on subtracting shared coefficients before sizing.** The extra checks below use the same rows under both interventions. The unscaled contrast in the first test is a comparison with the per-100 failure. In the second, opposite, shared and identical interventions give 1, .97561 and 0 on 1,737 joint constant draws out of 45,000. Opposite levels are disjoint. Within a cluster the absolute values must be summed before squaring. The larger sigma on an overlap is a convention, with no coverage proof.
- **All levels constant at different values** is reachable, as the third script shows. Today the pooled node is not constant. Specify s1=1 and s2=0 for no remaining exposure, s2=1 for positive remaining exposure with no varying rows, and zero for a fully cancelling contrast's own numerator before inheritance. This avoids 0/0 or infinity times zero. At m=4 the small cell remains, at 6 and 20 both receive supplements. State explicitly that the count criterion for the mixed case does not extend to a whole constant node. The latter's existing small-m calculation is not a uniform variance bound either.


### contrast.py

```python
from collections import Counter
import warnings,numpy as np,pandas as pd
from cleverly.interventions import Stochastic
from cleverly.longitudinal import SDR,DynamicRegimen
from sklearn.linear_model import LinearRegression,LogisticRegression
warnings.filterwarnings("ignore")
g=np.random.default_rng(345)
N,m=400,10
n=N+m
def mix(q,label):
 return DynamicRegimen(label,(Stochastic(lambda h:np.tile([1-q,q],(n,1)),label,density_kind="known"),))
z=g.binomial(m,.15,6500)
u=z[(z==0)|(z==m)]
f=pd.DataFrame(dict(A=(np.arange(n)>=N).astype(int),W=(np.arange(n)%10==0).astype(int)))
out=[]
for (a,b,c),freq in Counter(zip(g.binomial(40,.2,len(u)),g.binomial(360,.2,len(u)),u)).items():
 y=np.zeros(n)
 for j,k in enumerate((b,a)):y[np.flatnonzero(f.W==j)[:k]]=1
 y[N:]=c/m
 f["Y"]=y
 r=SDR({"hi":mix(.04,"hi"),"lo":mix(.02,"lo")},reference="lo",outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),random_state=0,n_folds=1).fit(f,outcome="Y",treatment=["A"],baseline=["W"],time_varying=[[]])
 h,l=[f"ey_regimen[{s}]" for s in ["hi","lo"]]
 d=r.contrast(lambda x:x[0]-x[1],[h,l],gradient=lambda x:np.array([1.,-1.]))
 def parts(lab):
  s=next(iter(r.fits[lab].steps))
  return s.clever[N:],min(3/m,np.mean((s.targeted[:N]-y[:N])**2))
 x,v=parts("hi")
 t,w=parts("lo")
 def share(x,v,e):
  b=sum(x*x)*v/n**2
  return b/(b+e.variance)
 lo,hi=d.plugin_interval
 out.extend([(d.supplies_inference,max(share(x,v,r[h]),share(t,w,r[l])),share(x-t,max(v,w),d),lo<=-.001<=hi)]*freq)
shown,s1,s2,cover=np.array(out).T
print(len(u),sum(shown),max(s1),min(s2),cover.mean(),cover.std()/np.sqrt(len(u)))
```

```text
1285 1285.0 0.06485905714817516 0.9455799575510003 0.9883268482490273 0.0029963517738514386
```


### pairs.py

```python
import numpy as np
rng=np.random.default_rng(3457)
N=400
m=10
B=45000
a=rng.binomial(m,.15,B)
b=rng.binomial(m,.85,B)
idx=((a==0)|(a==m))&((b==0)|(b==m))
x=rng.binomial(N,.2,sum(idx))/N
print(sum(idx))
for left,right in [([.96,.04,0],[.96,0,.04]),([.96,.04,0],[.98,.02,0]),([.96,.04,0],[.96,.04,0])]:
 # Common control and two separate rare arms. Saturated, same rows for both policies.
 l,r=np.array(left),np.array(right)
 v=x*(1-x)
 def share(p):
  hidden=v*np.sum(p[1:]**2)/m
  measured=v*p[0]**2/N
  return np.divide(hidden,hidden+measured,out=np.zeros_like(v),where=hidden+measured>0)
 d=l-r
 print(round(share(l).mean(),5),round(share(r).mean(),5),round(share(d).mean(),5))
```

```text
1737
0.06494 0.06494 1.0
0.06494 0.01639 0.97561
0.06494 0.06494 0.0
```


### opposite.py

```python
import warnings,numpy as np,pandas as pd
from cleverly.longitudinal import LTMLE,DynamicRegimen
from cleverly.interventions import Stochastic
from cleverly.longitudinal.sequential import constant_nodes
from sklearn.linear_model import LinearRegression,LogisticRegression
warnings.filterwarnings("ignore")
g=np.random.default_rng(34)
for m in [4,6,20]:
 n=200+m
 a=np.arange(n)>=200
 f=pd.DataFrame(dict(W=g.normal(size=n),A=a.astype(int),Y=a.astype(float)))
 def plan(q,s):
  return DynamicRegimen(s,(Stochastic(lambda h:np.tile([1-q,q],(n,1)),s,density_kind="known"),))
 r=LTMLE({"a":plan(.4,"a"),"b":plan(.5,"b")},reference="a",outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),random_state=0,n_folds=1).fit(f,outcome="Y",treatment=["A"],baseline=["W"],time_varying=[[]])
 print(m,constant_nodes(r.fits["a"]),[(e.inference,round(e.psi,5)) for e in r.estimates.values()])
```

```text
4 () [('influence_curve', 0.4), ('sparse_arm_plugin', 0.5), ('sparse_arm_plugin', 0.1)]
6 () [('influence_curve', 0.4), ('sparse_arm_plugin', 0.5), ('sparse_arm_plugin', 0.1)]
20 () [('influence_curve', 0.4), ('influence_curve', 0.5), ('influence_curve', 0.1)]
```


### Route audit for §3, lines 12–15

References here are under `src/cleverly/longitudinal` unless marked otherwise. These are implementation requirements and tests for the findings above. Where no failure was established, they are not counted again.

- **No finding on separating the two decisions.** Keep the whole-node exemption and the partial-level test distinct. An earlier constant prediction is insufficient. At each actual horizon use the observed repeated response, which can return to zero, or the appropriate event for subjects retained and still at risk, excluding earlier events (`data.py:2701–2734,3491,4943–4963`). Include held treatments and cause-specific competing events. Check the treatment type at that step on mixed panels. A unique continuous dose does not define a categorical cell.
- Ordinary sequential steps use weight times clever (`sequential.py:5515–5535`). Check SDR (`sdr.py:893–916,955–968`), incremental interventions (`ipsi.py:661–674`) and analytic and learned Riesz multipliers (`src/cleverly/riesz/longitudinal.py:570–580,707–737,1302`) on their own scales. Respect existing refusals. See the baseline finding for the three different coefficients and fold averages. Preserve the existing IPW all-cause check.
- Skip a step search on pooled g-formula (`gformula.py:2606–2614,2648–2674`), and guard empty steps and hazard-specific fits before indexing (`hazard.py:5977–5986`, `collaborative.py:3235–3243`, `separable.py:1620–1628`). Include hazard working models in the guard. No finding on leaving hazard inference alone. For iterated-mean working models, obtain the actual projection row even outside floor-matched designs (`estimator.py:7559–7561,7622–7666`). Test every contributing regimen and horizon. Boundary means at 0 or 1 may already be refused (`msm.py:709–731`). For isotonic pooling track contributors to each pooled point and separately the unprojected values used for bands (`estimator.py:5041–5098,11365–11409`).
- Variance already includes node terms at the suggested hook (`estimator.py:6387–6400,6550,6601–6606,6847`, `src/cleverly/inference/influence.py:5476`). Compute s1 by omitting only the new cells, preserving pooled terms and cluster cross products. Use the actual absolute-gradient implementation for the supplemented variance. Pass eligible cells or add data and alpha to `sequential.py:5292,5381`. The existing `BoundaryNode.level` is the estimate, so store treatment code separately (`src/cleverly/inference/node_variance.py:108–123`).
- Respect the reach restrictions for repeats, policies, separable, learned, fold-average, continuous and isotonic fits (`estimator.py:12726–12742`). Collect reasons across draws even at equal status rank (`src/cleverly/inference/influence.py:5668–5698`). Preserve them through score and sparse-history stamps and after combining medians, jackknife, replicate and survey results (`estimator.py:7043,9361–9409`). Withheld refits fail and the existing node term is added once (`src/cleverly/inference/replicate.py:1056–1089,1137`, `cluster_jackknife.py:628–675,841` in that directory). Explicitly distinguish linearized screening from a reported-variance claim. With numerator 1 and variance 10 the share is .091, with replacement variance 5 it is .167. Recheck after replacement if the latter is the intended promise.
- Propagate through later contrasts, ratios, restricted means and lost time, and totals (`estimator.py:2988,3177,3589,3826,11864`), save/load including absent fields on old objects (`:3940`), and fresh bound decisions (`:15789,15812,15982`). Bootstrap draws need the curve even when a public interval would be withheld (`frequency.py:503`, `estimator.py:12071`). Check band membership on the original fit (`:11516,12422`). Qualify `plan.md:33` so an excluded node can leave a family band on the others.

### Tests and feasibility

No further finding on the feasibility of the whole-arm change or on T1–7, T10–13, T15 and T17 by inspection. T8 needs expected names as well as equality, since both sets can be wrong. T9 needs a successful full-sample guard on low-cardinality data. T14 and T14a need the revised cost decision. In T14b–d test exact .01 and .10, h at equality, the two different denominators, cancellation, all-flat cells and an independently computed coefficient. T14e and T16 need the preconditions above. T14f should check all three recovered reads and distinguish OPEN, PASS and FAIL for floors. Extend T18 to the §6 consumers including tilts, refutation, validation and assessment, truncation and E-values. Add the zero-mass pattern to T19. In T20 check the p-value and the actual TOC(1) reason. The tests are prospective. Passing these examples could establish implementation agreement without establishing coverage.

## Limits

I read the specified plan material, the named documentation and relevant shipped code. I ran selected fits, simulated small laws, inspected saved rows and reproduced individual seeds. I did not run a suite or a registered study. Missing canonical rows, including the few-cluster parquet files, prevent a full verdict replay. I established no changed registered numerical verdict. The plans for future builders, labels and replays were evaluated with local calculations or temporary in-process substitutions. No release implementation exists to test end to end. The experiments measure frequencies under the stated laws, not across users. Conditional coverage means coverage among constant draws meeting the indicated availability or label filter. A zero empirical MCSE at a boundary is not zero uncertainty.

## Commands and tools used

- PowerShell with `git -C plans rev-parse HEAD`, `git -C tmle rev-parse HEAD`, `git -C tmle status --short --untracked-files=no`, `rg`, `rg --files`, `Get-Content`, `Get-ChildItem`, `Get-Item`, `Select-String`, `Select-Object`, `Where-Object`, `ForEach-Object`, `Resolve-Path`, `Get-Date`, `New-Item`, `Set-Content`, `Add-Content` and `Tee-Object`.
- Set `PYTHONDONTWRITEBYTECODE=1`, resolved `tmle/src` and `tmle` in that order for `PYTHONPATH`, used `tmp` for temporary files. Ran `env/Scripts/python.exe scratch/<name>.py` for the scripts printed above and exploratory variants, with NumPy, pandas, scikit-learn and the shipped library and study helpers. Used Python for report assembly and source/output checks. All report files are in scratch.
